"""make.py READ.json TEXTURES OUT.glb [--who m11|m106]: the person of the 3D view, from what read.cjs read.

One man of Microsoft's Rocketbox library (MIT), 1.75 m tall, in metres, facing +z: his skin (a mesh for the body and one for
the head, so that the view from his own eyes can leave the head out), his bones, a straw hat made here, and the movements
the viewer needs. README.md says where the library is and how this is run.
"""
import argparse
import base64
import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HEIGHT_M = 1.75
SEAT_M = 0.45                      # the bench's (html/scene3d/02e-furniture.js FURNITURE.bench.seat_m)
HIPS, HEAD = "Bip01", "Bip01_Head"
# Each movement the viewer asks for by name: the library's file, and what is done to it.
MOVES = {
    "stand": ("m_idle_neutral_02", "loop"),
    "look": ("m_idle_look_around_01", "once"),
    "walk": ("m_walk_fast_02", "stride"),
    "run": ("m_run_fast_01", "stride"),
    "left": ("m_turn_left_180", "turn"),
    "right": ("m_turn_right_180", "turn"),
    "sitdown": ("m_sit_down_chair_01", "once"),
    "sit": ("m_sit_chair_breathe_01", "seated"),
    "rest": ("m_sit_chair_idle_relaxed_01", "seated"),
    "standup": ("m_sit_stand_up_chair_01", "seated"),
}


def numbers(text, kind, wide):
    return np.frombuffer(base64.b64decode(text), dtype=kind).reshape(-1, wide)


def matrix(q):
    x, y, z, w = (q[..., i] for i in range(4))
    m = np.empty(q.shape[:-1] + (3, 3))
    m[..., 0, 0], m[..., 0, 1], m[..., 0, 2] = 1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)
    m[..., 1, 0], m[..., 1, 1], m[..., 1, 2] = 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)
    m[..., 2, 0], m[..., 2, 1], m[..., 2, 2] = 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)
    return m


def times(a, b):
    """The turn b, then a."""
    ax, ay, az, aw = (a[..., i] for i in range(4))
    bx, by, bz, bw = (b[..., i] for i in range(4))
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


class Man:
    def __init__(self, read):
        p = read["person"]
        self.bones = p["bones"]
        self.names = [b["name"] for b in self.bones]
        self.parent = [b["parent"] for b in self.bones]
        self.inverse = numbers(p["inverse"], "<f4", 16).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        self.position = numbers(p["position"], "<f4", 3).astype(float)
        self.normal = numbers(p["normal"], "<f4", 3).astype(float)
        self.uv = numbers(p["uv"], "<f4", 2).astype(float)
        self.joints = numbers(p["joints"], "<u2", 4).astype(int)
        self.weights = numbers(p["weights"], "<f4", 4).astype(float)
        self.wears = np.empty(len(self.position), dtype=object)
        for start, count, name in p["groups"]:
            self.wears[start:start + count] = name.split("_")[1]
        self.moves = {}
        for name, v in read["moves"].items():
            n = v["frames"]
            self.moves[name] = {"s": v["duration"], "q": numbers(v["turn"], "<f4", 4).reshape(n, -1, 4).astype(float),
                                "p": numbers(v["root"], "<f4", 3).astype(float)}

    def stands(self, q, p):
        """Where each bone is (its matrix), for the turns `q` and the hips at `p`."""
        out = []
        for i, b in enumerate(self.bones):
            t = np.eye(4)
            t[:3, :3], t[:3, 3] = matrix(q[i]), p if i == 0 else b["p"]
            out.append(t if self.parent[i] < 0 else out[self.parent[i]] @ t)
        return np.array(out)

    def skin(self, at, position=None, joints=None, weights=None):
        position = self.position if position is None else position
        joints, weights = self.joints if joints is None else joints, self.weights if weights is None else weights
        m = np.einsum("bij,bjk->bik", at, self.inverse)
        four = np.c_[position, np.ones(len(position))]
        return np.einsum("vk,vki->vi", weights, np.einsum("vkij,vj->vki", m[joints], four)[..., :3])


