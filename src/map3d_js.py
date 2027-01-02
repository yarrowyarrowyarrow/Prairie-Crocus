"""
map3d_js.py — Python→JS builders for the embedded map3d 3D view (V1.56).

Mirrors ``src/map_js.py``: every Python→JS call is built here with ``json.dumps``
so callers (``Map3DWidget``, hosting the built-in viewer ``html/scene3d.html``)
never format JavaScript by hand.

The 3D scene exposes ``window.permaSetSun(azimuthDeg, altitudeDeg)``, which
points a shadow-casting ``THREE.DirectionalLight`` — so the 3D shadows track
the *same* sun path as the 2D shade engine when we drive them from
``src/solar.py``. Angles follow the
project convention: azimuth degrees clockwise from north (0 = N, 90 = E,
180 = S, 270 = W); altitude degrees above the horizon.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Optional


def set_sun(azimuth_deg: float, altitude_deg: float) -> str:
    """JS to point the 3D scene's sun — and the shadows it casts — at a given
    azimuth (deg clockwise from north) and altitude (deg above the horizon).
    Guarded with ``&&`` so it is a no-op until the scene has registered the hook."""
    return ("window.permaSetSun && window.permaSetSun("
            f"{json.dumps(float(azimuth_deg))}, {json.dumps(float(altitude_deg))});")


def set_sun_for(lat: float, lng: float, when: datetime) -> Optional[str]:
    """Convenience: compute the sun position for ``lat``/``lng`` at local solar
    time ``when`` (reusing ``src/solar.sun_position``) and return the JS to apply
    it, or ``None`` when the sun is at/below the horizon (no meaningful shadow).

    ``when`` is a naive *local* solar datetime, matching ``shade.shade_grid_at`` —
    ``solar.sun_position`` expects UTC and re-derives local solar time from the
    longitude, so we shift by ``-lng/15`` here for consistency with the 2D engine."""
    from src.solar import sun_position
    sun = sun_position(lat, lng, when + timedelta(hours=-lng / 15.0))
    if sun.altitude <= 0:
        return None
    return set_sun(sun.azimuth, sun.altitude)


def parsed(text: str) -> str:
    """JS that reads JSON ``text``. The browser reads a park's four megabytes
    this way in an eighth of the time it takes over the same text as a literal
    (17 ms against 130, V4.86), and while it reads, the picture stands still."""
    return "JSON.parse('" + text.replace("\\", "\\\\").replace("'", "\\'") + "')"


#: What of a scene its hour decides (``scene_contract.light_at``), and how it
#: comes in (``scene3d_play_flow.how_shown``: the plants' growth, and the time
#: in which the one before melts into it): said with where it lies, for it was
#: written out at some other hour of its month.
LIGHT = ("sun", "is_night", "ease_growth", "soft")


def _scene_arg(scene: dict) -> str:
    """``scene`` as JS, all of it."""
    try:
        return parsed(json.dumps(scene or {}, allow_nan=False))
    except ValueError:                    # a number that JSON has no word for
        return json.dumps(scene)


def _noted(scene: dict, at: Optional[str], of: Optional[int]) -> str:
    """Where the page finds ``scene`` (V4.88, F397, ``html/scene3d/
    28j-named.js``): its address ``at`` (``web_assets.hold_text``), the light
    of the hour it is wanted at, and which it is: its yard's origin, the state
    of the design it is ``of``, its year and its month (the page may have it
    already, ``28k-kept.js``). Without an address, all of it."""
    if not at:
        return _scene_arg(scene)
    return json.dumps({"fetch": at, "of": of, **{k: scene.get(k) for k in ("year", "month", "origin")},
                       **{k: scene[k] for k in LIGHT if k in scene}})


def set_scene(scene: dict) -> str:
    """JS to (re)build the whole 3D scene from a Scene JSON dict
    (``src.scene_contract.build_scene`` output: terrain, buildings, plants,
    boundary, structures, sun — all in local metres). Guarded with ``&&``
    so it's a no-op until the viewer registers ``window.permaSetScene``."""
    return ("window.permaSetScene && window.permaSetScene("
            f"{_scene_arg(scene)});")


