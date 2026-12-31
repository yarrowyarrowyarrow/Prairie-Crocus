"""
city_ground.py — the Slope page's maps from a city's own bare ground
(V4.38, F342).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The owner, of the slope and water maps drawn for the park in V4.27 from the
app's own parts: "I really love the improved slope and water visuals you
generated as part of the process. Perhaps there is room to integrate that work
flow/style into the app itself?" This is that, with no new control: where a
region pack has a city's LiDAR (``city_lidar.survey_for``), the Slope page's
one *Generate* reads the survey's bare ground (0.2 m, pooled to 0.4 m) in
place of the City's 0.5 m contour lines gridded at 3 m, which cannot rank two
slopes 2% apart across 10 m (V4.26), and draws from it:

* **the slope in the page's own colours** (``terrain._SLOPE_RAMP``, the same
  bands) **over a hillshade**: lit from the north-west, 45° up, as a printed
  map is, with the relief in the light drawn :data:`RELIEF` times as steep as
  it is so that a yard's 2 or 3% shows. The colours are the true slope;
* **contours at the page's interval**, from the ground smoothed over a metre
  and a half, each line joined whole whichever way its pieces run
  (:func:`geometry.join_lines`), thinned to a tenth of a metre and with the
  tussocks' rings left out;
* **the water** from ``hydrology.flow_accumulation``, round the design's
  buildings and walls as the page's water always has been
  (``runoff.water_for``), **as dots sized by the ground draining through each
  point**, from :data:`DRAINS_FROM_M2`, and **cyan where it stands**.

The design's outlines are drawn over all of it by the map (the pictures sit in
their own pane under the property outline, ``html/map/01-core.js``).

Where there is no survey, the box is too big to read, a tile cannot be had or
the survey leaves a hole in the box, :func:`generate` gives back nothing but
its reason, and ``terrain.generate_terrain`` goes on as before: the City's
contours, NRCan's HRDEM, the coarse model (P9: ground is never invented).

**Everything that reads fine heights reads this ground (V5.13, F386)**, through
:func:`elevation_grid` and ``site_heights.fine_grid``: the downspouts' water,
Plan My Yard's wet and dry ground and the 3D's. The contours were drawn before
the newer suburbs were: on 40 random house lots they were 0.25 m out on the
older ones and 0.6 m, up to 1.6, on those built since, and they sent 112 of 160
downspouts' water another way. A yard the survey flew while it was dug up for
building (:func:`dug_up`) is the one place they are the better ground.

Qt-free; numpy. The network only through ``city_lidar.read`` (the City's
open-data server, credited in ``src/services.py``), and only on the terrain
worker's thread: what it fetched is kept in the data folder, so a second
*Generate* nearby reads no network.
"""

from __future__ import annotations

import math
from typing import Callable, Optional

from src import city_lidar, terrain
from src.geometry import join_lines
from src.log import get_logger

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:  # pragma: no cover
    _HAVE_NUMPY = False

_log = get_logger(__name__)

