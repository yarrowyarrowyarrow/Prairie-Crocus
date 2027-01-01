"""Fauna critter builders (Z-up; forward = +Y in Blender = -Z in the viewer).

One GLB per kind: bird (nine builds, fauna_birds.py), bat, mammal (mouse),
authored at the SAME nominal proportions as the procedural critters in
html/scene3d/21-critters.js, so the viewer's per-kind scale formulas apply
unchanged. Per-species looks are TINTS, not meshes: the viewer swaps every
material by NAME (conventions.MAT_*).

Wing objects (WingL/WingR) have their ORIGIN AT THE HINGE and zero local
rotation — the viewer wraps them in a pivot and drives roll for the flap. In a
multi-variant file node names are prefixed with the variant root
('hawk_WingL').

**No insect is baked (V5.30).** The bee, the butterfly, the fly and the beetle
this file built until then were four body plans for a thousand kinds; the viewer
builds each insect by its own form (html/scene3d/21b-insects.js).

build_critter(kind, rng, coll) → dict of created objects (roots).
"""

import math

# `bpy` MUST be imported before `bmesh` and `mathutils`. Under the standalone
# bpy wheel those are C extensions that only become importable once bpy's
# __init__ has run its path setup, so the alphabetical order isort wants makes
# this module unimportable on its own — it works only because build_all imports
# bpy first. Same fix, same reason, as the note in mesh_ops.py.
import bpy                                        # isort: skip
import bmesh                                      # noqa: I001
from mathutils import Matrix, Vector

from . import conventions as C
from .fauna_birds import build_bird
from .materials import fauna_material
from .mesh_ops import add_cone, add_uv_ball, bm_to_object

FAUNA_KINDS = ("bird", "bat", "mammal")


def _ball(name, coll, mat_name, r, scale, at, u=10, v=8):
    bm = bmesh.new()
    add_uv_ball(bm, r, scale, Matrix.Translation(Vector(at)), u=u, v=v)
    return bm_to_object(bm, name, coll, fauna_material(mat_name))


def _wing_obj(name, coll, mat_name, hinge_at, build):
    """A wing whose OBJECT ORIGIN is the hinge: mesh verts are hinge-relative."""
    bm = bmesh.new()
    build(bm)
    obj = bm_to_object(bm, name, coll, fauna_material(mat_name))
    obj.location = Vector(hinge_at)
    return obj


# ── bird ─────────────────────────────────────────────────────────────────────

# Nine body plans since V2.97 (F174), in their own module: fauna_birds.py.


# ── bat / mammal (21-critters.js critters) ────────────────────────────────────

def _bat_wing_shape(bm, s):
    """Scalloped membrane fan (port of the makeBatCritter wing shape)."""
    pts = [(0, 0), (0.34, -0.06), (0.32, 0.05), (0.18, 0.08), (0.1, 0.12)]
    verts = [bm.verts.new((x * s, y, 0)) for x, y in pts]
    bm.faces.new(verts if s > 0 else list(reversed(verts)))


def _build_bat(rng, coll, prefix=""):
    n = lambda s: C.part_name(prefix, s)
    objs = [
        _ball(n(C.NODE_BODY), coll, C.MAT_FUR, 0.08, (0.8, 1.3, 0.9), (0, 0, 0)),
        _ball(n(C.NODE_HEAD), coll, C.MAT_FUR, 0.055, (1, 1, 1),
              (0, 0.1, 0.03), u=8, v=6),
    ]
    for s, nm in ((-1, C.NODE_EAR_L), (1, C.NODE_EAR_R)):
        bm = bmesh.new()
        add_cone(bm, 0.02, 0.002, 0.06, 4,
                 Matrix.Translation((0.03 * s, 0.11, 0.07)))
        objs.append(bm_to_object(bm, n(nm), coll, fauna_material(C.MAT_FUR)))
    for s, nm in ((-1, C.NODE_WING_L), (1, C.NODE_WING_R)):
        def wing(bm, s=s):
            _bat_wing_shape(bm, s)
        objs.append(_wing_obj(n(nm), coll, C.MAT_MEMBRANE,
                              (0.02 * s, 0, 0.02), wing))
    return objs


def _build_mammal(rng, coll, prefix=""):
    n = lambda s: C.part_name(prefix, s)
    objs = [
        _ball(n(C.NODE_BODY), coll, C.MAT_FUR, 0.13, (0.9, 1.5, 0.85),
              (0, 0, 0.11)),
        _ball(n(C.NODE_HEAD), coll, C.MAT_FUR, 0.09, (1, 1, 1),
              (0, 0.17, 0.15), u=9, v=7),
    ]
    bm = bmesh.new()          # nose
    add_cone(bm, 0.03, 0.004, 0.08, 5,
             Matrix.Translation((0, 0.26, 0.13))
             @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    objs.append(bm_to_object(bm, n("Nose"), coll, fauna_material(C.MAT_FUR)))
    for s, nm in ((-1, C.NODE_EAR_L), (1, C.NODE_EAR_R)):
        objs.append(_ball(n(nm), coll, C.MAT_FUR, 0.04, (1, 0.4, 1),
                          (0.05 * s, 0.14, 0.23), u=7, v=5))
    bm = bmesh.new()          # tail: thin tapering cone trailing behind
    add_cone(bm, 0.012, 0.004, 0.3, 5,
             Matrix.Translation((0, -0.24, 0.09))
             @ Matrix.Rotation(math.pi / 2 - 0.35, 4, "X"))
    objs.append(bm_to_object(bm, n(C.NODE_TAIL), coll,
                             fauna_material(C.MAT_DARK)))
    return objs


_BUILDERS = {"bird": build_bird, "bat": _build_bat, "mammal": _build_mammal}


def build_critter(kind, rng, coll):
    """Build one critter kind into `coll`; returns the created objects."""
    return _BUILDERS[kind](rng, coll)