def offer_scene(scene: dict, at: Optional[str] = None, of: Optional[int] = None) -> str:
    """JS to hand the viewer the scene the sliders ask for (V4.86, F396,
    ``html/scene3d/28h-quick.js``), or to say where it lies (:func:`_noted`):
    built as :func:`set_scene`'s is, by the next frame that can show it,
    unless a newer one takes its place first. A view, a walk or the animals
    sent after it wait for it. A caller that reads the scene back or places a
    camera in it at once wants :func:`set_scene`. Guarded with ``&&``."""
    return ("window.permaOfferScene && window.permaOfferScene("
            f"{_noted(scene, at, of)});")


def move_light(light: dict) -> str:
    """JS to move the light to another hour of the scene that stands, or of
    the one on its way (V4.86, F396, ``html/scene3d/28h-quick.js``): ``light``
    is ``scene_contract.light_at``'s. Guarded with ``&&``."""
    return f"window.permaMoveLight && window.permaMoveLight({json.dumps(light)});"


def foresee_scene(scene: dict, at: Optional[str] = None, of: Optional[int] = None) -> str:
    """JS to hand the viewer a scene that a slider could ask for next, or to
    say where it lies (V4.86, F396, ``html/scene3d/28g-ahead.js``): it is made
    ready while nobody is asking for anything, and nothing of it is shown.
    Guarded with ``&&``."""
    return ("window.permaForesee && window.permaForesee("
            f"{_noted(scene, at, of)});")


def set_unseen(on: bool) -> str:
    """JS to say that nobody sees the page (V4.88, F397,
    ``src/scene3d_early_flow.py``): it goes on making what it is given, and
    leaves more of the computer to the map. And that somebody does: what is on
    its way is waited for from then on."""
    return f"window.permaUnseen && window.permaUnseen({'true' if on else 'false'});"


def set_camera_preset(name: str) -> str:
    """JS placing the camera at a named preset (V2.33, F69).

    'overview' | 'orbit' | 'walk' | 'sidewalk': the docent's own cameras, and
    the neighbour's-eye view (F77). Before / after asks for one; and for 'here'
    before it, which keeps the place the view is at, and 'back' after, which
    gives it back (V5.13, F485)."""
    return ("window.permaSetCameraPreset && window.permaSetCameraPreset("
            f"{json.dumps(str(name))});")


def _eased(ease: bool) -> str:
    """The trailing argument that asks the viewer to move the camera there
    over half a second instead of cutting (V3.99, F309,
    ``html/scene3d/29-camera.js``). Only a person's click asks: a still, a
    page of stills or a probe places the camera and reads it at once."""
    return ", true" if ease else ""


def show_view(name: str, ease: bool = False) -> str:
    """JS placing the camera at one of the window's named viewpoints (V3.44,
    ``html/scene3d/27-views.js``): ``'street'`` | ``'house'`` | ``'above'``
    (``src.scene3d_stops.VIEWS``) or ``'whole'``. Where each stands is in the
    scene (``views``, ``focus``); a view the scene cannot give shows the whole
    yard. ``ease``: move there rather than cut (V3.99).
    Guarded with ``&&``."""
    return ("window.permaShowView && window.permaShowView("
            f"{json.dumps(str(name))}{_eased(ease)});")


def look_at_plant(target: dict, ease: bool = False) -> str:
    """JS sending the camera to one plant and opening its card (V4.22, the
    plant chosen on the map; ``src/scene3d_chosen.py``). ``target`` is
    ``{plant_id, x, y, h}`` in scene metres. Guarded with ``&&``."""
    return ("window.permaLookAtPlant && window.permaLookAtPlant("
            f"{json.dumps(target or {})}{_eased(ease)});")


