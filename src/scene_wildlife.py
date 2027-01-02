"""
scene_wildlife.py — populate a 3D scene with the animals the design's plants
actually support (V2.12). Given the built scene's plants, it reads the
documented plant↔fauna edges and returns a capped, deterministic list of ambient
creatures — bees, butterflies, moths, birds, wasps, flies, beetles and small
mammals — each placed on or near a plant it uses, and each carrying a
compact *appearance* spec so the viewer can draw it looking like its real
species (a green metallic sweat bee ≠ a fuzzy bumble bee ≠ a leafcutter).

This is the data behind "walk the garden and meet its wildlife": the plant→animal
edge is made visible and literal (P3, P10 — relationships are the unit of value;
P5 — start from what the design already supports; P8 — the habitat you built,
inhabited). Honest per P9: only creatures with a *documented* edge to a present
plant are placed — nothing is invented.

Qt-free — the 3D window computes this from the DB and pushes it to the viewer via
``permaSetWildlife``. See docs/DESIGN_PHILOSOPHY.md.
"""

from __future__ import annotations

import math
import zlib
from typing import Callable, Optional

from src import (bird_body_plan, fauna_body_plan, insect_forms, lep_looks,
                 mammal_forms, scene_season)
from src.forage_round import PATCH_M, ROUND_STOPS, foraging_round  # noqa: F401
from src.forage_round import stop as _stop
from src.vine_habit import drawn_frame

# Per-taxon caps so a diverse yard shows a balanced community, not 40 bees.
_TAXON_CAP = {"bee": 8, "lepidoptera": 7, "bird": 6, "other_insect": 5, "mammal": 3}
_TOTAL_CAP = 26

# Who ranges over the yard and who keeps to its patch, and the round each
# visits: src/forage_round.py (V4.10, F323, imported above), which also says
# why the home-range patrol of V2.24 went.

_RANGING = frozenset({"bee", "fly", "wasp", "butterfly", "moth", "bird"})

# Relationships that make sense to *stand an animal on*, best-first per taxon —
# a bird on a fruiting shrub, a bee on a nectar flower, a mammal by cover.
_REL_PRIORITY = {
    "bee": ("nectar", "pollen"),
    "lepidoptera": ("nectar", "larval_host"),
    "bird": ("fruit_food", "nectar", "seed_food", "cover", "nesting"),
    "other_insect": ("nectar", "pollen", "cover"),
    "mammal": ("seed_food", "cover"),
}

_GOLDEN = math.pi * (3 - math.sqrt(5))


def _hash(*parts) -> int:
    h = 0
    for p in parts:
        for ch in str(p):
            h = (h * 31 + ord(ch)) & 0x7FFFFFFF
    return h


# ── Appearance ────────────────────────────────────────────────────────────────
# Each returns a compact dict the viewer turns into low-poly geometry. Colours
# encode the real look; the viewer never hard-codes a species.

# What an insect is built of comes with it since V5.30 (F173): `form` is the body the
# viewer builds, `mm` its typical length, and both tables are a genus at a time
# (src/insect_forms.py; butterflies and moths, src/lep_looks.py). `shape`, `build` and
# `size` are what the creature one flies as is built by (html/scene3d/06c-flyer.js).

#: A bee's abdomen seen from behind by who flies her: slender, unless her body says else.
_BEE_SHAPE = {"bumble": "round", "longhornbee": "round", "bee": "round",
              "diggerbee": "stout", "masonbee": "stout", "leafcutter": "stout",
              "carderbee": "stout"}


def _bee_appearance(genus: str, name: str, morph: dict = None) -> dict:
    """Bee look — the species' OWN record first (schema v58), her genus's look
    (``insect_forms.bee_look``) as the fallback for a species nobody has
    described."""
    out = {"kind": "bee", **insect_forms.bee_look(genus)}
    out["shape"] = _BEE_SHAPE.get(out["form"], "slender")
    out["build"] = "leafcutter" if out["form"] == "leafcutter" else out["shape"]
    out["size"] = _style(out["mm"], 13.0, 0.35, 1.6)
    return _apply_bee_morph(out, morph)


def _style(mm: float, usual: float, lo: float, hi: float) -> float:
    """How big beside its kin, compressed. A linear map would make a 6 mm
    Lasioglossum four pixels beside a 22 mm Bombus; the square root keeps the
    ORDER honest and every animal visible, which is the trade P9 asks for when
    precision would be useless rather than wrong."""
    return round(min(hi, max(lo, (float(mm) / usual) ** 0.5)), 3)


