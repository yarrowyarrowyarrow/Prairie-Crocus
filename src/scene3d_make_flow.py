"""
src/scene3d_make_flow.py — the scenes the sliders ask for, made beside the 3D
window (V4.86, F396).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md (time is a design
variable: a year, a month and an hour have to be as quick to look at as they
are to think of).

The owner, 24 December 2026, of the example park at Lifelike: *"the sliders are
not smooth whatsoever"*. Timed that day in the app's own window: while the Time
of year slider was dragged, the window's thread stood still for 85% of the time
and for up to two seconds at a step. It was building the scene (a quarter of a
second and more for 2,147 plants), writing 4 MB of it out, placing the animals
and filling the lists beside the picture. The slider's handle is moved by that
thread, and Qt puts the page's pictures on the screen from it, so the handle
stuck and the view stopped with it.

So the window's thread now says what it wants, and a thread of its own makes it:

* **An hour is its light.** Nothing of a scene depends on the hour but its sun
  and whether it is night (``scene_contract.light_at``; ``tests/
  test_scene3d_make.py`` holds it), so an hour hands the page those two and
  builds nothing.
* **A month or a year is made beside the window**, from a copy of the design
  taken when it last changed, and shown when it is there. The newest wins: a
  slider dragged through six months builds what it has reached by the time the
  thread is free.
* **What was made is kept** (:data:`KEPT_BYTES`), so going back is no work, and
  what was handed to the page to be made ready (``scene3d_ahead_flow``) is what
  the slider shows when it gets there. (The page keeps the months themselves,
  as they stood: V4.88, ``html/scene3d/28k-kept.js``.)
* **The page fetches it** (V4.88, F397). A scene is four megabytes of text, and
  as a script it held this thread, and then the page, while it went from one to
  the other. So it is written out once, on the thread that made it, and the page
  is told where it lies (``scene_text``).
* **What follows a picture** (the cards, the Fly door's list, *In this garden*:
  ``scene3d_settle_flow``) is worked out there too.

It is the same ``build_scene`` with the same answers: nothing is decided here
that a scene built at once would decide differently. A still, a window that is
not on the screen and an edit have theirs at once (:func:`push`).

One thread, one job at a time. ``Maker.lock`` is held while anything is worked
out that reads what the window keeps between scenes (its shade simulation, its
catalogue's answers), so a scene made at once waits for the one in hand.
**Whatever works there touches no widget**: what it found is handed to a function
that runs on the window's thread.
"""

from __future__ import annotations

import pickle
import sys
import threading
from collections import OrderedDict, deque

from PyQt6.QtCore import QObject, pyqtSignal

from src import machine_memory, scene_text
from src.log import get_logger

_log = get_logger("scene3d_make_flow")

#: The scenes kept, by how long they are written out: seven of the example park,
#: all there are of a small yard; twice and three times as many where the machine
#: has the memory, which is every month and year that a slider could ask for next
#: of the park too (V4.95; ``tests/test_scene3d_make.py`` holds it). One takes
#: half as much again as its text, put away (:meth:`Made.put_away`): 6 MB for the
#: park.
KEPT_BYTES = 35_000_000 * (1 + machine_memory.at_least(8) + machine_memory.at_least(16))
#: How long the window's thread may be kept waiting for its turn by the one that
#: works, in seconds. (Python's own is five times that: with it every little
#: thing the window does in Python, a label or a painted mark, waited 5 ms.)
SWITCH_S = 0.001
#: What it is while no such thread runs. (Read once: of two windows' threads the
#: second would find the first one's.)
_SWITCH_WAS = sys.getswitchinterval()
#: How long the thread waits for more before it ends, in seconds.
IDLE_S = 20.0
#: Which of the jobs waiting goes first: what a slider asked for, what follows
#: a picture, what is likely to be asked for next.
ASKED, FOLLOWS, AHEAD = 0, 1, 2
#: The members of a scene that are long, which nothing reads while a slider moves.
LONG = ("plants", "surfaces", "lines", "terrain", "buildings")


