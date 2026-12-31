#!/usr/bin/env python3
"""
scripts/run_tests.py — run the suite and report what it actually did.

    python scripts/run_tests.py                           # the fast tier, in parallel
    python scripts/run_tests.py --all                     # and the slow tier (what CI runs)
    python scripts/run_tests.py tests.test_cli            # one module
    python scripts/run_tests.py -j 1                      # one module at a time
    python scripts/run_tests.py --max-skips 25            # fail on silent skips
    python scripts/run_tests.py --one-process tests.test_x   # all in this process

Everything it prints is also written to ``test-results.txt`` in the repository
(gitignored; ``--report FILE`` to put it elsewhere), in UTF-8 whatever the
console's code page, with a heading saying which code it ran: the file to
open, read or pass on.

Each module in its own process (V3.90)
--------------------------------------
Until V3.90 every module ran in this one process, one after another. Two
things came of it. A full run took 25 minutes on four cores that sat three
quarters idle. And **one crash lost the whole run**: on the owner's Windows PC
Chromium lost its graphics context inside ``test_app_smoke``, the process
aborted, and no summary was printed, so the tests that had failed before it
could not be named. Now each module is a child process, ``-j`` of them at a
time (the most it has measured first, so the run does not end waiting on one
long module), and each child writes every test's outcome to a file as it
happens. A child that dies is reported with how it ended, the test it was in,
and the end of its output, and the other modules' results stand.

And its own temp folder, gone when it ends (V4.64)
--------------------------------------------------
Leaving with ``os._exit`` (below) also leaves everything a test put in the
temp folder: a throwaway catalogue for most modules, whole built websites for
some, 1.2 GB a run. Twenty-two runs filled a disk of 30 GB, and the run that
found it full died halfway. Each child is now given a folder of its own to
call temp, inside the run's, and that goes when the child has ended.

The slow tier
-------------
Tests marked ``@slow`` in ``tests/_support.py`` (the website builds, the
re-derivations from the point cache, the 3D render probes: half the suite's
time) skip unless ``--all`` or ``RUN_SLOW=1``. They are counted apart from the
other skips, so ``--max-skips`` still means what it meant: a missing dependency
fails the run, and leaving the slow tier out at a desk does not.

Why not ``python -m unittest discover -s tests -t .``
------------------------------------------------------
Still correct at a desk, where a person reads the summary. Unfit to be the only
thing CI looks at:

* **With PyQt6-WebEngine installed a process exits 139 at teardown, after the
  summary** (``Release of profile requested but WebEnginePage still not
  deleted``). It is WebEngine shutdown, not test code. Every process here takes
  its verdict from its own results and leaves with ``os._exit`` before
  interpreter teardown gets the chance.
* **A skipped test is a pass to CI.** Without the Qt runtime ~156 widget tests
  skip; without WebEngine another 47; without rasterio/pyproj 42. That is how
  PDF export raised ``NameError`` on every call for four minor versions behind
  a green suite. ``--max-skips`` turns a lost dependency into a failure, and
  every skip reason is printed with its count.

Modules are loaded by dotted name (``tests.test_x``), which imports the
``tests`` package first, so the offline guard and the suite's Chromium flags in
``tests/__init__.py`` are in place exactly as they are under ``-t .``.
"""

from __future__ import annotations

import argparse
import collections
import faulthandler
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMES_FILE = os.path.join(ROOT, ".test-times.json")   # gitignored
SLOW_TIER = "slow tier"                               # tests/_support.py's word
DEFAULT_JOBS = min(os.cpu_count() or 1, 8)
MODULE_TIMEOUT_S = 1200
REPORT_FILE = os.path.join(ROOT, "test-results.txt")  # gitignored


class Both:
    """What the run prints, on the screen and in the report file.

    The file is written in UTF-8 whatever the console's code page. That is
    why it exists: on Windows, output sent on to a file or a pipe is encoded
    in the code page, and the first failure whose message holds an arrow ended
    the report with ``UnicodeEncodeError``, so a person who saved the output
    to share lost exactly the part worth sharing."""

    def __init__(self, screen, file=None):
        self.screen, self.file = screen, file

    def write(self, text: str) -> int:
        self.screen.write(text)
        if self.file:
            self.file.write(text)
        return len(text)

    def flush(self) -> None:
        self.screen.flush()
        if self.file:
            self.file.flush()