def reset_view(ease: bool = False) -> str:
    """JS for Reset view: the whole yard, or the walker or the flyer back at
    their start (``html/scene3d/06-fly.js``). Driven raw by the sprite gallery
    as well. ``ease``: move there rather than cut (V3.99)."""
    return ("window.permaResetView && window.permaResetView("
            f"{'true' if ease else ''});")


def snapshot(px: int = 320, *, height: int = 0, pixel_ratio: int = 0,
             mime: str = "", quality: float = 0.0) -> str:
    """JS to render the CURRENT scene from the CURRENT camera into a ``px``-square
    frame and return a JPEG data URL.

    Drives the sprite gallery's contact sheet: push a specimen, snapshot it,
    repeat. Every thumbnail is drawn by the real viewer, so the sheet can never
    drift from what the app renders — which is the whole point of looking at
    them side by side. Guarded with ``&&`` so it's a no-op (undefined → ``''``
    via the caller) until the viewer registers ``permaSnapshot``."""
    opts = {"width": int(px), "height": int(height or px)}
    if pixel_ratio:
        # The drawing buffer is width x pixelRatio. Without this the capture's
        # real resolution depends on the display the app happens to be on,
        # which is why a print still asks for it explicitly (F69).
        opts["pixelRatio"] = int(pixel_ratio)
    if mime:
        opts["mime"] = str(mime)
    if quality:
        opts["quality"] = float(quality)
    return ("(window.permaSnapshot ? window.permaSnapshot("
            f"{json.dumps(opts)}) : '');")


def models_ready() -> str:
    """JS asking whether the baked GLB archetypes have finished loading.

    The contact sheet waits on this: models load asynchronously and rebuild the
    scene when they land, so thumbnails taken too early would be a sheet of the
    procedural *fallback* geometry presented as the finished article."""
    return "(window.permaModelsReady ? window.permaModelsReady() : true);"


def set_plants(records: list) -> str:
    """JS to (re)populate the 3D scene with placed plants. ``records`` are the
    per-plant 3D-state dicts from ``src.scene3d.placed_plants_3d_state`` (lat /
    lng / height_m / canopy_m / scale_factor / presence_opacity / plant_type /
    plant_id). Guarded with ``&&`` so it's a no-op until the scene registers the
    ``window.permaSetPlants`` hook."""
    return ("window.permaSetPlants && window.permaSetPlants("
            f"{json.dumps(records or [])});")


def set_bee_mode(on: bool, ease: bool = False) -> str:
    """JS to enter/leave the "fly as a bee" first-person mode in the built-in
    viewer (F37 increment 2). When on, OrbitControls is disabled and a low fly
    camera + bee-vision overlay take over; when off, the orbit view is restored
    (``ease``: as a move, V3.99).
    Guarded with ``&&`` so it's a no-op until the viewer registers the hook."""
    return ("window.permaSetBeeMode && window.permaSetBeeMode("
            f"{json.dumps(bool(on))}{_eased(ease)});")