def _apply_bee_morph(out: dict, morph: dict) -> dict:
    """Overlay a species' recorded morphology onto the genus fallback."""
    if not morph:
        return out
    if (morph.get("hair_colour"), morph.get("integument_colour")) == \
            insect_forms.ONE_LOOK_FOR_SIX:
        # One red estimate stood for six genera of cuckoo bee: each has its own now.
        morph = {k: v for k, v in morph.items()
                 if k not in ("hair_colour", "integument_colour", "band_pattern")}
    if morph.get("hair_colour"):
        out["fuzz"] = morph["hair_colour"]
    if morph.get("integument_colour"):
        out["dark"] = morph["integument_colour"]
    if morph.get("build"):
        out["build"] = morph["build"]
        # `shape` is the abdomen rescale and `build` the mesh; a leafcutter has
        # its own mesh but a stout abdomen, so they are not the same field.
        out["shape"] = "stout" if morph["build"] == "leafcutter" else morph["build"]
    if morph.get("metallic") is not None:
        out["metallic"] = bool(morph["metallic"])
    if morph.get("scopa_position"):
        out["scopa"] = morph["scopa_position"]
        # No pollen brush at all IS the cuckoo mark — see docs/FAUNA_FIELD_GUIDE.
        out["cuckoo"] = morph["scopa_position"] == "none"
    if morph.get("wing_tint"):
        out["wing_tint"] = morph["wing_tint"]
    if morph.get("band_pattern"):
        # Thorax + T1..T6, resolved to HEX here rather than sent as tokens.
        # The viewer then needs no colour vocabulary at all — the same contract
        # `fore`/`hind`/`edge` already follow — and BAND_COLOUR_HEX stays the
        # one definition instead of being mirrored into JS.
        from src.data_quality import (BAND_COLOUR_HEX,  # noqa: PLC0415
                                      band_pattern_tokens)
        toks = band_pattern_tokens(morph["band_pattern"])
        cols = [BAND_COLOUR_HEX.get(t) for t in toks]
        if cols and cols[0] and (out.get("form") == "bumble"
                                 or not morph.get("hair_colour")):
            # The first word is the thorax: one of nine words, so a colour of
            # its own on record says it better. Only a bumble bee's record has
            # one hex for the whole genus and the kind's own in the words.
            out["fuzz"] = cols[0]
        # An unknown token would be None; drop it rather than paint it black,
        # so a typo shows as a missing segment instead of a plausible bee.
        out["band_colours"] = [c for c in cols[1:] if c]
        # How many of T1..T6 are a contrasting (non-black) colour — the number
        # a person means by "a two-banded bee".
        out["bands"] = min(3, sum(1 for t in toks[1:] if t != "black"))
    if morph.get("body_length_mm"):
        mm = float(morph["body_length_mm"])
        out["size"] = _style(mm, 13.0, 0.35, 1.6)
        out["body_length_mm"] = mm
    return out


#: The silhouette one flies as, by the body it has in the yard.
_LEP_BUILD = {"swallowtail": "swallowtail", "skipper": "skipper"}


def _lep_appearance(name: str, sci: str, kind: str, morph: dict = None) -> dict:
    """Butterfly/moth look — the species' OWN record first (schema v58), its
    genus's wings (``lep_looks.look_for``) for whatever is not on record.

    Until V5.30 that fallback was seventeen tests on words in the COMMON NAME,
    which drew 310 of the 341 as one of sixteen animals."""
    # `kind` stays the day/night behaviour the roster and the flight code use. A
    # skipper flies by day like a butterfly and looks nothing like one, so a
    # recorded kind of 'skipper' reaches the viewer as a butterfly with the
    # skipper's build (V2.88).
    out = {"kind": "moth" if kind == "moth" else "butterfly",
           **lep_looks.look_for(sci, kind, morph)}
    out["build"] = _LEP_BUILD.get(out["form"], out["kind"])
    out["size"] = _style(out["mm"], 55.0, 0.4, 1.8)
    for key in ("resting_posture", "flight_style"):
        if (morph or {}).get(key):
            out[key] = morph[key]
    span = _recorded_span_mm(morph)
    if span:
        out["wingspan_mm"] = span
        out["size"] = _style(span, 55.0, 0.4, 1.8)
    return out


def _recorded_span_mm(morph: dict) -> float:
    """A lepidopteran's wingspan on record, or 0. The catalogue keeps the
    published RANGE; the viewer has to draw one animal, so it takes the middle —
    the single place that collapse happens, and it is a rendering decision
    rather than a data one."""
    lo = (morph or {}).get("wingspan_min_mm") or 0
    hi = (morph or {}).get("wingspan_max_mm") or 0
    return (float(lo) + float(hi)) / 2.0 if (lo or hi) else 0.0


# A bird's look, build and stance: src/bird_body_plan.py (V2.97, F174).


def _insect_appearance(row: dict) -> dict:
    """What an ``other_insect`` IS, from its description (V2.88), and the body
    its genus has (V5.30) — see src/fauna_body_plan.py."""
    sci = row.get("scientific_name", "") or ""
    group = fauna_body_plan.insect_group(sci, row.get("common_name", ""),
                                         row.get("description", "") or "")
    return fauna_body_plan.insect_appearance(group, sci)


def _lep_kind(row: dict, recorded: Optional[str] = None) -> str:
    """butterfly | moth | skipper — the RECORDED kind (lepidoptera_attributes,
    V2.88) first. The name test is the fallback for a row with no attributes;
    before V2.88 it was the only test, and it drew 159 moths whose common name
    is their binomial as butterflies."""
    if recorded in ("butterfly", "moth", "skipper"):
        return recorded
    n = (row.get("common_name") or "").lower()
    return ("moth" if ("moth" in n or "sphinx" in n or "clearwing" in n)
            else "butterfly")


