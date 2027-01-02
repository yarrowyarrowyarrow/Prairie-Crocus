"""
scene3d_edit_flow.py — planting and pulling in the *design*, from inside it
(V2.46).

Design principle P11 (the body and the site know things the screen does not)
and P13 (a native planting has to be loved to survive) — see
docs/DESIGN_PHILOSOPHY.md.

    Author's report: *"I want the 3D view and the tour a reference ecosystem to
    have the same functionality. I want to be able to plant a plant or remove
    one, to catch a bug in a net the guy holds, to make it more like a game."*

V2.43 gave the *reference* windows a trowel; the 3D preview of your own design —
the one you actually spend time in — stayed read-only. The viewer never needed
changing for this: ``html/scene3d/16-editing.js`` reports a point in scene
metres and knows nothing about which window it is in. What was missing was a
Python side for the design, and the difference from the sandbox is the whole
reason this is a separate module rather than a second caller of
:mod:`src.reference_edit_flow`:

============  ==========================  ==============================
              reference sandbox           the design
============  ==========================  ==============================
state         a throwaway sandbox file    the user's real project
undo          none                        MainWindow's undo stack
other views   just the 3D window          the 2D map, the plant panel,
                                          the planning panel, the score
saving        ``save_sandbox`` each edit  the project's own dirty flag
============  ==========================  ==============================

So every verb here goes through **the same path a map click takes** —
``ProjectStore`` for the write, ``_push_undo`` before it, and the panel/map
re-syncs after — rather than a second, quieter way to modify a design. A plant
you put in from the 3D view is undoable, appears on the map, counts toward the
Habitat Value Score, and is saved with everything else, because it is not a
different kind of plant.

**Ordering note**, same as the sandbox: these run as the *completion callbacks*
of the viewer's edit animations (``html/scene3d/17-anim.js``), so by the time
Python is told, the animation has finished and a rebuild is safe.
"""

from __future__ import annotations

from typing import Optional

#: What to say when a swing finds nothing at all (V2.46c). The viewer says
#: more in its own window since V4.01 (F318): which insect is nearest, and
#: which way (``netMissText``, html/scene3d/20-walker.js).
MISS_HINT = (
    "No insect within 5 m. Walk toward one until a ring appears round it, "
    "then swing.")

#: The three verbs, and the attribute each button hangs off ``win``.
_TOOLS = (
    ("plant", "_plant_btn", "🌱 Plant",
     "Click the ground to put in the plant chosen in the Plants panel, "
     "at the year on the slider, so it grows in from nursery stock."),
    ("pull", "_pull_btn", "✖ Remove",
     "Click a plant to take it out, and see what loses support."),
    ("net", "_net_btn", "🥅 Net",
     "Walk within 5 m of an insect until a ring appears round it, then "
     "click anywhere to swing. Kept in your 📓 field journal, then released: "
     "caught counts for more than seen."),
)


#: The Walk door's first tool, the one on when no verb is (V4.03).
LOOK_CLOSER = (
    "🔍 Look closer",
    "Click a plant or an animal to read about it: what it is, what it is "
    "recorded as food for and what it is recorded eating")


def build_walk_tools(win) -> list:
    """The Walk door's tools (V4.03, F327): *Look closer*, then the three
    verbs, as one choice, and the line that says what the chosen one does.

    Built here rather than in the window for the reason every flow module
    exists: one file owns this whole feature — the buttons, the mode, the
    bridge and the handlers. Until V4.03 they were Advanced tools' *Edit:*
    row, and clicking the active verb again was the way back to looking; now
    *Look closer* is that way, and it is on whenever no verb is.
    """
    from PyQt6.QtWidgets import QButtonGroup, QLabel, QPushButton

    group = QButtonGroup(win)
    group.setExclusive(True)
    look = QPushButton(LOOK_CLOSER[0])
    look.setCheckable(True)
    look.setToolTip(LOOK_CLOSER[1])
    look.clicked.connect(lambda _c=False: clear_mode(win))
    group.addButton(look)
    win._look_btn = look
    widgets = [look]
    for mode, attr, text, tip in _TOOLS:
        btn = QPushButton(text)
        btn.setCheckable(True)
        btn.setToolTip(tip)
        btn.clicked.connect(lambda _c=False, m=mode: set_mode(win, m))
        group.addButton(btn)
        setattr(win, attr, btn)
        widgets.append(btn)
    look.setChecked(True)
    win._edit_hint = QLabel("")
    win._edit_hint.setStyleSheet("color: #cfe8d2; font-size: 12px;")
    return widgets


