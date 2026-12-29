"""shelter.py: what is put up to sit under: a pergola, open to the sky between its boards, and a cabana,
a little room with a roof, three walls and a bench (V5.21, F528).

Both are built of the boards a yard's carpenter buys, at the sizes they are: posts of 14 cm, beams of
38 x 184 mm in pairs, rafters of 38 x 140, laths of 38 x 38. The owner says how long and how wide one is,
so a part's **group** says what becomes of it when it is another size than it was made (`_tgFrame`,
html/scene3d/02m-things.js), a letter for each way:

  along x: `l` goes with the left end, `r` with the right, `x` is drawn out, `n` is laid more often, `m` stays,
           `t` is in the middle, and there only when it is longer than `third` (things.py)
  along z: `b` goes with the back,    `f` with the front, `z` is drawn out, `n` is laid more often, `m` stays

and a number after them where there are several to choose from: `nz4` is the fifth rafter. What is drawn out
keeps its distance from both ends, so a roof hangs over by as much at every size: which is why boards that end
in different places are never of one group (`one_reach` says so when they are made), and a word after the two
letters tells such groups apart: `lz.wall`, `lz.eave`.
"""
from __future__ import annotations

import numpy as np

from looks import size_m
from made import box, head
from mesh import Thing, unit

FEET = 0.40                             # m of concrete below the lawn under what stands on posts
S = {k: size_m(k) for k in ("cedar", "deal", "cut", "iron", "zinc", "concrete", "paint")}


def one_reach(t, near=0.03):
    """`t`, once every board of a group that is drawn out ends where the others of it do. (What goes across the way
    it is drawn, a seam of a roof, lies where it lies.)"""
    for axis, letter in ((0, "x"), (2, "z")):
        for (look, group), p in t.parts.items():
            if group[0 if axis == 0 else 1] != letter or look == "cut":
                continue
            ends = np.array([(q[:, axis].min(), q[:, axis].max()) for q in p["pos"]])
            ends = ends[ends[:, 1] - ends[:, 0] > 0.2 * (ends[:, 1].max() - ends[:, 0].min())]
            if np.ptp(ends, axis=0).max() > near:
                raise ValueError("%s of %s: its boards end in several places: %s" % (group, look, np.unique(ends.round(2), axis=0).tolist()))
    return t


