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
demolished garage, a shrub read as a tree) comes out in one go.

**Since V3.95 (F306) every source is read at once** (``scan_sources``):
buildings and streets off the map tiles first, and, where the region pack has
a city's LiDAR, buildings' heights and trees' crowns measured from it, named
from the city's tree inventory. The owner's scan had taken over a minute and
read every building as 5 m. The canopy-height map's trees are asked for only
where no LiDAR measured them. A rescan measures buildings an earlier one left
at a placeholder height and replaces the trees it guessed (not one the person
named); the status line says how many.

**Since V3.96 (F307) the review says which row is which** on the map, and a
find's size is said in it (``scan_review``, ``scan_review_map``); since V5.13
(F457) your own yard's finds come first and the map stays on the yard.

**Since V5.37 (F581) the review offers the driveway a garage has** and no scan
sees (``driveway.guess``), after a scan that found nothing new as well, and since
V5.40 (F586) the walk to the front door (``front_walk.guess``); and what was asked
of one design is not written into another opened meanwhile.
"""

from __future__ import annotations

from contextlib import nullcontext
from typing import Optional

from PyQt6.QtCore import QObject, pyqtSignal

from src import clicked_thing, existing_trees, sun_shade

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
                + (" " + said if said else ""))
    line = (f"Found {n_bldg} building{'s' if n_bldg != 1 else ''} "
            f"and {n_trees} tree{'s' if n_trees != 1 else ''}.")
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
    # What was in the hand is put down (V5.13): the line below went on saying
    # "House — click its corners".
    if getattr(main, "_current_mode", "none") != "none":
        main._cancel_draw()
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
    main._scan_jobs = job = object()             # until all have answered
    waiting = Waiting(lidar=survey is not None)

    def _start_trees():
        # The canopy-height map's trees: where no LiDAR is, from the start;
        # where the LiDAR could not be read, once that is known.
        from src import tree_detect_flow
        trees = tree_detect_flow._TreeDetectWorker(
            bbox, tree_detect_flow._building_anchors(main._project), min_h)
        _run(main, trees, trees.done, lambda p: _arrived("trees", p))

    def _arrived(name, payload):
        if main._scan_jobs is not job:
            return                               # another design is open (put_away)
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
    from src.qt_safety import thread_for
    signal.connect(then)
    thread_for(worker, main).start()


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
    offers = _offers(main._project)
    if found or offers:
        from PyQt6.QtWidgets import QWidget
        from src.scan_review import ScanReview
        widget = getattr(main, "map_widget", None)
        review = ScanReview(
            found, main if isinstance(main, QWidget) else None,
            run_js=getattr(widget, "run_js", None),
            clicks=getattr(getattr(widget, "bridge", None), "map_clicked",
                           None), project=main._project, offers=offers)
        review.accepted.connect(lambda: finish(main, review, keep_ticked=True))
        review.rejected.connect(lambda: finish(main, review, keep_ticked=False))
        main._scan_review = review
        review.show()


def _offers(project: dict) -> list:
    """The driveways the yard may have and the walk to its front door; none
    where working them out failed: a guess never costs a person their scan."""
    from src import driveway, front_walk
    out: list = []
    for guess in (lambda: driveway.guess(project),
                  lambda: front_walk.guess(project, list(out))):
        try:
            out += guess()
        except Exception:                                  # noqa: BLE001
            from src.log import get_logger
            get_logger(__name__).exception("no driveway or walk was guessed")
    return out


def put_away(main) -> None:
    """Another design is opened: a scan still out and the review of the last one
    go with the design they were asked of."""
    main._scan_jobs = None
    review, main._scan_review = getattr(main, "_scan_review", None), None
    if review is not None:
        review.blockSignals(True)
        review.leave_map()
        review.close()


def finish(main, review, *, keep_ticked: bool) -> None:
    """The review closed: what the person said about each tree (V3.81, F276)
    and building (V3.96), a driveway or a walk they ticked (V5.37, V5.40) and,
    with *Keep the ticked*, the unticked taken out, as one undo step."""
    review.leave_map()
    answers, heights = review.answers(), review.heights()
    drop, add = review.unticked() if keep_ticked else [], review.taken()
    if not answers and not heights and not drop and not add:
        return
    remove(main, drop, answers=answers, heights=heights, add=add)


def remove(main, features: list, *, answers: list = (),
           heights: list = (), add: list = ()) -> int:
    """Take the unticked finds out of the design, write the answers given
    about the trees (``(feature, choice, height, crown)``) and buildings
    (``(feature, height)``) kept, and put in what was offered and ticked
    (``add``), as one undo step."""
    from src.scan_review_map import offered_as
    drop = {id(f) for f in features}
    new = " and the ".join(dict.fromkeys(offered_as(f) for f in add))
    kept = [a for a in answers if id(a[0]) not in drop]
    tall = [(f, h) for f, h in heights if id(f) not in drop]
    if not drop and not kept and not tall and not add:
        return 0
    persistence = getattr(main, "_persistence", None)
    label = ("remove scanned features" if drop else "tree details" if kept
             else "building heights" if tall else f"add the {new}")
    cm = (persistence.checkpoint(label) if persistence is not None
          else nullcontext())
    with cm:
        for feature, choice, height, crown in kept:
            existing_trees.apply_choice(feature.setdefault("properties", {}),
                                        choice, height_m=height, crown_m=crown)
        for feature, height in tall:
            props = feature.setdefault("properties", {})
            props["height_m"], props["height_measured"] = height, False
        for feature in add:                 # nobody drew it (clicked_thing.py)
            feature.setdefault("properties", {})["source"] = clicked_thing.SCAN
        main._project["features"] = [f for f in main._project["features"]
                                     if id(f) not in drop] + list(add)
    main._mark_modified()
    if persistence is not None:
        persistence.render_project_to_map()
    main._sync_planning_panel()
    main._map_events._refresh_shade_if_active()
    one = " and " not in new
    said = ([f"Took out the {len(drop)} you unticked."] if drop else []) + (
        [f"The {new} {'is' if one else 'are'} on the map: right-click "
         f"{'it' if one else 'one'} to say what it is made of."] if add else [])
    if said:
        main.site_panel.set_osm_status(" ".join(said))
    return len(drop)
