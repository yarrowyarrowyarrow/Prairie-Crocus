"""
src/controllers/generation.py — the Plan My Yard controller (named Generate
Design until V3.28).

Owns the Plan My Yard flow, extracted from MainWindow per this package's
controller pattern: show the goal dialog, plan beside the window
(:mod:`src.generate_worker`), and render the resulting plants onto the map and
into the live project. Living here (not as fat methods on MainWindow) keeps
``src/app.py`` under the architecture-guard ceiling.

Asked for new beds (F567, V5.29) it shows them on the map first
(:mod:`src.bed_preview_flow`), and plans when a person has said which to keep:
the beds come into the design with their plants, in one step to undo.
"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtWidgets import QDialog, QMessageBox

import src.project as project_io
from src import bed_preview_flow, plan_notes, selection_turn
from src.controllers.undo_support import undoable
from src.project_store import (
    laid, laid_beds, last_plan, store_for, without_plan,
)
from src.qt_safety import thread_for
from src.yard_overview import keep_where, where_asked

#: What is remembered of the answers and not the planner's to read.
_OURS = ("where", "beds", "mulch")


class GenerationController:
    """Drives the Generate-Design dialog, worker thread, and result rendering.

    Holds a MainWindow reference so it can read ``_project`` / ``map_widget`` /
    ``plant_panel`` and place plants through the same ProjectStore write path
    the manual placement gestures use."""

    def __init__(self, main_window):
        self._main = main_window
        self._thread = None                 # while a yard is being planned
        # The plan this run replaces (V3.18, PY-5): its ``plan_run``, or "".
        self._replacing = ""
        # The last plan's answers, for Try another (V3.29, PY-6), and its
        # notes and where it went, for About this plan (PY-8).
        self._answers: Optional[dict] = None
        self._about = None
        # New beds that come into the design with this run's plants (F567).
        self._beds: list = []
        self._unwanted = False              # its design was put away meanwhile

    # ── Entry point (shim target on MainWindow) ──────────────────────────────

    def open_dialog(self):
        from src.generate_design_dialog import GenerateDesignDialog
        main = self._main

        boundary = self._main._map_events._project_boundary_latlng()
        site_config = dict(
            main._project.get("properties", {}).get("site_config", {}) or {})
        has_pin = (site_config.get("latitude") is not None
                   and site_config.get("longitude") is not None)

        # F44: a first-timer opening this dialog used to face an all-unticked
        # list and no way to know which goals are sane. Fall back to the
        # beginner defaults (native, feeds something, stays put, buyable) —
        # only when the project has none of its own, so a user who
        # deliberately cleared every goal keeps that choice.
        from src.onboarding import first_run_goals
        from src import design_goals, region
        preselected = design_goals.normalize(
            site_config.get("priorities") or first_run_goals(site_config))

        # A second run replaced nothing until V3.18: the generator is
        # deterministic, so every plant landed on its own twin (R2).
        last_run, last_plants = last_plan(main._project.get("features"))
        # The first line says where the pin is; outside the two provinces
        # there is no plan (V3.25, ED-8; decision E3).
        from src import advanced_tools, yard_overview
        from src.generate_design_dialog import NEXT_STEP
        cov = region.coverage(site_config.get("latitude"),
                              site_config.get("longitude"))
        pack = (region.at(site_config["latitude"], site_config["longitude"])
                if has_pin else None)
        advanced = advanced_tools.is_on()
        from src import bed_preview, street_band
        street = street_band.side_for(site_config, main._project)
        dlg = GenerateDesignDialog(
            setting=site_config.get("yard_setting") or "front",
            street_side=street,
            has_boundary=bool(boundary), has_pin=has_pin,
            preselected=preselected, last_plan=last_plants,
            goals=design_goals.goals_for_site(site_config),
            coverage=region.message(cov), outside=cov.kind == region.OUTSIDE,
            coverage_warns=cov.kind in (region.PROVINCE, region.OUTSIDE),
            areas=yard_overview.where_areas(main._project),
            new_beds=(bed_preview.Offer(main._project, last_run)
                      if boundary else None),
            mulch_rings=bool(site_config.get("plan_mulch_rings")),
            fullness=site_config.get("plan_fullness") or "now",
            place=pack.short if pack is not None else "",
            advanced=advanced,
            fauna_options=self._fauna_options() if advanced else [],
            parent=main)
        result = self._exec(dlg)
        if result == NEXT_STEP and dlg.next_step:
            # PY-9: the dialog's button does what was missing.
            from src import yard_overview_flow
            yard_overview_flow.run_action(main, dlg.next_step)
            return
        if result != QDialog.DialogCode.Accepted:
            return

        goals = dlg.selected_goals()
        # Persist the chosen goals into the project's site_config priorities —
        # the field's intended home (and what pre-checks the dialog next time),
        # and the front-or-back answers (V3.29, PY-7): the street side the
        # person confirmed is the one the Overview's street item reads too.
        stored = main._project.setdefault("properties", {}).setdefault(
            "site_config", {})
        stored["priorities"] = goals
        stored["yard_setting"] = dlg.setting()
        stored["plan_mulch_rings"] = dlg.mulch_rings()           # V3.76
        stored["plan_fullness"] = dlg.fullness()                 # V5.13
        if dlg.setting() == "front" or dlg.street_side() != street:
            stored["street_side"] = dlg.street_side()
        site_config = dict(stored)
        main._mark_modified()

        # F5: hand the generator the existing drawn layer (existing trees/
        # buildings, existing-remnant + hardscape zones, restoration fill zones)
        # so it plants into the right areas and avoids the rest. Not the plan
        # being replaced: its pond would keep the new plan out of the water.
        answers = dict(
            site_config=site_config or None, boundary=boundary, goals=goals,
            budget=dlg.budget(), fauna_ids=dlg.selected_fauna(),
            match_site=dlg.match_site(), density=dlg.density(),
            cover=dlg.cover(), setting=dlg.setting(),
            street_side=dlg.street_side() if dlg.setting() == "front" else "",
            variant=0, where=dlg.where(), mulch=dlg.mulch_rings())
        if dlg.where() == "new":
            bed_preview_flow.begin(
                main, dlg.new_beds(),
                lambda beds: self._plant_beds(beds, answers))
            return
        bed_preview_flow.put_away(main)
        self._replacing = last_run if dlg.replace_last() else ""
        self._answers = answers
        self._run(answers)

    def _plant_beds(self, beds, answers: dict) -> None:
        """*Plant these* (F567): a plan for the beds a person kept of those
        shown (``bed_preview.Preview``), and for no others."""
        self._beds = beds.features()
        self._replacing = beds.replacing
        self._answers = dict(
            answers, where="beds",
            beds=[b["properties"]["shape_id"] for b in self._beds],
            boundary=self._main._map_events._project_boundary_latlng())
        self._run(self._answers)

    def _run(self, answers: dict) -> None:
        """Plan from ``answers``, on the ground the last plan is not on."""
        main = self._main
        existing_features = without_plan(
            main._project.get("features", []) or [], self._replacing,
            beds=self._beds_go(answers)) + self._beds
        if answers.get("beds"):
            from src.bed_preview import only_beds
            existing_features = only_beds(existing_features, answers["beds"])
        own_only = False
        if answers.get("where") == "yard":
            # Anywhere in the outline: the beds stop being the only ground. A
            # rain garden is still one, planted by its own rule (V3.83).
            from src.exclusion import opened
            existing_features = opened(existing_features, _is_bed)
        else:
            from src import yard_kinds
            # The beds asked for, and every one a rain garden: plant only them.
            own_only = (any(yard_kinds.own_planting_of(f)
                            for f in existing_features)
                        and not any(_is_bed(f) for f in existing_features))
        kw = {k: v for k, v in answers.items() if k not in _OURS}
        self._start(existing_features=existing_features, own_only=own_only,
                    **kw)

    def _beds_go(self, answers: dict) -> bool:
        """Whether the beds the last plan laid go with it: not when it is for
        them that this one is made."""
        return bool(self._beds) or answers.get("where") == "yard"

    def try_another(self) -> None:
        """PY-6: the same answers, the next variant, replacing the plan just
        made. One undo step, like any plan."""
        if self._answers is None or self._thread is not None:
            return
        if self._answers.get("beds") and not any(
                (f.get("properties") or {}).get("shape_id")
                in self._answers["beds"]
                for f in self._main._project.get("features") or []):
            self.open_dialog()              # its beds are gone: ask again
            return
        self._answers = dict(self._answers,
                             variant=self._answers.get("variant", 0) + 1)
        self._replacing, _n = last_plan(self._main._project.get("features"))
        bar = getattr(self._main, "plan_bar", None)
        if bar is not None:
            bar.set_busy(True)
        self._run(self._answers)

    def forget(self) -> None:
        """Another design takes this one's place. A plan still being made was
        this one's, and until V5.29 it landed in the other."""
        self._unwanted = self._thread is not None

    def show_about(self) -> None:
        """PY-8: About this plan, beside the map; never modal."""
        from src import advanced_tools
        from src.plan_about import AboutPlan
        main = self._main
        props = main._project.get("properties") or {}
        run, _n = last_plan(main._project.get("features"))
        answers = self._answers or {}
        summary = plan_notes.summary(
            main._project, props.get("generation_notes") or [],
            where=where_asked(main._project, run) or answers.get("where", ""),
            setting=answers.get("setting", ""), plan_run=run)
        notes = (props.get("generation_warnings") or []
                 if advanced_tools.is_on() else [])
        if self._about is not None:
            self._about.close()
        self._about = AboutPlan(summary, notes, parent=main)
        self._about.show()

    @staticmethod
    def _exec(dlg) -> int:
        """Show the dialog and wait (tests replace this)."""
        return dlg.exec()

    # ── Worker lifecycle (mirrors src/site_panel.py) ─────────────────────────

    def _start(self, *, site_config, boundary, goals,
               budget=None, fauna_ids=None, match_site=True,
               density="balanced", cover=None, existing_features=None,
               setting="", street_side="", variant=0, own_only=False):
        from src.generate_worker import GenerateWorker
        main = self._main
        if hasattr(main, "_act_generate"):
            main._act_generate.setEnabled(False)
        # The getting-started strip carries the other visible Generate button —
        # keep the two in step so a run can't be started twice.
        try:
            main.first_step_bar.set_generate_enabled(False)
        except AttributeError:
            pass
        main.statusBar().showMessage("Planning your yard…")

        worker = GenerateWorker(site_config=site_config,
                                boundary=boundary, goals=goals,
                                budget=budget, fauna_ids=fauna_ids,
                                match_site=match_site, density=density,
                                cover=cover, setting=setting,
                                street_side=street_side, variant=variant,
                                existing_features=existing_features,
                                own_only=own_only)
        worker.progress.connect(self._on_progress)
        worker.finished.connect(self._on_finished)
        worker.failed.connect(self._on_failed)
        self._thread = thread_for(worker, main)
        self._thread.start()

    def _on_progress(self, msg: str):
        self._main.statusBar().showMessage(msg)

    def _on_finished(self, project):
        try:
            if not self._unwanted:
                self._render(project)
        finally:
            self._finish_ui()

    def _on_failed(self, message: str):
        unwanted = self._unwanted
        self._finish_ui()
        if unwanted:
            return
        bar = getattr(self._main, "plan_bar", None)
        if bar is not None and bar.isVisible():
            bar.set_busy(False)
        from src import plain_messages
        plain_messages.tell_plan_failed(self._main, message)

    def _finish_ui(self):
        main = self._main
        if hasattr(main, "_act_generate"):
            main._act_generate.setEnabled(True)
        try:
            main.first_step_bar.set_generate_enabled(True)
        except AttributeError:
            pass
        self._thread, self._unwanted = None, False
        self._replacing, self._beds = "", []
        bed_preview_flow.set_busy(main, False)

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _fauna_options(self) -> list:
        """Native fauna (with at least one plant link) for the dialog's wildlife
        picker. Best-effort: returns [] if the registry is unavailable, so the
        dialog simply omits the picker."""
        try:
            from src.db.fauna import list_fauna, plants_for_fauna
        except Exception:  # noqa: BLE001
            return []
        out = []
        try:
            for f in list_fauna():
                if not f.get("ab_native", 1):
                    continue
                fid = f.get("id")
                if fid is None or not plants_for_fauna(fid):
                    continue  # no supporting plants → nothing to design toward
                out.append({"id": fid, "common_name": f.get("common_name"),
                            "taxon": f.get("taxon"), "icon": f.get("icon")})
        except Exception:  # noqa: BLE001
            return []
        return out

    @undoable("plan my yard")
    def _render(self, project):
        """Place every plant from the generated project onto the map and into
        the live project, under one shared placement group so the whole design
        deletes as a unit. Plants land through the ProjectStore write path,
        same as MainWindow's manual placement gestures."""
        main = self._main
        plants = list(_iter_generated_plants(project))
        bar = getattr(main, "plan_bar", None)
        if bar is not None and not plants:
            bar.set_busy(False)
        if not plants:
            QMessageBox.information(
                main, "Plan my yard",
                "The plan has no plants. Try fewer must-haves, or outline "
                "more ground to plant.")
            return

        # Replace, not stack (V3.18, PY-5): the last plan goes in the same
        # checkpoint the new one arrives in, so one Ctrl+Z brings it back.
        # The beds it laid go too, or are this plan's from now on (F567).
        bed_preview_flow.put_away(main)
        answers = self._answers or {}
        group_id = project_io.new_placement_group_id()
        replaced = bool(self._replacing) and bool(
            store_for(main).remove_plan(self._replacing,
                                        beds=self._beds_go(answers)))
        if replaced:
            for bed in laid_beds(main._project["features"], self._replacing):
                laid(bed, group_id)
        main._project["features"] += [laid(b, group_id) for b in self._beds]
        if replaced and getattr(main, "_persistence", None) is not None:
            main._persistence.redraw()
        else:
            for bed in self._beds:
                _draw_on_map(main.map_widget, bed)

        batch: list[tuple[int, str]] = []
        for props, lat, lng in plants:
            pid = props.get("plant_id")
            if pid is None or lat is None or lng is None:
                continue
            name = props.get("common_name", "")
            poly_name = props.get("polyculture_name", "") or ""
            qty = props.get("quantity", 1) or 1
            spacing_m, plant_type, _ = main._plant_info(pid)
            community_id = project_io.community_id_for(lat, lng)

            main.map_widget.place_plant_marker(
                pid, name, lat, lng, spacing_m=spacing_m, plant_type=plant_type,
                color=None, group_id=group_id, community_id=community_id)
            store_for(main).add_plant(
                pid, name, lat, lng, placement_group_id=group_id,
                polyculture_name=poly_name, pattern_kind="generated",
                quantity=qty, why_here=props.get("why_here"),
                plan_run=group_id,
                mulch_ring=bool(answers.get("mulch")))
            batch.append((pid, name))

        # The structures come too (V2.95, F185). The generator places a pond,
        # a bee hotel or a brush pile and scores the design with them, and the
        # map never received them: a design's pond-lilies seated in its pond
        # would have stood in a ring on the lawn. Written as the map's own
        # structure tool writes them; this method's checkpoint makes the whole
        # design, structures included, one undo step.
        # A pond the plan places is drawn at its outline, as the Yard palette
        # draws one (V3.72, src/yard_upgrade.py); a bee hotel stays an object.
        from src import yard_upgrade
        placed_structures = 0
        for struct_def, lat, lng in _iter_generated_structures(project):
            feature, _ = yard_upgrade.upgrade_feature(
                _structure_feature(struct_def, lat, lng, plan_run=group_id))
            main._project["features"].append(feature)
            _draw_on_map(main.map_widget, feature)
            placed_structures += 1

        # The ground it was asked for goes with it: the Overview, the mulch and
        # the printed plan measure that ground (F471, V5.13).
        keep_where(main._project, group_id, answers.get("where", ""))
        selection_turn.tell_map(main.map_widget, main._project)
        main.plant_panel.on_plants_placed_batch(batch)
        main._mark_modified()
        main._sync_planning_panel()
        main.statusBar().showMessage(
            ("Replaced your last plan: " if replaced
             else "Planned your yard: ")
            + (f"laid {len(self._beds)} bed"
               f"{'s' if len(self._beds) != 1 else ''}, " if self._beds
               else "")
            + f"placed {len(batch)} plants"
            + (f" and {placed_structures} structure"
               + ("s" if placed_structures != 1 else "")
               if placed_structures else "")
            + ". Drag, delete or add to it as you like.", 5000)

        # The notes stay with the design and wait behind About this plan
        # (V3.29, PY-8): a modal box after every plan stood between the
        # person and the map they had just asked for.
        plan_notes.note_beds(
            project, laid_beds(main._project["features"], group_id))
        props = project.as_dict().get("properties", {})
        stored = main._project.setdefault("properties", {})
        for key in ("generation_warnings", "generation_notes"):
            stored[key] = list(props.get(key) or [])
        if bar is not None:
            bar.show_plan(len(batch), len({pid for pid, _n in batch}),
                          group_id)


