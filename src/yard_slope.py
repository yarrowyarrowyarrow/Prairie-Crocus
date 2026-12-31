"""
yard_slope.py — which way a yard falls, in words (V5.13, F458).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The Slope page read a real yard's ground every 0.4 m off the City's own survey
and then said "Max slope: 32.0%, mean: 6.6% — Aspect: NE (59% of slope ≥2%) —
Water: 7 ponding cell(s) — 5 contour level(s)": of the outline's box, the
neighbours' garages in it, and nothing anybody asks of their own ground. What a
person asks is which way it falls and how much, and whether it falls to the
house. So:

* **front and back** (:mod:`src.frontage`), each past the house's own wall: a
  plane through its ground, said as a fall in centimetres or metres, the way of
  it (the street, the lane, the house) and how steep, in the words of the key.
  Ground no plane fits is said to be uneven, never given a direction it has not
  got (P9); where nobody knows the street's side, the yard is read whole;
* **beside the house** (:func:`beside_house`), wall by wall, over the first two
  metres: whether the ground falls toward it. Only where the ground was read
  every half metre or finer, and never between two houses too near to tell;
* **how much is steep**, and how much rain would stand on, inside the outline.

Numbers only: :func:`tell` puts them in the result's ``stats["yard"]``, plain
data that is kept with the design, and :func:`sentences` makes the words of them
wherever they are shown. A model read every ten metres or more says nothing of a
yard, and the sentence says so.

:func:`key` is the one list of the colours and their words, for the page and the
map's legend alike.

Qt-free; numpy. No network: what it reads has been read.
"""

from __future__ import annotations

import math
from typing import Optional

from src import hydrology
from src.frontage import compass
from src.log import get_logger
from src.projection import Projector

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:  # pragma: no cover
    _HAVE_NUMPY = False

_log = get_logger(__name__)

#: A band's word and what it is in centimetres to the metre, one for each of
#: ``terrain._SLOPE_RAMP``'s colours, in its order.
BANDS = (("Level", "under 2 cm in a metre"), ("Gentle", "2 to 5"),
         ("Moderate", "5 to 10"), ("Steep", "10 to 20"),
         ("Very steep", "20 to 33"), ("A bank", "over 33, 1 in 3"))
#: Heights further apart than this say nothing of one yard.
COARSE_M = 10.0
#: And only these say how the ground lies beside a wall.
FINE_M = 0.5
#: Ground this near a building is the survey's guess at what is under it.
BY_A_WALL_M = 0.6
#: Less of a part than this is not read.
LEAST_M2 = 12.0
#: Under this slope, or this fall in all, ground is called nearly level.
LEVEL_PCT, LEVEL_M = 1.0, 0.08
#: How much of a part's ups and downs a plane must account for to be its way.
PLANE = 0.6
#: Beside a house: how far out from the wall the ground is read, how often along
#: it, how much of it makes a side, and what counts as falling toward the house.
OUT_M, ALONG_M, LEAST_WALL_M = 2.4, 0.4, 2.0
NEAREST_M, LEAST_RUN_M = 0.4, 1.2
TOWARD_PCT, AWAY_PCT = 2.0, 1.0
#: Steeper than 1 in 3 is told of from this much.
BANK_PCT, BANK_M2 = 33.0, 10.0


# ── What the reading needs of a design ───────────────────────────────────────

def place_of(project: dict) -> dict:
    """The outline, the house, the buildings, the street's side and the pin, as
    plain data: the terrain's own thread touches nothing of the design."""
    from src import frontage, runoff
    front = frontage.frontage_for_project(project)
    house = frontage.house_in(project)
    site = ((project.get("properties") or {}).get("site_config") or {})
    pin = (site.get("latitude"), site.get("longitude"))
    ring = frontage.boundary_ring(project)
    return {
        "ring": [list(p[:2]) for p in ring] if ring else [],
        "house": [list(p[:2]) for p in house["geometry"]["coordinates"][0]]
        if house else [],
        "built": [[list(p[:2]) for p in r] for r, _words
                  in runoff._blocking_rings(project.get("features"))],
        "street": front.bearing if front.known else None,
        "lane": frontage.lane_behind(project, front),
        "pin": list(pin) if None not in pin else [],
    }