def _flight_for(row: dict, bee_m: dict = None, lep_m: dict = None,
                bird_m: dict = None, lep_kind: Optional[str] = None) -> dict:
    """Flight parameters for one creature, in the shape the viewer wants.

    Thin: :mod:`src.flight_model` owns every number and every band; this only
    picks which morphology row to hand it. Never raises — a creature with no
    morphology still flies, just on a wider band, and a scene must not fail to
    render because an allometry could not be evaluated.
    """
    try:
        from src.flight_model import animation_hz, flight_for
    except Exception:      # noqa: BLE001
        return {}
    taxon = (row.get("taxon") or "").strip().lower()
    sci = row.get("scientific_name") or ""
    try:
        if taxon == "lepidoptera":
            span = _recorded_span_mm(lep_m)
            # flight_model has had a skipper wingbeat since V2.45 that nothing
            # could reach, because this only ever passed moth or butterfly.
            f = flight_for("lepidoptera", scientific_name=sci,
                           wingspan_mm=span or None,
                           kind=_lep_kind(row, lep_kind),
                           flight_style=(lep_m or {}).get("flight_style") or "")
        elif taxon == "bee":
            f = flight_for("bee", scientific_name=sci,
                           body_length_mm=(bee_m or {}).get("body_length_mm"))
        elif taxon == "bird":
            bm = bird_m or {}
            f = flight_for("bird", scientific_name=sci,
                           mass_g=bm.get("mass_g"),
                           span_mm=bm.get("wingspan_mm"),
                           wing_area_cm2=bm.get("wing_area_cm2"),
                           style=bm.get("flight_style") or "")
        elif taxon == "mammal":
            # Only a bat has wings to say anything of: until V5.49 the card of a
            # mouse said how often they beat.
            if not mammal_forms.flies(sci, row.get("common_name") or ""):
                return {}
            f = flight_for("mammal", scientific_name=sci,
                           **mammal_forms.flight_args(sci, row.get("common_name") or ""))
        else:
            f = flight_for(taxon, scientific_name=sci)
    except Exception:      # noqa: BLE001
        return {}
    hz = (f.get("hz") or {}).get("mid") or 0
    return {
        # What to animate at — never above Nyquist, so a wing is either drawn
        # truthfully or drawn as the blur a human actually sees.
        "hz": round(animation_hz(hz), 2),
        "true_hz": round(hz, 1),
        "render": f.get("render", "discrete"),
        "style": f.get("style", ""),
        "basis": f.get("basis", ""),
        "burst": int((f.get("burst_beats") or {}).get("mid") or 0),
        "pause_s": round((f.get("pause_s") or {}).get("mid") or 0.0, 2),
        "dip_m": round((f.get("bound_dip_m") or {}).get("mid") or 0.0, 3),
    }


# ── Real size (V2.46) ────────────────────────────────────────────────────────
#
# Author's report: *"the relative size of the bees, butterflies, birds to the
# person that walks the scene is all wrong."* Measured against the models, it
# was not slightly wrong:
#
#     bee        0.54 m rendered   vs ~0.02 m real   —  27x too big
#     butterfly  0.83 m            vs ~0.10 m        —   8x
#     bird       0.74 m            vs ~0.13 m        —   6x
#     hoverfly   0.47 m            vs ~0.012 m       —  39x
#
# A bee was being drawn the size of a cat beside a 1.75 m walker. The scales
# came from per-kind constants in the viewer (`0.9 * size`, `0.46 * 1.15`) that
# were chosen by eye before there was any morphology to check them against.
#
# There is morphology now — bee `body_length_mm` (69/69), lep wingspan (31/31)
# and, since schema v63, bird `wingspan_mm` (24/24). So a creature is scaled to
# the size it actually is, and the viewer no longer decides how big an animal
# is (P9, and the realism half of P13).
#
# Each kind names WHICH axis of its model carries the measurement, because the
# models are not all built the same way — a bee's length runs down Z, a
# butterfly's wingspan across X. Measured from the shipped .glb files; see
# tests/test_creature_scale.py, which re-measures them.
_SIZE_AXIS = {
    "bee": "z",          # body length, nose to sting
    "butterfly": "x",    # wingspan, tip to tip
    "moth": "x",
    "bird": "x",         # wingspan: each build's width IS its span, wings
                         # spread at its birds' proportions (V2.97)
    "fly": "z",          # a body length too, since a fly has one (V5.30)
    "wasp": "z", "beetle": "z", "bug": "z", "ant": "z", "grasshopper": "z",
    "bat": "x",          # wingspan (a mammal's `form`, src/mammal_forms.py, V5.49)
    "mammal": "z",       # head and body, without the tail
}

#: Fallback real sizes, metres, for creatures with neither a measurement nor a
#: genus's typical length (`app["mm"]`). Deliberately small and honest rather
#: than "visible": a hoverfly IS 12 mm.
_SIZE_FALLBACK_M = {
    "bee": 0.011, "butterfly": 0.045, "moth": 0.040, "bird": 0.230,
    "fly": 0.010, "wasp": 0.012, "beetle": 0.008, "bug": 0.006, "ant": 0.005,
    "grasshopper": 0.022, "mammal": 0.090,
}

#: How many times life size several small animals together are drawn
#: (`insect_forms.CROWDS`): the floor below would make a wren of each aphid.
_CROWD_BOOST = 3.0


#: **The visibility floor** (V2.46c), in metres.
#:
#: V2.46 drew every animal at life size and offered a *Creatures:* multiplier —
#: Life size / x3 / x6 / x12 — to make the small ones findable. Both halves of
#: that were wrong, and the author said so precisely:
#:
#:     *"I don't want the birds changing size to x3 or more, they look
#:     ridiculous. The bugs are not visible unless x3, which is acceptable as a
#:     default I think. I don't know if we need this size changing as a
#:     changeable drop down menu."*
#:
#: A **global multiplier is the wrong shape** for the problem. The thing that
#: needs help is not "creatures", it is *creatures below a few centimetres*: a
#: goldfinch at 22 cm was always perfectly visible and x3 makes it a goose. Any
#: flat per-taxon boost has the same fault one level down — x3 on insects puts a
#: swallowtail at 24 cm, which is a goldfinch, and re-creates exactly the
#: confusion being complained about.
#:
#: So this is not a multiplier at all. It is a statement about **the screen**:
#: in walk mode, at a typical two-to-four metre viewing distance, one pixel is
#: roughly four millimetres of world. Under about three centimetres an animal
#: stops being a shape and becomes a speck, whatever it is.
#:
#: Applied as a *soft* floor — ``sqrt(m^2 + FLOOR^2)`` — rather than
#: ``max(m, FLOOR)``, which matters for three reasons:
#:
#: * it **never shrinks** anything;
#: * it **preserves ordering**. A hard floor collapses bee, beetle and hoverfly
#:   to one identical size; the soft one keeps the beetle smaller than the bee
#:   smaller than the fly, so the scene still reads as different animals;
#: * it **decays to nothing**. The exaggeration is largest where it is needed
#:   and vanishes where it is not — and that is the property the author actually
#:   asked for, in one line rather than a control they have to think about.
VISIBLE_FLOOR_M = 0.032