class Made:
    """The scene of one ``moment`` (year, month) of one state of the
    ``design``, at whatever hour it was made for. The page fetches it by its
    ``name``, and knows it by its moment and what it is ``of``
    (:meth:`Maker.known`). ``brief`` is what it says but for what is
    :data:`LONG`: all that a slider on the move asks of it."""

    __slots__ = ("design", "moment", "brief", "name", "of", "wild",
                 "_scene", "_packed", "_kinds", "_lines", "_says")

    def __init__(self, design: int, moment: tuple, scene: dict):
        self.design, self.moment, self._scene = design, moment, scene
        self.brief = {k: v for k, v in scene.items() if k not in LONG}
        self.name, self.of = scene_text.name(), None
        self._packed = self._kinds = self._lines = self._says = None
        self.wild: dict = {}          # is it night -> (its animals, how many of each group)

    @property
    def scene(self) -> dict:
        """All of it; of one that was put away, a new copy for whoever asks."""
        whole = self._scene                    # (read once: the thread may put it away meanwhile)
        return pickle.loads(self._packed) if whole is None else whole

    def put_away(self) -> None:
        """Pack it: one piece of bytes, for the six thousand lists and dicts
        of the park. Now and then Python looks through every one there is, and
        whatever thread it does that on, the window waits for it. With every
        month and year of the park kept as it was made that was 0.1 to 0.45 s
        at a time (V4.95); and packed, one takes a quarter of the room."""
        if self._scene is not None:
            _ = self.kinds
            self._packed = pickle.dumps(self._scene, -1)
            self._scene = None

    @property
    def kinds(self) -> tuple:
        """The kinds placed in it, whether or not they stand that year."""
        if self._kinds is None:
            self._kinds = tuple(sorted({p["plant_id"] for p in self.scene.get("plants") or ()
                                        if p.get("plant_id") is not None}))
        return self._kinds

    @property
    def said(self) -> dict:
        """What the viewer is handed: in short, where the page can fetch it."""
        return self.brief if self.lines else self.scene

    @property
    def lines(self):
        """The scene written out for the page to fetch; None where it holds a
        number that JSON has no word for."""
        if self._lines is None:
            try:
                self._lines = scene_text.scene(self.scene)
            except ValueError:
                self._lines = b""
        return self._lines or None

    @property
    def says(self) -> bytes:
        """What it says, in short, but for its light (which is the hour's)."""
        if self._says is None:
            from src.map3d_js import LIGHT
            self._says = scene_text.says(self.lines, *LIGHT) if self.lines else self.name.encode()
        return self._says


