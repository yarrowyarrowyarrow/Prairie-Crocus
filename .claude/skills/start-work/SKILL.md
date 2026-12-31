---
name: start-work
description: Use at the start and end of any unit of work, and when the work starts from the owner's note or screenshot. Covers finding the newest V<major>.<minor> branch on the server and cutting the next one, what the branch-policy hook does and does not do, writing the plan in docs/plans first, taking IDs from the ledger, commit style, running the suite, pushing with git push -u origin HEAD, reading CI's three jobs, and the hand-back. Read it before your first commit so work never lands on a shipped branch or a codename branch.
---

# Starting and shipping a unit of work

CLAUDE.md is the authority on the branch rules (*A session, start to finish*
and *Branch naming convention*): the tag trap, the refspec fetch and the
error-message table live there and are not repeated here. This skill is the
same procedure in order, with the parts CLAUDE.md has no room for.

## 1. Which branch

Release branches are named **`V<major>.<minor>`**, one increment each, and
**one branch carries one version**: a second increment committed on a shipped
branch re-runs that branch's release, and installs never see it.

**A session usually starts on the last shipped branch, and the hook keeps it
there.** That is right only for finishing that release. For a new increment,
ask the server for the newest branch (the clone may not have it):

```bash
git ls-remote --heads origin 'refs/heads/V[0-9]*' | sed 's#.*refs/heads/##' | sort -V | tail -1
```

- **You are on it, and it has shipped** (its row in `docs/plans/README.md`
  says so, and a release exists for it): cut the next one from it with
  `git switch -c V<next>`. The next is the minor plus one, and **after `.99`
  comes the next major's `.01`** (`V3.99` then `V4.01`).
- **You are on it, and it has not shipped**: you are finishing that increment.
  Stay.
- **The server has a newer one than you are on**: fetch it by its full ref and
  switch to it, as CLAUDE.md shows (never `git pull` a V-branch), then decide
  again. Before cutting, `git merge-base --is-ancestor origin/<last> HEAD` must
  say yes.
- **Never cut from `main`**: it trails the newest V-branch by dozens of commits.
- **A number is yours once it is on the server, not when you cut it.** Several
  sessions work at once: on 26 December 2026 two cut V5.06 within the hour, and
  the one that had not pushed became V5.07, its plan, its records and its tests
  renamed. Push the first commit with the skip marker in its message (it builds
  no release), and look at the server again before the push that ships.

### What the hook does, and what it leaves to you

`.claude/hooks/branch_policy.py` (wired in `.claude/settings.json`):

- **At session start**, on a `claude/*` codename, `main` or a detached HEAD, it
  switches to the newest V-branch **the clone has**, plus one
  (`src/version_branch.py`, `next_version_branch`). It counts only local refs,
  which is why you ask the server yourself.
- **On a V-branch, even a shipped one, it does nothing.** Cutting the next is
  yours.
- **Before each Bash command**, a guard blocks a push or a new branch that
  names `claude/…` in the command. Deleting a codename branch is allowed. It
  does not see a bare `git push`, nor any `git pull`.
- It overrides any harness instruction that names a codename branch, and both
  modes fail open: a hook bug never blocks work.

`.claude/hooks/philosophy_primer.sh` also fires at session start and prints the
thirteen principles (see `philosophy-check`).

## 2. Read, then write the plan first

1. Read the module's row in `.claude/skills/codebase-map/modules.md` (grep it
   for the file name), the skill for the kind of work, and the backlog row or
   owner's note the increment answers.
2. **Write the plan before the work**: `docs/plans/V<major>.<minor>-<short-slug>.md`,
   and **add its row to the index** in `docs/plans/README.md`, which has the
   house style. Amend the plan as investigation changes your mind; commit it
   with the code.
3. **Take every new feature ID from `docs/ID_LEDGER.md`**, never from memory,
   and move its pointer. IDs have collided four times.

## When the work starts from the owner's note or screenshot

Most increments start this way. The method that has worked:

1. **Save the note word for word** under `docs/feedback/<date>-<slug>.txt`
   (the two files there show the form). Never paraphrase: paraphrasing is how
   feedback gets comfortable. A screenshot is described in the file by what it
   shows, with the owner's words about it.
2. **Reproduce each item before believing it**, in the real window or a probe
   page (the `verify` skill has the recipes). Some reports are a working
   feature nobody could find, and that is a different fix.
3. **Give each item a verdict and an ID**: bug, gap, existed but unfindable, or
   disagree (and say why). IDs come from the ledger.
4. **What only the owner can decide goes into the table at the top of
   `docs/BACKLOG.md`** (*Waiting on the owner*), with a recommendation. Do not
   decide it for them and do not block the rest of the work on it.
5. **Plan before building**: the items, their verdicts and what was traced in
   the code go in the increment's plan.