#: How far round the box the ground is read (metres): the widest smoothing
#: below reaches three of its sigmas, so the box's edge sees ground both ways.
MARGIN_M = 5.0
#: The ground is smoothed (a Gaussian's sigma, metres) before each map is
#: drawn from it: the colours' slope over a metre, so a mowing rut does not
#: speckle them; the light over one cell, so the relief keeps its kerbs and
#: paths; the contours over a metre and a half, so a line follows the ground
#: and not each tussock; the water over half its routing step. Measured on the
#: park (V4.38): at 0.25 m the unsmoothed lines broke into 5,000 pieces.
SLOPE_SMOOTH_M = 1.0
LIGHT_SMOOTH_M = 0.4
CONTOUR_SMOOTH_M = 1.5
#: The relief in the light is drawn this many times as steep as it is.
RELIEF = 4.0
#: Where the light comes from: degrees clockwise from north, and up.
SUN_AZIMUTH, SUN_ALTITUDE = 315.0, 45.0
#: How dark the far side of a slope goes (a share of its colour), and how
#: much brighter than flat ground a slope facing the light may be.
SHADOW, BRIGHTEST = 0.55, 1.25
#: The paper the colours are laid on, as the ramp's own alpha lays them on the
#: map: a band's colour over flat ground is the colour the page has always
#: drawn, mixed with this much white.
PAPER = 220.0
#: The contours' grid (metres), how far a line may stray when it is thinned,
#: and the shortest ring (a tussock) and open line (the box's corner) kept.
CONTOUR_STEP_M = 0.8
CONTOUR_TOLERANCE_M = 0.1
SMALL_RING_M = 4.0
SHORT_LINE_M = 2.0
#: Most contour lines before the interval is doubled (terrain's own guard is
#: 200 levels), and most vertices handed to the map: a quarter-million on its
#: canvas froze it (``html/map/06-overlays.js``).
MAX_LEVELS = 200
MAX_VERTICES = 100_000
#: Water is drawn where at least this much ground drains through a point. At
#: 8 m² a gentle lawn's sheet of water drew as rows of dots a cell apart,
#: because routing cell to cell sends a plane's water down parallel lines on
#: the grid's own axes, channels that are not there; at 30 the rows thin to
#: the lines where the lawn's water gathers, and at 80 those fade too (the
#: park on the real map, V4.38).
DRAINS_FROM_M2 = 30.0
#: A dot's radius as a share of the routing step: the smallest, how it grows
#: with each e-fold of the ground draining through it, and the largest (a
#: little over half a step, so a channel's dots touch and read as a stream).
DOT_SMALLEST, DOT_GROWTH, DOT_LARGEST = 0.12, 0.1, 0.62
DOT_START = 0.18
#: The water picture's finest pixel (metres) and its most pixels a side: a
#: big box is drawn coarser, never bigger.
WATER_PIXEL_M = 0.1
WATER_MAX_PIXELS = 2048
#: How far past a yard's outline its water is drawn: where it comes in, and
#: where it goes (V5.13).
BY_THE_LOT_M = 3.0
#: How far round the box the water is routed, and cut away again (V5.13). Water
#: cannot leave a grid but at its lowest edge, so it runs along the others: a
#: false stream down each side of the picture.
ROUTE_ROUND_M = 4.0
#: A closed hollow this deep, over this much of a yard (m, m²), was dug for a
#: building when the survey was flown, and is not the yard's ground now: stated
#: estimates. Of 40 random house lots two have one, 1.2 and 1.7 m deep, and no
#: other has a hollow of 0.3 m anywhere in it (V5.13).
DUG_DEEP_M, DUG_WIDE_M2 = 0.5, 40.0
DUG = "dug"
#: The water's colours: its blue, and cyan where it stands.
WATER_RGBA = (21, 101, 192, 235)
STANDING_RGBA = (0, 229, 255, 190)
#: How opaque the map draws the water picture (the coarse picture is 0.65;
#: dots are thin, and fade to nothing sooner).
WATER_OPACITY = 0.85


# ── Reading ──────────────────────────────────────────────────────────────────

def survey_here(bbox: dict):
    """The survey of the pack holding the box's middle, or ``None``."""
    return city_lidar.survey_for(0.5 * (bbox["south"] + bbox["north"]),
                                 0.5 * (bbox["west"] + bbox["east"]))


def widest_m(survey) -> float:
    """About how wide a box the survey's ground is read for, metres."""
    side = city_lidar.MAX_CELLS * survey.cell * city_lidar.POOL
    return 10.0 * math.floor((side - 2 * MARGIN_M - 2.0) / 10.0)


def why_words(reason: str, survey) -> str:
    """The status line's few words when the ground was not read here."""
    if reason == city_lidar.TOO_BIG:
        return (f"{survey.name} is read for areas up to about "
                f"{widest_m(survey):.0f} m across: drag a smaller rectangle "
                "for its finer ground")
    if reason == "hole":
        return f"{survey.name} does not cover all of this area"
    if reason == DUG:
        return (f"{survey.name} was flown ({survey.flown}) while this yard "
                "was dug up for building, so older contour lines are read")
    return city_lidar.reason_words(reason, survey)


# ── The ground on the map's grid ─────────────────────────────────────────────

def _conv1d(a, w, axis: int):
    k = (len(w) - 1) // 2
    pad = [(0, 0), (0, 0)]
    pad[axis] = (k, k)
    p = np.pad(a, pad, mode="constant")
    out = np.zeros_like(a)
    n = a.shape[axis]
    for i, wi in enumerate(w):
        sl = [slice(None), slice(None)]
        sl[axis] = slice(i, i + n)
        out += wi * p[tuple(sl)]
    return out