class Maker(QObject):
    """One thread that works for one 3D window, and what it has made."""

    _answered = pyqtSignal()

    def __init__(self, win):
        super().__init__(win)
        self.lock = threading.RLock()
        self._wake = threading.Condition()     # over the four below
        self._jobs: list = []                  # [(rank, name, work, then)]
        self._busy = None                      # the rank of the one in hand
        self._thread = None
        self._over = False
        self._answers: deque = deque()         # [(then, answer)], for the window's thread
        self._answered.connect(self._land)
        # The design: how many states of it there have been, and a copy of this one.
        self.design, self._packed, self._ground = 0, None, None
        self._there = (0, None)                # the thread's own, unpacked
        self.kept: OrderedDict = OrderedDict()     # moment -> Made
        self._run, self._said = 0, {}          # moment -> what its scene says, of a run of states (known)
        self.shown = None                      # the moment the page was last given
        self.asked = None                      # the moment being made for the sliders

    # ── the design ─────────────────────────────────────────────────────────

    def take_design(self, project: dict, ground) -> bool:
        """The design (or the ground under it) may have changed: what is made
        from here on is made of this. False where it is what it was, and all
        that was made of it is right yet (V4.88): a window opened again, an
        edit undone. (The catalogue, which a scene is made of too, does not
        change while the app runs: ``catalogue_reads``.)"""
        try:
            packed = pickle.dumps(project, -1)
        except Exception:                                  # noqa: BLE001
            packed = None                      # (then every scene is made at once)
            _log.exception("a design that cannot be copied")
        if (ground is self._ground or ground == self._ground) and self._is(project, packed):
            return False
        self.drop("asked", "animals", "after", "follows", "ahead")
        self.design += 1
        self.kept.clear()
        self.shown = self.asked = None
        self._ground, self._packed = ground, packed
        return True

    def _is(self, project: dict, packed) -> bool:
        """Whether the design held is ``project``: the same bytes, or the same
        read again. (5 ms of 2,147 plants.)"""
        if packed is None or self._packed is None:
            return False
        return packed == self._packed or pickle.loads(self._packed) == project

    def has_design(self) -> bool:
        return self._packed is not None

    def known(self, made: Made) -> None:
        """Before it is handed over: what the page is told it is ``of``. The
        design's state would do, but most of what changes a design changes no
        scene of it: its rain and its soil arrive, a note is written, the
        example is opened again with every plant numbered anew. So states whose
        scenes say the same go by one number, and what the page has put together
        of the last is right yet. One moment of a run says one thing: a scene
        that says another begins the next."""
        if self._said.setdefault(made.moment, made.says) != made.says:
            self._run, self._said = self._run + 1, {made.moment: made.says}
        made.of = self._run

    def order(self, win, moment: tuple, *, night=None):
        """The work that makes ``moment``: the design's scene then, and its
        animals by day or by ``night`` (whichever the hour is, if that is not
        said). For the thread."""
        design, packed, ground = self.design, self._packed, self._ground
        year, month = moment
        when, memo, reads = win._when().replace(month=month), win._memo, win._reads

        def work() -> Made:
            made = self.kept.get(moment)
            if made is None or made.design != design:
                if self._there[0] != design:
                    self._there = (design, pickle.loads(packed))
                from src.scene_contract import build_scene
                made = Made(design, moment, build_scene(
                    self._there[1], year=year, elevation=ground, when=when, memo=memo))
                _ = made.says                              # (written here, not when it is asked for)
            dark = night
            if dark is None:
                from src.scene_contract import light_at
                dark = light_at(made.brief.get("origin") or {}, when)["is_night"]
            if dark not in made.wild:
                made.wild[dark] = animals(dict(made.scene, is_night=dark), reads)
            made.put_away()
            return made
        return work

    def keep(self, made: Made) -> None:
        """Keep it, and let the longest unasked for go."""
        if made.design != self.design or not made._lines:
            return
        self.kept[made.moment] = made
        self.kept.move_to_end(made.moment)
        total = sum(len(m._lines) for m in self.kept.values())
        for moment in list(self.kept)[:-1]:
            if total <= KEPT_BYTES:
                break
            total -= len(self.kept.pop(moment)._lines)

    def room_beside(self, moments) -> bool:
        """Whether one more could be kept, and all of these too."""
        sizes = [len(m._lines) for at, m in self.kept.items() if at in moments]
        return sum(sizes) + max(sizes, default=0) <= KEPT_BYTES

    # ── the thread ─────────────────────────────────────────────────────────

    def beside(self, rank: int, name: str, work, then) -> None:
        """``work()`` there, and ``then(its answer)`` here; ``None`` is the
        answer of one that failed. Of the jobs of one ``name`` that wait, the
        newest is the only one."""
        with self._wake:
            self._jobs = [j for j in self._jobs if j[1] != name]
            self._jobs.append((rank, name, work, then))
            self._over = False                 # (one that was to end after a long job goes on)
            if self._thread is None:
                self._thread = threading.Thread(target=self._go_on, daemon=True,
                                                name="the 3D window's scenes")
                self._thread.start()
            self._wake.notify_all()

    def drop(self, *names) -> None:
        """What waits under these names is not wanted any more."""
        with self._wake:
            self._jobs = [j for j in self._jobs if j[1] not in names]

    def hurried(self, rank: int) -> bool:
        """Whether something more pressing than ``rank`` waits: a long job asks,
        and gives way."""
        return any(j[0] < rank for j in list(self._jobs))

    def _next(self, upto: int = AHEAD):
        jobs = [j for j in self._jobs if j[0] <= upto]
        if not jobs:
            return None
        job = min(jobs, key=lambda j: j[0])
        self._jobs.remove(job)
        return job

    def _do(self, job) -> None:
        _rank, name, work, then = job
        with self.lock:
            try:
                answer = work()
            except Exception:                              # noqa: BLE001
                _log.exception("%s, beside the window", name)
                answer = None
        self._answers.append((then, answer))

    def _go_on(self) -> None:
        sys.setswitchinterval(min(_SWITCH_WAS, SWITCH_S))
        try:
            while True:
                with self._wake:
                    if not self._wake.wait_for(lambda: self._jobs or self._over, IDLE_S) or self._over:
                        self._thread = None
                        return
                    job = self._next()
                    self._busy = job[0]
                self._do(job)
                with self._wake:
                    self._busy = None
                    self._wake.notify_all()
                try:
                    self._answered.emit()
                except RuntimeError:                       # the window has gone
                    return
        finally:
            sys.setswitchinterval(_SWITCH_WAS)

    def _land(self) -> None:
        """The answers, on the window's thread. From a signal, so nothing may
        escape (an exception out of a Qt slot ends the process)."""
        while self._answers:
            then, answer = self._answers.popleft()
            try:
                then(answer)
            except Exception:                              # noqa: BLE001
                _log.exception("what was made beside the 3D window")

    def finish(self, upto: int = ASKED) -> None:
        """All that waits up to that rank, and what it brings with it, now:
        something is about to read it."""
        while True:
            with self._wake:
                self._wake.wait_for(lambda: self._busy is None or self._busy > upto)
                job = self._next(upto)
            if job is not None:
                self._do(job)
            elif not self._answers:
                return
            self._land()

    def stop(self) -> None:
        """The window closed: nothing more, and the thread ends."""
        with self._wake:
            self._jobs, self._over, thread = [], True, self._thread
            self._wake.notify_all()
        if thread is not None:
            thread.join(3.0)
        self._answers.clear()
        self.asked = None