def timber(t, a, b, high, thick, look="cedar", side=(0, 0, 1), tails=(0.0, 0.0), seg=0.42, soft=0.0035, lanes=2, tint=None, group=None,
           ends="cut", deep=0.52):
    """A board on its edge from `a` to `b`: `high` upright, `thick` toward `side`. `tails`: how far from each end
    its lower edge begins to run up in a curve, `deep` of its height gone at the very end, as rafters are cut."""
    rng = t.rng
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    x = (b - a) / L
    z = unit(np.asarray(side, float) - np.dot(side, x) * x)
    y = np.cross(z, x)
    if y[1] < -1e-6:
        y, z = -y, -z
    h, w, c = high / 2, thick / 2, min(soft, thick * 0.3)
    at = set(np.linspace(c, L - c, max(1, int(np.ceil(L / seg))) + 1)) | {0.0, L}
    for tail, from_ in zip(tails, (0, 1)):
        for f in (0.06, 0.17, 0.32, 0.50, 0.72, 1.0) if tail else ():
            at.add(L - f * tail if from_ else f * tail)
    at = np.array(sorted(at))
    at = at[np.r_[True, np.diff(at) > 1e-4]]

    def cut(s):
        out = 0.0
        for tail, far in zip(tails, (s, L - s)):
            if tail and far < tail:
                f = 1 - far / tail
                out = max(out, deep * high * (1 - np.sqrt(1 - f * f) if f < 1 else 1.0))
        return out
    # Its two wide faces each out of a strip of the sheet, so that the edge of a strip is never seen across one.
    sheet, tall, fit = S[look], S[look] / 6, min(high, S[look] / 6 - 0.008)
    u0, (va, vb, vt) = rng.uniform(0, 1), rng.permutation(6)[:3] * tall + rng.uniform(0.002, 0.006)
    pos, nor, uv = [], [], []
    for i, s in enumerate(at):
        lo, inset = -h + cut(s), c if i in (0, len(at) - 1) else 0.0
        run = np.linspace(lo + c, h - c, lanes + 1)
        ds = 0.02
        rise = (cut(min(L, s + ds)) - cut(max(0, s - ds))) / (min(L, s + ds) - max(0, s - ds))
        k = 1 / np.hypot(1, rise)
        ring = [(q, w, 0, 0, 1, va + (q + h) / high * fit) for q in run] + [(h, w - c, 0, 1, 0, vt), (h, -w + c, 0, 1, 0, vt + thick)] \
            + [(q, -w, 0, 0, -1, vb + (q + h) / high * fit) for q in run[::-1]] + [(lo, -w + c, rise * k, -k, 0, vt), (lo, w - c, rise * k, -k, 0, vt + thick)]
        for yy, zz, nx, ny, nz, v in ring:
            mid = (h + lo) / 2
            yy, zz = mid + (yy - mid) * (1 - inset / max(h - mid, 1e-6)), zz * (1 - inset / w)
            if inset:
                nx = nx + (1.0 if i else -1.0)
            pos.append(a + x * s + y * yy + z * zz)
            nor.append(unit(x * nx + y * ny + z * nz))
            uv.append((u0 + s / sheet, 1 - v / sheet))
    R, tri = 2 * (lanes + 1) + 4, []
    for i in range(len(at) - 1):
        for j in range(R):
            p, q = i * R + j, i * R + (j + 1) % R
            tri += [[p, p + R, q], [q, p + R, q + R]]
    tn = rng.uniform(0.90, 1.08) if tint is None else tint
    if np.ndim(tn) == 0:
        tn = np.array([tn * rng.uniform(0.985, 1.015), tn, tn * rng.uniform(0.98, 1.02)])
    pos = np.array(pos)
    t.add(look, pos, nor, uv, tri, tn, group)
    if ends:
        for e, out in ((0, -x), (len(at) - 1, x)):
            q = pos[e * R:(e + 1) * R]
            rel = q - q.mean(0)
            kx, ky = rng.integers(2, size=2)
            cx, cy = rng.uniform(0.35, 0.65, 2)
            uvq = np.stack([(kx + np.clip(cx + rel @ z / 0.30, 0.02, 0.98)) / 2, (ky + np.clip(cy + rel @ y / 0.30, 0.02, 0.98)) / 2], 1)
            t.add(ends, q, np.tile(out, (R, 1)), uvq, [[0, j, j + 1] for j in range(1, R - 1)], np.asarray(tn) * 0.92, group)
    return t


def post(t, x, z, top, group, p=0.14, foot=0.0, tint=None):
    """A post of 14 cm, its edges eased, its grain upright."""
    t.board((x, foot, z), (x, top, z), p, p, "cedar", up=(0, 0, 1), soft=0.006, seg=0.3, lane=0.08, tint=t.rng.uniform(0.86, 0.98) if tint is None else tint, group=group)


def shoe(t, x, z, group, p=0.14, up=0.045):
    """What a post stands on: a round of concrete a little over the ground, and a steel shoe bolted to it, which
    holds the wood off the wet. It goes down `FEET`, for a yard that slopes."""
    r = 0.15
    keep = t.at
    t.put(off=(x, 0, z))
    t.turned([(r - 0.012, -FEET), (r - 0.006, 0.016), (r - 0.020, 0.028), (0.0005, 0.030)], "concrete", 24, S["concrete"], tint=0.92, group=group)
    t.at = keep
    box(t, (x - p / 2 - 0.004, 0.030, z - p / 2 + 0.006), (x + p / 2 + 0.004, up, z + p / 2 - 0.006), "iron", 0.85, 0.001, group)
    for s in (-1, 1):
        box(t, (x + s * (p / 2 + 0.0035) - 0.0030, 0.030, z - 0.045), (x + s * (p / 2 + 0.0035) + 0.0030, 0.205, z + 0.045), "iron", 0.85, 0.001, group)
        for y, dz in ((0.085, -0.018), (0.160, 0.018)):
            head(t, (x + s * (p / 2 + 0.0066), y, z + dz), (s, 0, 0), "zinc", 0.0105, 0.0065, 0.75, 6, group)