def set_walking(win, on: bool) -> None:
    """Leaving the walk puts every verb down (V4.03).

    V2.46d showed the net only while the walker was out there to hold it, and
    kept Plant and Remove in the overview, reasoning that clicking the ground
    from above is a good way to place a plant. Since V4.03 all three are the
    Walk door's (the owner's YD12: *"walking as a person (this can include the
    planting/removing plants, catching creatures…)"*), so their row shows only
    while walking, and a trowel left out would plant on the next click in
    Look: leaving the walk clears it.
    """
    if not on:
        clear_mode(win)


def set_mode(win, mode: str) -> None:
    """Turn one verb on and the other two off.

    Since V4.03 the verbs and *Look closer* are one ``QButtonGroup``, so
    clicking the active verb leaves it on and *Look closer* is the way back to
    looking. A window without the group (a test's stand-in) still clears a
    verb whose button is off.
    """
    want = mode if getattr(win, _button_attr(mode)).isChecked() else ""
    if not want and getattr(win, "_look_btn", None) is not None:
        win._look_btn.setChecked(True)
    for m, attr, _t, _tip in _TOOLS:
        getattr(win, attr).setChecked(m == want)
    hint = ""
    if want == "plant":
        hint = _plant_hint(win)
    elif want == "pull":
        hint = "Click a plant to remove it."
    elif want == "net":
        hint = "Walk up to a creature until a ring appears, then swing."
    pick = win._current_plant_pick() if want == "plant" else None
    if want:
        from src import scene3d_play_flow                    # noqa: PLC0415
        scene3d_play_flow.rest(win)   # nobody can aim at a year that goes by
    win.viewer.set_edit_mode(want, pick)
    _hint(win, hint)        # after it: the mode's own words take the same place


def _hint(win, words: str) -> None:
    """What the chosen tool does, in the line beside the tools. Beside the map
    there is no room for one, and the picture says it (F518, V5.20): the row
    had been measured while the line was empty, and its words then squeezed
    the tools until theirs were cut."""
    win._edit_hint.setText(words)
    doors = getattr(win, "doors", None)
    if doors is None:
        return
    doors.fit()
    if words and not doors.has_room_for(win._edit_hint):
        _say(win, words)


def _plant_hint(win) -> str:
    """What the trowel plants, and when: the slider's year is the year it goes
    in (V2.44), and since V3.44 the window opens on the fifth summer."""
    pick = win._current_plant_pick()
    if not pick:
        return "Choose a plant in the Plants panel first."
    from src.scene3d_stops import when_words
    year = int(win._year.value())
    when = f" in the {when_words(year).lower()}" if year > 0 else ""
    return f"Planting {pick['common_name']}{when}."


def refresh_hint(win) -> None:
    """The year moved while the trowel was out: say when it plants now."""
    btn = getattr(win, "_plant_btn", None)
    if btn is not None and btn.isChecked():
        _hint(win, _plant_hint(win))


def clear_mode(win) -> None:
    """Put every verb down and *Look closer* up (V3.44; V4.03): the walk is
    being left, and a trowel left out would plant on the next click."""
    # A plant Plant one put on the trowel goes down with it (V4.09, F335).
    win._trowel_pick = None
    look = getattr(win, "_look_btn", None)
    if look is not None:
        look.setChecked(True)         # the group puts the verbs down
    for _m, attr, _t, _tip in _TOOLS:
        btn = getattr(win, attr, None)
        if btn is not None and btn.isChecked():
            btn.setChecked(False)
    if getattr(win, "_edit_hint", None) is not None:
        _hint(win, "")
    win.viewer.set_edit_mode("", None)


def _button_attr(mode: str) -> str:
    return next(a for m, a, _t, _tip in _TOOLS if m == mode)


def connect_bridge(win) -> bool:
    """Wire the viewer's JS→Python channel. False when there is none.

    ``Map3DWidget`` always has one; a viewer without one (a test's stand-in)
    leaves editing off rather than raising — the right failure, because the
    window still previews the design, which is what it did before V2.46.
    """
    bridge = getattr(win.viewer, "bridge", None)
    if bridge is None:
        for _m, attr, _t, _tip in _TOOLS:
            btn = getattr(win, attr, None)
            if btn is not None:
                btn.setEnabled(False)
                btn.setToolTip("Editing needs the built-in 3D viewer.")
        return False
    bridge.plant_requested.connect(
        lambda x, y, pid, nm: on_plant_requested(win, x, y, pid, nm))
    bridge.pull_requested.connect(
        lambda x, y: on_pull_requested(win, x, y))
    bridge.species_inspected.connect(
        lambda kind, key: on_inspected(win, kind, key))
    bridge.species_caught.connect(lambda name: on_caught(win, name))
    bridge.out_of_reach.connect(lambda name: on_out_of_reach(win, name))
    bridge.plant_chosen.connect(lambda pid: on_plant_chosen(win, pid))
    return True