def run_heading(argv: list[str]) -> str:
    """The report file's first lines: what was run, on which code, where."""
    import platform

    def git(*a: str) -> str:
        try:
            return subprocess.run(["git", *a], cwd=ROOT, capture_output=True,
                                  text=True, encoding="utf-8", errors="replace",
                                  timeout=10).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return ""
    branch = git("rev-parse", "--abbrev-ref", "HEAD") or "?"
    commit = git("rev-parse", "--short", "HEAD") or "?"
    changed = git("status", "--porcelain", "--untracked-files=no")
    return (f"Prairie Crocus test run, {time.strftime('%Y-%m-%d %H:%M')}\n"
            f"code:    {branch} at {commit}"
            f"{', with uncommitted changes' if changed else ''}\n"
            f"python:  {platform.python_version()} on {platform.platform()}\n"
            f"command: python scripts/run_tests.py {' '.join(argv)}".rstrip()
            + "\n\n")


def all_test_modules() -> list[str]:
    """Every ``tests/test_*.py`` as a dotted module name, sorted."""
    names = sorted(f[:-3] for f in os.listdir(os.path.join(ROOT, "tests"))
                   if f.startswith("test_") and f.endswith(".py"))
    return [f"tests.{n}" for n in names]


def first_line(reason: str) -> str:
    reason = (reason or "").strip()
    return reason.splitlines()[0] if reason else "(no reason given)"


def is_slow_tier(reason: str) -> bool:
    return first_line(reason).startswith(SLOW_TIER)


def skip_summary(reasons) -> list[tuple[int, str]]:
    """``(count, reason)`` pairs, most frequent first."""
    counts = collections.Counter(first_line(r) for r in reasons)
    return sorted(((n, r) for r, n in counts.items()), key=lambda x: (-x[0], x[1]))


# ── a child: one module, every outcome written as it happens ─────────────────

def run_child(module: str, events_path: str, timeout_s: float) -> None:
    """Run one module here and write one JSON line per event to
    ``events_path``: ``start`` and ``end`` for each test, then ``done``.
    Written and flushed as they happen, so a crash leaves the record of every
    test before it and the name of the one it was in."""
    os.chdir(ROOT)
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    faulthandler.enable()
    # A module that hangs prints every thread's stack and ends, so the parent
    # reports where it was rather than only that it never finished.
    faulthandler.dump_traceback_later(timeout_s, exit=True)
    log = open(events_path, "w", encoding="utf-8")

    def say(**event):
        log.write(json.dumps(event) + "\n")
        log.flush()

    import tests  # noqa: F401  -- the offline guard and Chromium flags, first
    try:  # before any QApplication, or the window tests skip (CLAUDE.md)
        import PyQt6.QtWebEngineWidgets  # noqa: F401
    except Exception:  # noqa: BLE001
        pass

    class Recorder(unittest.TextTestResult):
        current = None

        def startTest(self, test):                         # noqa: N802
            self.current, self.outcome, self.why = test, "ok", []
            self.t0 = time.perf_counter()
            say(e="start", t=test.id())
            super().startTest(test)

        def stopTest(self, test):                          # noqa: N802
            super().stopTest(test)
            say(e="end", t=test.id(), o=self.outcome,
                s=round(time.perf_counter() - self.t0, 3),
                why="\n".join(self.why))
            self.current = None

        def _note(self, test, outcome, why):
            mine = self.current is not None and (
                test is self.current
                or getattr(test, "test_case", None) is self.current)
            if not mine:
                # setUpClass or setUpModule failing or skipping: no test was
                # started, so the outcome is its own line.
                say(e="end", t=str(test), o=outcome, s=0.0, why=why, alone=True)
                return
            rank = {"ok": 0, "skip": 1, "fail": 2, "error": 3}
            if rank[outcome] > rank[self.outcome]:
                self.outcome = outcome
            self.why.append(why)

        def addFailure(self, test, err):                   # noqa: N802
            super().addFailure(test, err)
            self._note(test, "fail", self.failures[-1][1])

        def addError(self, test, err):                     # noqa: N802
            super().addError(test, err)
            self._note(test, "error", self.errors[-1][1])

        def addSkip(self, test, reason):                   # noqa: N802
            super().addSkip(test, reason)
            self._note(test, "skip", reason)

        def addUnexpectedSuccess(self, test):              # noqa: N802
            super().addUnexpectedSuccess(test)
            self._note(test, "fail", "unexpected success")

        def addSubTest(self, test, subtest, err):          # noqa: N802
            super().addSubTest(test, subtest, err)
            if err is None:
                return
            if issubclass(err[0], test.failureException):
                self._note(subtest, "fail", self.failures[-1][1])
            else:
                self._note(subtest, "error", self.errors[-1][1])

    t0 = time.perf_counter()
    try:
        suite = unittest.defaultTestLoader.loadTestsFromName(module)
    except Exception as exc:  # noqa: BLE001
        say(e="end", t=module, o="error", s=0.0, alone=True,
            why=f"could not load the module: {exc!r}")
    else:
        unittest.TextTestRunner(stream=sys.stderr, resultclass=Recorder,
                                verbosity=1).run(suite)
    say(e="done", s=round(time.perf_counter() - t0, 3))
    log.close()
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)