def brace(t, x, z, way, top, group, long=0.52, wide=0.089, thick=0.038):
    """A strut at 45 degrees from a post up to the beam over it, on the side `way` (+1 or -1 along x)."""
    t.board((x + way * 0.05, top - long - 0.02, z), (x + way * (0.07 + long), top, z), wide, thick, "cedar", up=(0, 0, 1), soft=0.004, seg=0.3, group=group)


def pergola():
    """Four posts, two pairs of beams, rafters across them with their ends shaped, and laths over the rafters: about
    half of a summer's light comes through. It has no floor: it stands on the lawn, the gravel or the patio there is.
    A long one has a third pair of posts in its middle."""
    t = Thing(97)
    L, W, H, p = 3.6, 3.0, 2.6, 0.14
    px, pz = L / 2 - p / 2, W / 2 - p / 2
    lath, rafter, beam = 0.038, 0.140, 0.184
    under = H - lath - rafter                                       # the rafters' lower edge
    top = under + 0.025                                             # they are notched over the beams
    for x, a, ways in ((-px, "l", (1,)), (px, "r", (-1,)), (0.0, "t", (-1, 1))):
        for z, b in ((-pz, "b"), (pz, "f")):
            shoe(t, x, z, a + b)
            post(t, x, z, top - 0.012, a + b, foot=0.045)
            for way in ways:
                brace(t, x, z, way, top - beam * 0.45, a + b)
            for s in (-1, 1):                                        # two bolts through the pair and the post
                for dx, y in ((-0.030, top - 0.052), (0.030, top - 0.132)):
                    head(t, (x + dx, y, z + s * (p / 2 + 0.038 + 0.0006)), (0, 0, s), "zinc", 0.0125, 0.0075, 0.70, 6, a + b)
    far = L / 2 + 0.30
    for z, b in ((-pz, "xb"), (pz, "xf")):
        for s in (-1, 1):
            timber(t, (-far, top - beam / 2, z + s * (p / 2 + 0.019)), (far, top - beam / 2, z + s * (p / 2 + 0.019)), beam, 0.038, tails=(0.30, 0.30), seg=0.5, group=b)
    out, n = W / 2 + 0.42, 10
    for i, x in enumerate(np.linspace(-(L / 2 + 0.18), L / 2 + 0.18, n)):
        timber(t, (x, under + rafter / 2, -out), (x, under + rafter / 2, out), rafter, 0.038, side=(1, 0, 0), tails=(0.27, 0.27), seg=0.55, group=f"nz{i}")
    far, m = L / 2 + 0.26, 18
    for i, z in enumerate(np.linspace(-(W / 2 + 0.22), W / 2 + 0.22, m)):
        timber(t, (-far, H - lath / 2, z), (far, H - lath / 2, z), lath, lath, seg=0.9, lanes=1, group=f"xn{i}")
    return one_reach(t)


