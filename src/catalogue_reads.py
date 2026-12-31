"""
catalogue_reads.py — the catalogue's answers about the plants on screen,
read once for a 3D window (V4.45, F383; docs/plans/V4.45-a-push-that-asks-once.md).

The design's 3D window asks the catalogue the same questions at every push:
which animals the plants standing are recorded with, how many of each group
they support, each animal's season, each bee's, moth's and bird's
measurements, and, for *In this garden*, what each plant feeds and who eats
it. On the example park (2,147 plants, 106 kinds) the creatures' questions
were about 27 ms of every push and *In this garden*'s about 45 ms of every
step to another year, and their answers change only with the kinds asked
about.

A :class:`Reads` keeps each answer by its question for the life of the
window that holds it, the last :data:`KEPT` of each kind, and hands the same
object back every time. **What it hands out is shared: nothing may change it
in place** (``tests/test_catalogue_reads.py`` holds the window's readers to
that, and every answer to a fresh read's). The question is the function and
its plant ids in the order given, except where the function sorts the ids
itself or counts a set, when their order cannot change the answer and the
set is the question. An empty answer, which a failure also gives, is asked
again the next time, and a question asked with a connection of its own
(``connect``, the tests') is never kept.

Why keeping is safe: the catalogue is written when its database is seeded
(``db.plants.init_db``, before a window opens), and the one write a session
makes to it, a plant's marker colour, is in none of these answers. A window
opened again starts a new Reads all the same, and a Reads whose database has
moved (the tests move it) forgets what it kept.

:data:`FRESH` asks every question afresh: it is what a caller without a
window's Reads gets, so there is one path through the readers either way.

Qt-free.
"""

from __future__ import annotations

import threading
from typing import Callable, Optional

#: How many answers of each kind a Reads keeps, the latest asked last. One
#: set of the example park's answers is about 5 MB, most of it its 3,051
#: animal rows; six cover a session's Year stops and a few edits.
KEPT = 6


def _set(plant_ids) -> tuple:
    return tuple(sorted({int(p) for p in plant_ids or ()}))


class Reads:
    """The catalogue's answers, each kept by its question."""

    keeps = True

    def __init__(self) -> None:
        self._kept: dict = {}            # kind -> {arguments: answer}
        self._db: Optional[str] = None
        self._lock = threading.RLock()   # the window's thread and the one beside it (V4.86)

    def _ask(self, question: tuple, answer: Callable):
        if not self.keeps:
            return answer()
        with self._lock:
            return self._asked(question, answer)

    def _asked(self, question: tuple, answer: Callable):
        from src.db import plants
        if plants._DB_PATH != self._db:
            self._kept.clear()
            self._db = plants._DB_PATH
        kind, args = question[0], question[1:]
        store = self._kept.setdefault(kind, {})
        if args in store:
            store[args] = value = store.pop(args)     # the latest, last
            return value
        value = answer()
        if value:
            store[args] = value
            while len(store) > KEPT:
                store.pop(next(iter(store)))
        return value

    # ── The creatures (scene_wildlife) ─────────────────────────────────────

    def fauna_for_plants(self, plant_ids) -> list:
        """``db.fauna.fauna_for_plants``: every animal row recorded with these
        plants, in the order the query gives for these ids in this order."""
        ids = tuple(plant_ids)

        def answer():
            from src.db import fauna
            return fauna.fauna_for_plants(list(ids))
        return self._ask(("fauna_for_plants", ids), answer)

    def support_by_taxon(self, plant_ids) -> dict:
        """``scene_wildlife.support_by_taxon``: how many animals of each group
        these plants support. A count of distinct animals, so asked once for
        the set of ids, in whatever order and however often each comes."""
        ids = _set(plant_ids)

        def answer():
            from src import scene_wildlife
            return scene_wildlife.support_by_taxon(list(ids))
        return self._ask(("support_by_taxon", ids), answer)

    def plant_months(self, plant_ids) -> dict:
        """``what_it_feeds.plant_months``, which sorts the ids itself."""
        ids = _set(plant_ids)

        def answer():
            from src import what_it_feeds
            return what_it_feeds.plant_months(list(ids))
        return self._ask(("plant_months", ids), answer)

    def animal_seasons(self) -> dict:
        """``what_it_feeds.animal_seasons``: every animal's own months."""
        def answer():
            from src import what_it_feeds
            return what_it_feeds.animal_seasons()
        return self._ask(("animal_seasons",), answer)

    def _fauna_table(self, name: str) -> dict:
        def answer():
            from src.db import fauna
            return getattr(fauna, name)()
        return self._ask((name,), answer)

    def lep_activity_seasons(self) -> dict:
        """``db.fauna.lep_activity_seasons``."""
        return self._fauna_table("lep_activity_seasons")

    def bee_morphology(self) -> dict:
        """``db.fauna.bee_morphology``."""
        return self._fauna_table("bee_morphology")

    def lep_morphology(self) -> dict:
        """``db.fauna.lep_morphology``."""
        return self._fauna_table("lep_morphology")

    def bird_morphology(self) -> dict:
        """``db.fauna.bird_morphology``."""
        return self._fauna_table("bird_morphology")

    def lep_kinds(self) -> dict:
        """``db.fauna.lep_kinds``."""
        return self._fauna_table("lep_kinds")

    # ── In this garden (through_the_year.candidates, garden_list) ──────────

    def _feeds(self, name: str, plant_ids, connect, *, as_set=False):
        ids = _set(plant_ids) if as_set else tuple(plant_ids)

        def answer():
            from src import what_it_feeds
            if name == "_plant_rows":
                return what_it_feeds._plant_rows(list(ids), connect)
            return getattr(what_it_feeds, name)(list(ids), connect=connect)
        if connect is not None:
            return answer()
        return self._ask((name, ids), answer)

    def plant_food(self, plant_ids, *, connect=None) -> dict:
        """``what_it_feeds.plant_food``, which sorts the ids itself."""
        return self._feeds("plant_food", plant_ids, connect, as_set=True)

    def animals_fed(self, plant_ids, *, connect=None) -> list:
        """``what_it_feeds.animals_fed``."""
        return self._feeds("animals_fed", plant_ids, connect)

    def plant_rows(self, plant_ids, connect=None) -> dict:
        """``what_it_feeds._plant_rows``: each plant's months and kind. It
        sorts the ids itself."""
        return self._feeds("_plant_rows", plant_ids, connect, as_set=True)


class _Fresh(Reads):
    """Every question asked afresh."""

    keeps = False


#: Asks every question afresh: the readers' default without a window's Reads.
FRESH = _Fresh()