# ── The reading ──────────────────────────────────────────────────────────────

def _mask(elev: dict, ring: list, edge_m: float = 0.0):
    out = np.zeros((elev["rows"], elev["cols"]), dtype=bool)
    if ring:
        cells = hydrology.cells_in_ring(elev, ring, edge_m)
        if cells:
            rr, cc = zip(*cells)
            out[list(rr), list(cc)] = True
    return out


def _grid(elev: dict, place: dict) -> tuple:
    """``(z, x, y, m² a cell, projector)``: the heights and where each stands,
    in metres about the outline's middle, or the box's."""
    z = np.asarray(elev["grid"], dtype=np.float64)
    b, rows, cols = elev["bbox"], elev["rows"], elev["cols"]
    ring = [(p[1], p[0]) for p in place.get("ring") or []]
    proj = Projector.for_positions(ring or [
        (b["south"], b["west"]), (b["north"], b["east"])])
    west, north = proj.to_xy(b["north"], b["west"])
    east, south = proj.to_xy(b["south"], b["east"])
    x, y = np.meshgrid(np.linspace(west, east, cols),
                       np.linspace(north, south, rows))
    each = ((east - west) / max(1, cols - 1)) * ((north - south)
                                                 / max(1, rows - 1))
    return z, x, y, each, proj


def _way(x, y, z, each: float) -> Optional[dict]:
    """How a piece of ground falls: ``{m2, fall_m, slope_pct, bearing}``, the
    bearing ``None`` where it is level or no one way."""
    if len(z) < 12 or len(z) * each < LEAST_M2:
        return None
    a = np.column_stack((x - x.mean(), y - y.mean(), np.ones(len(z))))
    fit, *_rest = np.linalg.lstsq(a, z, rcond=None)
    steep = math.hypot(fit[0], fit[1])
    low, high = np.percentile(z, 3), np.percentile(z, 97)
    out = {"m2": round(float(len(z) * each), 1),
           "range_m": round(float(high - low), 2),
           "fall_m": round(float(high - low), 2), "slope_pct": 0.0,
           "bearing": None}
    if steep < 1e-6:
        return out
    along = -(a[:, 0] * fit[0] + a[:, 1] * fit[1]) / steep
    # End to end, but for the last of a corner.
    long = float(np.percentile(along, 99) - np.percentile(along, 1))
    if steep * 100.0 < LEVEL_PCT or steep * long < LEVEL_M:
        return out
    spread = float(((z - z.mean()) ** 2).sum())
    left = float(((z - a @ fit) ** 2).sum())
    if spread <= 0 or 1.0 - left / spread < PLANE:
        return out
    out.update(fall_m=round(steep * long, 2), slope_pct=round(steep * 100, 1),
               bearing=round(math.degrees(math.atan2(-fit[0], -fit[1]))
                             % 360.0, 1))
    return out


def _ends(x, y, z) -> Optional[tuple]:
    """``(from, to)``: the sides the highest and the lowest tenth of a piece of
    ground stand on, seen from its middle, or ``None`` where they stand on
    neither."""
    hi, lo = z >= np.percentile(z, 90), z <= np.percentile(z, 10)
    mx, my = x.mean(), y.mean()
    reach = 0.15 * max(np.ptp(x), np.ptp(y))
    out = []
    for m in (hi, lo):
        dx, dy = float(x[m].mean() - mx), float(y[m].mean() - my)
        if math.hypot(dx, dy) < reach:
            return None
        out.append(math.degrees(math.atan2(dx, dy)) % 360.0)
    turn = abs((out[0] - out[1] + 180.0) % 360.0 - 180.0)
    return tuple(compass(b) for b in out) if turn > 60.0 else None


