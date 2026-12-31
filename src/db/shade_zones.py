"""
shade_zones.py — Storage helper for the derived shade-tag cache (V1.53).

Caches the OUTPUT of the cast-shade analysis: a shade tag
(``full_sun`` / ``partial_shade`` / ``full_shade``) per planting zone, keyed by
project + zone id, so the placement UI and analysis panel can read a project's
shade classification without recomputing the grid.

Per CLAUDE.md the global SQLite DB must never hold project *geometry* — footprint
polygons and heights live in the per-project ``.perma.geojson`` file. This module
stores only the derived tag and the fraction it came from. ``project_key`` is a
stable id derived from the project file path (a sha1 of the absolute path), never
geometry.

Mirrors the ``get_cached_climate`` / ``store_cached_climate`` helper style in
``src/db/plants.py`` and uses the same ``get_connection()`` convention.
"""

from __future__ import annotations

import hashlib
import math
import os
from typing import Optional

from src.db.plants import get_connection
from src.projection import M_PER_DEG_LAT

# Shade-fraction → tag thresholds. Single source of truth, aligned with the
# _SHADE_RAMP buckets in src/shade.py and zoning's 0.4 SHADED threshold:
#   < 0.15  → full_sun       (essentially lit)
#   < 0.40  → partial_shade  (light/dappled)
#   >= 0.40 → full_shade     (meaningfully shaded most of the day)
_FULL_SUN_BELOW = 0.15
_PARTIAL_BELOW = 0.40

# The catalogue's sun_requirement vocabulary these tags align with.
SHADE_TAGS = ("full_sun", "partial_shade", "full_shade")


def tag_for_fraction(frac: float) -> str:
    """Map a season-average shade fraction (0..1) to a sun_requirement-aligned
    tag. The boundaries match ``src/shade.py``'s ramp and ``src/zoning.py``."""
    if frac < _FULL_SUN_BELOW:
        return "full_sun"
    if frac < _PARTIAL_BELOW:
        return "partial_shade"
    return "full_shade"


def project_key_for(path: Optional[str]) -> str:
    """Stable cache key for a project. Derived from the absolute project file
    path (sha1) so it is short, filesystem-safe, and — importantly — carries NO
    geometry. Unsaved projects (no path) get the sentinel ``"__unsaved__"``."""
    if not path:
        return "__unsaved__"
    norm = os.path.abspath(os.path.expanduser(str(path)))
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()


def store_zone_tags(project_key: str, rows: list) -> int:
    """Persist (or overwrite) shade tags for a project. ``rows`` is an iterable
    of dicts with keys ``zone_id``, ``shade_tag`` and optional ``shade_frac``,
    ``centroid_lat``, ``centroid_lng``. Returns the number of rows written.

    Callers typically ``clear_zone_tags`` first for a clean recompute, but this
    uses ``INSERT OR REPLACE`` so re-storing the same zone_id is also safe."""
    conn = get_connection()
    written = 0
    try:
        for row in rows:
            tag = row["shade_tag"]
            if tag not in SHADE_TAGS:
                raise ValueError(f"invalid shade_tag {tag!r}")
            conn.execute(
                "INSERT OR REPLACE INTO shade_zone_cache "
                "(project_key, zone_id, shade_tag, shade_frac, "
                " centroid_lat, centroid_lng, computed_at) "
                "VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
                (
                    project_key,
                    str(row["zone_id"]),
                    tag,
                    row.get("shade_frac"),
                    row.get("centroid_lat"),
                    row.get("centroid_lng"),
                ),
            )
            written += 1
        conn.commit()
    finally:
        conn.close()
    return written


def clear_zone_tags(project_key: str) -> None:
    """Remove all cached shade tags for one project (scoped by project_key)."""
    conn = get_connection()
    try:
        conn.execute(
            "DELETE FROM shade_zone_cache WHERE project_key = ?",
            (project_key,),
        )
        conn.commit()
    finally:
        conn.close()


def get_zone_tags(project_key: str) -> dict:
    """Return ``{zone_id: {shade_tag, shade_frac, centroid_lat, centroid_lng}}``
    for a project. Empty dict on miss."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT zone_id, shade_tag, shade_frac, centroid_lat, centroid_lng "
            "FROM shade_zone_cache WHERE project_key = ?",
            (project_key,),
        ).fetchall()
        return {
            r["zone_id"]: {
                "shade_tag":    r["shade_tag"],
                "shade_frac":   r["shade_frac"],
                "centroid_lat": r["centroid_lat"],
                "centroid_lng": r["centroid_lng"],
            }
            for r in rows
        }
    finally:
        conn.close()


def has_tags(project_key: str) -> bool:
    """True when a project has any cached shade tags (i.e. the user has run
    'Classify planting zones' at least once)."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT 1 FROM shade_zone_cache WHERE project_key = ? LIMIT 1",
            (project_key,),
        ).fetchone()
        return row is not None
    finally:
        conn.close()


