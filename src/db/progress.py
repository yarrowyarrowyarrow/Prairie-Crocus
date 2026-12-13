"""
progress.py — the species-discovery ledger and the learner's place (V2.43).

Design principle P5 (perception is constructed — make the invisible visible)
and P13 (a native planting has to be loved to survive) — see
docs/DESIGN_PHILOSOPHY.md.

Learn mode needs one thing before any of the rest of it is worth building: a
reason to look closely. This is that reason, at its cheapest — a record of
every species the person has actually found. (A count of how much of the
catalogue was still dark fed a line on the start screen; the line went, and
the count with it in V3.94.)

Two tables, both schema v62, both **user-authored**:

  ``discovered_species``  what you have found, and how
  ``learn_state``         where you are up to (companion choice, last sandbox,
                          lesson position) — a small key/value store

**Neither is ever wiped by the reseed.** That is the single most important fact
about this module and it is enforced by a test: a schema bump rebuilds the
catalogue from the shipped JSON, and rebuilding the catalogue must not delete
the record of what somebody found in it. This is the same reasoning that keeps
user polycultures (schema v46) and user photographs (v55) alive across an
upgrade, with one simplification — those tables need an ``origin`` column
because they hold a mix of shipped and authored rows, and these hold nothing
shipped at all.

Keyed by name, in the ``scientific_name`` column, never by id. (The 3D
viewer writes an animal's **common** name there: its catch and its card both
send the name it draws. Read it both ways, as ``field_journal`` does; see
:func:`ledger`.) Plant and fauna ids are not stable across a reseed; a
ledger keyed on them would come back after an upgrade pointing at different
species, which is worse than losing it outright because nothing would look
wrong.

Nothing here raises. A ledger is an ornament on the real work: if the DB is
locked or the table is missing, the honest result is "nothing discovered yet",
not a traceback in front of somebody trying to learn about bees.
"""

from __future__ import annotations

import datetime
import sqlite3
from typing import Optional

#: How a species came to be discovered. Kept as a closed vocabulary so a later
#: achievement can distinguish "walked past it in a scene" from "went out and
#: identified it" — the P11 distinction that makes an outdoor achievement
#: mean something.
HOW_INSPECTED = "inspected"    # clicked in a 3D scene
HOW_PLANTED = "planted"        # placed it yourself
HOW_CAUGHT = "caught"          # reserved for the net
HOW_DIRECTORY = "directory"    # opened its page in the Field Guide
_HOWS = frozenset({HOW_INSPECTED, HOW_PLANTED, HOW_CAUGHT, HOW_DIRECTORY})

#: The two halves of the catalogue a learner can work through.
PLANT = "plant"
FAUNA = "fauna"
_KINDS = frozenset({PLANT, FAUNA})


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(
        timespec="seconds")


def _conn() -> Optional[sqlite3.Connection]:
    """A connection, or ``None`` if the database cannot be opened.

    Imported lazily and defensively: this module is called from paint-adjacent
    code and must never be the reason a window fails to open.
    """
    try:
        from src.db.plants import get_connection
        return get_connection()
    except Exception:                                      # noqa: BLE001
        return None


# ── Writing ──────────────────────────────────────────────────────────────────