def animals(scene: dict, reads) -> tuple:
    """Ambient wildlife: the animals the design's plants support, placed on the
    plants they use (V2.12), and how many of each group they support. They
    follow the year, the month and whether it is night, from the catalogue's
    answers kept while the same kinds stand (V4.45). A data hiccup never breaks
    the scene."""
    try:
        from src.scene_contract import standing_plants
        from src.scene_wildlife import wildlife_for_scene
        ids = [p["plant_id"] for p in standing_plants(scene) if p.get("plant_id")]
        return wildlife_for_scene(scene, reads=reads), reads.support_by_taxon(ids)
    except Exception:                                      # noqa: BLE001
        return [], None


# ── the window's side ───────────────────────────────────────────────────────

def attach(win) -> None:
    """Give the window its maker."""
    win._maker = Maker(win)
    win._unseen = False                   # nobody has opened it, and it is made ready (scene3d_early_flow)
    win._page_busy = False                # whether the page has a scene it has not shown yet
    win.viewer.bridge.scene_shown.connect(lambda: setattr(win, "_page_busy", False))
    win.viewer.bridge.scene_missed.connect(lambda: _missed(win))
    win.viewer.detail_lowered.connect(lambda _level: another_detail(win))


def moment_of(win) -> tuple:
    return int(win._year.value()), int(win._month.value())


def _light(win, scene: dict) -> dict:
    from src.scene_contract import light_at
    return light_at(scene.get("origin") or {}, win._when())