def _draw_on_map(map_widget, feature) -> None:
    """Draw a design feature on the map as a design's open draws it."""
    props = feature.get("properties") or {}
    et = props.get("element_type")
    if et == "structure":
        lng, lat = feature["geometry"]["coordinates"][:2]
        map_widget.load_structure(project_io.structure_map_def(props), lat,
                                  lng)
    elif et == "hedgerow":
        line = project_io.feature_to_hedgerow(feature)
        if line:
            map_widget.load_hedgerow(line)
    elif (shape := project_io.feature_to_shape(feature)) is not None:
        map_widget.load_shape(shape)


def _is_bed(feature) -> bool:
    """A drawn bed, or since V3.71 a placed raised bed or rock garden: ground
    the plan plants into (``src/yard_kinds.py``). A rain garden is not one
    here (V3.83): it is planted by a rule of its own, wherever the plan goes."""
    from src import yard_kinds
    props = feature.get("properties") or {}
    return (props.get("element_type") in ("custom_shape", "structure")
            and yard_kinds.is_fill(feature)
            and not yard_kinds.own_planting_of(feature))


def _iter_generated_structures(project):
    """Yield ``(struct_def, lat, lng)`` for each structure in ``project``, the
    definition carrying its ``id`` and ``size_m``."""
    for f in project.as_dict().get("features", []):
        props = f.get("properties", {})
        if props.get("element_type") != "structure":
            continue
        coords = (f.get("geometry", {}) or {}).get("coordinates") or []
        sd = dict(props.get("struct_def") or {})
        sid = props.get("struct_id") or sd.get("id")
        if len(coords) < 2 or not sid:
            continue
        sd["id"] = sid
        sd["size_m"] = float(props.get("size_m") or sd.get("size_m") or 4.0)
        yield sd, coords[1], coords[0]


def _structure_feature(struct_def: dict, lat: float, lng: float,
                       plan_run: str = "") -> dict:
    """A structure feature in the shape the map's structure tool writes
    (``map_events._on_structure_placed``), stamped with the plan that placed
    it so a replace takes it away with its plants."""
    props = {
        "element_type": "structure",
        "struct_id": struct_def["id"],
        "name": struct_def.get("name") or struct_def["id"],
        "size_m": struct_def["size_m"],
        "struct_def": struct_def,
    }
    if plan_run:
        props["plan_run"] = plan_run
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lng, lat]},
        "properties": props,
    }


def _iter_generated_plants(project):
    """Yield ``(properties, lat, lng)`` for each plant feature in ``project``."""
    for f in project.as_dict().get("features", []):
        props = f.get("properties", {})
        if props.get("element_type") != "plant":
            continue
        coords = (f.get("geometry", {}) or {}).get("coordinates") or []
        if len(coords) >= 2:
            yield props, coords[1], coords[0]
