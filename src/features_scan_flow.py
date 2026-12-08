"""
features_scan_flow.py — Scan this area (F207, V3.10): Placement › Yard ›
Already here since V3.81 (F278), Site › Features before.

Design principle P8 — see docs/DESIGN_PHILOSOPHY.md.

The owner: "a scan of both the map layer and the satellite layer to work in
synchronicity to provide an accurate placement of existing buildings and trees
… that can then be useful in the 3D view as well as the birds eye designers
view."

Everything a scan needs already existed, behind two buttons with two status
lines and two undo steps: buildings from OpenStreetMap (or the offline building
pack), and trees from the free 1 m canopy-height map, with the satellite photo
read instead when the height map cannot be reached, corrected by the satellite
alignment (``tree_detect_flow``, V2.26). *Scan this area* runs both at once,
adds what they find as **one undo step**, and opens a **review**: each building
and tree found, ticked, so what is not really there (a felled tree, a
demolished garage, a shrub read as a tree) comes out in one go. A row frames
its find on the map.

**Since V3.95 (F306) every source is read at once** (``scan_sources``):
buildings and streets off the map tiles first, and, where the region pack has
a city's LiDAR, buildings' heights and trees' crowns measured from it, named
from the city's tree inventory. The owner's scan had taken over a minute and
read every building as 5 m. The canopy-height map's trees are asked for only
where no LiDAR measured them. A rescan measures buildings an earlier one left
at a placeholder height and replaces the trees it guessed (not one the person
named); the status line says how many.

Not yet: the review telling which row is which on the map, and editing a
find's size in place (V3.96).
"""

from __future__ import annotations

from contextlib import nullcontext
from typing import Optional

from PyQt6.QtCore import QObject, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QLabel, QListWidget, QListWidgetItem,
    QVBoxLayout,
)

from src import existing_trees, sun_shade

#: What a scan adds, and so what the review lists.
FOUND_TYPES = ("existing_tree", "existing_building", "canopy_footprint")


# A review row's words and where it is on the map: the same as a row of Sun &
# Shade › Existing features (V3.37), so they live with that list, Qt-free.
describe = sun_shade.describe_feature
centre = sun_shade.feature_centre


def summary(found: list, osm: dict, trees: dict, gathered: dict = None,
            *, updated: int = 0, replaced: int = 0) -> str:
    """The status line: what the scan found and where it came from, or, when
    it added nothing, what each source said (offline, nothing nearby, all
    already marked).

    A building fetch that failed is said even when trees came (V3.37): until
    then the line read "found 0 buildings and 4 trees", which is a yard with
    no buildings, the "Found 0" lie V2.13 took out of the import."""
    from src.scan_sources import words
    osm = osm or {}
    said = words(gathered, updated=updated,
                 replaced=replaced) if gathered else ""
    if not found:
        bits = [m for m in (osm.get("message"), (trees or {}).get("message"),
                            said) if m]
        return "The scan added nothing new. " + " ".join(bits)
    n_trees = sum(1 for f in found
                  if (f.get("properties") or {}).get("element_type")
                  == "existing_tree")
    n_bldg = len(found) - n_trees
    if "failed" in osm:
        from src.osm_features import failure_words
        own = (f"{n_bldg} building{'s' if n_bldg != 1 else ''} the LiDAR saw "
               "and " if n_bldg else "")
        return (f"The scan found {own}{n_trees} tree"
                f"{'s' if n_trees != 1 else ''}. "
                + failure_words(osm["failed"], lost="no mapped buildings came")
                + " " + (said + " " if said else "")
                + "Untick in the list any that are not there.")
    line = (f"The scan found {n_bldg} building{'s' if n_bldg != 1 else ''} "
            f"and {n_trees} tree{'s' if n_trees != 1 else ''}: untick in the "
            f"list any that are not there.")
    if said:
        line += " " + said
    return line