#: **Where an insect stops shrinking as somebody comes near it** (V5.31, F571), in metres.
#:
#: The floor above is for who stands two to four metres away, and it was the same
#: from everywhere. Since V5.30 an insect sits on the flower it visits, and a bee as
#: large as a violet sat there from close by. So an insect is drawn at two sizes:
#: ``m`` from afar and ``near_m`` from close by, and the viewer goes from the one to
#: the other by how far the eye is (`critterSizeAt`, html/scene3d/07-wildlife.js). The
#: owner, 1 January 2027, asked whether they should come down to life size, "stopping
#: at about 1 cm for the smallest so you can still see them": *"Shrink them up close"*.
NEAR_FLOOR_M = 0.010

#: The kinds that shrink; a bird, a bat and a mouse are as large as they are from
#: anywhere. The viewer's `INSECT_KINDS` (tests/test_near_size.py holds them equal).
INSECTS = frozenset({"bee", "butterfly", "moth", "fly", "wasp", "beetle", "bug",
                     "ant", "grasshopper"})

#: Never claim a boost below this in the label — 1.05x is not worth a sentence.
_BOOST_WORTH_SAYING = 1.15


def size_sentence(size: dict, drawn_m: float = None) -> str:
    """One honest line about how big this animal is, and whether the screen is
    lying about it (P5 + P9). ``drawn_m`` is how large it is drawn where somebody
    asks (V5.31); without it, as large as it is from afar.

    This is what the removed dropdown was really for. A control that says
    "x3" tells you the scene is exaggerated but not *which* animals or *by how
    much*; a creature that says *"11 mm — shown 3x life size"* when you look at
    it tells you exactly, only when it matters, and teaches the real number in
    passing. An animal drawn life size says only its size.
    """
    try:
        true_m = float(size.get("true_m") or size.get("m") or 0)
        boost = float(size.get("boost") or 1.0)
        if drawn_m and true_m > 0:
            boost = float(drawn_m) / true_m
    except (TypeError, ValueError):
        return ""
    if true_m <= 0:
        return ""
    # Halves round up, as `Math.round` does in the viewer's `_sizeLine`, which
    # must say the same words: Python's own rounding takes 12.5 mm to 12.
    measure = (f"{_round_half_up(true_m * 1000)} mm" if true_m < 0.1
               else f"{_round_half_up(true_m * 100)} cm")
    if size.get("about"):             # its genus's typical length, not its own (V5.30)
        measure = f"about {measure}"
    if size.get("what"):              # "wingspan": a crane 1.1 m tall is 198 cm
        measure = f"{size['what']} {measure}"
    if boost >= _BOOST_WORTH_SAYING:
        # Under 2x a whole number would say "shown 1x life size" of a 40 mm
        # butterfly drawn 1.3 times too big (V3.94), so it keeps one decimal.
        times = (f"{_round_half_up(boost * 10) / 10:.1f}" if boost < 2
                 else f"{_round_half_up(boost)}")
        return f"{measure}, shown {times}× life size so you can see it"
    return f"{measure}, shown life size"


def _round_half_up(x: float) -> int:
    return math.floor(x + 0.5)


def _drawn_size(m: float) -> float:
    """The size to *draw* an animal of real size ``m`` at. See
    :data:`VISIBLE_FLOOR_M`.

    ==============  ========  =======  ==========
    animal          real      drawn    boost
    ==============  ========  =======  ==========
    ladybeetle      8 mm      33 mm    4.1x
    leafcutter bee  11 mm     34 mm    3.1x
    hoverfly        15 mm     35 mm    2.4x
    a moth          40 mm     51 mm    1.3x
    swallowtail     79 mm     85 mm    1.08x
    chickadee       203 mm    206 mm   1.01x
    northern flicker 500 mm   501 mm   1.002x
    ==============  ========  =======  ==========

    The birds are the point: they move by one percent, which is nothing, so
    "don't change the birds" and "make the bugs visible" stop being in tension.
    """
    m = max(0.0, float(m))
    return math.sqrt(m * m + VISIBLE_FLOOR_M * VISIBLE_FLOOR_M)


def _near_size(m: float) -> float:
    """The size an insect of real size ``m`` is drawn at from close by: its own, and
    about a centimetre where it is smaller than that (:data:`NEAR_FLOOR_M`). The
    smaller of two stays the smaller one: 2 mm is drawn 8.2 mm, 6 mm 9.4 and 8 mm 9.7.
    """
    m = max(0.0, float(m))
    return m if m >= NEAR_FLOOR_M else NEAR_FLOOR_M * (m / NEAR_FLOOR_M) ** 0.125