def push(win, *, now: bool = False) -> None:
    """The design as it is, at the moment the sliders say, made here and at
    once: an opened window's, a still's (``now``: built at once by the page
    too, which a camera is about to be placed in). Or there already, where the
    design is what it was when that moment was made (V4.88): then opening the
    window again is no work, here or in the page."""
    maker = win._maker
    if not maker.take_design(win._main._project, win._elevation):
        maker.finish(ASKED)                   # (it may be in the making)
    from src.scene_contract import build_scene
    with maker.lock:
        year, month = moment = moment_of(win)
        made = maker.kept.get(moment)
        if made is None:
            made = Made(maker.design, moment, build_scene(
                win._main._project, year=year, elevation=win._elevation,
                when=win._when(), memo=win._memo))
        night = _light(win, made.brief)["is_night"]
        if night not in made.wild:
            made.wild[night] = animals(dict(made.scene, is_night=night), win._reads)
    show(win, made, now=now)


def ready(win, project=None) -> None:
    """The design as it is, or a ``project`` that may be the next, at the moment
    the sliders say, made beside a window that nobody has opened yet, and handed
    to its page (V4.88, ``scene3d_early_flow``): :func:`push` finds it there.
    Nothing where the design cannot be copied; it is made at the click then, as
    it was."""
    maker, moment = win._maker, moment_of(win)
    maker.take_design(project or win._main._project, win._elevation)
    if not maker.has_design():
        return
    made = maker.kept.get(moment)
    if made is not None:
        show(win, made)
        return
    maker.asked = moment
    maker.beside(ASKED, "asked", maker.order(win, moment), lambda made: _arrived(win, made))


def changed(win) -> None:
    """The design, or the ground under it, is not what it was: its scene,
    beside the window where one stands already."""
    if _stands(win):
        win._maker.take_design(win._main._project, win._elevation)
        slide(win)
    else:
        win._push_scene()


def _stands(win) -> bool:
    return win.isVisible() and brief(win) is not None


def standing(win):
    """The scene that stands, at its hour: all of it, for whoever lists what is
    in it. One that was put away is unpacked for the first who asks (10 ms of
    the park): the lists do, once the picture rests, and no slider does."""
    it = win._standing
    if isinstance(it, tuple):
        made, more = it
        it = win._standing = dict(made.scene, **more)
    return it


def brief(win):
    """What it says but for what is :data:`LONG`; or all of it, if that is there."""
    it = win._standing
    return dict(it[0].brief, **it[1]) if isinstance(it, tuple) else it


def slide(win) -> None:
    """A slider moved, and the design is what it was."""
    maker, moment = win._maker, moment_of(win)
    if not _stands(win) or not maker.has_design():
        win._push_scene()
        return
    maker.asked = None
    maker.drop("asked")                       # whatever it was, the slider is not there any more
    if moment == maker.shown:
        _move_light(win)
        return
    made = maker.kept.get(moment)
    if made is not None:
        show(win, made)
        return
    if maker.shown is not None:               # its light at once, on what stands: its plants follow
        _move_light(win, alone=True)
    maker.asked = moment
    maker.beside(ASKED, "asked",
                 maker.order(win, moment, night=_light(win, brief(win))["is_night"]),
                 lambda made: _arrived(win, made))


def _arrived(win, made) -> None:
    """What a slider asked for is made."""
    maker = win._maker
    if made is None:                          # it failed: said where it always was
        maker.asked = None
        if win.isVisible():
            win._push_scene()
        return
    maker.keep(made)
    if made.design != maker.design or not (win.isVisible() or win._unseen):
        return
    if made.moment == moment_of(win):
        maker.asked = None
    elif maker.asked is None or win._page_busy:
        return            # one the slider has passed by is worth showing only while it waits for its own, to a page with nothing to do
    if made.moment != maker.shown:
        show(win, made)


def after(win, what) -> None:
    """``what()`` once the page has been given the scene a slider asked for:
    at once where none is on its way."""
    if win._maker.asked is None:
        what()
    else:
        win._maker.beside(ASKED, "after", lambda: True, lambda _: what())