def found_since(project: dict, before: set) -> list:
    """The buildings and trees in ``project`` that were not in it before (by
    identity: a scan only appends)."""
    return [f for f in project.get("features", [])
            if id(f) not in before
            and (f.get("properties") or {}).get("element_type") in FOUND_TYPES]


def scan_area(main) -> None:
    """Buildings and trees for the boundary (or 60 m round the pin), every
    source at once off the UI thread (``scan_sources``, V3.95); the
    canopy-height map's trees only where no city LiDAR measured them; added
    together; then reviewed."""
    from src.osm_features import bbox_with_area_note
    from src import city_lidar, scan_sources

    # One scan at a time (V3.37): a second press used to start a second scan,
    # two more queries at a server that limits each address.
    if getattr(main, "_scan_jobs", None):
        main.site_panel.set_osm_status(
            "Still scanning: what it finds will show here.")
        return
    sc = dict(main._project.get("properties", {}).get("site_config", {}) or {})
    boundary = main._map_events._project_boundary_latlng()
    margin = main.site_panel.osm_neighbour_margin()
    bbox, area_note = bbox_with_area_note(boundary, sc, pad_m=max(30.0, margin))
    if bbox is None:
        main.site_panel.set_osm_status("Find your yard or outline it first.")
        return
    try:
        min_h = float(main.site_panel.tree_min_height())
    except Exception:                                      # noqa: BLE001
        min_h = None
    survey = city_lidar.survey_for((bbox["south"] + bbox["north"]) / 2,
                                   (bbox["west"] + bbox["east"]) / 2)
    main.site_panel.set_osm_status(
        f"Scanning: buildings off the map, heights and trees from "
        f"{survey.name}… (a few seconds)" if survey is not None else
        "Scanning: buildings off the map, trees from the canopy-height "
        "map… (~10–30 s)")
    outline_feats, outlines = scan_sources.unmeasured_outlines(
        main._project, bbox)
    worker = _ScanWorker(dict(
        bbox=bbox, outlines=outlines, catalogue=existing_trees.catalogue_trees(),
        min_height_m=min_h, cache_dir=city_lidar.cache_dir(), survey=survey))
    where = dict(boundary=boundary, margin=margin, area_note=area_note,
                 bbox=bbox, outline_feats=outline_feats)
    main._scan_jobs = ([worker], [])             # kept alive while it runs
    waiting = Waiting(lidar=survey is not None)

    def _start_trees():
        # The canopy-height map's trees: where no LiDAR is, from the start;
        # where the LiDAR could not be read, once that is known.
        from src import tree_detect_flow
        trees = tree_detect_flow._TreeDetectWorker(
            bbox, tree_detect_flow._building_anchors(main._project), min_h)
        main._scan_jobs[0].append(trees)
        _run(main, trees, trees.done, lambda p: _arrived("trees", p))

    def _arrived(name, payload):
        step = waiting.arrive(name, payload)
        if step == Waiting.TREES:
            _start_trees()
        elif step == Waiting.APPLY:
            main._scan_jobs = None
            _apply(main, waiting.results, **where)

    _run(main, worker, worker.done, lambda g: _arrived("gathered", g))
    if waiting.trees_now:
        _start_trees()


class Waiting:
    """What a scan still waits for (Qt-free, so it is tested). Where no
    city LiDAR is, the canopy-height map is asked at the same time as the
    rest; where there is one, only if it measured nothing."""

    TREES, APPLY = "start the canopy-height map", "apply"

    def __init__(self, *, lidar: bool):
        self.results: dict = {}
        self.trees_now = not lidar
        self._want = {"gathered"} | ({"trees"} if self.trees_now else set())

    def arrive(self, name: str, payload) -> Optional[str]:
        self.results[name] = payload
        if (name == "gathered" and "trees" not in self._want
                and not (payload or {}).get("measured")):
            self._want.add("trees")
            return self.TREES
        return self.APPLY if self._want <= set(self.results) else None