def set_bee_targets(plant_ids: list, bee_label: str = "",
                    kind: str = "bee", host_ids: list = None,
                    appearance: dict = None, feeds: bool = True) -> str:
    """JS to mark the plants a chosen pollinator uses, so the fly-through floats
    a glowing nectar beacon over each one (F37 increment 2; lepidoptera V2.12).

    ``plant_ids`` are the ADULT nectar plants (DB ids from
    ``bee_habitat.target_plant_ids_for_bee`` / ``lep_habitat.nectar_plant_ids_for_lep``);
    the viewer shows a beacon only for those present AND in bloom for the scene
    month. ``bee_label`` is the creature's display name for the HUD. ``kind`` is
    ``'bee'`` | ``'butterfly'`` | ``'moth'`` and selects the flying avatar.
    ``host_ids`` are larval-host plant ids (butterflies/moths) shown as
    "caterpillar nursery" markers — present-gated, not bloom-gated, and never
    collectable. ``appearance`` is the flown creature's look spec (from
    ``scene_wildlife.appearance_for_fauna``) so the avatar matches the species —
    a green sweat bee ≠ a bumble bee. ``feeds`` is False only for an adult that
    is known not to feed (``lep_habitat.never_feeds``): with no nectar plant the
    hint says that of it, and of any other that no flower is on record (V5.30).
    Guarded with ``&&``."""
    ids = [int(p) for p in (plant_ids or [])]
    hosts = [int(p) for p in (host_ids or [])]
    return ("window.permaSetBeeTargets && window.permaSetBeeTargets("
            f"{json.dumps(ids)}, {json.dumps(str(bee_label or ''))}, "
            f"{json.dumps(str(kind or 'bee'))}, {json.dumps(hosts)}, "
            f"{json.dumps(appearance or None)}, {json.dumps(bool(feeds))});")


def set_bee_lights(which: str) -> str:
    """JS for which of the flown insect's flowers are lit (V5.27, F565):
    ``"all"`` of them, ``"one"`` of each kind, or ``"none"``. What it can
    drink from does not change. Guarded with ``&&``."""
    which = which if which in ("one", "none") else "all"
    return ("window.permaSetBeeLights && window.permaSetBeeLights("
            f"{json.dumps(which)});")


def set_wildlife(creatures: list, summary: dict = None) -> str:
    """JS to populate the scene with ambient wildlife — the animals the design's
    plants support, each on/near a plant it uses, with a per-species appearance
    spec (V2.12). ``creatures`` is ``src.scene_wildlife.wildlife_for_scene``
    output. ``summary`` is an optional ``{taxon: distinct-species-count}`` of the
    design's total wildlife support (from the Habitat Value Score), shown as the
    "who lives here" roster headline (V2.13). Shown in the orbit + walk views
    (hidden while flying as one creature). Guarded with ``&&``."""
    return ("window.permaSetWildlife && window.permaSetWildlife("
            f"{json.dumps(creatures or [])}, {json.dumps(summary or None)});")


def set_insects(on: bool) -> str:
    """JS to draw the insects or leave them out (V5.22, F535): bees,
    butterflies, moths, flies and beetles; the birds and the other animals
    stay. Guarded with ``&&``."""
    return ("window.permaSetInsects && window.permaSetInsects("
            f"{json.dumps(bool(on))});")


def set_garden(block: dict) -> str:
    """JS to hand the viewer *In this garden*'s month (V4.06, F321):
    ``src.garden_list.build`` output, pushed with each scene. Guarded with
    ``&&`` so it's a no-op until the viewer registers
    ``window.permaSetGarden`` (``html/scene3d/28b-garden.js``)."""
    return ("window.permaSetGarden && window.permaSetGarden("
            f"{json.dumps(block or {})});")


def show_garden(on: bool) -> str:
    """JS to open or close *In this garden*'s drawer (the 🌼 button in row 1,
    V4.06). Guarded with ``&&``."""
    return ("window.permaShowGarden && window.permaShowGarden("
            f"{json.dumps(bool(on))});")


def set_journal(block: dict) -> str:
    """JS to hand the viewer the field journal (V4.13, F329):
    ``src.field_journal.build`` output. Guarded with ``&&`` so it's a no-op
    until the viewer registers ``window.permaSetJournal``
    (``html/scene3d/28d-journal.js``)."""
    return ("window.permaSetJournal && window.permaSetJournal("
            f"{json.dumps(block or {})});")


def show_journal(on: bool) -> str:
    """JS to open or close the field journal (the Walk door's 📓, V4.13).
    Guarded with ``&&``."""
    return ("window.permaShowJournal && window.permaShowJournal("
            f"{json.dumps(bool(on))});")