def cabana():
    """A room to sit in, out of the sun, the rain and the wind: a floor of boards a step up, a roof of steel that sheds
    snow to the back, boards close together behind, slats at the sides, the front open, and a bench along the back."""
    t = Thing(113)
    rng = t.rng
    L, W, p = 3.6, 2.6, 0.14
    px, pz = L / 2 - p / 2 - 0.021, W / 2 - p / 2 - 0.021            # the walls are outside the posts, flush with the outline
    slope, low, floor, notch = 0.17, 2.075, 0.12, 0.032              # `notch`: how deep the rafters are cut over the beams
    under = lambda z: low + (z + W / 2) * slope                     # the rafters' lower edge over a line of the floor
    back, front = -W / 2 - 0.22, W / 2 + 0.40
    lean = np.hypot(1, slope)
    # The floor: boards along it on a frame, and the frame's own face.
    m = 18
    for i, z in enumerate(np.linspace(-W / 2 + 0.071, W / 2 - 0.071, m)):
        t.board((-L / 2 + 0.002, floor - 0.0125, z), (L / 2 - 0.002, floor - 0.0125, z), 0.1385, 0.025, "deal", seg=0.6, lane=0.08, group=f"xn{i}", tint=rng.uniform(0.86, 1.06))
    for z, b in ((-W / 2 + 0.024, "xb.sill"), (W / 2 - 0.024, "xf.sill")):
        timber(t, (-L / 2 + 0.01, 0.045, z), (L / 2 - 0.01, 0.045, z), 0.105, 0.038, seg=0.7, tint=0.80, group=b)
    for x, a in ((-L / 2 + 0.024, "lz.sill"), (L / 2 - 0.024, "rz.sill")):
        timber(t, (x, 0.045, -W / 2 + 0.045), (x, 0.045, W / 2 - 0.045), 0.105, 0.038, side=(1, 0, 0), seg=0.7, tint=0.80, group=a)
    # What it stands on: concrete under each corner and in the middle, seen where a lawn falls away under it.
    for x, a in ((-L / 2 + 0.14, "l"), (0.0, "m"), (L / 2 - 0.14, "r")):
        for z, b in ((-W / 2 + 0.14, "b"), (W / 2 - 0.14, "f")):
            box(t, (x - 0.11, -FEET, z - 0.11), (x + 0.11, -0.0085, z + 0.11), "concrete", 0.9, 0.006, a + b)
    # Its posts, the beam they carry behind and the pair in front, and the struts either side of the way in.
    for x, a in ((-px, "l"), (px, "r")):
        post(t, x, -pz, under(-pz) - 0.09, a + "b", foot=floor - 0.03)
        post(t, x, pz, under(pz) - 0.01, a + "f", foot=floor - 0.03)
        brace(t, x, pz, -np.sign(x), under(pz) - 0.12, a + "f", long=0.40)
        for dx, y in ((-0.030, under(pz) - 0.034), (0.030, under(pz) - 0.114)):
            head(t, (x + dx, y, pz + p / 2 + 0.0386), (0, 0, 1), "zinc", 0.0125, 0.0075, 0.70, 6, a + "f")
    for s in (-1, 1):
        z = pz + s * (p / 2 + 0.019)
        timber(t, (-L / 2 - 0.02, under(z) - 0.092 + notch, z), (L / 2 + 0.02, under(z) - 0.092 + notch, z), 0.184, 0.038, seg=0.6, group="xf")
    timber(t, (-L / 2 + 0.02, under(-pz) - 0.070 + notch, -pz), (L / 2 - 0.02, under(-pz) - 0.070 + notch, -pz), 0.140, 0.089, seg=0.6, group="xb.beam")
    # Behind: boards close together from the floor to the beam. At the sides: slats a hand apart, level, so that
    # the roof runs up over them and the air goes through.
    y, k = floor + 0.082, 0
    while y < under(-W / 2) - 0.06:
        t.board((-L / 2 + 0.002, y, -W / 2 + 0.0105), (L / 2 - 0.002, y, -W / 2 + 0.0105), 0.1415, 0.021, "cedar", up=(0, 0, -1), seg=0.45, lane=0.075, group="xb", tint=rng.uniform(1.02, 1.20))
        y, k = y + 0.1405, k + 1
    y = floor + 0.060
    while y < under(-W / 2) - 0.03:
        for x, a, s in ((-L / 2 + 0.0105, "l", -1), (L / 2 - 0.0105, "r", 1)):
            t.board((x, y, -W / 2 + 0.023), (x, y, W / 2 - 0.022), 0.089, 0.021, "cedar", up=(s, 0, 0), seg=0.4, lane=0.10, group=a + "z", tint=rng.uniform(1.02, 1.20))
            for z, b in ((-pz, "b"), (pz, "f")):
                head(t, (x + s * 0.0111, y, z), (s, 0, 0), group=a + b)
        y += 0.118
    for x, a, s in ((-L / 2, "lb", -1), (L / 2, "rb", 1)):            # a strip up each corner behind, over the boards' ends
        t.board((x - s * 0.040, 0.02, -W / 2 - 0.0105), (x - s * 0.040, under(-W / 2) - 0.02, -W / 2 - 0.0105), 0.082, 0.019, "cedar", up=(0, 0, -1), seg=0.4, group=a, tint=0.88)
    # The roof: rafters, the boards on them, steel over those with a rib every 41 cm, and a face board all round.
    side = L / 2 + 0.22
    for i, x in enumerate(np.linspace(-side + 0.045, side - 0.045, 8)):
        timber(t, (x, under(back) + 0.07, back + 0.022), (x, under(front) + 0.07, front - 0.022), 0.140, 0.038, side=(1, 0, 0), seg=0.5, group=f"nz{i}")
    deck = lambda z: under(z) + 0.070 * lean + 0.070                  # the rafters' upper edge
    lane = np.linspace(back + 0.004, front - 0.004, 23)
    xs = np.linspace(-side + 0.004, side - 0.004, 9)
    for face, up_ in ((0.0, -1), ):
        X, Z = np.meshgrid(xs, lane, indexing="ij")
        P = np.stack([X, deck(Z) + face, Z], -1).reshape(-1, 3)
        n = unit(np.array([0, 1, -slope])) * up_
        tri = [q for i in range(len(xs) - 1) for j in range(len(lane) - 1) for q in ((i * 23 + j, i * 23 + j + 1, i * 23 + j + 24), (i * 23 + j, i * 23 + j + 24, i * 23 + j + 23))]
        t.add("deal", P, np.tile(n, (len(P), 1)), np.stack([X / S["deal"], Z * lean / S["deal"]], -1).reshape(-1, 2), tri, 0.96, "xz")
    steel, tone = deck(0) + 0.021, np.array([0.112, 0.124, 0.129])      # (steel comes painted: a look with no metal's shine, in dark grey)
    lies = lambda z, h=0.0: steel + z * slope + h
    xs = np.linspace(-side - 0.012, side + 0.012, 11)
    zz = np.linspace(back - 0.030, front + 0.012, 9)
    # Corners beside each seam and not only under it, where a corner sees no sky and the roof was black (V5.21).
    at = np.unique(np.clip(np.concatenate([xs, xs - 0.035, xs + 0.035, (xs[1:] + xs[:-1]) / 2]), xs[0], xs[-1]).round(5))
    X, Z = np.meshgrid(at, zz, indexing="ij")
    wave = 0.0012 * np.sin(np.arange(len(at)) * 2.4)[:, None] * np.sin(np.arange(9) * 1.7)[None, :]
    P = np.stack([X, lies(Z) + wave, Z], -1).reshape(-1, 3)
    tri = [q for i in range(len(at) - 1) for j in range(8) for q in ((i * 9 + j, i * 9 + j + 1, i * 9 + j + 10), (i * 9 + j, i * 9 + j + 10, i * 9 + j + 9))]
    up_ = unit(np.array([0, 1, -slope]))
    t.add("paint", P, np.tile(up_, (len(P), 1)), np.stack([X / S["paint"], Z * lean / S["paint"]], -1).reshape(-1, 2), tri, tone, "xz")
    for x in xs:                                                     # a seam standing up between two sheets
        x = np.clip(x, xs[0] + 0.007, xs[-1] - 0.007)
        a, b = (x, lies(zz[0], 0.012), zz[0]), (x, lies(zz[-1], 0.012), zz[-1])
        t.bar(np.linspace(a, b, 7), 0.026, 0.013, "paint", up=(0, 1, 0), soft=0.004, sheet=S["paint"], tint=tone * 1.12, group="xz")
    lip = 0.055                                                      # and its edge turned down all round
    for (a, b), n in ((((xs[0], zz[0]), (xs[-1], zz[0])), (0, 0, -1)), (((xs[0], zz[-1]), (xs[-1], zz[-1])), (0, 0, 1)),
                      (((xs[0], zz[0]), (xs[0], zz[-1])), (-1, 0, 0)), (((xs[-1], zz[0]), (xs[-1], zz[-1])), (1, 0, 0))):
        q = np.linspace(a, b, 9)
        y1 = lies(q[:, 1], 0.001)
        P = np.concatenate([np.stack([q[:, 0], y1, q[:, 1]], 1), np.stack([q[:, 0], y1 - lip, q[:, 1]], 1)])
        run = np.linalg.norm(q - q[0], axis=1) / S["paint"]
        uv = np.concatenate([np.stack([run, 0 * run], 1), np.stack([run, 0 * run + lip / S["paint"]], 1)])
        tri = [f for i in range(8) for f in ((i, i + 1, i + 9), (i + 1, i + 10, i + 9))]
        for s, off in ((1, 0.0), (-1, 0.0015)):
            t.add("paint", P - np.asarray(n, float) * off, np.tile(np.asarray(n, float) * s, (18, 1)), uv, tri, tone, "xz")
    for z, b in ((back + 0.0105, "xb.eave"), (front - 0.0105, "xf.eave")):
        timber(t, (-side + 0.022, deck(z) - 0.082, z), (side - 0.022, deck(z) - 0.082, z), 0.164, 0.021, seg=0.6, tint=0.94, group=b)
    for x, a in ((-side + 0.0105, "lz.eave"), (side - 0.0105, "rz.eave")):
        timber(t, (x, deck(back) - 0.082, back), (x, deck(front) - 0.082, front), 0.164, 0.021, side=(1, 0, 0), seg=0.5, tint=0.94, group=a)
    # The bench along the back: four boards on three frames, and two to lean on.
    seat, deep = floor + 0.45, 0.46
    zb = -W / 2 + 0.021 + p + 0.012
    for i in range(4):
        z = zb + 0.055 + i * (deep - 0.055) / 3.6
        t.board((-L / 2 + 0.05, seat - 0.019, z), (L / 2 - 0.05, seat - 0.019, z), 0.100, 0.038, "cedar", seg=0.45, lane=0.06, soft=0.005, group="xb.seat", tint=rng.uniform(1.12, 1.25))
    for i, y in enumerate((seat + 0.17, seat + 0.33)):
        z = zb - 0.030 - i * 0.030
        t.board((-L / 2 + 0.05, y, z), (L / 2 - 0.05, y, z), 0.110, 0.025, "cedar", up=(0, 0.19, 1), seg=0.45, lane=0.06, soft=0.005, group="xb.seat", tint=rng.uniform(1.12, 1.25))
    for x, a in ((-L / 2 + 0.22, "nb0"), (0.0, "nb1"), (L / 2 - 0.22, "nb2")):
        timber(t, (x, seat - 0.080, zb), (x, seat - 0.080, zb + deep), 0.084, 0.038, side=(1, 0, 0), seg=0.5, group=a, tint=0.9)
        for z in (zb + 0.045, zb + deep - 0.055):
            t.board((x + 0.038, floor, z), (x + 0.038, seat - 0.040, z), 0.089, 0.038, "cedar", up=(1, 0, 0), seg=0.3, group=a, tint=0.9)
    return one_reach(t)