def _run(main, worker, signal, then) -> None:
    """Run a worker on a thread of its own and hand its answer to ``then``
    on the UI thread."""
    from PyQt6.QtCore import QThread
    thread = QThread(main)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    signal.connect(then)
    signal.connect(thread.quit)
    thread.finished.connect(thread.deleteLater)
    main._scan_jobs[1].append(thread)
    thread.start()


class _ScanWorker(QObject):
    """``scan_sources.gather`` off the UI thread."""

    done = pyqtSignal(object)

    def __init__(self, kwargs: dict):
        super().__init__()
        self._kw = kwargs

    def run(self):
        from src import scan_sources
        kw = dict(self._kw)
        bbox = kw.pop("bbox")
        try:
            got = scan_sources.gather(bbox, **kw)
        except Exception:                                  # noqa: BLE001
            from src.log import get_logger
            get_logger(__name__).exception("scan failed")
            got = {"map": {"failed": []}, "measured": False, "trees": [],
                   "buildings": [], "survey": None, "lidar_why": None}
        self.done.emit(got)


def _apply(main, results: dict, *, boundary, margin, area_note, bbox,
           outline_feats=()) -> None:
    """Everything answered: add buildings and trees as one undo step, then
    review."""
    from src import scan_sources, tree_detect_flow
    gathered = results.get("gathered") or {}
    before = {id(f) for f in main._project.get("features", [])}
    persistence = getattr(main, "_persistence", None)
    cm = (persistence.checkpoint("scan this area") if persistence is not None
          else nullcontext())
    with cm:
        put = scan_sources.apply_to_project(
            main._project, gathered, bbox=bbox, boundary=boundary,
            margin_m=margin, area_note=area_note, outline_feats=outline_feats)
        osm = put["osm"]
        trees = None
        if "trees" in results:
            trees = tree_detect_flow.import_tree_result(
                main, results.get("trees"), boundary=boundary, margin=margin,
                area_note=area_note)
    found = found_since(main._project, before)
    if found or put["updated"] or put["replaced"] or put["moved"]:
        main._mark_modified()
        main._map_events._reload_existing_features()
        # A shade map on screen takes in what was found (V3.37).
        main._map_events._refresh_shade_if_active()
    main.site_panel.set_osm_status(summary(
        found, osm, trees, gathered, updated=put["updated"],
        replaced=put["replaced"]))
    if found:
        from PyQt6.QtWidgets import QWidget
        review = ScanReview(found, main if isinstance(main, QWidget)
                            else None)
        review.frame_requested.connect(
            lambda lat, lng: main.map_widget.fit_bounds(
                lat - 0.0004, lng - 0.0006, lat + 0.0004, lng + 0.0006))
        review.accepted.connect(lambda: finish(main, review, keep_ticked=True))
        review.rejected.connect(lambda: finish(main, review, keep_ticked=False))
        main._scan_review = review
        review.show()


def finish(main, review, *, keep_ticked: bool) -> None:
    """The review closed: what the person said about each tree (V3.81, F276)
    and, with *Keep the ticked*, the unticked taken out, as one undo step."""
    answers = review.answers()
    drop = review.unticked() if keep_ticked else []
    if not answers and not drop:
        return
    remove(main, drop, answers=answers)


def remove(main, features: list, *, answers: list = ()) -> int:
    """Take the unticked finds out of the design and write the answers given
    about the trees kept, as one undo step."""
    drop = {id(f) for f in features}
    kept = [(f, c, h) for f, c, h in answers if id(f) not in drop]
    if not drop and not kept:
        return 0
    persistence = getattr(main, "_persistence", None)
    label = ("remove scanned features" if drop else "tree details")
    cm = (persistence.checkpoint(label) if persistence is not None
          else nullcontext())
    with cm:
        for feature, choice, height in kept:
            existing_trees.apply_choice(feature.setdefault("properties", {}),
                                        choice, height_m=height)
        main._project["features"] = [f for f in main._project["features"]
                                     if id(f) not in drop]
    main._mark_modified()
    if persistence is not None:
        persistence.render_project_to_map()
    main._sync_planning_panel()
    main._map_events._refresh_shade_if_active()
    if drop:
        main.site_panel.set_osm_status(
            f"Took out the {len(drop)} you unticked.")
    return len(drop)