# ── his hat ──────────────────────────────────────────────────────────────────
# Sewn of a plaited braid of straw that goes round and round, as a straw hat is. Its picture lies in the corner of the
# head's that nothing uses: along it the way from the crown's middle out over the brim, across it an eighth of the
# way round, and back again.
HAT = {"x": (0.375, 0.992), "y": (0.785, 0.992), "round": 8, "braid": 0.72, "band": 2.6}


def hat_profile(width):
    """(how far out of the head's ring, how far up, how far along the straw) from the crown's middle to the brim's edge
    and back underneath, cm. `width`: the ring's mean half-width."""
    crown = [(0.0, 10.3), (0.22, 10.75), (0.45, 10.9), (0.66, 10.55), (0.80, 9.7), (0.885, 8.3), (0.93, 6.4), (0.965, 4.2), (0.99, 2.0), (1.0, 0.45)]
    rows = [(r * width - width, y) for r, y in crown]
    brim = [(0.55, 0.0), (2.3, -0.12), (4.4, -0.22), (6.5, -0.45), (8.3, -0.85), (9.3, -1.25)]
    rows += brim
    along = [0.0]
    for (a, b), (c, d) in zip(rows, rows[1:]):
        along.append(along[-1] + float(np.hypot(c - a, d - b)))
    out = [(r, y, s) for (r, y), s in zip(rows, along)]
    edge = along[-1]
    out += [(9.42, -1.42, edge + 0.2)] + [(r, y - 0.34, s) for (r, y), s in list(zip(rows, along))[:9:-1]]
    out += [(-0.2, -0.3, along[9]), (-2.6, 0.9, along[8]), (-4.6, 1.6, along[7])]      # its lining, against the head: no sky is seen between them
    return out, edge + 0.3


def hat_mesh(ring, tilt, turns=48):
    """The hat round a head whose ring at the brow is `ring` (x, z of its middle, half-width, half-length, height), cm."""
    cx, cz, a, b, y0 = ring
    prof, length = hat_profile((a + b) / 2)
    pos, uv, tri = [], [], []
    n = turns
    for r, y, s in prof:
        for k in range(n + 1):
            t = 2 * np.pi * k / n
            c, d = np.sin(t), np.cos(t)                     # c across, d ahead
            crown = r <= 0.0 and y > 2 or y == 0.45
            half = (a + b) / 2
            if crown:                                       # a crown keeps the head's own egg shape, softer to its top
                f = (r + half) / half
                x, z = c * a * f, d * b * f
                y1 = y - 0.9 * max(0.0, 1 - abs(x) / (0.5 * a)) * max(0.0, min(1.0, (y - 8.0) / 2.5)) * (0.55 + 0.45 * d * f)
            else:
                x, z = c * (a + r), d * (b + r)
                out = max(0.0, r / 9.3)
                # Worn: dipping before and behind, lifted at the sides, and nowhere quite true.
                y1 = y - out ** 1.6 * (1.7 * d * d - 0.9 * c * c) + 0.32 * out * np.sin(3 * t + 0.7) + 0.2 * out * np.sin(5 * t + 2.0)
            pos.append((x, y1, z))
            m = (k * HAT["round"] / n) % 2
            uv.append((min(1.0, s / length), m if m <= 1 else 2 - m))
    rows = len(prof)
    for i in range(rows - 1):
        for k in range(n):
            p, q = i * (n + 1) + k, (i + 1) * (n + 1) + k
            tri += [(p, q, p + 1), (p + 1, q, q + 1)]
    pos, tri = np.array(pos), np.array(tri)
    c, s = np.cos(tilt), np.sin(tilt)                       # leaning back on the head
    pos = np.c_[pos[:, 0], c * pos[:, 1] + s * pos[:, 2], -s * pos[:, 1] + c * pos[:, 2]] + (cx, y0, cz)
    face = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    keep = np.linalg.norm(face, axis=1) > 1e-9
    tri, face = tri[keep], face[keep]
    nor = np.zeros_like(pos)
    for j in range(3):
        np.add.at(nor, tri[:, j], face)
    g = nor.reshape(rows, n + 1, 3)
    g[:, 0] = g[:, n] = g[:, 0] + g[:, n]                   # its seam
    g[0] = g[0].sum(0)
    nor /= np.maximum(1e-9, np.linalg.norm(nor, axis=1))[:, None]
    uv = np.array(uv)
    uv = np.c_[HAT["x"][0] + uv[:, 0] * (HAT["x"][1] - HAT["x"][0]), HAT["y"][0] + 0.004 + uv[:, 1] * (HAT["y"][1] - HAT["y"][0] - 0.008)]
    return pos, nor, uv, tri, length