def set_water(items: list) -> str:
    """JS to hand the viewer each downspout's water (V4.15, F330):
    ``src.scene_water.for_scene`` output. Guarded with ``&&`` until the viewer
    registers ``window.permaSetWater`` (``html/scene3d/28e-rain.js``)."""
    return ("window.permaSetWater && window.permaSetWater("
            f"{json.dumps(items or [])});")


def show_rain(on: bool) -> str:
    """JS to start (or stop) the rain moment (Look's 🌧, V4.15). Guarded."""
    return ("window.permaRain && window.permaRain("
            f"{json.dumps(bool(on))});")


def show_creature(name: str, plant_ids: list) -> str:
    """JS for the Fly door's ✨ *Show its plants* (V4.06, YD17): the
    creature's card opens and every plant of ``plant_ids`` standing in the
    scene is lit on the ground, with no labels. Guarded with ``&&``."""
    payload = {"name": str(name or ""),
               "plant_ids": [int(p) for p in plant_ids or []]}
    return ("window.permaShowCreature && window.permaShowCreature("
            f"{json.dumps(payload)});")


def set_dossier(dossier: dict, at: Optional[str] = None) -> str:
    """JS to hand the viewer the learning content behind a click (V2.29) —
    ``src.scene_dossier.build_dossier`` output, ``{plants: {...}, fauna: {...}}``.

    Pushed alongside each scene so a click needs no round trip: the 3D bridge is
    one-directional (no QWebChannel), and shipping the card's content with the
    geometry is what lets the inspector work in walk / fly / bee modes too.
    Guarded with ``&&`` so it's a no-op until the viewer registers
    ``window.permaSetDossier``. ``at`` is where the page finds the same,
    written out already (two megabytes for the example park, V4.88)."""
    return ("window.permaSetDossier && window.permaSetDossier("
            f"{json.dumps({'fetch': at} if at else dossier or {})});")


def set_wildlife_labels(on: bool) -> str:
    """JS to toggle the "who lives here" roster + always-on name labels over the
    ambient wildlife (V2.13) — identify the scene without hovering. Guarded with
    ``&&`` so it's a no-op until the viewer registers ``permaSetWildlifeLabels``."""
    return ("window.permaSetWildlifeLabels && window.permaSetWildlifeLabels("
            f"{json.dumps(bool(on))});")


def set_cinematic(on: bool) -> str:
    """JS to toggle the hands-free cinematic flyover (V2.13): a slow auto-orbit
    with letterbox bars while the host advances the growth year / season / time
    of day. Guarded with ``&&`` so it's a no-op until the viewer registers
    ``window.permaSetCinematic``."""
    return ("window.permaSetCinematic && window.permaSetCinematic("
            f"{json.dumps(bool(on))});")


def set_play(says: Optional[dict]) -> str:
    """JS to say what is played through in the picture (V5.43, F284,
    ``html/scene3d/28ea-play.js``): ``scene3d_play_flow.Play.says``, or
    ``None`` when nothing is. Guarded with ``&&``."""
    return f"window.permaSetPlay && window.permaSetPlay({json.dumps(says)});"


def set_cinematic_caption(big: str, sub: str = "") -> str:
    """JS to set the flyover's lower-third caption for the current beat
    (e.g. big='Year 5', sub='the canopy fills in'). Guarded with ``&&``."""
    return ("window.permaSetCinematicCaption && window.permaSetCinematicCaption("
            f"{json.dumps(str(big or ''))}, {json.dumps(str(sub or ''))});")


def next_caption(year: int, month: int, big: str, sub: str = "") -> str:
    """JS for the words of the beat whose picture is on its way: the viewer puts
    them up in the frame that first shows that year and month (V5.13, F482)."""
    return ("window.permaCineNext && window.permaCineNext("
            f"{int(year)}, {int(month)}, {json.dumps(str(big or ''))}, "
            f"{json.dumps(str(sub or ''))});")