class ScanReview(QDialog):
    """Every find, ticked; *Keep the ticked* removes the rest. Not modal, so
    the map can be panned and the satellite switched on while reviewing."""

    frame_requested = pyqtSignal(float, float)

    def __init__(self, found: list, parent=None):
        super().__init__(parent)
        self.setWindowTitle("What the scan found")
        self.setModal(False)
        self._found = list(found)
        lay = QVBoxLayout(self)
        intro = QLabel(
            "Untick what is not really there (a felled tree, a shrub read as a "
            "tree, a building since taken down). Click a row to see it on the "
            "map; switch on 🛰 Satellite to check it against the photo. Click "
            "a tree to say what it is and how tall.")
        intro.setWordWrap(True)
        lay.addWidget(intro)
        self.list = QListWidget()
        self.list.setAccessibleName("Buildings and trees the scan found")
        for i, f in enumerate(self._found):
            item = QListWidgetItem(describe(f))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked)
            item.setData(Qt.ItemDataRole.UserRole, i)
            self.list.addItem(item)
        self.list.currentItemChanged.connect(self._frame)
        self.list.currentItemChanged.connect(self._show_details)
        lay.addWidget(self.list, 1)
        # What a chosen tree is and how tall (V3.81, F276): the canopy-height
        # map measures a height and nothing else; the photo's colour guesses
        # conifer or broadleaf where it is clear.
        from src.tree_details import TreeDetailsForm
        self.details = TreeDetailsForm(self)
        self.details.setVisible(False)
        self.details.what.currentIndexChanged.connect(self._answered)
        self.details.height.valueChanged.connect(self._answered)
        lay.addWidget(self.details)
        self._answers: dict = {}
        self._showing = None
        buttons = QDialogButtonBox()
        keep = buttons.addButton("Keep the ticked",
                                 QDialogButtonBox.ButtonRole.AcceptRole)
        keep.setDefault(True)
        buttons.addButton("Keep all", QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)
        self.resize(440, 520)

    def _show_details(self, item, _previous=None):
        i = None if item is None else item.data(Qt.ItemDataRole.UserRole)
        tree = (i is not None and (self._found[i].get("properties") or {})
                .get("element_type") == "existing_tree")
        self._showing = None
        self.details.setVisible(bool(tree))
        if tree:
            props = dict(self._found[i].get("properties") or {})
            if i in self._answers:
                existing_trees.apply_choice(props, self._answers[i][0],
                                            height_m=self._answers[i][1])
            self.details.show_tree(props)
            self._showing = i

    def _answered(self, *_):
        i = self._showing
        if i is None:
            return
        choice, height = self.details.answer()
        self._answers[i] = (choice, height)
        props = dict(self._found[i].get("properties") or {})
        existing_trees.apply_choice(props, choice, height_m=height)
        for row in range(self.list.count()):
            item = self.list.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == i:
                item.setText(describe({"properties": props}))

    def answers(self) -> list:
        """``(feature, choice, height_m)`` for each tree the person changed."""
        out = []
        for i, (choice, height) in sorted(self._answers.items()):
            props = dict(self._found[i].get("properties") or {})
            if existing_trees.apply_choice(props, choice, height_m=height):
                out.append((self._found[i], choice, height))
        return out

    def unticked(self) -> list:
        return [self._found[self.list.item(i).data(Qt.ItemDataRole.UserRole)]
                for i in range(self.list.count())
                if self.list.item(i).checkState() != Qt.CheckState.Checked]

    def _frame(self, item, _previous=None):
        if item is None:
            return
        where = centre(self._found[item.data(Qt.ItemDataRole.UserRole)])
        if where is not None:
            self.frame_requested.emit(*where)