def smooth(z, sigma_cells: float):
    """``z`` under a Gaussian of ``sigma_cells``, where it has heights only:
    a cell with none (NaN) weighs nothing, and stays NaN when nothing within
    reach has one. Below a tenth of a cell, ``z`` as it is."""
    z = np.asarray(z, dtype=np.float64)
    if sigma_cells < 0.1:
        return z.copy()
    k = max(1, int(math.ceil(3.0 * sigma_cells)))
    x = np.arange(-k, k + 1, dtype=np.float64)
    w = np.exp(-0.5 * (x / sigma_cells) ** 2)
    w /= w.sum()
    valid = np.isfinite(z)
    num = np.where(valid, z, 0.0)
    den = valid.astype(np.float64)
    for axis in (0, 1):
        num = _conv1d(num, w, axis)
        den = _conv1d(den, w, axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = num / den
    out[den < 1e-6] = np.nan
    return out


def lattice(bbox: dict, step_m: float, *, centred: bool) -> tuple:
    """``(rows, cols)`` of a grid over ``bbox`` at about ``step_m``: with
    ``centred``, a picture's pixels (their middles half a step in from the
    edges); otherwise terrain's elevation grid (``terrain.grid_dims``: the
    first and last rows on the edges)."""
    if not centred:
        cols, rows = terrain.grid_dims(bbox, step_m)
        return rows, cols
    width_m, height_m = terrain.bbox_size_m(bbox)
    return (max(2, int(math.ceil(height_m / step_m))),
            max(2, int(math.ceil(width_m / step_m))))


def _positions(heights, bbox: dict, rows: int, cols: int, centred: bool):
    """Each cell of the grid as a fractional ``(row, col)`` of the read's
    window. The survey's projection is worked at the four corners and mixed
    between them: across a box this size it bends by less than a millimetre."""
    corners = [heights.survey.grid_xy(lat, lng)
               for lat, lng in ((bbox["north"], bbox["west"]),
                                (bbox["north"], bbox["east"]),
                                (bbox["south"], bbox["west"]),
                                (bbox["south"], bbox["east"]))]
    if centred:
        t = (np.arange(rows) + 0.5) / rows
        u = (np.arange(cols) + 0.5) / cols
    else:
        t = np.arange(rows) / max(1, rows - 1)
        u = np.arange(cols) / max(1, cols - 1)
    tt, uu = np.meshgrid(t, u, indexing="ij")

    def mix(i):
        nw, ne, sw, se = (c[i] for c in corners)
        return (nw * (1 - uu) + ne * uu) * (1 - tt) + (sw * (1 - uu)
                                                       + se * uu) * tt
    x, y = mix(0), mix(1)
    return (heights.y_top - y) / heights.cell, (x - heights.x0) / heights.cell


def _bilinear(z, rr, cc):
    rows, cols = z.shape
    r0 = np.clip(np.floor(rr).astype(int), 0, rows - 2)
    c0 = np.clip(np.floor(cc).astype(int), 0, cols - 2)
    tr = np.clip(rr - r0, 0.0, 1.0)
    tc = np.clip(cc - c0, 0.0, 1.0)
    top = z[r0, c0] * (1 - tc) + z[r0, c0 + 1] * tc
    bot = z[r0 + 1, c0] * (1 - tc) + z[r0 + 1, c0 + 1] * tc
    return top * (1 - tr) + bot * tr


def ground_on(heights, bbox: dict, step_m: float, smooth_m: float, *,
              centred: bool = False):
    """The bare ground over ``bbox`` on a grid of about ``step_m``, smoothed
    over ``smooth_m`` first (row 0 the north, column 0 the west). NaN where
    the survey has no ground within reach."""
    z = smooth(heights.ground, smooth_m / heights.cell)
    rows, cols = lattice(bbox, step_m, centred=centred)
    rr, cc = _positions(heights, bbox, rows, cols, centred)
    return _bilinear(z, rr, cc)


# ── Slope and light ──────────────────────────────────────────────────────────

def _gradients(z, dx: float, dy: float):
    """``(dz/dx east, dz/dy north)``: centred differences inside, one-sided at
    the edges, exactly as ``terrain.compute_slope_grid`` takes them."""
    d_row, d_col = np.gradient(np.asarray(z, dtype=np.float64), dy, dx)
    return d_col, -d_row


def slope_pct(z, dx: float, dy: float):
    """Slope in percent, ``terrain.compute_slope_grid``'s numbers."""
    gx, gy = _gradients(z, dx, dy)
    return np.hypot(gx, gy) * 100.0


def aspect_deg(z, dx: float, dy: float):
    """The way each cell faces downhill, degrees from north, ``-1`` where it
    is level: ``terrain.compute_aspect_grid``'s numbers."""
    gx, gy = _gradients(z, dx, dy)
    deg = np.degrees(np.arctan2(-gx, -gy)) % 360.0
    return np.where((gx == 0) & (gy == 0), -1.0, deg)


def light(z, dx: float, dy: float):
    """How lit each cell is against level ground (1): the sun at
    :data:`SUN_AZIMUTH` and :data:`SUN_ALTITUDE`, the relief :data:`RELIEF`
    times as steep as it is."""
    gx, gy = _gradients(z, dx, dy)
    gx, gy = gx * RELIEF, gy * RELIEF
    az, alt = math.radians(SUN_AZIMUTH), math.radians(SUN_ALTITUDE)
    sun = (math.sin(az) * math.cos(alt), math.cos(az) * math.cos(alt),
           math.sin(alt))
    lit = (-gx * sun[0] - gy * sun[1] + sun[2]) / np.sqrt(gx * gx + gy * gy
                                                          + 1.0)
    return np.clip(lit, 0.0, 1.0) / sun[2]


def ramp_rgba(slope):
    """The page's colour band of each cell, ``terrain._slope_to_rgba``'s:
    an ``(h, w, 4)`` array of its RGBA."""
    out = np.zeros(np.shape(slope) + (4,), dtype=np.float64)
    out[...] = terrain._SLOPE_RAMP[-1][1]
    below = -np.inf
    for upper, rgba in terrain._SLOPE_RAMP:
        out[(slope >= below) & (slope < upper)] = rgba
        below = upper
    return out


def slope_picture(slope, lit):
    """The slope in the page's colours over the light, as opaque RGBA bytes
    ``(h, w, 4)``: each band's colour laid on :data:`PAPER` by the ramp's own
    alpha, then darkened or brightened by the light."""
    band = ramp_rgba(slope)
    alpha = band[..., 3:4] / 255.0
    mixed = band[..., :3] * alpha + (1.0 - alpha) * PAPER
    shade = np.clip(SHADOW + (1.0 - SHADOW) * lit, 0.0, BRIGHTEST)
    out = np.empty(np.shape(slope) + (4,), dtype=np.uint8)
    out[..., :3] = np.clip(np.rint(mixed * shade[..., None]), 0, 255)
    out[..., 3] = 255
    return out


def png(rgba) -> bytes:
    """``(h, w, 4)`` bytes as a PNG (``terrain.encode_png_rgba``), packed at
    zlib's level 6: at 9 the slope packs no smaller and the water's dots an
    eighth smaller, in seven times the time (the park, V4.38)."""
    h, w = rgba.shape[:2]
    return terrain.encode_png_rgba(np.ascontiguousarray(
        rgba, dtype=np.uint8).tobytes(), w, h, level=6)


# ── Contours ─────────────────────────────────────────────────────────────────

def levels_for(z, interval_m: float) -> tuple:
    """``(levels, interval)``: every ``interval_m`` across the grid's
    heights, as ``terrain._levels_for_grid`` counts them; doubled until there
    are at most :data:`MAX_LEVELS` (the second item says what was used)."""
    lo_z, hi_z = float(np.nanmin(z)), float(np.nanmax(z))
    iv = float(interval_m)
    while True:
        lo = math.floor(lo_z / iv) * iv
        hi = math.ceil(hi_z / iv) * iv
        n = int(round((hi - lo) / iv)) + 1
        if n <= MAX_LEVELS:
            return [round(lo + i * iv, 4) for i in range(max(0, n))], iv
        iv *= 2.0


def _segments(z, level: float) -> list:
    """Marching squares over ``z`` at ``level`` (``terrain._MS_CASES``):
    each crossing as two ends ``(edge, (row, col))``, the cells worked at
    once. ``edge`` names the grid edge an end lies on, which the next cell
    shares: its two cells work its point alike, to the bit."""
    cols = z.shape[1]
    tl, tr, br, bl = z[:-1, :-1], z[:-1, 1:], z[1:, 1:], z[1:, :-1]
    idx = ((tl >= level).astype(np.int8) * 8 | (tr >= level) * 4
           | (br >= level) * 2 | (bl >= level) * 1)
    rr, cc = np.nonzero((idx != 0) & (idx != 15))
    if not len(rr):
        return []
    a, b, c, d = tl[rr, cc], tr[rr, cc], br[rr, cc], bl[rr, cc]

    def frac(p, q):
        span = q - p
        flat = np.abs(span) < 1e-12
        return np.where(flat, 0.5, (level - p) / np.where(flat, 1.0, span))
    at = {"T": (rr + 0.0, cc + frac(a, b)), "R": (rr + frac(b, c), cc + 1.0),
          "B": (rr + 1.0, cc + frac(d, c)), "L": (rr + frac(a, d), cc + 0.0)}
    # Across edges are even, down edges odd, each by the cell it starts at.
    names = {"T": (rr * cols + cc) * 2, "B": ((rr + 1) * cols + cc) * 2,
             "L": (rr * cols + cc) * 2 + 1, "R": (rr * cols + cc + 1) * 2 + 1}
    pts = {e: (at[e][0].tolist(), at[e][1].tolist()) for e in at}
    ids = {e: names[e].tolist() for e in names}
    out = []
    for k, case in enumerate(idx[rr, cc].tolist()):
        for e0, e1 in terrain._MS_CASES[case]:
            out.append(((ids[e0][k], (pts[e0][0][k], pts[e0][1][k])),
                        (ids[e1][k], (pts[e1][0][k], pts[e1][1][k]))))
    return out


def _thin(pts, tolerance: float) -> list:
    """Douglas–Peucker on metre points ``[(x, y), ...]``: the indices kept."""
    n = len(pts)
    if n < 3:
        return list(range(n))
    p = np.asarray(pts, dtype=np.float64)
    keep = np.zeros(n, dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        seg = p[b] - p[a]
        length = math.hypot(seg[0], seg[1])
        q = p[a + 1:b] - p[a]
        if length < 1e-9:
            dist = np.hypot(q[:, 0], q[:, 1])
        else:
            dist = np.abs(q[:, 0] * seg[1] - q[:, 1] * seg[0]) / length
        i = int(np.argmax(dist))
        if dist[i] > tolerance:
            keep[a + 1 + i] = True
            stack.append((a, a + 1 + i))
            stack.append((a + 1 + i, b))
    return [i for i in range(n) if keep[i]]


def contour_lines(z, levels: list, bbox: dict, *,
                  tolerance_m: float = CONTOUR_TOLERANCE_M) -> list:
    """Contours of ``z`` (terrain's elevation grid over ``bbox``) as
    ``terrain.marching_squares`` hands them to the map: ``[{elevation_m,
    segments: [[[lat, lng], ...], ...]}]``, each line whole, rounded once
    (``terrain._chaikin``) and thinned to ``tolerance_m``, the tussocks'
    rings and the corners' scraps left out."""
    rows, cols = z.shape
    width_m, height_m = terrain.bbox_size_m(bbox)
    sx, sy = width_m / max(1, cols - 1), height_m / max(1, rows - 1)
    lat_span = bbox["north"] - bbox["south"]
    lng_span = bbox["east"] - bbox["west"]
    out = []
    for level in levels:
        kept = []
        for line in join_lines(_segments(z, level)):
            xy = [(c * sx, r * sy) for r, c in line]
            run = sum(math.dist(xy[i], xy[i + 1]) for i in range(len(xy) - 1))
            ring = len(line) > 2 and math.dist(line[0], line[-1]) < 1e-9
            if run < (SMALL_RING_M if ring else SHORT_LINE_M):
                continue
            pts = terrain._chaikin([list(p) for p in line], 1)
            keep = _thin([(c * sx, r * sy) for r, c in pts], tolerance_m)
            kept.append([[bbox["north"] - pts[i][0] / max(1, rows - 1)
                          * lat_span,
                          bbox["west"] + pts[i][1] / max(1, cols - 1)
                          * lng_span] for i in keep])
        if kept:
            out.append({"elevation_m": round(level, 2), "segments": kept})
    return out


def vertices(contours: list) -> int:
    return sum(len(s) for c in contours for s in c["segments"])


# ── Water ────────────────────────────────────────────────────────────────────

def routing_step(bbox: dict, cell: float) -> float:
    """The read's cell, doubled until the box's grid holds at most
    ``hydrology.ROUTE_MAX_CELLS``: the routing grids' own cap."""
    from src import hydrology
    step = float(cell)
    while True:
        cols, rows = terrain.grid_dims(bbox, step)
        if cols * rows <= hydrology.ROUTE_MAX_CELLS:
            return step
        step *= 2.0


def dot_radius_m(drains_m2, step_m: float):
    """A dot's radius (metres) for the ground draining through it."""
    a = np.maximum(np.asarray(drains_m2, dtype=np.float64), DRAINS_FROM_M2)
    share = DOT_START + DOT_GROWTH * np.log(a / DRAINS_FROM_M2)
    return step_m * np.clip(share, DOT_SMALLEST, DOT_LARGEST)


def water_picture(on: dict, flow: dict, bbox: dict) -> tuple:
    """``(rgba (h, w, 4), pixel_m)``: the water routed over ``on`` as dots
    where at least :data:`DRAINS_FROM_M2` drains through a cell, sized by
    how much, and cyan over every cell where it stands; transparent
    elsewhere. The picture spans ``bbox``."""
    width_m, height_m = terrain.bbox_size_m(bbox)
    px = max(WATER_PIXEL_M, max(width_m, height_m) / WATER_MAX_PIXELS)
    w = max(1, int(math.ceil(width_m / px)))
    h = max(1, int(math.ceil(height_m / px)))
    img = np.zeros((h, w, 4), dtype=np.float64)
    rows, cols = on["rows"], on["cols"]
    sx, sy = w / max(1, cols - 1), h / max(1, rows - 1)
    accum = np.asarray(flow["accum"], dtype=np.float64)
    ponding = np.asarray(flow["ponding"], dtype=bool)
    for r, c in zip(*np.nonzero(ponding)):
        y0, y1 = int(math.floor((r - 0.5) * sy)), int(math.ceil((r + 0.5) * sy))
        x0, x1 = int(math.floor((c - 0.5) * sx)), int(math.ceil((c + 0.5) * sx))
        img[max(0, y0):min(h, y1), max(0, x0):min(w, x1)] = STANDING_RGBA
    width_cell = width_m / max(1, cols - 1)
    height_cell = height_m / max(1, rows - 1)
    step = 0.5 * (width_cell + height_cell)
    rr, cc = np.nonzero((accum >= DRAINS_FROM_M2) & ~ponding)
    if len(rr):
        order = np.argsort(accum[rr, cc], kind="stable")
        rr, cc = rr[order], cc[order]
        radii = dot_radius_m(accum[rr, cc], step) / px
        discs: dict = {}
        colour = np.asarray(WATER_RGBA[:3], dtype=np.float64)
        for r, c, rad in zip(rr.tolist(), cc.tolist(), radii.tolist()):
            key = round(rad, 1)
            disc = discs.get(key)
            if disc is None:
                k = int(math.ceil(key + 0.5))
                yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
                disc = discs[key] = np.clip(key + 0.5 - np.hypot(yy, xx),
                                            0.0, 1.0) * WATER_RGBA[3]
            k = (disc.shape[0] - 1) // 2
            yc, xc = int(round(r * sy)), int(round(c * sx))
            y0, y1, x0, x1 = yc - k, yc + k + 1, xc - k, xc + k + 1
            cy0, cx0 = max(0, y0), max(0, x0)
            cy1, cx1 = min(h, y1), min(w, x1)
            if cy0 >= cy1 or cx0 >= cx1:
                continue
            part = disc[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
            sub = img[cy0:cy1, cx0:cx1]
            over = part > sub[..., 3]
            sub[over, :3] = colour
            sub[..., 3] = np.maximum(sub[..., 3], part)
    return np.clip(np.rint(img), 0, 255).astype(np.uint8), px


# ── The whole page ───────────────────────────────────────────────────────────

def _source(survey) -> str:
    name = survey.name[:1].upper() + survey.name[1:]
    return f"{name}, bare ground flown {survey.flown}"


def _read(bbox: dict, survey, stream, cache_dir) -> tuple:
    """``(the survey's bare ground over bbox, "")`` or ``(None, reason)``."""
    if stream is None and cache_dir is None:
        cache_dir = city_lidar.cache_dir()
    return city_lidar.read_why(bbox, survey, cache_dir=cache_dir,
                               stream=stream, margin_m=MARGIN_M,
                               layers=(city_lidar.GROUND,))


def dug_up(heights, bbox: dict, lot) -> bool:
    """Whether the yard, ``lot`` (``[(lat, lng)]``), was dug up for building
    when it was flown: ground :data:`DUG_DEEP_M` below any way out for water,
    over :data:`DUG_WIDE_M2` of it."""
    if not lot or len(lot) < 3:
        return False
    from src import hydrology
    try:
        elev = _grid(heights, bbox, 3.0, 1.5)
    except _Hole:
        return False
    depth = hydrology.flow_accumulation(elev)["depth"]
    ring = [[p[1], p[0]] for p in lot]
    deep = sum(1 for r, c in hydrology.cells_in_ring(elev, ring)
               if depth[r][c] >= DUG_DEEP_M)
    width_m, height_m = terrain.bbox_size_m(bbox)
    return deep * (width_m / max(1, elev["cols"] - 1)) * (
        height_m / max(1, elev["rows"] - 1)) >= DUG_WIDE_M2


def elevation_grid(bbox: dict, step_m: Optional[float] = None, *, lot=None,
                   survey=None, stream: Optional[Callable] = None,
                   cache_dir: Optional[str] = None) -> tuple:
    """``(elev, "")``: the bare ground over ``bbox`` as ``terrain``'s
    elevation grid, every ``step_m`` metres and smoothed over half of it, with
    its ``source`` and ``resolution_m``; with no step, the one the Slope
    page's water is routed at, so the two read the same ground. ``(None,
    reason)`` where it cannot be read, does not cover the box, or flew the
    yard (``lot``) while it was :func:`dug_up`."""
    survey = survey if survey is not None else survey_here(bbox)
    if survey is None or not _HAVE_NUMPY:
        return None, city_lidar.NOT_COVERED
    heights, why = _read(bbox, survey, stream, cache_dir)
    if heights is None:
        return None, why
    step = float(step_m or routing_step(bbox, heights.cell))
    try:
        elev = _grid(heights, bbox, step, 0.5 * step)
    except _Hole:
        return None, "hole"
    if dug_up(heights, bbox, lot):
        return None, DUG
    return dict(elev, source=_source(survey), resolution_m=step), ""


def generate(bbox: dict, options: dict, *, survey=None,
             stream: Optional[Callable] = None,
             cache_dir: Optional[str] = None) -> dict:
    """The Slope page's result (``terrain.generate_terrain``'s keys) drawn
    from the city's bare ground, or ``{"ok": False, "warnings": [...]}``
    where it cannot be (an empty list where no city has flown the place).
    ``survey``, ``stream`` and ``cache_dir`` stand in for the pack's survey,
    the network and the data folder (the tests)."""
    if not _HAVE_NUMPY:
        return {"ok": False, "warnings": []}
    survey = survey if survey is not None else survey_here(bbox)
    if survey is None:
        return {"ok": False, "warnings": []}
    heights, why = _read(bbox, survey, stream, cache_dir)
    if heights is not None and dug_up(heights, bbox, options.get("boundary")):
        heights, why = None, DUG
    if heights is None:
        return {"ok": False, "warnings": [why_words(why, survey)]}
    try:
        return _draw(heights, bbox, options, survey)
    except _Hole:
        return {"ok": False, "warnings": [why_words("hole", survey)]}


def pixels_in(bbox: dict, rows: int, cols: int, ring: list):
    """Which pixels of a picture over ``bbox`` have their middles inside
    ``ring`` (``[lng, lat]``)."""
    from src import hydrology
    up = 0.5 * (bbox["north"] - bbox["south"]) / rows
    side = 0.5 * (bbox["east"] - bbox["west"]) / cols
    middles = {"rows": rows, "cols": cols, "bbox": {
        "north": bbox["north"] - up, "south": bbox["south"] + up,
        "west": bbox["west"] + side, "east": bbox["east"] - side}}
    return _cells(middles, hydrology.cells_in_ring(middles, ring))


def _cells(elev: dict, cells: set):
    out = np.zeros((elev["rows"], elev["cols"]), dtype=bool)
    if cells:
        rr, cc = zip(*cells)
        out[list(rr), list(cc)] = True
    return out


def lines_in(contours: list, ring: list) -> list:
    """The contours inside ``ring`` (``[lng, lat]``), cut at it."""
    from shapely.geometry import LineString, Polygon
    lot = Polygon([(p[0], p[1]) for p in ring]).buffer(0)
    out = []
    for c in contours:
        kept = []
        for seg in c["segments"]:
            if len(seg) < 2:
                continue
            cut = LineString([(p[1], p[0]) for p in seg]).intersection(lot)
            for part in getattr(cut, "geoms", [cut]):
                if part.geom_type == "LineString" and len(part.coords) > 1:
                    kept.append([[y, x] for x, y in part.coords])
        if kept:
            out.append(dict(c, segments=kept))
    return out


def _water(heights, bbox: dict, options: dict, source: str) -> tuple:
    """``(the picture over bbox, cells it would stand on, their m²)``. With an
    outline to keep to, the water inside it and as it comes and goes over its
    line, :data:`BY_THE_LOT_M` out, and what stands inside it."""
    from src import hydrology, runoff
    from src.osm_features import pad_bbox
    step = routing_step(bbox, heights.cell)
    for wide in (pad_bbox(bbox, ROUTE_ROUND_M), bbox):
        z = ground_on(heights, wide, step, 0.5 * step)
        if np.all(np.isfinite(z)):
            break
    elev = {"grid": _whole(z).tolist(), "rows": z.shape[0],
            "cols": z.shape[1], "bbox": dict(wide), "source": source}
    on, flow = runoff.water_for(elev, options.get("features"),
                                options.get("boundary"))
    n, s, e, w = (bbox[k] for k in ("north", "south", "east", "west"))
    only = options.get("only")
    inside = _cells(on, hydrology.cells_in_ring(
        on, only or [[w, s], [e, s], [e, n], [w, n], [w, s]]))
    stands = np.asarray(flow["ponding"], dtype=bool)
    if only:
        near = _cells(on, hydrology.cells_in_ring(on, only, BY_THE_LOT_M))
        flow = dict(flow, ponding=stands & near,
                    accum=np.where(near, np.asarray(flow["accum"]), 0.0))
    picture, _px = water_picture(on, flow, wide)
    high, across = picture.shape[:2]
    up = int(round(high * (wide["north"] - n) / (wide["north"] - wide["south"])))
    side = int(round(across * (w - wide["west"]) / (wide["east"] - wide["west"])))
    width_m, height_m = terrain.bbox_size_m(wide)
    cells = int((stands & inside).sum())
    return (picture[up:high - up, side:across - side], cells,
            cells * width_m / max(1, on["cols"] - 1)
            * height_m / max(1, on["rows"] - 1))


def _grid(heights, bbox: dict, step_m: float, smooth_m: float) -> dict:
    """The ground as ``terrain``'s elevation grid."""
    z = _whole(ground_on(heights, bbox, step_m, smooth_m))
    return {"grid": z.tolist(), "rows": z.shape[0], "cols": z.shape[1],
            "bbox": dict(bbox)}


class _Hole(Exception):
    """The survey leaves part of the box without ground."""


def _whole(z):
    if not np.all(np.isfinite(z)):
        raise _Hole()
    return z


def _draw(heights, bbox: dict, options: dict, survey) -> dict:
    want_contours = options.get("want_contours", True)
    want_slope = options.get("want_slope_overlay", True)
    want_water = options.get("want_water", False)
    asked = float(options.get("interval_m") or 0.5)
    cell = heights.cell
    width_m, height_m = terrain.bbox_size_m(bbox)
    # The outline alone, where the area asked for is the yard's (V5.13, F458).
    only = options.get("only") or []
    stats: dict = {}
    warnings: list = []

    # The colours and the light: one pixel a cell, its middle where the
    # map's picture puts it.
    z = _whole(ground_on(heights, bbox, cell, SLOPE_SMOOTH_M, centred=True))
    rows, cols = z.shape
    dx, dy = width_m / cols, height_m / rows
    slope = slope_pct(z, dx, dy)
    stats["min_elev"] = round(float(z.min()), 2)
    stats["max_elev"] = round(float(z.max()), 2)
    stats["max_slope_pct"] = round(float(slope.max()), 2)
    asp = terrain.dominant_aspect_for_grid(aspect_deg(z, dx, dy).tolist(),
                                           slope.tolist())
    if asp["dominant"]:
        stats["dominant_aspect"] = asp["dominant"]
        stats["dominant_aspect_share"] = asp["share"]
        stats["mean_slope_pct"] = round(float(slope.mean()), 2)
    slope_png = None
    if want_slope:
        lit = light(_whole(ground_on(heights, bbox, cell, LIGHT_SMOOTH_M,
                                     centred=True)), dx, dy)
        picture = slope_picture(slope, lit)
        if only:
            picture[~pixels_in(bbox, rows, cols, only)] = 0
        for ring in (options.get("yard") or {}).get("built") or []:
            # What lies under a roof is the survey's guess (V5.13).
            picture[pixels_in(bbox, rows, cols, ring)] = 0
        slope_png = png(picture)

    contours: list = []
    interval = asked
    if want_contours:
        zc = _whole(ground_on(heights, bbox, CONTOUR_STEP_M,
                              CONTOUR_SMOOTH_M))
        levels, interval = levels_for(zc, asked)
        if interval != asked:
            warnings.append(f"contours every {asked:g} m would be over "
                            f"{MAX_LEVELS} lines here: drawn every "
                            f"{interval:g} m")
        tol = CONTOUR_TOLERANCE_M
        contours = contour_lines(zc, levels, bbox, tolerance_m=tol)
        while vertices(contours) > MAX_VERTICES and tol < 2.0:
            tol *= 2.0
            contours = contour_lines(zc, levels, bbox, tolerance_m=tol)
        if only:
            contours = lines_in(contours, only)

    water_png = None
    if want_water:
        picture, stands, m2 = _water(heights, bbox, options, _source(survey))
        water_png = png(picture)
        stats["n_ponding"], stats["standing_m2"] = stands, round(m2, 1)
        stats["water_dem_coarse"] = False

    return {
        "ok": True, "error": None,
        "source": _source(survey),
        "contours": contours,
        "slope_png_bytes": slope_png,
        "slope_bbox": dict(bbox) if slope_png else None,
        "water_png_bytes": water_png,
        "water_bbox": dict(bbox) if water_png else None,
        "water_arrows": [],
        "water_opacity": WATER_OPACITY,
        # What yard_slope reads: the ground as the colours have it, and as it
        # was flown for the first two metres beside a wall.
        "elev": _grid(heights, bbox, cell, SLOPE_SMOOTH_M),
        "elev_fine": _grid(heights, bbox, cell, 0.0),
        "stats": stats,
        "warnings": warnings,
        "interval_m": interval,
        "resolution_m": cell,
        "bbox": dict(bbox),
    }