def _turn(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def _toward(part: str, bearing: float, street: float, lane: bool) -> str:
    """What a part's ground falls toward."""
    off = _turn(bearing, street)
    if off <= 60.0:
        return "street" if part == "front" else "house"
    if off >= 120.0:
        return ("house" if part == "front" else "lane" if lane else "back")
    return compass(bearing)


def front_and_back(x, y, walls: list, street: float) -> list:
    """``[("front", …), ("back", …)]``: which places lie past the house's own
    walls, toward the street (a bearing) and away from it. ``x``, ``y`` and the
    walls' corners in metres east and north of one place."""
    ux, uy = math.sin(math.radians(street)), math.cos(math.radians(street))
    out = [px * ux + py * uy for px, py in walls]
    t = x * ux + y * uy
    return [("front", t > max(out)), ("back", t < min(out))]


def _parts(x, y, z, clear, inside, each, place, proj) -> list:
    """The front and the back past the house's walls where it is known which is
    which, else the yard in one piece."""
    street, house = place.get("street"), place.get("house") or []
    if inside is not None and street is not None and len(house) >= 3:
        out = []
        for name, m in front_and_back(
                x, y, proj.project_many([(p[1], p[0]) for p in house]), street):
            m &= clear
            way = _way(x[m], y[m], z[m], each) if m.any() else None
            if way:
                if way["bearing"] is not None:
                    way["toward"] = _toward(name, way["bearing"], street,
                                            bool(place.get("lane")))
                out.append(dict(way, name=name))
        if out:
            return out
    way = _way(x[clear], y[clear], z[clear], each) if clear.any() else None
    if not way:
        return []
    ends = _ends(x[clear], y[clear], z[clear])
    if ends:
        way["from"], way["to"] = ends
    return [dict(way, name="yard" if inside is not None else "area")]


def _bilinear(z, r, c):
    rows, cols = z.shape
    r0 = np.clip(np.floor(r).astype(int), 0, rows - 2)
    c0 = np.clip(np.floor(c).astype(int), 0, cols - 2)
    tr, tc = np.clip(r - r0, 0.0, 1.0), np.clip(c - c0, 0.0, 1.0)
    return ((z[r0, c0] * (1 - tc) + z[r0, c0 + 1] * tc) * (1 - tr)
            + (z[r0 + 1, c0] * (1 - tc) + z[r0 + 1, c0 + 1] * tc) * tr)


def beside_house(elev: dict, place: dict) -> Optional[dict]:
    """How the ground lies against the house's walls: ``{"toward": [[side, m of
    fall over 2 m], …], "read": sides read, "away": how many fall away}``, the
    steepest toward it first; ``None`` where no side could be read.

    Each wall is read out from it at right angles, as far as :data:`OUT_M` or
    half way to the next building: between two houses the ground is a trough,
    and its far side is not this house's."""
    from src.geometry import signed_area
    house = place.get("house") or []
    if len(house) < 3:
        return None
    z, x, y, _each, proj = _grid(elev, place)
    walls = proj.project_many([(p[1], p[0]) for p in house])
    if math.dist(walls[0], walls[-1]) < 0.05:
        walls = walls[:-1]
    if signed_area(walls) < 0:
        walls.reverse()
    built = np.zeros(z.shape, dtype=bool)
    for ring in place.get("built") or []:
        built |= _mask(elev, ring)
    x0, y0 = x[0, 0], y[0, 0]
    dx = (x[0, -1] - x0) / (z.shape[1] - 1)
    dy = (y[-1, 0] - y0) / (z.shape[0] - 1)
    steps = np.arange(NEAREST_M, 2 * OUT_M + 0.01, ALONG_M)
    sides: dict = {}
    for (ax, ay), (bx, by) in zip(walls, walls[1:] + walls[:1]):
        long = math.dist((ax, ay), (bx, by))
        if long < 1.0:
            continue
        ux, uy = (bx - ax) / long, (by - ay) / long
        nx, ny = uy, -ux                                    # out over the wall
        name = compass(math.degrees(math.atan2(nx, ny)) % 360.0)
        for s in np.arange(ALONG_M, long - ALONG_M + 0.01, ALONG_M):
            px, py = ax + ux * s + nx * steps, ay + uy * s + ny * steps
            r, c = (py - y0) / dy, (px - x0) / dx
            on = ((r >= 0) & (c >= 0) & (r <= z.shape[0] - 1)
                  & (c <= z.shape[1] - 1))
            hit = np.zeros(len(steps), dtype=bool)
            hit[on] = built[np.rint(r[on]).astype(int),
                            np.rint(c[on]).astype(int)]
            # A thing in the way: read to half way to it, and no further.
            far = steps[np.argmax(hit)] / 2.0 if hit.any() else OUT_M
            use = on & (steps <= min(far, OUT_M) + 1e-9)
            d = steps[use]
            if len(d) < 3 or d[-1] - d[0] < LEAST_RUN_M - ALONG_M - 1e-9:
                continue
            h = _bilinear(z, r[use], c[use])
            lean = float(((d - d.mean()) * (h - h.mean())).sum()
                         / ((d - d.mean()) ** 2).sum())
            sides.setdefault(name, []).append(lean)
    read = {n: float(np.mean(v)) * 100.0 for n, v in sides.items()
            if len(v) * ALONG_M >= LEAST_WALL_M}
    if not read:
        return None
    toward = sorted(((p, n) for n, p in read.items() if p >= TOWARD_PCT),
                    reverse=True)
    return {"toward": [[n, round(p / 100.0 * 2.0, 2)] for p, n in toward],
            "read": len(read),
            "away": sum(1 for p in read.values() if p <= -AWAY_PCT)}


def at_pin(elev: dict, place: dict, source: str = "") -> Optional[dict]:
    """The ground at the pin, as the page's elevation box has it
    (``property_data.fetch_elevation``'s keys)."""
    pin = place.get("pin") or []
    at = hydrology.cell_at(elev, *pin) if len(pin) == 2 else None
    if at is None:
        return None
    z, x, y, _each, _proj = _grid(elev, place)
    r, c = at
    dx = abs(x[0, 1] - x[0, 0])
    k = max(1, int(round(1.0 / max(dx, 1e-6))))        # a metre either way
    r0, r1 = max(0, r - k), min(z.shape[0] - 1, r + k)
    c0, c1 = max(0, c - k), min(z.shape[1] - 1, c + k)
    east = (z[r, c1] - z[r, c0]) / (x[r, c1] - x[r, c0])
    north = (z[r0, c] - z[r1, c]) / (y[r0, c] - y[r1, c])
    steep = math.hypot(east, north)
    out = {"elevation_m": float(z[r, c]), "slope_pct": steep * 100.0,
           "slope_deg": math.degrees(math.atan(steep)), "source": source,
           "aspect_deg": None, "aspect": "Level"}
    if steep >= 0.005:
        deg = math.degrees(math.atan2(-east, -north)) % 360.0
        from src.terrain import classify_aspect_8way
        out.update(aspect_deg=deg, aspect=classify_aspect_8way(deg))
    return out


def _band_m2(slope, each: float) -> list:
    from src.terrain import _SLOPE_RAMP
    out, below = [], -1.0
    for upper, _rgba in _SLOPE_RAMP:
        out.append(round(float(((slope >= below) & (slope < upper)).sum()
                               * each), 1))
        below = upper
    return out


def read(elev: dict, place: dict, *, cell_m: float,
         fine: Optional[dict] = None) -> Optional[dict]:
    """What the ground of ``elev`` (``terrain``'s grid: row 0 the north) says
    of the yard in ``place`` (:func:`place_of`), as plain numbers. ``fine`` is
    the same ground as it was read, not smoothed, for what lies beside a wall.
    ``None`` where it cannot be read at all."""
    if not _HAVE_NUMPY or not elev or not elev.get("grid"):
        return None
    if cell_m >= COARSE_M:
        return {"coarse_m": round(float(cell_m), 1)}
    z, x, y, each, proj = _grid(elev, place)
    ring = place.get("ring") or []
    inside = _mask(elev, ring) if len(ring) >= 3 else None
    b = elev["bbox"]
    if inside is not None:
        lats = [p[1] for p in ring]
        lngs = [p[0] for p in ring]
        room = 0.02 * max(b["north"] - b["south"], b["east"] - b["west"])
        if (min(lats) < b["south"] - room or max(lats) > b["north"] + room
                or min(lngs) < b["west"] - room
                or max(lngs) > b["east"] + room):
            inside = None               # an area that is not the whole yard
    built = np.zeros(z.shape, dtype=bool)
    for r in place.get("built") or []:
        built |= _mask(elev, r, BY_A_WALL_M)
    clear = ~built if inside is None else inside & ~built
    if not clear.any():
        return None
    dy_dx = ((y[0, 0] - y[-1, 0]) / (z.shape[0] - 1),
             (x[0, -1] - x[0, 0]) / (z.shape[1] - 1))
    grad = np.gradient(z, *dy_dx)
    slope = np.hypot(*grad)[clear] * 100.0
    out = {"parts": _parts(x, y, z, clear, inside, each, place, proj),
           "mean_pct": round(float(slope.mean()), 1),
           "max_pct": round(float(slope.max()), 1),
           "bands_m2": _band_m2(slope, each),
           "yard": inside is not None}
    if inside is not None and cell_m <= FINE_M:
        out["house"] = beside_house(fine or elev, place)
    return out


def tell(result: dict, options: dict) -> dict:
    """The Slope page's ``result`` with the yard's own reading in its ``stats``
    (``yard``, and ``pin``), read off the heights it carries (``elev``, which
    are taken out: no page wants them). Never the reason a map is not drawn."""
    elev, fine = result.pop("elev", None), result.pop("elev_fine", None)
    place = (options or {}).get("yard")
    if not elev or not place or not _HAVE_NUMPY:
        return result
    try:
        cell = float(result.get("resolution_m") or 0.0)
        said = read(elev, place, cell_m=cell, fine=fine)
        if said:
            result["stats"]["yard"] = said
        if cell and cell < COARSE_M:
            pin = at_pin(elev, place, result.get("source") or "")
            if pin:
                result["stats"]["pin"] = pin
    except Exception as exc:  # noqa: BLE001 — the map is drawn all the same
        _log.warning("the yard's fall was not read: %s", exc)
    return result


# ── The words ────────────────────────────────────────────────────────────────

def about(metres: float) -> str:
    """"about 35 cm", "about 1.8 m", "about 12 m"."""
    if metres < 0.975:
        return f"about {max(5, int(round(metres * 20)) * 5)} cm"
    return f"about {metres:.1f} m" if metres < 9.95 else f"about {metres:.0f} m"


def band_of(pct: float) -> int:
    from src.terrain import _SLOPE_RAMP
    return next(i for i, (upper, _c) in enumerate(_SLOPE_RAMP) if pct < upper)


def _steep(pct: float) -> str:
    """"gentle, 3 cm in each metre"."""
    word = BANDS[band_of(pct)][0].lower()
    return f"{word}, {max(1, round(pct))} cm in each metre"


_WHOSE = {"front": "Your front yard", "back": "Your back yard",
          "yard": "Your yard", "area": "This area"}
_WHERE = {"street": "toward the street", "house": "toward the house",
          "lane": "toward the lane", "back": "toward the back of the lot"}


def _part_words(part: dict) -> str:
    whose = _WHOSE[part["name"]]
    if part.get("bearing") is not None and part["name"] in ("front", "back"):
        where = _WHERE.get(part["toward"], f"toward the {part['toward']}")
        return (f"{whose} falls {about(part['fall_m'])} {where}: "
                f"{_steep(part['slope_pct'])}.")
    if part["range_m"] < 0.15 or (part["name"] in ("front", "back")
                                  and part["range_m"] < 0.25):
        return f"{whose} is nearly level."
    if part.get("from") and part.get("to"):
        how = (f": {_steep(part['slope_pct'])}"
               if part.get("bearing") is not None else "")
        return (f"{whose} falls {about(part['range_m'])}, from its "
                f"{part['from']} side to its {part['to']}{how}.")
    return (f"{whose} is uneven: {about(part['range_m'])} between its highest "
            "and its lowest ground.")


def _house_words(house: dict) -> str:
    toward = house.get("toward") or []
    if toward:
        names = [n for n, _m in toward]
        sides = (names[0] if len(names) == 1
                 else ", ".join(names[:-1]) + " and " + names[-1])
        return (f"Beside the house, on its {sides} "
                f"side{'s' if len(names) > 1 else ''}, the ground falls toward "
                f"it, {about(toward[0][1])} in 2 m: rain there runs to the "
                "house.")
    if house.get("read", 0) >= 2 and house.get("away") == house.get("read"):
        return "Beside the house the ground falls away from it."
    if house.get("read", 0) >= 2:
        return "Beside the house no ground falls toward it."
    return ""


def sentences(said: Optional[dict]) -> list:
    """What :func:`read` found, in a few sentences, the yard's first. ``[]``
    for nothing read, or for numbers a file made up."""
    if not isinstance(said, dict):
        return []
    try:
        if said.get("coarse_m"):
            return [f"Only heights {float(said['coarse_m']):.0f} m apart were "
                    "found here: they show how the land lies, not how one yard "
                    "does."]
        out = [_part_words(p) for p in said.get("parts") or []]
        if said.get("house"):
            out.append(_house_words(said["house"]))
        bank = float((said.get("bands_m2") or [0.0])[-1])
        if bank >= BANK_M2:
            step = 5 if bank < 100 else 10
            out.append(f"About {int(round(bank / step)) * step} m² of it is a "
                       "bank, steeper than 1 in 3.")
        return [s for s in out if s]
    except (KeyError, TypeError, ValueError, IndexError, StopIteration):
        return []


def colours() -> list:
    """Each band's colour as the map draws it over level ground, ``#rrggbb``."""
    from src import city_ground
    from src.terrain import _SLOPE_RAMP
    out = []
    for _upper, (r, g, b, a) in _SLOPE_RAMP:
        a /= 255.0
        out.append("#" + "".join(
            f"{int(round(v * a + (1.0 - a) * city_ground.PAPER)):02x}"
            for v in (r, g, b)))
    return out


def key(said: Optional[dict] = None) -> list:
    """The colours and their words, ``[{"colour", "word", "label"}, …]``: the
    bands ``said`` has some of (a square metre at least), or all six."""
    m2 = (said or {}).get("bands_m2") if isinstance(said, dict) else None
    have = (m2 if isinstance(m2, list) and len(m2) == len(BANDS)
            and all(isinstance(v, (int, float)) for v in m2) else None)
    return [{"colour": c, "word": word, "label": f"{word} ({cm})"}
            for i, (c, (word, cm)) in enumerate(zip(colours(), BANDS))
            if have is None or have[i] >= 1.0]


def fine_print(result: dict) -> str:
    """The line under the sentences: how steep on the whole, what water would
    stand on, where the heights are from, and whatever went otherwise."""
    from src.terrain import grid_words
    stats = result.get("stats") or {}
    said = stats.get("yard") or {}
    bits = []
    if "mean_pct" in said:
        where = " inside your outline" if said.get("yard") else ""
        bits.append(f"Average slope{where} {said['mean_pct']:.0f}%, steepest "
                    f"{said['max_pct']:.0f}%.")
    elif "mean_slope_pct" in stats:
        bits.append(f"Average slope {stats['mean_slope_pct']:.0f}%, steepest "
                    f"{stats['max_slope_pct']:.0f}%.")
    bits.extend(result.get("water_words") or [])
    source = (result.get("source") or "").strip()
    if source:
        bits.append(f"From {source[0].lower() + source[1:] if source[:4] == 'The ' else source}"
                    f"{grid_words(result.get('resolution_m'))}.")
    bits.extend("⚠ " + w[:1].upper() + w[1:].rstrip(".") + "."
                for w in result.get("warnings") or [] if w)
    return " ".join(bits)