def on_plant_chosen(win, plant_id: int, *, get_plant=None) -> bool:
    """*Plant one* beside a native that would feed a creature in a month
    with nothing here for it (V4.09, F335; the drawer and the tour's empty
    month): that plant on the trowel, and the window in Walk with 🌱 Plant
    on, since the trowel is the Walk door's (V4.03). It stays on the trowel
    until the trowel goes down (:func:`clear_mode`), then the Plants panel's
    choice is the trowel's again.

    Only a native by the design's rule is put there, whatever the page
    sends: the page offers nothing else, and the window does not take its
    word for it. False when nothing changed."""
    if get_plant is None:
        from src.db.plants import get_plant                 # noqa: PLC0415
    try:
        pid = int(plant_id)
        row = get_plant(pid) or {}
    except (TypeError, ValueError):
        return False
    name = (row.get("common_name") or "").strip()
    if not row or not name:
        return False
    from src import design_native                            # noqa: PLC0415
    if not design_native.rule(win._site_config())(row):
        _say(win, f"{name} is not {design_native.words(win._site_config())}, "
                  f"so it is not offered here.")
        return False
    from src import scene3d_doors_flow                       # noqa: PLC0415
    from src.scene3d_doors import WALK                       # noqa: PLC0415
    scene3d_doors_flow.enter(win, WALK)
    win._trowel_pick = {"plant_id": pid, "common_name": name}
    win._plant_btn.setChecked(True)
    set_mode(win, "plant")
    _say(win, f"Click the ground to plant {name}.")
    return True


def on_out_of_reach(win, name: str):
    """A swing that caught nothing. Always says something.

    An empty ``name`` means "nothing was in reach at all" rather than "that
    particular animal was too far" — the viewer sends both, because a click
    that silently does nothing is indistinguishable from a broken button, and
    that was half of *"catching the bugs is impossible"*.
    """
    # The viewer has said it already, in its own window and with more to say
    # (which insect is nearest, and which way): this is the main window's copy.
    _say(win, f"{name} is out of reach. Walk closer and swing again."
         if name else MISS_HINT, in_view=False)


def scene_center(win) -> Optional[tuple]:
    """The (lat, lng) the viewer's scene metres are measured from.

    Both 3D windows stash ``build_scene``'s origin as ``_last_origin`` on
    every push. The wild landscapes' went by the place it was opened with until
    V5.13 (F515): a plant went down beside the spot that was pressed, and on
    another day 5.5 km from it. Without one there is no way to turn a click
    into a place, and every verb below declines rather than guessing.
    """
    o = getattr(win, "_last_origin", None) or {}
    try:
        return (float(o["lat"]), float(o["lng"]))
    except (KeyError, TypeError, ValueError):
        return None


def _say(win, text: str, *, in_view: bool = True) -> None:
    """Put a line where the user is looking: in the 3D window, where the
    mode's hint is (V4.01, F318), and in the main window's status bar, the
    surface every other design edit reports through.

    Until V4.01 it went only to the status bar, behind the 3D window, so a
    catch, a miss or a planting said nothing anyone could see: *"Not catching
    anything feelings bad and like something is broken."*
    """
    if in_view:
        try:
            win.viewer.say(text)
        except Exception:      # noqa: BLE001
            pass
    try:
        win._main.statusBar().showMessage(text, 6000)
    except Exception:      # noqa: BLE001
        pass


def on_plant_requested(win, x: float, y: float,
                       plant_id: int, common_name: str):
    """Place the picked species at a point given in scene-local metres."""
    from src.project_store import store_for
    # `offset_latlng` and `plant_consequence` are Qt-free and window-agnostic —
    # reference_edit owns the metres↔degrees maths for both windows so the
    # sandbox and the design cannot disagree about where a click landed.
    from src.reference_edit import offset_latlng, plant_consequence

    center = scene_center(win)
    pick = win._current_plant_pick()
    pid = int(plant_id or 0) or int((pick or {}).get("plant_id") or 0)
    if center is None or not pid:
        _say(win, "Choose a plant in the Plants panel first.")
        return
    name = common_name or (pick or {}).get("common_name") or "plant"
    lat, lng = offset_latlng(center[0], center[1], float(x), float(y))

    main = win._main
    import src.project as project_io
    group_id = project_io.new_placement_group_id()
    # Undo BEFORE the write, exactly as map_events._on_plant_placed does — the
    # snapshot has to be of the state the user would be returned to.
    main._push_undo({
        "action": "place_plant",
        "plant_id": pid, "common_name": name,
        "lat": lat, "lng": lng,
        "placement_group_id": group_id,
    })
    record = store_for(main).add_plant(
        pid, name, lat, lng, placement_group_id=group_id,
        # The year on the slider is when this went in the ground, so it grows
        # from nursery stock rather than appearing as mature as its neighbours
        # (V2.44, src/scene3d.first_summer).
        planted_year=int(win._year.value()))
    _resync(win, main)
    _say(win, plant_consequence(record))
    _record_seen_plant(pid)