def show(win, made: Made, *, now: bool = False) -> None:
    """A scene, at the hour the slider says, to the viewer: shown when it is
    ready, the newest first, or built at once with ``now``; and what of the
    window goes with it."""
    from src import scene3d_play_flow as play_flow
    from src import scene3d_rain_flow as rain_flow
    from src import scene3d_settle_flow as settle_flow
    from src import scene3d_stops as stops
    maker, (year, month) = win._maker, made.moment
    maker.shown = made.moment
    more = _light(win, made.brief)
    # The year moved since the last push: the viewer grows the plants
    # from the size they were shown at (V4.12, F311, 05b-grow.js). Only
    # then: a probe or a still gets the scene as it is. And a moment that is
    # played, or was chosen by its name, melts in (V5.43).
    grows = getattr(win, "_pushed_year", None) not in (None, year)
    more.update(play_flow.how_shown(win, made.moment, grows, now=now))
    win._pushed_year = year
    # Keep the origin and the built scene for the creature list, the
    # tour and In this garden.
    win._standing, scene = (made, more), dict(made.brief, **more)
    win._last_origin = scene.get("origin")
    win._marks.place(win._last_origin, month)
    win._lay_month_track(made.kinds)
    maker.known(made)
    win._page_busy = not now
    if now:
        win.viewer.apply_scene(standing(win))
    else:
        win.viewer.offer_scene(dict(made.said, **more), made)
    maker.keep(made)
    rain_flow.push(win)         # the downspouts' water (V4.15, F330)
    win.view_bar.set_view_available(
        "house", "house" in (scene.get("views") or {}), stops.NO_HOUSE)
    win.when_bar.set_season_basis((scene.get("season") or {}).get("basis", ""))
    first = scene.get("origin") != win._shown_origin
    if first:
        win._shown_origin = scene.get("origin")
        win._on_new_design(scene)
    _animals_for(win, made)
    # Once the picture is shown: the Fly door's list, the cards, and In
    # this garden (V4.86, F396).
    settle_flow.after_push(win, now=now, first=first)


def another_detail(win) -> None:
    """The page makes what stands again, in another Detail, chosen or lowered by
    itself to keep moving (V4.90). It has let go of what it was given to make
    ready: the months next to it are wanted in that one, once it is there."""
    from src import scene3d_ahead_flow as ahead_flow
    if _stands(win):
        win._page_busy = True
        ahead_flow.after_push(win)


def _missed(win) -> None:
    """The page could not fetch what it was told of: it is sent whole, as every
    scene and its cards were until V4.88. (The page came from the same server,
    so this is for what nobody has thought of.)"""
    made = win._maker.kept.get(win._maker.shown)
    if made is not None and standing(win) is not None:
        win.viewer.offer_scene(standing(win))
        _animals_for(win, made)
        if win._dossier:
            win.viewer.set_dossier(win._dossier)


def _move_light(win, *, alone: bool = False) -> None:
    """The hour the slider says, over what stands. Its animals go with it from
    day to night and back, but where it goes ``alone``, ahead of its scene."""
    scene = brief(win)
    light = _light(win, scene)
    if all(scene.get(k) == v for k, v in light.items()):
        return
    it = win._standing
    win._standing = (it[0], dict(it[1], **light)) if isinstance(it, tuple) else dict(it, **light)
    win.viewer.move_light(light)
    made = win._maker.kept.get(win._maker.shown)
    if not alone and made is not None and light["is_night"] != bool(scene.get("is_night")):
        _animals_for(win, made)


def _animals_for(win, made: Made) -> None:
    """The animals of the day or of the night, whichever it is: here if they
    are placed already, and when they are if not."""
    maker, night = win._maker, bool(brief(win).get("is_night"))
    if night in made.wild:
        win.viewer.set_wildlife(*made.wild[night])
        return

    def then(got) -> None:
        if (got is not None and got.design == maker.design and got.moment == maker.shown
                and bool(brief(win).get("is_night")) == night):
            win.viewer.set_wildlife(*got.wild[night])
    maker.beside(ASKED, "animals", maker.order(win, made.moment, night=night), then)


def finish(win) -> None:
    """What a slider asked for and the page has not been given yet, now."""
    win._maker.finish(ASKED)


def stop(win) -> None:
    """The window closed."""
    from src.web_assets import let_texts_go
    win._maker.stop()
    let_texts_go()