# ── the parent: schedule the children and read what they wrote ───────────────

class Module:
    """One module's child process and what it reported."""

    #: How long a path to a child's temp folder may be. Chromium keeps a socket
    #: some 45 characters below it, and a socket's whole path may have 104 on
    #: macOS, whose own temp folder is half of that already.
    TEMP_PATH_MAX = 58

    def __init__(self, name: str, folder: str, number: int = 0):
        self.name = name
        self.temp = os.path.join(folder, f"t{number}")
        stem = name.replace(".", "_")
        self.events_path = os.path.join(folder, stem + ".jsonl")
        self.log_path = os.path.join(folder, stem + ".log")
        self.proc = None
        self.started = 0.0
        self.seconds = 0.0
        self.code = None
        self.killed = False
        self.events: list[dict] = []

    def start(self, env: dict, timeout_s: float) -> None:
        self.started = time.monotonic()
        self._log = open(self.log_path, "wb")
        if os.name == "nt" or len(self.temp) <= self.TEMP_PATH_MAX:
            os.makedirs(self.temp, exist_ok=True)
            env = dict(env, TMPDIR=self.temp, TEMP=self.temp, TMP=self.temp)
        self.proc = subprocess.Popen(
            [sys.executable, os.path.abspath(__file__), "--child", self.name,
             self.events_path, str(timeout_s)],
            stdout=self._log, stderr=subprocess.STDOUT, env=env, cwd=ROOT)

    def poll(self, kill_after_s: float) -> bool:
        """True once the child has ended (killed if it overran)."""
        if self.proc.poll() is None:
            if time.monotonic() - self.started < kill_after_s:
                return False
            self.proc.kill()
            self.proc.wait()
            self.killed = True
        self.code = self.proc.returncode
        self.seconds = time.monotonic() - self.started
        self._log.close()
        self.events = _read_events(self.events_path)
        shutil.rmtree(self.temp, ignore_errors=True)
        return True

    # What the events say.

    def ends(self) -> list[dict]:
        return [e for e in self.events if e.get("e") == "end"]

    def finished(self) -> bool:
        return any(e.get("e") == "done" for e in self.events)

    def crashed(self) -> bool:
        return self.killed or not self.finished()

    def running_when_it_ended(self) -> str:
        ended = {e["t"] for e in self.ends()}
        started = [e["t"] for e in self.events if e.get("e") == "start"]
        open_ = [t for t in started if t not in ended]
        return open_[-1] if open_ else ""

    def bad(self) -> list[dict]:
        return [e for e in self.ends() if e["o"] in ("fail", "error")]


def _read_events(path: str) -> list[dict]:
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    break  # the line the crash cut short
    except OSError:
        pass
    return out