def hat_picture(wide, high, length, girth):
    """Its colour and how high each strand stands, `wide` along the straw and `high` round it."""
    rng = np.random.default_rng(7)
    s = np.linspace(0, length, wide)[None, :].repeat(high, 0)
    t = np.linspace(0, girth, high)[:, None].repeat(wide, 1)
    row = np.floor(s / HAT["braid"])
    y = s / HAT["braid"] - row                                # across the braid, 0 to 1
    side = np.where(y < 0.5, -1.0, 1.0)
    slant = (t + side * (y - 0.5) * HAT["braid"] * 0.9 + 0.17 * row) / 0.36   # the strands of a plait, each way from its middle
    which = np.floor(slant)
    f = slant - which
    strand = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1))
    braid = np.sqrt(np.clip(1 - (2 * y - 1) ** 2, 0, 1))
    height = 0.62 * braid + 0.38 * strand * (0.4 + 0.6 * braid)
    tone = rng.uniform(0.86, 1.1, 4096)[((which * 7 + row * 131 + (side > 0) * 977) % 4096).astype(int)]
    old = np.asarray(Image.fromarray((rng.random((max(2, high // 24), max(2, wide // 24))) * 255).astype("uint8")).resize((wide, high), Image.BICUBIC)) / 255
    base = np.array([208.0, 180.0, 130.0]) / 255
    rgb = base[None, None, :] * (tone * (0.42 + 0.62 * height) * (0.93 + 0.14 * old))[..., None]
    rgb[..., 2] *= 0.9 + 0.12 * height
    band = (s > length * 0) & (np.abs(s - BAND_AT[0]) < HAT["band"] / 2)
    weave = 0.9 + 0.1 * np.sin(s * 40) * np.sin(t * 40)
    cloth = np.array([72.0, 62.0, 48.0]) / 255
    rgb[band] = (cloth[None, None, :] * weave[..., None])[band]
    height[band] = 1.0
    return np.clip(rgb, 0, 1), height


BAND_AT = [0.0]                                              # how far along the straw the ribbon's middle is: set by hat()


def bumps(height, deep):
    """A tangent-space normal map of a height field."""
    dy, dx = np.gradient(height * deep)
    n = np.dstack([-dx, dy, np.ones_like(height)])           # (green is up the picture, as glTF has it)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


# ── his pictures ─────────────────────────────────────────────────────────────
def picture(path, size):
    return np.asarray(Image.open(path).convert("RGB").resize((size, size), Image.LANCZOS)).astype(float) / 255


def soft(mask, r):
    return np.asarray(Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))).astype(float) / 255


def dyed(rgb, mask, to, contrast=1.0):
    """The cloth under `mask` in the colour `to` (sRGB, 0 to 255), its folds and its weave kept."""
    grey = rgb @ np.array([0.3, 0.59, 0.11])
    mean = (grey * mask).sum() / mask.sum()
    fold = np.clip(grey / mean, 0, 2.2) ** contrast
    new = np.clip(np.array(to)[None, None, :] / 255 * fold[..., None], 0, 1)
    return rgb * (1 - mask[..., None]) + new * mask[..., None]


def dress(who, body):
    """Working clothes for a garden, dyed from what the library gave him; and which of it is rubber."""
    n = len(body)
    y, x = np.mgrid[0:n, 0:n] / n
    grey, hi, lo = body.mean(2), body.max(2), body.min(2)
    if who == "m11":                                          # a work shirt, sage, where the library has near black
        shirt = (((x > 0.315) & (x < 0.685) & (y < 1.0)) | ((y > 0.43) & (y < 0.61) & ((x < 0.31) | (x > 0.69)))) & (hi < 0.42) & ~((y > 0.86) & (np.abs(x - 0.5) > 0.12))
        return dyed(body, soft(shirt, n / 700), CLOTH["coat"], 0.9), np.zeros((n, n))
    brown = (hi - lo < 0.24) & (grey < 0.47) & (body[..., 0] >= body[..., 2] - 0.02) & ~((y > 0.78) & ((x < 0.38) | (x > 0.62)))
    legs = (y < 0.345) & ((x < 0.31) | (x > 0.69))
    boots = soft((hi - lo > 0.24) & (body[..., 0] > body[..., 2] + 0.2) & (((y > 0.33) & (y < 0.46)) | (y > 0.8)), n / 700)
    body = dyed(body, soft(brown & ~legs, n / 700), CLOTH["coat"], 0.95)
    body = dyed(body, soft(brown & legs, n / 700), CLOTH["legs"], 0.95)
    return dyed(body, boots, CLOTH["boots"], 0.8), boots


CLOTH = {"coat": (96, 98, 74), "legs": (74, 84, 98), "boots": (52, 66, 50)}


def shines(who, boots, spec, straw):
    """How rough each part is: (body, head), 512 square, as glTF packs it (green rough, blue metal)."""
    n = 512
    small = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).resize((n, n), Image.LANCZOS)) / 255
    y, x = np.mgrid[0:n, 0:n] / n
    body = 0.93 - 0.5 * small(boots) - 0.25 * small(spec[0].mean(2))
    face = 0.66 - 0.9 * small(spec[1].mean(2))
    if who == "m106":
        eye = np.hypot((x - 0.262) / 0.075, (y - 0.932) / 0.09)
        face = np.where(eye < 1, 0.1, face)
        face = np.where((x < 0.22) & (y > 0.61), 0.4, face)
    x0, x1, y0, y1 = (int(round(v * n)) for v in (*HAT["x"], *HAT["y"]))
    face[y0:y1, x0:x1] = 0.8
    return [np.dstack([np.ones((n, n)), np.clip(r, 0.08, 1), np.zeros((n, n))]) for r in (body, face)]


def under_the_brim(face):
    """The sky does not reach a face under a hat: the brow is the darkest, the chin has all of it."""
    n = len(face)
    y, x = np.mgrid[0:n, 0:n] / n
    k = np.interp(y, [0.0, 0.16, 0.27, 0.4, 0.55], [0.62, 0.62, 0.74, 0.92, 1.0])
    k = np.where(y > 0.6, 1.0, k)
    return face * k[..., None]


# ── his movements ────────────────────────────────────────────────────────────
def clip(man, kind, move, size, hips_up, hips_sat, seat_z, lift):
    """One movement as the viewer plays it: turns, where the hips are, how long, and how far it carries him."""
    q, p, s = move["q"].copy(), move["p"].copy(), move["s"]
    says = {}
    if kind == "stride":
        carries = p[-1, 2] - p[0, 2]
        says["m"] = round(float(carries * size), 4)
        p[:, 2] -= np.linspace(0, carries, len(p))
        # A stride begins as the left foot is furthest ahead: so a walk goes over into a run in step.
        foot = man.names.index("Bip01_L_Foot")
        ahead = [man.stands(q[f], p[f])[foot][2, 3] for f in range(len(q) - 1)]
        k = int(np.argmax(ahead))
        q, p = np.concatenate([q[k:-1], q[:k + 1]]), np.concatenate([p[k:-1], p[:k + 1]])
        p[:, 2] -= p[:-1, 2].mean()
    if kind == "turn":
        first = matrix(q[0, 0])
        yaw = []
        for f in range(len(q)):
            d = matrix(q[f, 0]) @ first.T @ np.array([0, 0, 1.0])
            yaw.append(np.arctan2(d[0], d[2]))
        yaw = np.unwrap(yaw)
        for f, a in enumerate(yaw):
            c, d = np.cos(-a), np.sin(-a)
            p[f] = (c * p[f, 0] + d * p[f, 2], p[f, 1], -d * p[f, 0] + c * p[f, 2])
            q[f, 0] = times(np.array([0, np.sin(-a / 2), 0, np.cos(-a / 2)]), q[f, 0])
        says["turns"] = [round(float(v / yaw[-1]), 4) for v in yaw]
    if kind == "seated":
        p[:, 2] += seat_z
    # The library's chair is a little lower than the bench: the lower he is, the more of the difference he is given.
    p[:, 1] += lift * np.clip((hips_up - p[:, 1]) / (hips_up - hips_sat), 0, 1)
    if kind == "loop" or kind == "seated" and s > 4:
        q[-1], p[-1] = q[0], p[0]
    for f in range(1, len(q)):
        flip = (q[f] * q[f - 1]).sum(-1) < 0
        q[f, flip] *= -1
    return {"q": q, "p": p * size, "s": s, "says": says}


GRIP = (0.082, 0.026, 0.004)                                 # the middle of the fist, from the wrist, in the hand's own axes (m)
POLE = (-0.179, 0.490, 0.853)                                # the way a net's handle goes out of it (he faces +z, his right is -x)


def fist(man, q, p):
    """The turns of his right arm as it holds a net out ahead of him: {bone: turn}."""
    q = q.copy()
    n = man.names.index
    unit = lambda v: np.array(v, float) / np.linalg.norm(v)

    def world():
        return man.stands(q, p)[:, :3, :3]

    def set_world(bone, m):
        i = n(bone)
        q[i] = quaternion(world()[man.parent[i]].T @ m)

    def point(bone, way):                                     # its length along `way`, turned no more than it must be
        m = world()[n(bone)]
        a, b = m[:, 0] / np.linalg.norm(m[:, 0]), unit(way)
        v, c = np.cross(a, b), a @ b
        k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        set_world(bone, (np.eye(3) + k + k @ k / (1 + c)) @ m)

    point("Bip01_R_UpperArm", (-0.16, -np.cos(0.42), np.sin(0.42)))
    point("Bip01_R_Forearm", (0.02, -np.cos(0.97), np.sin(0.97)))
    z = unit(POLE)
    x = unit(np.cross(np.cross(z, (0.0, -0.8, 0.6)), z))
    set_world("Bip01_R_Hand", np.c_[x, np.cross(z, x), z])
    for k, turns in {"1": (62, 70, 42), "2": (66, 74, 42), "3": (68, 74, 42), "4": (66, 72, 40)}.items():
        for j, name in enumerate((f"Bip01_R_Finger{k}", f"Bip01_R_Finger{k}1", f"Bip01_R_Finger{k}2")):
            a = np.radians(turns[j]) / 2
            base = np.array([0, 0, 0, 1.0])
            q[n(name)] = times(base, np.array([0, 0, np.sin(a), np.cos(a)]))
    arm = ["Bip01_R_UpperArm", "Bip01_R_Forearm", "Bip01_R_Hand"] + [b for b in man.names if b.startswith("Bip01_R_Finger") and b[14] in "1234"]
    return {n(b): q[n(b)] for b in arm}


def quaternion(m):
    w = np.sqrt(max(0.0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    if w > 1e-3:
        return np.array([(m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w), w])
    i = int(np.argmax(np.diag(m)))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = np.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2
    q = np.zeros(4)
    q[i], q[j], q[k], q[3] = s / 4, (m[j, i] + m[i, j]) / s, (m[k, i] + m[i, k]) / s, (m[k, j] - m[j, k]) / s
    return q


# ── the file ─────────────────────────────────────────────────────────────────
class Glb:
    def __init__(self):
        self.bin = b""
        self.json = {"asset": {"version": "2.0"}, "bufferViews": [], "accessors": []}

    def view(self, data, stride=None, target=None):
        self.bin += b"\0" * (-len(self.bin) % 4)
        v = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(data)}
        if stride:
            v["byteStride"] = stride
        if target:
            v["target"] = target
        self.json["bufferViews"].append(v)
        self.bin += data
        return len(self.json["bufferViews"]) - 1

    def numbers(self, a, norm=False, ends=False, target=None):
        kind = {"float32": 5126, "uint16": 5123, "uint8": 5121, "int16": 5122, "int8": 5120}[a.dtype.name]
        wide = 1 if a.ndim == 1 else a.shape[1]
        acc = {"componentType": kind, "count": len(a), "type": {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}[wide]}
        if norm:
            acc["normalized"] = True
        if ends:
            acc["min"], acc["max"] = np.atleast_1d(a.min(0)).tolist(), np.atleast_1d(a.max(0)).tolist()
        acc["bufferView"] = self.view(a.tobytes(), target=target)
        self.json["accessors"].append(acc)
        return len(self.json["accessors"]) - 1

    def write(self, path):
        self.bin += b"\0" * (-len(self.bin) % 4)
        self.json["buffers"] = [{"byteLength": len(self.bin)}]
        text = json.dumps(self.json, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        whole = 12 + 8 + len(text) + 8 + len(self.bin)
        Path(path).write_bytes(struct.pack("<4sII", b"glTF", 2, whole) + struct.pack("<I4s", len(text), b"JSON") + text
                               + struct.pack("<I4s", len(self.bin), b"BIN\0") + self.bin)
        return whole


def shared(pos, nor, uv, joints, weights):
    """The corners that are the same, once; which of them each corner is."""
    key = np.c_[np.round(pos, 3), np.round(nor, 2), np.round(uv, 4), joints, np.round(weights, 3)]
    _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    order = np.argsort(first)
    rank = np.empty_like(order)
    rank[order] = np.arange(len(order))
    return first[order], rank[back.reshape(-1)]


def jpeg(rgb, quality, smooth=True):
    out = io.BytesIO()
    Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype("uint8")).save(out, "JPEG", quality=quality, optimize=True, subsampling=2 if smooth else 0)
    return out.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("read"), ap.add_argument("textures"), ap.add_argument("out")
    ap.add_argument("--who", default="m11")
    ap.add_argument("--ring", default="", help="the head at the brow: x, z, half-width, half-length, height (cm)")
    a = ap.parse_args()
    man, tex = Man(json.loads(Path(a.read).read_text(encoding="utf-8"))), Path(a.textures)
    first = {k: (v if v[0] in man.moves else ("m_idle_neutral_01", "loop")) for k, v in MOVES.items()}
    stand = man.moves[first["stand"][0]]
    at = man.stands(stand["q"][0], stand["p"][0])
    tall = man.skin(at)[:, 1]
    size = HEIGHT_M / (tall.max() - tall.min())
    look = {"m11": ((-0.55, 2.65, 8.75, 10.2, 172.6), 0.10), "m106": ((-0.55, 2.0, 9.6, 11.2, 173.2), 0.10)}[a.who]
    ring = tuple(float(v) for v in a.ring.split(",")) if a.ring else look[0]

    # The hat, where it sits as he stands, taken back into the pose his skin was made in.
    hpos, hnor, huv, htri, length = hat_mesh(ring, look[1])
    prof = hat_profile((ring[2] + ring[3]) / 2)[0]
    BAND_AT[0] = float(np.interp(-(0.45 + HAT["band"] / 2), [-y for _, y, _ in prof[:10]], [s for _, _, s in prof[:10]]))
    head = man.names.index(HEAD)
    back = np.linalg.inv(at[head] @ man.inverse[head])
    hpos = hpos @ back[:3, :3].T + back[:3, 3]
    turn = back[:3, :3] / np.cbrt(np.linalg.det(back[:3, :3]))
    hnor = hnor @ turn.T

    glb = Glb()
    J = glb.json
    J["asset"]["copyright"] = "Copyright (c) 2020 Microsoft (Rocketbox, MIT License); hat and edits by Prairie Crocus"
    J["extensionsUsed"] = J["extensionsRequired"] = ["KHR_mesh_quantization"]

    # What he wears.
    n = 1024
    body, face = picture(tex / f"{a.who}_body_color.tga", n), picture(tex / f"{a.who}_head_color.tga", n)
    body, boots = dress(a.who, body)
    face = under_the_brim(face)
    rough = shines(a.who, boots, [picture(tex / f"{a.who}_{k}_specular.tga", n) for k in ("body", "head")], None)
    bn, fn = picture(tex / f"{a.who}_body_normal.tga", n), picture(tex / f"{a.who}_head_normal.tga", n)
    x0, x1, y0, y1 = (int(round(v * n)) for v in (*HAT["x"], *HAT["y"]))
    straw, high = hat_picture(x1 - x0, y1 - y0, length, 2 * np.pi * (ring[2] + ring[3]) / 2 * 1.35 / HAT["round"])
    face[y0:y1, x0:x1], fn[y0:y1, x0:x1] = straw, bumps(high, 2.4)
    # (His hair's loose strands, the library's third material, are under the hat: left out.)
    J["images"], J["textures"] = [], []
    for data, q, s in ((body, 86, True), (bn, 84, False), (face, 88, True), (fn, 84, False), (rough[0], 80, True), (rough[1], 80, True)):
        J["images"].append({"mimeType": "image/jpeg", "bufferView": glb.view(jpeg(data, q, s))})
        J["textures"].append({"source": len(J["images"]) - 1, "sampler": 0})
    J["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}]
    J["materials"] = [{"name": name, "pbrMetallicRoughness": {"baseColorTexture": {"index": c}, "metallicFactor": 0, "roughnessFactor": 1,
                                                             "metallicRoughnessTexture": {"index": r}},
                       "normalTexture": {"index": b}} for name, c, b, r in (("body", 0, 1, 4), ("head", 2, 3, 5))]

    # His skin.
    meshes = []
    for name, mat in (("body", 0), ("head", 1)):
        on = man.wears == name
        pos, nor, uv, jo, we = man.position[on], man.normal[on], man.uv[on].copy(), man.joints[on], man.weights[on]
        uv[:, 1] = 1 - uv[:, 1]
        idx = np.arange(len(pos))
        if name == "head":
            b = len(pos)
            pos, nor, uv = np.r_[pos, hpos], np.r_[nor, hnor], np.r_[uv, huv]
            jo, we = np.r_[jo, np.tile([head, 0, 0, 0], (len(hpos), 1))], np.r_[we, np.tile([1.0, 0, 0, 0], (len(hpos), 1))]
            idx = np.r_[idx, b + htri.reshape(-1)]
        keep, which = shared(pos, nor, uv, jo, we)
        idx = which[idx]
        w8 = np.floor(we[keep] / we[keep].sum(1, keepdims=True) * 255).astype(int)
        w8[np.arange(len(w8)), we[keep].argmax(1)] += 255 - w8.sum(1)
        jo8 = np.where(w8 > 0, jo[keep], 0)
        nn = nor[keep] / np.maximum(1e-9, np.linalg.norm(nor[keep], axis=1))[:, None]
        n8 = np.c_[np.round(nn * 127), np.zeros(len(nn))].astype("int8")
        at_ = {"POSITION": glb.numbers((pos[keep] * size).astype("float32"), ends=True, target=34962), "NORMAL": None,
               "TEXCOORD_0": glb.numbers(np.round(np.clip(uv[keep], 0, 1) * 65535).astype("uint16"), norm=True, target=34962),
               "JOINTS_0": glb.numbers(jo8.astype("uint8"), target=34962), "WEIGHTS_0": glb.numbers(w8.astype("uint8"), norm=True, target=34962)}
        v = glb.view(n8.tobytes(), stride=4, target=34962)
        J["accessors"].append({"componentType": 5120, "count": len(n8), "type": "VEC3", "normalized": True, "bufferView": v})
        at_["NORMAL"] = len(J["accessors"]) - 1
        meshes.append({"name": name, "primitives": [{"attributes": at_, "material": mat, "indices": glb.numbers(idx.astype("uint16"), target=34963)}]})
        print(f"{name}: {len(keep)} points, {len(idx) // 3} faces")
    J["meshes"] = meshes

    # His bones, as he stands.
    rest = stand["q"][0].copy()
    nodes = []
    for i, b in enumerate(man.bones):
        nodes.append({"name": b["name"].replace("Bip01_", "").replace("Bip01", "Hips"),
                      "translation": [float(v) for v in (stand["p"][0] if i == 0 else np.array(b["p"])) * size], "rotation": [float(v) for v in rest[i]]})
    for i, k in enumerate(man.parent):
        if k >= 0:
            nodes[k].setdefault("children", []).append(i)
    inv = man.inverse.copy()
    inv[:, :3, 3] *= size
    J["skins"] = [{"joints": list(range(len(nodes))), "skeleton": 0, "inverseBindMatrices": glb.numbers(inv.transpose(0, 2, 1).reshape(-1, 16).astype("float32"))}]
    nodes += [{"name": m["name"], "mesh": i, "skin": 0} for i, m in enumerate(meshes)]
    nodes.append({"name": "person", "children": [0, len(nodes) - 2, len(nodes) - 1]})
    J["nodes"], J["scenes"], J["scene"] = nodes, [{"nodes": [len(nodes) - 1]}], 0

    # How he moves.
    hips_up = stand["p"][0][1]
    sat = man.moves.get(MOVES["sit"][0])
    seat_z = lift = 0.0
    hips_sat = hips_up - 30
    if sat:
        hips_sat = sat["p"][0][1]
        seat_z = man.moves[MOVES["sitdown"][0]]["p"][-1][2]
        v = man.skin(man.stands(sat["q"][0], sat["p"][0]))
        under = v[(np.abs(v[:, 0]) < 18) & (v[:, 2] < sat["p"][0][2] + 16) & (v[:, 1] < hips_sat + 5)][:, 1].min()
        lift = SEAT_M / size - under
        print(f"seated: the hips {hips_sat * size:.3f} m up, what he sits on {under * size:.3f}, lifted {lift * size:.3f}; {-seat_z * size:.3f} m behind where he stood")
    J["animations"], extras = [], {"size": round(size, 5), "seat": round(-seat_z * size, 4), "moves": {}}
    for name, (file, kind) in first.items():
        c = clip(man, kind, man.moves[file], size, hips_up, hips_sat, seat_z, lift)
        if name in ("walk", "left"):                          # recorded with no fingers: a hand at rest has them a little bent
            for i, b in enumerate(man.names):
                if "_Finger" in b:
                    c["q"][:, i] = rest[i]
        t = glb.numbers(np.linspace(0, c["s"], len(c["q"])).astype("float32"), ends=True)
        one = glb.numbers(np.zeros(1, "float32"), ends=True)
        samplers, channels = [], []
        for i in range(len(man.bones)):
            q = c["q"][:, i]
            moves = np.degrees(2 * np.arccos(np.clip(np.abs((q * q[0]).sum(-1)), 0, 1))).max()
            off = np.degrees(2 * np.arccos(np.clip(abs((q[0] * rest[i]).sum()), 0, 1)))
            if moves < 0.3 and off < 0.3:
                continue
            still = moves < 0.3
            out = glb.numbers(np.round((q[:1] if still else q) * 32767).astype("int16"), norm=True)
            samplers.append({"input": one if still else t, "output": out, "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": i, "path": "rotation"}})
        samplers.append({"input": t, "output": glb.numbers(c["p"].astype("float32")), "interpolation": "LINEAR"})
        channels.append({"sampler": len(samplers) - 1, "target": {"node": 0, "path": "translation"}})
        J["animations"].append({"name": name, "samplers": samplers, "channels": channels})
        extras["moves"][name] = c["says"]
        print(f"{name}: {file}, {c['s']:.2f} s, {len(channels)} bones", {k: v for k, v in c["says"].items() if k != "turns"} or "")
    one = glb.numbers(np.zeros(1, "float32"), ends=True)
    samplers, channels = [], []
    for i, q in fist(man, rest, stand["p"][0]).items():
        samplers.append({"input": one, "output": glb.numbers(np.round(q[None] * 32767).astype("int16"), norm=True), "interpolation": "LINEAR"})
        channels.append({"sampler": len(samplers) - 1, "target": {"node": i, "path": "rotation"}})
    J["animations"].append({"name": "hold", "samplers": samplers, "channels": channels})
    extras["grip"], extras["pole"] = list(GRIP), list(POLE)
    J["scenes"][0]["extras"] = extras
    print(a.out, round(glb.write(a.out) / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