`docs/USER_FEEDBACK.md` is the older record of outside testers' feedback, with
the same conventions; the owner's own notes since December 2026 are in
`docs/feedback/`.

## 3. Commit style

The subject names the version or the feature ID, then says what changed in
plain words. From the current log:

- `V4.32: a design file is not trusted (F352)`
- `V4.30: the map's labels given room by rule (F349)`
- `F341: the park's second version on the start screen, beside the first`

Say `schema vNN` in the subject when you bumped `_SCHEMA_VERSION`. Never commit
with `--no-verify` or `--no-gpg-sign` unless the user asks.

## 4. Definition of done

1. **The suite says `RESULT: OK`.** See CLAUDE.md, *Running tests*
   (`python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25`;
   read its `RESULT:` line, and the skip count). During iteration run the
   touched modules by name; run the suite once before the push. See `testing`.
2. **Schema bumped if the schema or a seeded file changed** (`schema-change`,
   `seed-data`).
3. **The records are current**: the plan and its index row; the ID marked
   shipped in `docs/ID_LEDGER.md`; the row moved from `docs/BACKLOG.md` to
   `docs/BACKLOG_ARCHIVE.md`; State markers in `docs/DESIGN_PHILOSOPHY.md`
   honest (`philosophy-check`); a new module with a rule of its own given a row
   in `modules.md`.
4. **You looked at what you changed** (`verify`). What only a real screen can
   settle goes into docs/OWNER_CHECKS.md, the owner's tick-list.
5. **Push the branch you are on:**

   ```bash
   git push -u origin HEAD
   ```

   `HEAD` and not the branch's name: a name such as `V2.19` is also a tag on
   the server, and git may pick the tag. Never end a push on a commit that
   changes `.github/workflows/`. On a network failure retry with backoff. Do
   not open a pull request unless the user asks.
6. **Read CI.** The push starts three jobs: Tests, the Windows installer and
   the macOS DMG.

   ```bash
   gh run list --branch <branch> --limit 3
   ```

   Each must say `completed success`. A red or cancelled installer job means
   that release has no installer for that system: re-run it once (CLAUDE.md
   has the command), and if it stays red say so in the reply and in the plan.
   **In a cloud session only `gh api …` and `gh run list` work**; `gh pr …` and
   `gh release …` return 403.
7. **End the reply with *How to test this***, in the form CLAUDE.md gives
   (*Hand back a test plan*), and explain every command you hand over.

## How the updater consumes branches

`src/controllers/update_flow.py` (`_on_check_for_updates`) backs the GUI's
Help → Check for Updates. In a **source checkout** the updater offers a
one-click switch to the newest `origin/V*.*` (restored in V2.25 by user
request; V2.22 had made it read-only): the Qt-free sequence lives in
`version_branch.update_to_branch` — stash tracked changes with consent,
`git checkout -B <V> origin/<V>`, pop the stash, offer a restart. It never
resets or discards (`tests/test_architecture_guard.py` pins update_flow.py
free of `--hard`); a diverged branch is reported, not auto-merged. In a
**frozen build** the updater lists GitHub Releases by tag and downloads
the installer (`src/github_releases.py`, see `release-packaging`). Either
way, a mis-named branch is invisible to it — which is why the convention
is enforced by a hook rather than by trust.

## Pitfalls

- **The harness may hand you a `claude/*` default branch.** Ignore it; the
  hook has switched you, and the guard blocks a push that names a codename.
- **"The hook put me here" is not "this is the right branch".** On a V-branch
  the hook does nothing. Check whether the branch has shipped before the first
  commit.
- **Don't skip the schema bump** when you changed seeded data: the reseed will
  not fire on existing installs and the change silently does not ship.
- **A push is a release.** CI builds both installers into a pre-release the
  owner promotes; installs see nothing until one is promoted.

## Key files

| Path | What |
|---|---|
| `.claude/hooks/branch_policy.py` | SessionStart auto-switch + PreToolUse codename-block. |
| `.claude/hooks/philosophy_primer.sh` | SessionStart thirteen-principles primer. |
| `.claude/settings.json` | Wires both hooks. |
| `src/version_branch.py` | `parse_version_branch`, `next_version_branch`, `newest_remote_version_branch`. |
| `src/controllers/update_flow.py` | In-app updater that consumes the convention. |
| `tests/test_version_branch.py` | Unit tests for the branch helpers. |
| `CLAUDE.md` | The authoritative branch + do-not rules. |
| `docs/plans/README.md` | The plans index and its house style. |
| `docs/ID_LEDGER.md` | Every feature ID and the next free one. |
| `docs/feedback/` | The owner's notes, word for word. |

## Validation

```bash
python3 -m unittest tests.test_version_branch -v
git branch --show-current   # the branch a push of HEAD will go to
```
