"""
seed_birds.py — seeding the two bird tables from their master files.

``bird_morphology`` (schema v63, V2.45) carries the mass, wingspan and flight
style :mod:`src.flight_model` turns into a wingbeat; ``bird_seasons`` (schema
v111, V4.06) carries the months each bird is about, which
``what_it_feeds.out_in`` asks before a bird is drawn or named in a month.

Both ran from ``src/db/plants.py`` until V4.06, which moved them here when the
second one took that file over its line limit. ``init_db`` still calls them,
in the same place in the reseed: after ``_seed_fauna``, since a row joins its
bird by scientific name, and a bird the registry lacks is skipped rather than
stored orphaned.
"""

import json
import os
import sqlite3

from src.resources import resource_path

_MORPH_JSON = resource_path("data", "bird_morphology_master.json")
_SEASONS_JSON = resource_path("data", "bird_seasons_master.json")


def morphology(conn: sqlite3.Connection) -> int:
    """
    Load ``data/bird_morphology_master.json`` into ``bird_morphology``
    (schema v63, V2.45) — mass, wingspan and flight style for the 24 birds, so
    :mod:`src.flight_model` can compute wingbeat frequency instead of the
    viewer using a hardcoded constant.

    Mirrors ``src.db.plants._seed_bee_attributes`` exactly, including the
    dependency: must run *after* ``_seed_fauna`` so scientific_name resolves to
    fauna_id. Birds not in the fauna registry are skipped rather than inserted
    orphaned.

    ``verified`` rides along per row (P9). Every row ships 0 — the values are
    from published literature but were entered without network access to check
    them against the primary sources, and a number nobody has verified must not
    be presented as one that has been.
    """
    if not os.path.exists(_MORPH_JSON):
        return 0

    with open(_MORPH_JSON, "r", encoding="utf-8") as f:
        entries = json.load(f)

    sci_to_fid = {
        row["scientific_name"]: row["id"]
        for row in conn.execute(
            "SELECT id, scientific_name FROM fauna WHERE taxon = 'bird'"
        ).fetchall()
    }

    rows: list[tuple] = []
    for e in entries:
        if "scientific_name" not in e:
            continue
        fid = sci_to_fid.get(e["scientific_name"])
        if fid is None:
            continue
        rows.append((
            fid,
            e.get("mass_g"),
            e.get("wingspan_mm"),
            e.get("wing_area_cm2"),
            e.get("flight_style") or "unknown",
            e.get("morph_data_source") or "",
            e.get("morph_data_citation") or "",
            1 if e.get("verified") else 0,
            e.get("notes") or "",
        ))

    if rows:
        conn.executemany(
            "INSERT OR IGNORE INTO bird_morphology "
            "  (fauna_id, mass_g, wingspan_mm, wing_area_cm2, flight_style, "
            "   morph_data_source, morph_data_citation, verified, notes) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
    return len(rows)


def seasons(conn: sqlite3.Connection) -> int:
    """
    Load ``data/bird_seasons_master.json`` into ``bird_seasons`` (schema v111,
    V4.06): the months each bird is about, which ``what_it_feeds.out_in``
    asks before a bird is drawn or named in a month.

    Mirrors :func:`morphology`, including the dependency (after
    ``_seed_fauna``) and ``verified`` riding along per row (P9): a row read
    off GBIF's records by ``scripts/fetch_bird_months.py`` ships 1 (38 since
    V4.07), one still a session's draft ships 0. A row whose months are not 1
    to 12 is skipped, never stored as a season it does not say.
    """
    if not os.path.exists(_SEASONS_JSON):
        return 0
    with open(_SEASONS_JSON, "r", encoding="utf-8") as f:
        entries = json.load(f)
    sci_to_fid = {
        row["scientific_name"]: row["id"]
        for row in conn.execute(
            "SELECT id, scientific_name FROM fauna WHERE taxon = 'bird'"
        ).fetchall()
    }
    rows: list[tuple] = []
    for e in entries:
        fid = sci_to_fid.get(e.get("scientific_name"))
        months = sorted({int(m) for m in e.get("months") or ()})
        if fid is None or not months or not all(1 <= m <= 12 for m in months):
            continue
        rows.append((
            fid, e.get("season") or "", ",".join(str(m) for m in months),
            e.get("season_source") or "", e.get("season_citation") or "",
            1 if e.get("verified") else 0, e.get("notes") or "",
        ))
    if rows:
        conn.executemany(
            "INSERT OR IGNORE INTO bird_seasons "
            "  (fauna_id, season, months, season_source, season_citation, "
            "   verified, notes) VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
    return len(rows)