def set_walk_mode(on: bool, ease: bool = False) -> str:
    """JS to enter/leave the third-person "walk the garden" mode (V2.12): a
    walking human avatar with a follow camera, strolling among the ambient
    wildlife; leaving returns to the overview (``ease``: as a move, V3.99).
    Guarded with ``&&`` so it's a no-op until the viewer registers
    ``window.permaSetWalkMode``."""
    return ("window.permaSetWalkMode && window.permaSetWalkMode("
            f"{json.dumps(bool(on))}{_eased(ease)});")


def set_bee_tour(on: bool) -> str:
    """JS to toggle the seasonal nectar tour in the fly-through (V2.12): the
    flyer auto-hops flower to flower, and the host advances the scene month
    underneath it so blooms come and go across the year. Guarded with ``&&`` so
    it's a no-op until the viewer registers ``window.permaSetBeeTour``."""
    return ("window.permaSetBeeTour && window.permaSetBeeTour("
            f"{json.dumps(bool(on))});")


def set_tour_plan(plan: dict) -> str:
    """JS to give the fly view's tour its months and, for each, the plants
    that would flower for the creature (V4.01, F319, ``src.scene3d_tour.plan``):
    ``{"months": [m…], "would": {month: [names]}}``, and since V4.09 (F335)
    ``would_ids``, each name's plant id for *Plant one*. Guarded with ``&&``
    so it's a no-op until the viewer registers ``window.permaSetTourPlan``."""
    p = plan or {}
    clean = {"months": [int(m) for m in p.get("months") or []],
             "would": {str(int(m)): [str(n) for n in names]
                       for m, names in (p.get("would") or {}).items()},
             "would_ids": {str(int(m)): [int(i) for i in ids]
                           for m, ids in (p.get("would_ids") or {}).items()},
             "recorded": bool(p.get("recorded", True))}
    return ("window.permaSetTourPlan && window.permaSetTourPlan("
            f"{json.dumps(clean)});")


def say(text: str) -> str:
    """JS to show a line in the 3D window for a few seconds, where the mode's
    hint is (V4.01, F318): a catch, a miss, a planting. Guarded with ``&&`` so
    it's a no-op until the viewer registers ``window.permaSay``; the text is
    JSON-encoded and the viewer escapes it, so a name cannot become markup."""
    return f"window.permaSay && window.permaSay({json.dumps(str(text or ''))});"


def set_door(name: str) -> str:
    """JS to tell the viewer which of the 3D window's doors is open (V4.03,
    F327): ``look``, ``walk`` or ``fly``. Esc in the picture goes back to
    Look from the other two. Guarded with ``&&`` so it's a no-op until the
    viewer registers ``window.permaSetDoor``."""
    door = name if name in ("look", "walk", "fly") else "look"
    return f"window.permaSetDoor && window.permaSetDoor({json.dumps(door)});"


def set_quality(level: int) -> str:
    """JS to set the viewer's geometry detail (0 Stylised · 1 Balanced · 2 Lifelike). The
    yard is made in it beside the picture that stands, and takes its place when it is
    there (V4.90, ``28l-detail.js``); with nothing standing yet, what comes is made in it
    from the start. Guarded with ``&&`` so it's a no-op until the scene registers
    ``window.permaOfferQuality``."""
    return ("window.permaOfferQuality && window.permaOfferQuality("
            f"{int(level)});")


def set_edit_mode(mode: str, pick: dict = None) -> str:
    """JS to put the trowel in the user's hand (V2.43, ``16-editing.js``).

    ``mode`` is ``'plant'``, ``'pull'`` or ``''`` (off); ``pick`` is the
    ``{plant_id, common_name}`` on the trowel, needed only for ``'plant'``.
    Guarded with ``&&`` so it's a no-op until the viewer registers
    ``window.permaSetEditMode``.
    """
    return ("window.permaSetEditMode && window.permaSetEditMode("
            f"{json.dumps(str(mode or ''))}, {json.dumps(pick or None)});")