def how_it_ended(code: int, killed: bool, timeout_s: float) -> str:
    if killed:
        return f"did not finish in {timeout_s:.0f} s and was stopped"
    if code is None:
        return "never started"
    if code < 0:
        try:
            return f"was ended by {signal.Signals(-code).name}"
        except ValueError:
            return f"was ended by signal {-code}"
    if code > 255:   # a Windows status code
        known = {0xC0000005: "an access violation",
                 0xC0000409: "how Windows ends a program that aborts",
                 0xC00000FD: "a stack overflow"}
        what = known.get(code & 0xFFFFFFFF)
        return f"ended with code {code & 0xFFFFFFFF:#x}" + (f", {what}" if what else "")
    if code == 3 and os.name == "nt":
        return "ended with code 3, how Windows reports an abort"
    if code == 0:
        return "ended before writing its results"
    return f"ended with code {code}"


def output_tail(path: str, lines: int = 30) -> list[str]:
    """The end of a child's output; from a fatal error on, where there is one,
    because that is the part that says where it died."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read().splitlines()
    except OSError:
        return []
    for marker in ("Fatal Python error", "Timeout (0:", "Traceback (most recent"):
        at = [i for i, line in enumerate(text) if line.startswith(marker)]
        if at:
            return text[at[-1]:at[-1] + 45]
    return text[-lines:]


def load_times(tier: str) -> dict:
    try:
        with open(TIMES_FILE, encoding="utf-8") as f:
            return json.load(f).get(tier, {})
    except (OSError, ValueError, AttributeError):
        return {}


def save_times(tier: str, modules: list[Module]) -> None:
    try:
        with open(TIMES_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    tier_times = data.setdefault(tier, {})
    for m in modules:
        if not m.crashed():
            tier_times[m.name] = round(m.seconds, 2)
    try:
        with open(TIMES_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=0, sort_keys=True)
    except OSError:
        pass


def plural(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def minutes(seconds: float) -> str:
    seconds = int(round(seconds))
    return f"{seconds // 60} min {seconds % 60} s" if seconds >= 60 else f"{seconds} s"


def run_parallel(names: list[str], args, env: dict) -> int:
    tier = "all" if args.all else "fast"
    known = load_times(tier)
    # The longest first, as last measured; one never measured before is taken
    # to be long, so a new slow module cannot be the last one started.
    order = sorted(names, key=lambda m: -known.get(m, float("inf")))
    folder = tempfile.mkdtemp(prefix="run_tests_")
    # One seeded catalogue for the whole run, made by the first module to ask
    # (tests/_support.temp_db): a copy is milliseconds, a seed most of a second.
    env = dict(env, PRAIRIE_CROCUS_TEST_TEMPLATE=os.path.join(folder, "template"))
    waiting = [Module(n, folder, i) for i, n in enumerate(order)]
    running: list[Module] = []
    done: list[Module] = []
    out = args.out
    print(f"{plural(len(names), 'module')}, {'every tier' if args.all else 'the fast tier (--all adds the slow tier)'}, "
          f"{args.jobs} at a time.", file=out, flush=True)
    column = 0
    wall0 = time.monotonic()
    try:
        while waiting or running:
            while waiting and len(running) < args.jobs:
                m = waiting.pop(0)
                m.start(env, args.module_timeout)
                running.append(m)
            time.sleep(0.05)
            for m in list(running):
                if not m.poll(args.module_timeout + 30):
                    continue
                running.remove(m)
                done.append(m)
                mark = "C" if m.crashed() else ("F" if m.bad() else ".")
                if args.verbose or mark != ".":
                    if column:
                        print(file=out)
                        column = 0
                    word = {"C": "CRASHED", "F": "FAILED ", ".": "ok     "}[mark]
                    print(f"{word} {m.name:<44} {m.seconds:6.1f} s  "
                          f"({plural(len(m.ends()), 'test')})", file=out, flush=True)
                    continue
                print(".", end="", file=out, flush=True)
                column += 1
                if column == 60:
                    print(f" {len(done)}/{len(names)}", file=out, flush=True)
                    column = 0
    except KeyboardInterrupt:
        for m in running:
            m.proc.kill()
        print("\nstopped", file=out)
        return 130
    if column:
        print(file=out)
    wall = time.monotonic() - wall0
    save_times(tier, done)
    ok = report(done, names, args, wall, out)
    if ok:
        shutil.rmtree(folder, ignore_errors=True)
    else:
        print(f"each module's whole output is in {folder}", file=out)
    say_where_the_report_is(args, sys.stdout)
    print("RESULT: " + ("OK" if ok else "FAILED"), file=out, flush=True)
    return 0 if ok else 1


def say_where_the_report_is(args, screen) -> None:
    """On the screen only, and before RESULT, which stays the last line."""
    if args.out.file:
        print(f"this report is saved in {os.path.abspath(args.report)}", file=screen)


def report(done: list[Module], names: list[str], args, wall: float, out) -> bool:
    bad = [(m, e) for m in done for e in m.bad()]
    crashed = [m for m in done if m.crashed()]
    for m, e in bad:
        print(f"\n{'=' * 70}\n{e['o'].upper()}: {e['t']}\n{'-' * 70}\n"
              f"{e.get('why', '').rstrip()}", file=out)
    for m in crashed:
        inside = m.running_when_it_ended()
        print(f"\n{'=' * 70}\nCRASHED: {m.name} "
              f"{how_it_ended(m.code, m.killed, args.module_timeout)}", file=out)
        print(("while running " + inside) if inside else
              "between tests (loading the module, a class's setup, or after)", file=out)
        print(f"{plural(len(m.ends()), 'test')} had reported before it ended. "
              "The end of its output:", file=out)
        for line in output_tail(m.log_path):
            print("    " + line, file=out)

    ends = [e for m in done for e in m.ends()]
    run = [e for e in ends if not e.get("alone")]
    skips = [e for e in ends if e["o"] == "skip"]
    slow = [e for e in skips if is_slow_tier(e.get("why", ""))]
    other = [e for e in skips if not is_slow_tier(e.get("why", ""))]
    fails = [e for e in ends if e["o"] == "fail"]
    errors = [e for e in ends if e["o"] == "error"]

    print("", file=out)
    print("slowest modules:", file=out)
    for m in sorted(done, key=lambda m: -m.seconds)[:8]:
        print(f"  {m.seconds:7.1f} s  {m.name}", file=out)
    print(f"modules: {len(names)} run"
          + (f", {len(args.exclude)} excluded ({', '.join(args.exclude)})"
             if args.exclude else "")
          + (f", {len(crashed)} crashed" if crashed else ""), file=out)
    print(f"tests:   {len(run)} run, {len(fails)} failed, {len(errors)} errors, "
          f"{len(other)} skipped"
          + (f", and {len(slow)} of them the slow tier, left out (--all runs them)"
             if slow else ""), file=out)
    if other:
        print("skipped, by reason:", file=out)
        for n, reason in skip_summary(e.get("why", "") for e in other):
            print(f"  {n:4d}  {reason}", file=out)
    serial = sum(m.seconds for m in done)
    print(f"time:    {minutes(wall)} on {args.jobs} processes "
          f"({minutes(serial)} of module time)", file=out)

    ok = not fails and not errors and not crashed
    if args.max_skips is not None and len(other) > args.max_skips:
        print(f"FAIL: {len(other)} tests skipped, more than the {args.max_skips} "
              "allowed -- a dependency is probably missing, and a skipped test "
              "proves nothing.", file=out)
        ok = False
    return ok


def run_one_process(names: list[str], args) -> int:
    """Every module in this process, one after another: what this script did
    before V3.90, kept for a debugger and for comparing the two."""
    os.chdir(ROOT)
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    faulthandler.enable()
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    out = Both(sys.stderr, args.out.file)
    result = unittest.TextTestRunner(
        verbosity=2 if args.verbose else 1, stream=out).run(suite)
    reasons = [r for _t, r in result.skipped]
    slow = [r for r in reasons if is_slow_tier(r)]
    other = [r for r in reasons if not is_slow_tier(r)]
    print("", file=out)
    print(f"modules: {len(names)} run"
          + (f", {len(args.exclude)} excluded ({', '.join(args.exclude)})"
             if args.exclude else ""), file=out)
    print(f"tests:   {result.testsRun} run, {len(result.failures)} failed, "
          f"{len(result.errors)} errors, {len(other)} skipped"
          + (f", and {len(slow)} of them the slow tier, left out (--all runs them)"
             if slow else ""), file=out)
    if other:
        print("skipped, by reason:", file=out)
        for n, reason in skip_summary(other):
            print(f"  {n:4d}  {reason}", file=out)
    ok = result.wasSuccessful()
    if args.max_skips is not None and len(other) > args.max_skips:
        print(f"FAIL: {len(other)} tests skipped, more than the "
              f"{args.max_skips} allowed -- a dependency is probably missing, "
              "and a skipped test proves nothing.", file=out)
        ok = False
    say_where_the_report_is(args, sys.stderr)
    print("RESULT: " + ("OK" if ok else "FAILED"), file=out)
    return 0 if ok else 1


def main(argv=None) -> int:
    # A character the console cannot show is shown as "?" rather than ending
    # the run; the report file has it as it was.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("modules", nargs="*",
                    help="dotted module names (default: every tests/test_*.py)")
    ap.add_argument("--exclude", action="append", default=[],
                    help="a dotted module name to leave out; repeatable")
    ap.add_argument("--all", action="store_true",
                    help="run the slow tier too (what CI runs); RUN_SLOW=1 "
                         "does the same")
    ap.add_argument("-j", "--jobs", type=int, default=DEFAULT_JOBS,
                    help=f"modules at a time (default {DEFAULT_JOBS}: this "
                         "computer's cores, at most 8)")
    ap.add_argument("--max-skips", type=int, default=None,
                    help="fail the run when more tests than this are skipped "
                         "(the slow tier not counted)")
    ap.add_argument("--module-timeout", type=float, default=MODULE_TIMEOUT_S,
                    help="seconds one module may take before it is stopped "
                         f"(default {MODULE_TIMEOUT_S})")
    ap.add_argument("--one-process", action="store_true",
                    help="run every module in this process, one after another, "
                         "as before V3.90 (for a debugger)")
    ap.add_argument("-v", "--verbose", action="store_true",
                    help="a line for every module, not only the ones that failed")
    ap.add_argument("--report", default=REPORT_FILE, metavar="FILE",
                    help="also write the report here, in UTF-8, to read or "
                         "share (default: test-results.txt in the repository; "
                         "--report \"\" writes none)")
    args = ap.parse_args(argv)
    args.jobs = max(1, args.jobs)
    if os.environ.get("RUN_SLOW") == "1":
        args.all = True

    # Named twice, a module would run beside itself and both write one results file: each reads as crashed.
    names = list(dict.fromkeys(args.modules)) or all_test_modules()
    unknown = [m for m in args.exclude if m not in names]
    if unknown:
        # An exclusion that matches nothing is a typo, and a typo here quietly
        # runs a module somebody meant to keep out -- or, reversed, hides that
        # the module was renamed and is no longer excluded from anything.
        print(f"--exclude names no module in this run: {', '.join(unknown)}",
              file=sys.stderr)
        return 2
    names = [m for m in names if m not in set(args.exclude)]

    if args.all:
        os.environ["RUN_SLOW"] = "1"
    else:
        os.environ.pop("RUN_SLOW", None)
    args.out = Both(sys.stdout, open_report(args.report, argv))
    try:
        if args.one_process:
            return run_one_process(names, args)
        return run_parallel(names, args, child_env())
    finally:
        if args.out.file:
            args.out.file.close()


def open_report(path: str, argv: list[str]):
    """The report file, its heading written; None when not wanted or when it
    cannot be written (said once, and the run goes on)."""
    if not path:
        return None
    try:
        f = open(path, "w", encoding="utf-8")
    except OSError as exc:
        print(f"could not write the report to {path} ({exc}); "
              "the run goes on without it", file=sys.stderr)
        return None
    f.write(run_heading(argv))
    return f


def child_env() -> dict:
    env = dict(os.environ)
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    env["PYTHONUNBUFFERED"] = "1"
    # A child's output goes to a file, which Windows would otherwise write in
    # its own code page: a test printing an arrow would fail for that alone.
    env["PYTHONIOENCODING"] = "utf-8"
    return env


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        run_child(sys.argv[2], sys.argv[3], float(sys.argv[4]))
    code = main()
    sys.stdout.flush()
    sys.stderr.flush()
    # Not sys.exit: see the module docstring. Qt WebEngine's shutdown segfaults
    # in a GPU-less process after every test has already reported, and the
    # verdict above is the one that counts.
    os._exit(code)