def _size_for(row: dict, app: dict, bee_m: dict = None, lep_m: dict = None,
              bird_m: dict = None) -> dict:
    """``{m, true_m, axis, boost}`` — how big to draw this animal, how big it
    really is, and along which model axis to measure that; ``about`` where that
    is its genus's typical length and nobody's measurement (V5.30); ``near_m``
    how big to draw an insect from close by (V5.31).

    ``m`` is the *drawn* size (the visibility floor applied); ``true_m`` is the
    measurement. Both travel, because the viewer needs the first and the label
    has to be able to admit the second (P9) — a creature shown at three times
    life size must say so rather than teach somebody that a leafcutter bee is
    the size of a walnut.

    Never raises and never returns zero: a creature with no morphology gets its
    kind's fallback, which is still far closer to life than the constant it
    replaces.
    """
    kind = (app or {}).get("kind") or ""
    taxon = (row.get("taxon") or "").strip().lower()
    m, about = None, False
    try:
        if taxon == "bee":
            v = (bee_m or {}).get("body_length_mm")
            m = float(v) / 1000.0 if v else None
        elif taxon == "lepidoptera":
            m = _recorded_span_mm(lep_m) / 1000.0
        elif taxon == "bird":
            v = (bird_m or {}).get("wingspan_mm")
            m = float(v) / 1000.0 if v else None
    except (TypeError, ValueError):
        m = None
    if not m or m <= 0:
        typical = (app or {}).get("mm")
        about = bool(typical)
        m = typical / 1000.0 if typical else _SIZE_FALLBACK_M.get(kind, 0.05)
    crowd = (app or {}).get("form") in insect_forms.CROWDS
    bat = taxon == "mammal" and (app or {}).get("form") == "bat"
    # (A mouse is no speck from four metres: a mammal is as large as it is.)
    drawn = m if taxon == "mammal" else m * _CROWD_BOOST if crowd else _drawn_size(m)
    out = {
        "m": round(drawn, 4),
        "true_m": round(m, 4),
        "axis": _SIZE_AXIS.get("bat" if bat else kind, "z"),
        "what": ("wingspan" if bat or taxon in ("bird", "lepidoptera")
                 else "body" if taxon == "mammal" else ""),
        # 1.0 means "drawn life size" — the viewer only labels a boost above
        # _BOOST_WORTH_SAYING, but the number itself is always here.
        "boost": round(drawn / m, 2) if m > 0 else 1.0,
    }
    if about:
        out["about"] = True
    if kind in INSECTS:
        # (A crowd of aphids is some six of their lengths across, and over a
        # centimetre as it is, so each of them comes down to its own size.)
        out["near_m"] = round(m if crowd else min(drawn, _near_size(m)), 4)
    return out


def support_by_taxon(plant_ids: list) -> dict:
    """``{taxon: distinct-species-count}`` of native fauna the given plants
    support — the design's total ecological reach, shown as the 3D roster's
    headline so the Habitat Value Score's wildlife tally is legible where you
    see the animals. Uses the same documented edges as the score (P6). Empty on
    error / no plants."""
    ids = [int(p) for p in (plant_ids or [])]
    if not ids:
        return {}
    try:
        from src.db.fauna import fauna_supported_by_plants
    except Exception:      # noqa: BLE001
        return {}
    out: dict = {}
    for taxon in ("bee", "lepidoptera", "bird", "other_insect", "mammal"):
        try:
            n = len(fauna_supported_by_plants(ids, taxon=taxon))
        except Exception:      # noqa: BLE001
            n = 0
        if n:
            out[taxon] = n
    return out


def appearance_for_fauna(fauna_id: int) -> Optional[dict]:
    """The per-species appearance spec for one fauna id — reused by the
    fly-through so the flown avatar looks like the chosen species (a green sweat
    bee, a leafcutter, a mining bee…). Returns None for taxa without a look."""
    from src.db.fauna import (bee_morphology, get_fauna, lep_kinds,
                              lep_morphology)
    row = get_fauna(fauna_id)
    if not row:
        return None
    # One creature, so fetch only the table it needs.
    kind = None
    if row.get("taxon") == "bee":
        morph = bee_morphology().get(fauna_id)
    elif row.get("taxon") == "lepidoptera":
        morph = lep_morphology().get(fauna_id)
        kind = lep_kinds().get(fauna_id)
    else:
        morph = None
    app = _appearance_for(row, morph, lep_kind=kind)
    if app is not None:
        # How big the flown creature REALLY is (V2.46c / F110). The avatar in
        # front of the fly camera was a hand-picked 0.46 scale parked 1.5 m out
        # — roughly half a metre of butterfly against flowers that were
        # correctly 7 cm, which is why the flora read as miniature:
        #
        #     *"the fly as a bee/butterfly mode will need to be altered to be
        #     the appropriate size relative to the flora."*
        #
        # Under `real_size`, NOT `size` — `app["size"]` is already a relative
        # style scalar (0.35–1.8) that the avatar builders multiply by, and
        # quietly changing its meaning would rescale every procedural body.
        taxon = row.get("taxon")
        app["real_size"] = _size_for(
            row, app,
            bee_m=morph if taxon == "bee" else None,
            lep_m=morph if taxon == "lepidoptera" else None)
    return app


def _appearance_for(row: dict, morph: dict = None,
                    lep_kind: Optional[str] = None) -> Optional[dict]:
    """`morph` is this species' schema-v58 morphology row, or None. When it is
    None every branch falls back to the pre-v58 name tables, which is what an
    undescribed species — or a pre-v58 database — gets. `lep_kind` is the
    recorded butterfly/moth/skipper (V2.88), see `_lep_kind`."""
    taxon = row.get("taxon")
    name = row.get("common_name", "")
    sci = row.get("scientific_name", "")
    if taxon == "bee":
        genus = sci.split(" ")[0] if sci else ""
        return _bee_appearance(genus, name, morph)
    if taxon == "lepidoptera":
        return _lep_appearance(name, sci, _lep_kind(row, lep_kind), morph)
    if taxon == "bird":
        return bird_body_plan.appearance(name, sci)
    if taxon == "other_insect":
        return _insect_appearance(row)
    if taxon == "mammal":
        return mammal_forms.appearance(sci, name)      # bats included; the diel filter gates them
    return None