#: The side of the squares the spots are sorted into, metres (:class:`Spots`).
_SQUARE_M = 5.0


class Spots:
    """One project's spots, read once, to ask about many plants (V5.13: each
    plant had read them all afresh, and there are a hundred times as many
    since ``src/sun_spots.py`` lays them)."""

    def __init__(self, project_key: str):
        self._squares: dict = {}
        for info in get_zone_tags(project_key).values():
            lat, lng = info.get("centroid_lat"), info.get("centroid_lng")
            if lat is None or lng is None:
                continue
            if not self._squares:
                self._lat0, self._lng0 = lat, lng
                self._kx = M_PER_DEG_LAT * (math.cos(math.radians(lat)) or 1e-9)
            x, y = self._metres(lat, lng)
            self._squares.setdefault(self._square(x, y), []).append(
                (x, y, info.get("shade_tag")))

    def __bool__(self) -> bool:
        return bool(self._squares)

    def _metres(self, lat, lng) -> tuple:
        return ((lng - self._lng0) * self._kx,
                (lat - self._lat0) * M_PER_DEG_LAT)

    @staticmethod
    def _square(x, y) -> tuple:
        return int(x // _SQUARE_M), int(y // _SQUARE_M)

    def tag_at(self, lat: float, lng: float,
               max_dist_m: float = 30.0) -> Optional[str]:
        """The tag of the spot nearest ``(lat, lng)``, or ``None`` when the
        nearest is farther than ``max_dist_m``: a plant well outside the yard
        is not given a distant spot's light."""
        if not self._squares:
            return None
        x, y = self._metres(lat, lng)
        i, j = self._square(x, y)
        best = (max_dist_m * max_dist_m, None)
        for ring in range(int(max_dist_m // _SQUARE_M) + 2):
            # A square this many away holds nothing nearer than this.
            if ((ring - 1) * _SQUARE_M) ** 2 > best[0] and ring:
                break
            for di in range(-ring, ring + 1):
                edge = abs(di) == ring
                for dj in (range(-ring, ring + 1) if edge
                           else sorted({-ring, ring})):
                    for sx, sy, tag in self._squares.get((i + di, j + dj), ()):
                        d2 = (sx - x) ** 2 + (sy - y) ** 2
                        if d2 <= best[0]:
                            best = (d2, tag)
        return best[1]


def tag_at(project_key: str, lat: float, lng: float,
           max_dist_m: float = 30.0) -> Optional[str]:
    """The tag of the spot nearest one place (:meth:`Spots.tag_at`); for many
    places, keep a :class:`Spots`."""
    return Spots(project_key).tag_at(lat, lng, max_dist_m)


def _percent(n: int, of: int) -> str:
    share = 100.0 * n / of
    return "under 1%" if 0 < share < 1 else f"{share:.0f}%"


def format_classification_status(n_spots: int, counts: dict,
                                 mismatches: Optional[list] = None) -> str:
    """What the page says when the yard has been read: how much of its ground
    is in each light, then the kinds that stand in the wrong one, the first
    three of them. Until V5.13 it counted "spots", which nobody can picture."""
    if not n_spots:
        return ""
    status = ("Of the ground round your buildings, "
              f"{_percent(counts.get('full_sun', 0), n_spots)} is in full sun, "
              f"{_percent(counts.get('partial_shade', 0), n_spots)} in part "
              "shade and "
              f"{_percent(counts.get('full_shade', 0), n_spots)} in full "
              "shade.")
    if mismatches:
        n = len(mismatches)
        status += (f"\n{n} kind{'s' if n != 1 else ''} "
                   f"stand{'' if n != 1 else 's'} in the wrong light:")
        status += "".join(f"\n• {m}" for m in mismatches[:3])
        if n > 3:
            status += f"\n(+{n - 3} more)"
    return status


def tag_counts(project_key: str) -> dict:
    """Convenience: ``{tag: count}`` for a project's cached zones — for a
    read-only breakdown in the analysis panel without recomputing."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT shade_tag, COUNT(*) AS n FROM shade_zone_cache "
            "WHERE project_key = ? GROUP BY shade_tag",
            (project_key,),
        ).fetchall()
        out = {t: 0 for t in SHADE_TAGS}
        for r in rows:
            out[r["shade_tag"]] = r["n"]
        return out
    finally:
        conn.close()
