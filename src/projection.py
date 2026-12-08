"""
projection.py — Lat/lng ↔ local-metre projection (single source of truth).

Prairie Crocus's distance and area maths uses an equirectangular
("cosLat") approximation: one degree of latitude is ~111,320 m
everywhere, and one degree of longitude is that scaled by cos(latitude).
That's accurate to ~1% over spans under a couple of km at prairie
latitudes — and the app designs single properties, where the error is
centimetres. This module centralises that maths behind :class:`Projector`
so no caller re-inlines the constants; the ~1% error bar is part of the
module's contract, shipped openly rather than behind a geodesy stack.

History: V1.x carried a parallel pyproj/UTM backend behind a per-project
``use_utm_projection`` flag "for one release cycle". No code path ever
enabled it, frozen builds didn't ship pyproj, and every function paid the
dual-branch tax — it was deleted in V2.22. If genuinely large sites ever
become a use case, reintroduce an alternative backend *behind this same
Projector interface*; that seam is the part worth keeping.
"""

from __future__ import annotations

import math

# Metres per degree of latitude (WGS-84 mean). Public so other modules
# (shade, property_data, succession) share one source of truth instead of
# re-inlining the literal.
M_PER_DEG_LAT = 111320.0
_M_PER_DEG_LAT = M_PER_DEG_LAT  # internal alias kept for existing references


class Projector:
    """Convert between WGS-84 lat/lng and local metres about an origin.

    Construct with an origin ``(lat0, lng0)`` — typically a design's
    boundary centroid. ``to_xy`` returns metres east / north of the
    origin (which maps to ``(0, 0)``); *relative* distances between
    points are what callers use, and those are accurate.
    """

    def __init__(self, lat0: float, lng0: float):
        self.lat0 = lat0
        self.lng0 = lng0
        cos_lat = math.cos(math.radians(lat0))
        self._cos_lat = cos_lat if abs(cos_lat) > 1e-9 else 1e-9

    @classmethod
    def for_positions(cls, positions: list) -> "Projector":
        """Build a Projector with its origin at the centroid of
        ``positions`` (a list of ``(lat, lng)`` pairs). Empty list →
        origin at (0, 0)."""
        if not positions:
            return cls(0.0, 0.0)
        lat0 = sum(p[0] for p in positions) / len(positions)
        lng0 = sum(p[1] for p in positions) / len(positions)
        return cls(lat0, lng0)

    def to_xy(self, lat: float, lng: float) -> tuple[float, float]:
        """Project ``(lat, lng)`` to ``(x_metres, y_metres)``."""
        x = (lng - self.lng0) * _M_PER_DEG_LAT * self._cos_lat
        y = (lat - self.lat0) * _M_PER_DEG_LAT
        return x, y

    def to_latlng(self, x: float, y: float) -> tuple[float, float]:
        """Inverse of :meth:`to_xy`."""
        lng = self.lng0 + x / (_M_PER_DEG_LAT * self._cos_lat)
        lat = self.lat0 + y / _M_PER_DEG_LAT
        return lat, lng

    def project_many(self, positions: list) -> list[tuple[float, float]]:
        """Project a list of ``(lat, lng)`` pairs to local ``(x, y)``."""
        return [self.to_xy(lat, lng) for lat, lng in positions]

    def distance_m(self, lat1: float, lng1: float,
                   lat2: float, lng2: float) -> float:
        """Planar distance in metres between two lat/lng points under this
        projection."""
        x1, y1 = self.to_xy(lat1, lng1)
        x2, y2 = self.to_xy(lat2, lng2)
        return math.hypot(x2 - x1, y2 - y1)


# ── Module-level conveniences (terrain / polyculture / scene callers) ────────

def metres_per_deg(lat: float) -> tuple[float, float]:
    """Approx ``(m_per_deg_lat, m_per_deg_lng)`` at ``lat``."""
    cos_lat = math.cos(math.radians(lat))
    if abs(cos_lat) < 1e-9:
        cos_lat = 1e-9
    return _M_PER_DEG_LAT, _M_PER_DEG_LAT * cos_lat


def to_local_xy(positions: list) -> list[tuple[float, float]]:
    """Project ``[lat, lng]`` positions into local metres about their
    centroid."""
    if not positions:
        return []
    return Projector.for_positions(positions).project_many(positions)