def on_pull_requested(win, x: float, y: float):
    """Remove the plant nearest a point given in scene-local metres."""
    from src.project_store import ProjectStore, store_for
    from src.reference_edit import nearest_plant, pull_consequence

    center = scene_center(win)
    if center is None:
        return
    main = win._main
    target = nearest_plant(main._project, center, float(x), float(y))
    if target is None:
        _say(win, "Nothing there to remove. Click closer to a plant.")
        return
    # The verdict is computed BEFORE the removal: pull_plant_impact simulates
    # the pull itself and returns nothing for a plant already gone.
    line = pull_consequence(ProjectStore(main._project).placed_plants,
                            target["plant_id"])
    # A *snapshot* checkpoint, not a `_push_undo` entry: `_do_undo` dispatches
    # on `entry["action"]` through a registered handler table, and a removal has
    # no per-action handler — it reverses through the generic before/after
    # snapshot the `@undoable` decorator uses for exactly this case. Pushing a
    # made-up action name would have looked right and undone nothing.
    with _checkpoint(main, "remove plant"):
        removed = store_for(main).remove_plant(
            int(target["plant_id"]), float(target["lat"]),
            float(target["lng"]), feature_id=target.get("feature_id", ""),
            newest_first=True)
    if removed is None:
        return
    try:
        main.plant_panel.on_plant_removed(int(target["plant_id"]))
    except Exception:      # noqa: BLE001
        pass
    _resync(win, main)
    _say(win, line or f"Removed {target.get('common_name', 'it')}.")


def on_inspected(win, kind: str, key: str):
    """Clicking a creature or a plant in the design discovers it too.

    The ledger is keyed by *scientific name*, never by id — ids are not stable
    across a reseed and a ledger of them would silently re-point on upgrade.
    """
    try:
        from src.db import progress
    except Exception:      # noqa: BLE001
        return
    if kind == "fauna":
        progress.record_seen(progress.FAUNA, key,
                             how=progress.HOW_INSPECTED, where="design")
        _journal(win)
        return
    try:
        _record_seen_plant(int(key), how=progress.HOW_INSPECTED)
    except (TypeError, ValueError):
        pass


def on_caught(win, name: str):
    """A creature was netted in your own yard. Recorded, then released."""
    try:
        from src.db import progress
        fresh = progress.record_seen(progress.FAUNA, name,
                                     how=progress.HOW_CAUGHT, where="design")
    except Exception:      # noqa: BLE001
        return
    _journal(win)
    _say(win, f"Caught {name}: new in your 📓 field journal! Released."
         if fresh else f"Caught {name} and let it go.")


def _journal(win) -> None:
    """The open field journal shows what was just written (V4.13)."""
    from src import scene3d_journal_flow
    scene3d_journal_flow.refresh(win)


# ── Shared tail ──────────────────────────────────────────────────────────────


def _checkpoint(main, label: str):
    """``main._persistence.checkpoint(label)``, or a no-op when there is no
    persistence controller (the bare-fake-main pattern the controller tests
    use). Same degradation as ``controllers.undo_support.undoable``."""
    from contextlib import nullcontext
    persistence = getattr(main, "_persistence", None)
    return persistence.checkpoint(label) if persistence is not None \
        else nullcontext()


def _resync(win, main) -> None:
    """Everything that has to agree with the project after an edit.

    The 2D map is redrawn from the project rather than patched, because the
    edit did not come from the map and there is no marker to reconcile — the
    same call the split-view controller makes.
    """
    try:
        main._persistence.render_project_to_map()
    except Exception:      # noqa: BLE001
        pass
    for call in (lambda: main._mark_modified(),
                 lambda: main._sync_planning_panel()):
        try:
            call()
        except Exception:      # noqa: BLE001
            pass
    try:
        # Asked for already: the rebuild the edit queued would be a second one.
        from src import follow_design, scene3d_make_flow
        scene3d_make_flow.changed(win)
        follow_design.settled(win)
    except Exception:      # noqa: BLE001
        pass


def _record_seen_plant(plant_id: int, how: str = "") -> None:
    try:
        from src.db import progress
        from src.db.plants import get_plant
        name = (get_plant(int(plant_id)) or {}).get("scientific_name") or ""
        if name:
            progress.record_seen(progress.PLANT, name,
                                 how=how or progress.HOW_PLANTED,
                                 where="design")
    except Exception:      # noqa: BLE001
        pass
