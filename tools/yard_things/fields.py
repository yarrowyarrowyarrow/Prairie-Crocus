"""fields.py: the noise, the relief and the picture files the yard's things are made with.

Everything here is a sheet that repeats: its left edge meets its right and its top its bottom, so
that a board or a trunk of any length can be laid with it. A sheet is a colour (0 to 1, as a
picture has it) and a relief in millimetres, from which its normals and its hollows' shade come.
"""
from __future__ import annotations

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree


def field(shape, seed, beta=1.0, along=1.0, lo=0.0, hi=None):
    """A repeating random field, mean 0 and spread 1. `beta`: how much slower the large than the
    small (0 is sand, 2 is hills). `along`: how many times longer its forms are along x than across.
    `lo`, `hi`: the least and the most waves over the sheet's height."""
    h, w = shape
    white = np.random.default_rng(seed).standard_normal((h, w))
    fy = np.fft.fftfreq(h)[:, None] * h
    fx = np.fft.rfftfreq(w)[None, :] * w * (h / w)
    f = np.hypot(fy, fx * along)
    amp = np.where(f > 0, np.maximum(f, 1e-6) ** -beta, 0.0)
    if lo:
        amp = amp * (1 - np.exp(-(f / lo) ** 4))
    if hi:
        amp = amp * np.exp(-(f / hi) ** 4)
    out = np.fft.irfft2(np.fft.rfft2(white) * amp, s=(h, w))
    return (out - out.mean()) / (out.std() + 1e-12)


def wave(n, seed, waves=3, beta=1.5):
    """A repeating line of `n` numbers, mean 0 and spread 1, of no more than `waves` waves."""
    rng = np.random.default_rng(seed)
    t = np.arange(n) / n * 2 * np.pi
    out = sum((k ** -beta) * np.cos(k * t + rng.uniform(0, 2 * np.pi)) * rng.uniform(0.5, 1.0)
              for k in range(1, waves + 1))
    return (out - out.mean()) / (out.std() + 1e-12)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    """Between two colours, or two pictures, by `t`."""
    a, b, t = np.asarray(a, float), np.asarray(b, float), np.asarray(t, float)
    if a.ndim == 1 and t.ndim == 2:
        a = a[None, None, :]
    if b.ndim == 1 and t.ndim == 2:
        b = b[None, None, :]
    return a + (b - a) * (t[..., None] if t.ndim == 2 else t)


def rgb(text):
    """'#a68a6c' as three numbers from 0 to 1."""
    return np.array([int(text[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0


def moved(img, dy, dx):
    """`img` read at each place moved by (dy, dx) pixels, going round at the edges."""
    h, w = dy.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    at = [yy + dy, xx + dx]
    if img.ndim == 2:
        return ndimage.map_coordinates(img, at, order=1, mode="grid-wrap")
    return np.stack([ndimage.map_coordinates(img[..., k], at, order=1, mode="grid-wrap")
                     for k in range(img.shape[2])], -1)


def cells(shape, count, seed, along=1.0, jitter=1.0, k=2, at=None):
    """The sheet cut into cells round `count` places: how far each point is from the nearest `k` of
    them (pixels across the grain), and which they are. `along`: cells so many times longer in x.
    `at`: where to ask, (y, x) arrays, for a sheet already pushed about."""
    h, w = shape
    rng = np.random.default_rng(seed)
    wide = w / along                              # the sheet's width, measured across the grain
    rows = max(1, int(round(np.sqrt(count * h / wide))))
    cols = max(1, int(round(count / rows)))
    gy, gx = np.mgrid[0:rows, 0:cols].astype(float)
    p = np.stack([(gy + 0.5 + (rng.random(gy.shape) - 0.5) * jitter) / rows * h,
                  (gx + 0.5 * (gy % 2) + 0.25 + (rng.random(gx.shape) - 0.5) * jitter) / cols * wide], -1).reshape(-1, 2)
    p %= [h, wide]
    tree = cKDTree(p, boxsize=[h, wide])
    if at is None:
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
    else:
        yy, xx = at
    q = np.stack([(yy % h).ravel(), ((xx / along) % wide).ravel()], -1)
    q = np.minimum(q, np.nextafter([h, wide], 0))
    d, i = tree.query(q, k=k, workers=-1)
    return d.reshape(h, w, k), i.reshape(h, w, k), len(p)


def blur(a, px):
    """Softened by `px`, going round at the edges."""
    s = (px, px) + (0,) * (a.ndim - 2)
    return ndimage.gaussian_filter(a, s, mode="wrap")


def hollow(relief_mm, mm, reach=(2.0, 6.0, 18.0), most=1.0):
    """How much of the sky a place in the relief sees, 0 to 1, by how far it lies under what is round
    it: a crack is dark at its foot. `mm`: millimetres to a pixel."""
    out = np.ones_like(relief_mm)
    for r in reach:
        under = np.maximum(0, blur(relief_mm, r / mm) - relief_mm)
        out *= 1 / (1 + most * 1.6 * under / r * 2.2)
    return out


def normals(relief_mm, mm):
    """The relief's slopes as a normal map's x and y (x right, y up the picture), each -1 to 1."""
    dx = (np.roll(relief_mm, -1, 1) - np.roll(relief_mm, 1, 1)) / (2 * mm)
    dy = (np.roll(relief_mm, -1, 0) - np.roll(relief_mm, 1, 0)) / (2 * mm)
    n = np.stack([-dx, dy, np.ones_like(dx)], -1)          # the picture's rows go down, its y up
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n


def save(folder, name, colour, relief_mm, rough, mm, metal=None, quality=82, fine=84):
    """Write a sheet's two pictures: `name.webp`, its colour, and `name_n.jpg`, its normals in red
    and green and how rough it is in blue."""
    c = np.clip(colour, 0, 1)
    Image.fromarray((c * 255 + 0.5).astype(np.uint8)).save(folder / f"{name}.webp", quality=quality, method=6)
    n = normals(relief_mm, mm)
    out = np.stack([n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, np.clip(np.broadcast_to(rough, c.shape[:2]), 0, 1)], -1)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(folder / f"{name}_n.jpg", quality=fine, subsampling=0, optimize=True)


def lit(colour, relief_mm, mm, rough=0.8, sun=(-0.45, 0.5, 0.74), sky=0.42):
    """The sheet as it would look lying in the sun: to look at while making one."""
    n = normals(relief_mm, mm)
    s = np.array(sun) / np.linalg.norm(sun)
    d = np.clip((n * s).sum(-1), 0, 1)
    c = np.clip(colour, 0, 1) ** 2.2
    out = c * (sky + 1.05 * d)[..., None]
    return np.clip(out, 0, 1) ** (1 / 2.2)