# ── Season + day/night activity (V2.12; the season one rule since V4.06) ──
# When each animal is out. Whether it is about this month, and at this plant,
# is `what_it_feeds.out_in`, the rule the Design tab and *In this garden* ask
# too (V4.06): its own season (a bee's, butterfly's or moth's flight season, a
# bird's season, else the warm months) and the plant feeding it then. Diel:
# bees + most birds + flower/dragonflies are day; owls, moths, bats are night;
# hawkmoths/hummingbird clearwings ("day_dusk") and small mammals are both.


def _diel(taxon: str, name: str, lep_activity: Optional[str]) -> str:
    """'day' | 'night' | 'both' — when this creature is active."""
    n = name.lower()
    if taxon == "bee":
        return "day"
    if taxon == "lepidoptera":
        return {"day": "day", "night": "night", "day_dusk": "both"}.get(
            lep_activity or "day", "day")
    if taxon == "bird":
        return "night" if "owl" in n else "day"
    if taxon == "other_insect":
        return "both" if "lacewing" in n else "day"
    if taxon == "mammal":
        return "night"                       # bats + nocturnal small mammals
    return "day"


def _out_now(row: dict, pid, month: int, is_night: bool, seasons: dict,
             food_months: dict, lep_seasons: dict) -> bool:
    """Whether this creature is out at this plant now: awake at this hour,
    and, in a month, there by the one rule (``what_it_feeds.out_in``) for the
    adult the scene draws. No month known: no season asked (a probe's scene)."""
    from src import what_it_feeds as feeds
    taxon, fid = row.get("taxon"), row.get("id")
    diel = _diel(taxon, row.get("common_name", ""),
                 lep_seasons.get(fid, (None, None))[0]
                 if taxon == "lepidoptera" else None)
    if is_night and diel == "day":
        return False
    if (not is_night) and diel == "night":
        return False
    if not month:
        return True
    f = food_months.get(pid) or {}
    return month in feeds.out_in(row.get("relationship", ""),
                                 f.get("bloom") or (), f.get("fruit") or (),
                                 taxon or "", feeds.own_months(fid, seasons),
                                 adults=True, held=f.get("held") or ())


# ── Placement height above the anchor plant's base (metres) ───────────────────

def _perch_height(kind: str, height_m: float, rel: str) -> float:
    """Where on the plant this kind sits, in metres above the plant's base.

    The plant's rendered top is exactly ``ground + height_m`` (the archetypes are
    normalised to height 1 and scaled by it), so anything returned here that is
    ``>= height_m`` puts the animal in open air ABOVE the plant. That is what the
    old formulas did for small plants — bird ``h * 1.05`` and bee ``h * 0.9 +
    0.15`` both exceed ``h`` under ~1.5 m — and it is why a user saw creatures
    hovering well clear of the flowers they are supposed to be using.

    Everything is now clamped strictly inside the plant.
    """
    h = max(0.1, height_m)
    if kind == "bird":
        # Perched IN the crown: the upper-middle of a tree, and low enough on a
        # herb that the bird is among the stems rather than balanced on the tip.
        return h * (0.72 if h > 1.0 else 0.80)
    if kind in ("beetle", "bug", "ant", "grasshopper"):
        return h * 0.45                              # on a leaf or a stem
    if kind == "mammal":
        return 0.0                                   # its feet are on the ground
    # Flower visitors sit AT the bloom, which is the top of the plant — just
    # inside it, never floating over it.
    if kind in ("bee", "fly", "wasp"):
        return min(h * 0.95, h - 0.02)
    # butterfly / moth
    return min(h * 0.93, h - 0.02)


#: The viewer draws a groundcover no taller than this (html/scene3d/04-quality.js
#: `_BODY_H`); tests/test_accuracy_render.py keeps the two in step. An animal
#: perched on one uses it, or a bee sits 57 cm up an 18 cm mat (V2.88).
GROUNDCOVER_DRAWN_MAX_M = 0.18


def _drawn_height(pl: dict) -> float:
    # A body the scene decided (a vine, a pond plant, a cactus) is drawn at its
    # block's height whatever its type, as the viewer's bodyHeightOf reads it:
    # the plains prickly pear is a 30 cm groundcover, not an 18 cm mat (V2.93).
    up = scene_season.up(pl)     # the share a herb coming up stands at (V3.46)
    if pl.get("drawn"):
        return up * (float(pl["drawn"].get("height_m") or 0.0) or 0.5)
    h = float(pl.get("height_m") or 0.5)
    return up * (min(h, GROUNDCOVER_DRAWN_MAX_M)
                 if pl.get("plant_type") == "groundcover" else h)


# ── Main ──────────────────────────────────────────────────────────────────────