def record_seen(kind: str, scientific_name: str, *,
                how: str = HOW_INSPECTED, where: str = "") -> bool:
    """Record that the user has found this species. Returns ``True`` the
    **first** time a species is seen, so a caller can say "new!" without
    querying first.

    Re-recording an existing species bumps ``times_seen`` and the last-seen
    stamp but leaves ``first_seen_at`` alone: the first sighting is the one
    worth keeping. ``how`` is left alone too, with one exception (V4.13,
    F329): a **catch raises it to ``caught``**, and nothing lowers it. Until
    then the first ``how`` stood forever, so looking closer at a bee and then
    netting it left it "inspected", and the field journal would have denied
    the catch the window had just announced. A catch is the thing a person is
    proud of; the rewrite worth refusing is the one that takes it away.
    """
    name = (scientific_name or "").strip()
    if kind not in _KINDS or not name:
        return False
    if how not in _HOWS:
        how = HOW_INSPECTED
    conn = _conn()
    if conn is None:
        return False
    try:
        with conn:
            cur = conn.execute(
                "UPDATE discovered_species "
                "   SET times_seen = times_seen + 1, last_seen_at = ?, "
                "       how = CASE WHEN ? = ? THEN ? ELSE how END "
                " WHERE kind = ? AND scientific_name = ?",
                (_now(), how, HOW_CAUGHT, HOW_CAUGHT, kind, name))
            if cur.rowcount:
                return False
            conn.execute(
                "INSERT INTO discovered_species "
                "  (kind, scientific_name, first_seen_at, last_seen_at, "
                "   how, times_seen, where_seen) "
                "VALUES (?, ?, ?, ?, ?, 1, ?)",
                (kind, name, _now(), _now(), how, where or ""))
        return True
    except Exception:                                      # noqa: BLE001
        return False
    finally:
        try:
            conn.close()
        except Exception:                                  # noqa: BLE001
            pass


# ── Reading ──────────────────────────────────────────────────────────────────

def discovered(kind: str = "") -> set[str]:
    """The set of scientific names discovered, for one kind or for both."""
    conn = _conn()
    if conn is None:
        return set()
    try:
        if kind in _KINDS:
            rows = conn.execute(
                "SELECT scientific_name FROM discovered_species WHERE kind = ?",
                (kind,)).fetchall()
        else:
            rows = conn.execute(
                "SELECT scientific_name FROM discovered_species").fetchall()
        return {r[0] for r in rows}
    except Exception:                                      # noqa: BLE001
        return set()
    finally:
        try:
            conn.close()
        except Exception:                                  # noqa: BLE001
            pass


def ledger(kind: str = "") -> list[dict]:
    """Every row of the ledger, for one kind or both, most recently seen
    first: ``{kind, name, first_seen_at, last_seen_at, how, times_seen,
    where_seen}``, for the field journal (V4.13, F329).

    ``name`` is what was recorded, which is not always what the column is
    called: the 3D viewer records an animal by its **common** name (its
    catch and its card both send ``critterInfo.name``), so a reader looks a
    name up both ways (``src/field_journal.py``).
    """
    conn = _conn()
    if conn is None:
        return []
    try:
        sql = ("SELECT kind, scientific_name, first_seen_at, last_seen_at, "
               "how, times_seen, where_seen FROM discovered_species")
        args: tuple = ()
        if kind in _KINDS:
            sql += " WHERE kind = ?"
            args = (kind,)
        rows = conn.execute(sql + " ORDER BY last_seen_at DESC, "
                            "scientific_name", args).fetchall()
        keys = ("kind", "name", "first_seen_at", "last_seen_at", "how",
                "times_seen", "where_seen")
        return [dict(zip(keys, r)) for r in rows]
    except Exception:                                      # noqa: BLE001
        return []
    finally:
        try:
            conn.close()
        except Exception:                                  # noqa: BLE001
            pass


# ── Where the learner is up to ───────────────────────────────────────────────

def get_state(key: str, default: str = "") -> str:
    conn = _conn()
    if conn is None:
        return default
    try:
        row = conn.execute("SELECT value FROM learn_state WHERE key = ?",
                           (key,)).fetchone()
        return row[0] if row else default
    except Exception:                                      # noqa: BLE001
        return default
    finally:
        try:
            conn.close()
        except Exception:                                  # noqa: BLE001
            pass


def set_state(key: str, value: str) -> bool:
    conn = _conn()
    if conn is None:
        return False
    try:
        with conn:
            conn.execute(
                "INSERT INTO learn_state (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, str(value)))
        return True
    except Exception:                                      # noqa: BLE001
        return False
    finally:
        try:
            conn.close()
        except Exception:                                  # noqa: BLE001
            pass


#: Keys used by :func:`get_state` / :func:`set_state`. Named constants rather
#: than string literals at the call sites, because a typo in a key is a silent
#: reset of somebody's progress.
LAST_COMMUNITY = "last_community"       # the sandbox you were last in
COMPANION = "companion"                 # reserved for F85
