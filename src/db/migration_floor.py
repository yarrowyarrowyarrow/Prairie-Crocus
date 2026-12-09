"""
src/db/migration_floor.py — a database too old to migrate is rebuilt (V3.94).

Schema v46 (V2.22, July 2026) is the oldest database ``init_db`` migrates. An
older one is set aside, never deleted, as ``permadesign.db.before-v46`` beside
it, before ``schema.sql`` touches it; ``init_db`` builds a new one; and what a
person made in the old one is copied across: their plant communities and their
plant mixes (recipes). Photos (v55), discovered species and the learn state
(v62) did not exist yet.

A community is the person's when its name is not one the app ships: the rule
schema v46 itself used, since before it a row did not say. Plant ids are not
stable across a reseed, so plants are matched by scientific name, then common
name, as ``plants._remap_user_polyculture_plants`` matches them.

Why, and what was checked first: docs/plans/V3.94-the-floor-and-the-unused.md.
"""

from __future__ import annotations

import json
import os
import sqlite3

from src.log import get_logger

_log = get_logger(__name__)

#: The oldest schema version ``init_db`` still migrates.
FLOOR = 46
SUFFIX = ".before-v46"


def _version_and_plants(path: str) -> "tuple[int, int]":
    conn = sqlite3.connect(path)
    try:
        try:
            row = conn.execute("SELECT version FROM _schema_version").fetchone()
            version = row[0] if row else 0
        except sqlite3.OperationalError:
            version = 0
        try:
            plants = conn.execute("SELECT COUNT(*) FROM plants").fetchone()[0]
        except sqlite3.OperationalError:
            plants = 0
        return version, plants
    finally:
        conn.close()


def too_old(path: str) -> bool:
    """Whether the database at ``path`` predates the floor: stamped below it,
    or never stamped with plants in it (a database from before v2, or a first
    seed that crashed; ``schema.sql`` does not create the version table, so the
    two look alike, and both are better rebuilt). No file, or an empty one, is a
    fresh install."""
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        return False
    try:
        version, plants = _version_and_plants(path)
    except sqlite3.DatabaseError:
        return False        # not a database: init_db fails on it as it always has
    return 0 < version < FLOOR or (version == 0 and plants > 0)


def set_aside_if_too_old(path: str) -> "str | None":
    """Rename a too-old database out of the way and return where it went;
    ``None`` when it is not too old."""
    if not too_old(path):
        return None
    kept, n = path + SUFFIX, 2
    while os.path.exists(kept):
        kept, n = f"{path}{SUFFIX}.{n}", n + 1
    os.replace(path, kept)
    _log.warning("%s is older than schema v%d: kept at %s, and a new one built",
                 path, FLOOR, kept)
    return kept


def _rows(conn, table: str) -> "list[dict]":
    try:
        return [dict(r) for r in conn.execute(f"SELECT * FROM {table}")]
    except sqlite3.OperationalError:
        return []                               # the table did not exist yet


def _insert(conn, table: str, row: dict) -> int:
    """Insert the columns of ``row`` that ``table`` has, all but its id."""
    have = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
    keys = [k for k in row if k in have and k != "id"]
    cur = conn.execute(
        f"INSERT INTO {table} ({', '.join(keys)}) "
        f"VALUES ({', '.join('?' for _ in keys)})", [row[k] for k in keys])
    return cur.lastrowid


def _plant_ids(old, new) -> "dict[int, int]":
    """Each old plant id to the new catalogue's row for the same species."""
    by_sci, by_common = {}, {}
    for r in new.execute("SELECT id, scientific_name, common_name FROM plants"):
        if r[1]:
            by_sci.setdefault(r[1], r[0])
        if r[2]:
            by_common.setdefault(r[2], r[0])
    out = {}
    for r in old.execute("SELECT id, scientific_name, common_name FROM plants"):
        found = by_sci.get(r[1]) or by_common.get(r[2])
        if found is not None:
            out[r[0]] = found
    return out


def _shipped_names() -> "set[str]":
    from src.db.polycultures import EXAMPLE_POLYCULTURES

    def walk(defs):
        for d in defs:
            yield d["name"]
            yield from walk(d.get("variations", []))
    return set(walk(EXAMPLE_POLYCULTURES))


def _copy(old, new) -> dict:
    from src.db.plants import _role_to_layer_functions
    from src.db.polycultures import _normalize_role

    plant = _plant_ids(old, new)
    names = {r["id"]: r["name"] for r in _rows(old, "polycultures")}
    shipped = _shipped_names()
    mine = [r for r in _rows(old, "polycultures") if r["name"] not in shipped]
    community = {}
    for r in mine:
        community[r["id"]] = _insert(new, "polycultures", dict(
            r, origin="user", parent_id=None,
            center_plant_id=plant.get(r.get("center_plant_id"))))
    # A parent is a copied community, or the shipped example of that name.
    example = {name: i for i, name in new.execute(
        "SELECT id, name FROM polycultures WHERE origin = 'seed'")}
    for r in mine:
        parent = (community.get(r.get("parent_id"))
                  or example.get(names.get(r.get("parent_id"))))
        if parent:
            new.execute("UPDATE polycultures SET parent_id = ? WHERE id = ?",
                        (parent, community[r["id"]]))
    counts = {"communities": len(community), "members": 0, "recipes": 0,
              "recipe_members": 0, "dropped": 0}
    for m in _rows(old, "polyculture_members"):
        if m["polyculture_id"] not in community:
            continue                            # a shipped example's member
        if m["plant_id"] not in plant:
            counts["dropped"] += 1
            continue
        if not m.get("layer") and m.get("functions") in (None, "", "[]"):
            layer, functions = _role_to_layer_functions(
                _normalize_role(m.get("role")))
            m.update(layer=layer, functions=json.dumps(functions))
        _insert(new, "polyculture_members", dict(
            m, polyculture_id=community[m["polyculture_id"]],
            plant_id=plant[m["plant_id"]]))
        counts["members"] += 1
    recipe = {r["id"]: _insert(new, "polyculture_recipes", r)
              for r in _rows(old, "polyculture_recipes")}
    counts["recipes"] = len(recipe)
    for m in _rows(old, "polyculture_recipe_members"):
        if m["recipe_id"] not in recipe or m["plant_id"] not in plant:
            counts["dropped"] += 1
            continue
        _insert(new, "polyculture_recipe_members", dict(
            m, recipe_id=recipe[m["recipe_id"]], plant_id=plant[m["plant_id"]]))
        counts["recipe_members"] += 1
    return counts


def carry_across(kept: str) -> "dict | None":
    """Copy what a person made in the database set aside at ``kept`` into the
    new one, which ``init_db`` has seeded. Returns what was copied, or ``None``
    when it could not be, with the reason in the log: the old file stays where
    it is either way."""
    from src.db.plants import get_connection
    old = sqlite3.connect(kept)
    old.row_factory = sqlite3.Row
    new = get_connection()
    try:
        counts = _copy(old, new)
        new.commit()
    except Exception:                                    # noqa: BLE001
        new.rollback()
        _log.exception("could not copy communities and mixes from %s; "
                       "the file is kept", kept)
        return None
    finally:
        old.close()
        new.close()
    _log.info("copied from %s: %s", kept, counts)
    return counts