def wildlife_for_scene(scene: dict, *,
                       fauna_edges: Optional[Callable] = None,
                       locality: Optional[Callable] = None,
                       max_creatures: int = _TOTAL_CAP,
                       reads=None) -> list[dict]:
    """Return ambient creatures for ``scene`` (a ``build_scene`` result).

    ``fauna_edges`` resolves ``plant_ids -> list of fauna+relationship rows``
    (defaults to ``src.db.fauna.fauna_for_plants``; injectable for tests). Each
    returned creature: ``{kind, x, y, h, name, on, rel, seed, app, route,
    stops}``, ``stops`` naming each route point's plant (V4.10, F323).

    ``locality`` is ``scientific_name -> band`` (``src.fauna_fit``; by default
    for the scene's ``origin``): an animal recorded only far from the yard, or
    only as a stray, is not drawn (F190, V3.37), so an Edmonton yard's
    bearberry no longer brings a ptarmigan down from the mountains.

    ``reads`` is a window's ``catalogue_reads.Reads`` (V4.45, F383): the
    catalogue's answers kept while the same kinds stand. Without one each
    question is asked afresh.
    """
    # Each plant where it is DRAWN: a vine is on its host's crown (V2.89).
    # ... and only a plant that stands this year (V3.43): a bee had been sent
    # to plants the same scene marked dead.
    from src.scene_contract import standing_plants
    plants = [drawn_frame(p) for p in standing_plants(scene)
              if p.get("plant_id")]
    if not plants:
        return []
    by_id = {p["plant_id"]: p for p in plants}
    # Every planting in the design, whole: a bird's stance looks for its trees
    # here, and a stop's HEIGHT comes from the plant it is over (an anchor's
    # perch height carried to every waypoint once rested a bird 3.6 m above a
    # 0.4 m coneflower).
    all_pl = list(plants)
    if reads is None:
        from src.catalogue_reads import FRESH as reads
    if fauna_edges is None:
        fauna_edges = reads.fauna_for_plants

    rows = fauna_edges(list(by_id.keys()))
    if not rows:
        return []
    if locality is None:
        from src.fauna_fit import rule
        origin = scene.get("origin") or {}
        locality = rule(origin.get("lat"), origin.get("lng"))
    from src.fauna_fit import DRAWN
    rows = [r for r in rows
            if locality(r.get("scientific_name") or "") in DRAWN]

    # Season + day/night truth (V2.12): only show a creature when it is actually
    # out. Attribute maps are best-effort — if unavailable, nothing is gated.
    month = int(scene.get("month") or 0)
    is_night = bool(scene.get("is_night"))
    seasons = reads.animal_seasons()
    try:
        food_months = reads.plant_months(list(by_id))
    except Exception:      # noqa: BLE001
        food_months = {}
    try:
        lep_seasons = reads.lep_activity_seasons()
        # Two queries for the whole roster (schema v58) rather than one per
        # creature — the same shape as the season lookups above.
        bee_morph = reads.bee_morphology()
        lep_morph = reads.lep_morphology()
        # V2.45: mass + wingspan + flight style, the input to flight_model.
        bird_morph = reads.bird_morphology()
    except Exception:      # noqa: BLE001
        lep_seasons = {}
        bee_morph, lep_morph, bird_morph = {}, {}, {}
    try:
        # V2.88: moth or butterfly, as recorded. Its own guard, so that losing
        # it degrades to the name test instead of taking the seasons with it.
        lep_kind = reads.lep_kinds()
    except Exception:      # noqa: BLE001
        lep_kind = {}

    # Per species, keep ALL its best-rank (plant, relationship) candidates, so a
    # species that uses several present plants can be spread across them rather
    # than piling every animal onto one keystone shrub (the old clumping bug).
    cand: dict = {}    # fauna_id -> {"best_rank", "row", "plants": [pid,...]}
    # Every present plant each species is tied to, with its best relationship
    # there: a bird's stance may seat it on a tree it nests in when the one it
    # shelters in is still a sapling (bird_body_plan.place, V2.97).
    tied: dict = {}    # fauna_id -> {pid: (rank, relationship)}
    for r in rows:
        fid = r.get("id")
        pid = r.get("plant_id")
        if fid is None or pid not in by_id:
            continue
        # Season + day/night: skip a creature that is not out at this plant
        # now (V4.06: the plant feeds it this month, and it is about).
        if not _out_now(r, pid, month, is_night, seasons, food_months,
                        lep_seasons):
            continue
        prio = _REL_PRIORITY.get(r.get("taxon"), ())
        rank = prio.index(r["relationship"]) if r.get("relationship") in prio else len(prio)
        t = tied.setdefault(fid, {})
        if pid not in t or rank < t[pid][0]:
            t[pid] = (rank, r.get("relationship", ""))
        c = cand.get(fid)
        if c is None or rank < c["best_rank"]:
            cand[fid] = {"best_rank": rank, "row": {**r}, "plants": [pid]}
        elif rank == c["best_rank"] and pid not in c["plants"]:
            c["plants"].append(pid)

    # Which of the candidates get the capped slots. This was the COMMON NAME
    # until V2.88, so the first eight bees alphabetically always won and 65% of
    # a daytime design's animals had names starting with "A" (13% of the
    # catalogue do). A stable hash of the species and the design's plant set is
    # neutral about names, relationship types and how generalist a species is;
    # it is the same for one design on every push and different between designs.
    design = ",".join(sorted(str(k) for k in by_id))    # str: ids may be mixed
    chosen = sorted(cand.values(),
                    key=lambda c: (c["row"].get("taxon", ""),
                                   zlib.crc32(f"{c['row'].get('id')}|{design}"
                                              .encode("utf-8")),
                                   c["row"].get("common_name", "")))
    # Round-robin how many animals each plant already carries, so shared plants
    # don't stack: a species prefers a candidate plant with the fewest so far.
    load: dict = {}
    per_taxon: dict = {}
    creatures: list[dict] = []
    bird_tops: set = set()          # tree tops a hawk or owl already holds
    for c in chosen:
        r = c["row"]
        taxon = r.get("taxon")
        cap = _TAXON_CAP.get(taxon, 3)
        if per_taxon.get(taxon, 0) >= cap:
            continue
        _fid = r.get("id")
        app = _appearance_for(
            r, bee_morph.get(_fid) if taxon == "bee"
            else lep_morph.get(_fid) if taxon == "lepidoptera" else None,
            lep_kind=lep_kind.get(_fid))
        if app is None:
            continue
        seed = _hash(r.get("id"), r.get("plant_id"))
        # Pick the least-loaded candidate plant (ties broken deterministically).
        pid = min(sorted(c["plants"]),
                  key=lambda q: (load.get(q, 0), (seed + q) % 7))
        load[pid] = load.get(pid, 0) + 1
        p = by_id[pid]
        canopy = max(0.3, float(p.get("canopy_m") or 0.5))
        ang = (seed % 360) * math.pi / 180.0
        # A ring INSIDE the crown, so an animal sits among the foliage it is
        # there to use. `canopy_m` is the full width, so the old `canopy * 0.55`
        # was 1.1x the crown RADIUS — always just outside the leaves — and its
        # flat 0.7 m floor put a bee that far from a 0.3 m aster. The k-th
        # animal on one plant still steps outward so they don't stack.
        k = load[pid] - 1
        rad = max(0.15, canopy * 0.30) + 0.35 * k
        on_foot = app.get("build") == "passerine"

        def _ph(pl):
            if on_foot and _drawn_height(pl) <= bird_body_plan.LOW_PLANT_M:
                return 0.0       # nothing in it to sit on: it stands there (V5.41)
            return _perch_height(app["kind"], _drawn_height(pl),
                                 r.get("relationship", ""))
        base_h = _ph(p)
        # Its round (V4.10, F323): the plantings that feed it now, in a
        # foraging order, each stop saying which plant it is and why.
        tie = {q: rel for q, (_rk, rel) in tied.get(_fid, {}).items()}
        visits = foraging_round(p, plants, tie, app["kind"] in _RANGING)
        route = [[q["x"], q["y"], round(_ph(q), 2)] for q in visits]
        route[0][2] = round(base_h, 2)
        stops = [_stop(q, tie) for q in visits]
        if on_foot and not all(w[2] for w in route):
            app["stands"] = True
        crit = {
            "kind": app["kind"],
            "x": round(p["x"] + math.cos(ang) * rad, 2),
            "y": round(p["y"] + math.sin(ang) * rad, 2),
            # Small per-animal height jitter separates same-plant, same-band
            # animals — but only DOWNWARD. A symmetric ±10% put a bee 1.03 m up
            # a 1.0 m cinquefoil, undoing the clamp _perch_height just applied;
            # there is room below a perch and never any above it.
            "h": round(base_h * (1.0 - ((seed >> 6) % 20) / 100.0), 2),
            "name": r.get("common_name", ""),
            "on": p.get("common_name", ""),
            # The anchor plant's id as well as its name: the 3D inspector draws
            # food-web threads from a clicked plant to the animals that use it,
            # and matching on a display name would tie two plantings of the same
            # species together (V2.29).
            "on_id": pid,
            "rel": r.get("relationship", ""),
            "seed": seed % 100000,
            "app": app,
            # How this species' wings actually move (V2.45). Real hertz from
            # published allometry, the bout structure they beat in, and whether
            # the beat is renderable at all — see src/flight_model.py. The
            # viewer had hardcoded per-taxon constants before this.
            "flight": _flight_for(r, bee_morph.get(_fid),
                                  lep_morph.get(_fid), bird_morph.get(_fid),
                                  lep_kind=lep_kind.get(_fid)),
            # How big it really is (V2.46). The viewer scales the built model
            # so this axis measures this many metres — so it no longer decides
            # how big an animal is from a constant chosen by eye.
            "size": _size_for(r, app, bee_morph.get(_fid),
                              lep_morph.get(_fid), bird_morph.get(_fid)),
            "route": route,
            # What each route point is: the plant, its name and what the
            # animal does there, or None for a point that is not a plant.
            "stops": stops,
            "_ax": p["x"], "_ay": p["y"],
        }
        # Where its body stands (V2.97): a hawk in a tall tree, a grouse on
        # the ground, a duck on the pond; an owl with no tree is not drawn.
        if taxon == "bird" and not bird_body_plan.place(
                crit, p, all_pl, scene,
                [by_id[q] for q in sorted(tied.get(_fid, {}), key=str)],
                _drawn_height, bird_tops,
                {q: rel for q, (_rk, rel) in tied.get(_fid, {}).items()}):
            continue
        if taxon == "mammal":
            mammal_forms.place(crit, p, visits, seed, scene,
                               [_stop(q, tie) for q in visits])
        creatures.append(crit)
        per_taxon[taxon] = per_taxon.get(taxon, 0) + 1
        if len(creatures) >= max_creatures:
            break

    bird_body_plan.share_the_water(creatures)
    _relax_spacing(creatures)
    for c in creatures:
        c.pop("_ax", None); c.pop("_ay", None); c.pop("_fixed", None); c.pop("_water", None)
    return creatures


def _relax_spacing(creatures: list, min_sep: float = 0.85, tries: int = 12) -> None:
    """Nudge overlapping creatures apart in the ground plane so a rich scene
    reads as individuals, not a blob. Each creature is pushed radially outward
    from its anchor plant until it clears its neighbours (deterministic)."""
    placed: list = []
    for c in creatures:
        if c.get("_fixed"):             # a bird's stance (bird_body_plan)
            placed.append((c["x"], c["y"])); continue
        ax, ay = c.get("_ax", c["x"]), c.get("_ay", c["y"])
        vx, vy = c["x"] - ax, c["y"] - ay
        r = math.hypot(vx, vy) or 0.01
        ux, uy = vx / r, vy / r
        step = 0
        while step < tries:
            clash = any((c["x"] - q[0]) ** 2 + (c["y"] - q[1]) ** 2 < min_sep ** 2
                        for q in placed)
            if not clash:
                break
            # Spiral out: grow the radius and rotate a little each try.
            step += 1
            r += 0.35
            ang = math.atan2(uy, ux) + step * 0.7
            c["x"] = round(ax + math.cos(ang) * r, 2)
            c["y"] = round(ay + math.sin(ang) * r, 2)
        placed.append((c["x"], c["y"]))