# ── Transverse Mercator (V3.95, F306) ────────────────────────────────────────
# A city's survey comes in its own grid (Alberta's 3TM for Edmonton's LiDAR),
# and a yard's half-metre cells cannot take the cosLat ~1%. Krüger's series to
# the fourth order of n (the form in Karney 2011), good to a millimetre within
# a few degrees of the central meridian. The parameters come from the region
# pack, never from code. ``tests/test_projection_tm.py`` holds it to EPSG's
# worked example (Guidance Note 7-2, British National Grid).

#: GRS 1980, the ellipsoid of NAD83: ``(a, f)``.
GRS80 = (6378137.0, 1 / 298.257222101)


def _tm_series(ellipsoid):
    a, f = ellipsoid
    n = f / (2 - f)
    n2, n3, n4 = n * n, n ** 3, n ** 4
    big_a = a / (1 + n) * (1 + n2 / 4 + n4 / 64)
    alpha = (n / 2 - 2 * n2 / 3 + 5 * n3 / 16 + 41 * n4 / 180,
             13 * n2 / 48 - 3 * n3 / 5 + 557 * n4 / 1440,
             61 * n3 / 240 - 103 * n4 / 140,
             49561 * n4 / 161280)
    beta = (n / 2 - 2 * n2 / 3 + 37 * n3 / 96 - n4 / 360,
            n2 / 48 + n3 / 15 - 437 * n4 / 1440,
            17 * n3 / 480 - 37 * n4 / 840,
            4397 * n4 / 161280)
    delta = (2 * n - 2 * n2 / 3 - 2 * n3 + 116 * n4 / 45,
             7 * n2 / 3 - 8 * n3 / 5 - 227 * n4 / 45,
             56 * n3 / 15 - 136 * n4 / 35,
             4279 * n4 / 630)
    return n, big_a, alpha, beta, delta


def _tm_xi_eta(lat, dlng, n, alpha):
    phi, lam = math.radians(lat), math.radians(dlng)
    c = 2 * math.sqrt(n) / (1 + n)
    t = math.sinh(math.atanh(math.sin(phi)) - c * math.atanh(c * math.sin(phi)))
    xi0 = math.atan2(t, math.cos(lam))
    eta0 = math.atanh(math.sin(lam) / math.sqrt(1 + t * t))
    xi = xi0 + sum(al * math.sin(2 * j * xi0) * math.cosh(2 * j * eta0)
                   for j, al in enumerate(alpha, 1))
    eta = eta0 + sum(al * math.cos(2 * j * xi0) * math.sinh(2 * j * eta0)
                     for j, al in enumerate(alpha, 1))
    return xi, eta


def tm_forward(lat: float, lng: float, *, lon0: float, k0: float = 1.0,
               fe: float = 0.0, fn: float = 0.0, lat0: float = 0.0,
               ellipsoid=GRS80) -> tuple[float, float]:
    """``(easting, northing)`` in metres of a point on a transverse Mercator
    grid with central meridian ``lon0`` and origin latitude ``lat0``."""
    n, big_a, alpha, _b, _d = _tm_series(ellipsoid)
    xi, eta = _tm_xi_eta(lat, lng - lon0, n, alpha)
    xi_origin, _ = _tm_xi_eta(lat0, 0.0, n, alpha)
    return fe + k0 * big_a * eta, fn + k0 * big_a * (xi - xi_origin)


def tm_inverse(x: float, y: float, *, lon0: float, k0: float = 1.0,
               fe: float = 0.0, fn: float = 0.0, lat0: float = 0.0,
               ellipsoid=GRS80) -> tuple[float, float]:
    """``(lat, lng)`` of a transverse Mercator grid point (the inverse of
    :func:`tm_forward`)."""
    n, big_a, alpha, beta, delta = _tm_series(ellipsoid)
    xi_origin, _ = _tm_xi_eta(lat0, 0.0, n, alpha)
    xi = (y - fn) / (k0 * big_a) + xi_origin
    eta = (x - fe) / (k0 * big_a)
    xi0 = xi - sum(b * math.sin(2 * j * xi) * math.cosh(2 * j * eta)
                   for j, b in enumerate(beta, 1))
    eta0 = eta - sum(b * math.cos(2 * j * xi) * math.sinh(2 * j * eta)
                     for j, b in enumerate(beta, 1))
    chi = math.asin(math.sin(xi0) / math.cosh(eta0))
    phi = chi + sum(d * math.sin(2 * j * chi) for j, d in enumerate(delta, 1))
    lam = math.atan2(math.sinh(eta0), math.cos(xi0))
    return math.degrees(phi), lon0 + math.degrees(lam)
