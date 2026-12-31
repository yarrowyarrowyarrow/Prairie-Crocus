"""
tests/test_label_room.py — the map's labels given room by rule (V4.30).

The owner, 18 December 2026, with a picture of the example park's map: "The
labels are overwhelming." Every drawn area named its middle (22 pieces of
"Garden court"), every tree and object named itself (155 "Ravine forest
(LiDAR)"), and every side of the outline gave its length, at every zoom, over
one another. An object's or an area's label was a box 0 px wide, so its dark
ground was a pill beside its words. No setting was added: since V4.30
``html/map/11c-label-room.js`` gives the labels room by rule each time the
zoom or what is drawn changes (its header has the rules).

Three parts: ``labelRoom``, the rule, run under node (the chunk declares and
runs nothing until initMap calls ``initLabelRoom``); the wiring, read from the
source; and the real map in headless Chromium (``html/label_room_probe.html``):
an outline with a short side, four pieces of one court, a meadow, an L-shaped
bed, three benches, a shed, an oak and a hedge, read at a metre to 1, 3, 8 and
25 px.
"""

import json
import math
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.geometry import in_ring  # noqa: E402
from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_MAP = _ROOT / "html" / "map"


def _room(items, opts=None):
    """``labelRoom(items, opts)`` as node runs it."""
    script = "\n".join([
        (_MAP / "11c-label-room.js").read_text(encoding="utf-8"),
        f"console.log(JSON.stringify(labelRoom({json.dumps(items)}, "
        f"{json.dumps(opts or {})})));"])
    return run_node(script)


def _asides(items, taken):
    """What shows round the boxes ``taken``, and how far each label steps."""
    return run_node("\n".join([
        (_MAP / "11c-label-room.js").read_text(encoding="utf-8"),
        f"const items = {json.dumps(items)};",
        f"const how = labelRoom(items, {{ taken: {json.dumps(taken)} }});",
        "console.log(JSON.stringify([how, items.map(it => it.aside)]));"]))


def _clear(x, y, ring):
    """How far (x, y) is from the nearest edge of ``ring``."""
    best = math.inf
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        t = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / (
            (bx - ax) ** 2 + (by - ay) ** 2)
        t = max(0.0, min(1.0, t))
        best = min(best, math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
    return best


def _area(text, x, y, bw, bh, w=80, h=20, inside=True):
    return {"kind": "area", "text": text, "x": x, "y": y, "w": w, "h": h,
            "bw": bw, "bh": bh, "size": bw * bh, "inside": inside}


def _ring(bw, bh, x=0, y=0):
    """An area's own ground, a rectangle about (x, y), as labelAside reads it."""
    return [{"x": x + a * bw / 2, "y": y + b * bh / 2}
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _object(text, x, y, span, w=70, h=20, iw=18, ih=18):
    return {"kind": "object", "text": text, "x": x, "y": y, "w": w, "h": h,
            "iw": iw, "ih": ih, "span": span, "size": span * span}


@skip_without_node
class TheRule(unittest.TestCase):

    def test_the_outlines_area_always_shows(self):
        lot = {"kind": "lot", "text": "⬡ 2176 m²", "x": 0, "y": 0, "w": 90, "h": 24}
        self.assertEqual(_room([lot]), ["name"])

    def test_a_sides_length_waits_for_a_side_long_enough(self):
        side = {"kind": "edge", "text": "57 m", "x": 0, "y": 0, "w": 40, "h": 18}
        self.assertEqual(_room([dict(side, span=60)]), ["none"])      # under 1.6 times
        self.assertEqual(_room([dict(side, span=64)]), ["name"])

    def test_an_area_is_named_only_inside_itself_and_no_bigger(self):
        self.assertEqual(_room([_area("Meadow", 0, 0, 120, 60)]), ["name"])
        self.assertEqual(_room([_area("Meadow", 0, 0, 120, 60, inside=False)]), ["none"],
                         "the middle of its box is outside it: the name would float")
        self.assertEqual(_room([_area("Meadow", 0, 0, 70, 60)]), ["none"], "too narrow")
        self.assertEqual(_room([_area("Meadow", 0, 0, 120, 18)]), ["none"], "too low")
        thin = dict(_area("Path", 0, 0, 200, 200), size=1200)          # a diagonal path
        self.assertEqual(_room([thin]), ["none"], "its label bigger than the path")

    def test_a_name_is_said_once_in_a_neighbourhood(self):
        got = _room([_area("Garden court", 0, 0, 100, 40),
                     _area("Garden court", 110, 0, 120, 40),      # the biggest
                     _area("Garden court", 220, 0, 100, 40),
                     _area("Garden court", 700, 0, 100, 40),      # far off
                     _area("Rain meadow", 110, 100, 120, 40)])
        self.assertEqual(got, ["none", "name", "none", "name", "name"])

    def test_a_reach_can_be_asked_for(self):
        two = [_area("Court", 0, 0, 100, 40), _area("Court", 300, 0, 100, 40)]
        self.assertEqual(_room(two), ["name", "name"])
        self.assertEqual(_room(two, {"reachPx": 400}), ["name", "none"])

    def test_an_object_shows_its_name_its_icon_or_nothing(self):
        self.assertEqual(_room([_object("🏠 Shed", 0, 0, 80)]), ["name"])
        self.assertEqual(_room([_object("🏠 Shed", 0, 0, 40)]), ["icon"])
        self.assertEqual(_room([_object("🏠 Shed", 0, 0, 14)]), ["icon"])
        self.assertEqual(_room([_object("🏠 Shed", 0, 0, 13)]), ["none"])

    def test_one_of_a_kind_nearby_is_labelled(self):
        """As a plan drawing labels one bench of a row."""
        benches = [_object("💺 Bench", x, 0, 20) for x in (0, 30, 60)]
        benches.append(_object("💺 Bench", 600, 0, 20))
        self.assertEqual(_room(benches), ["icon", "none", "none", "icon"])

    def test_no_label_covers_another(self):
        got = _room([dict(_area("Small bed", 0, 0, 100, 40), ring=_ring(100, 40)),
                     _area("Big bed", 30, 10, 200, 80)])
        self.assertEqual(got, ["none", "name"], "the bigger area first")
        got = _room([_area("Meadow", 0, 0, 200, 80), _object("🏠 Shed", 20, 0, 90)])
        self.assertEqual(got, ["name", "none"], "the shed's name and icon both covered")
        got = _room([_area("Meadow", 0, 0, 200, 80), _object("🏠 Shed", 60, 0, 90)])
        self.assertEqual(got, ["name", "icon"], "its icon clears what its name did not")

    def test_the_outline_comes_first_then_its_sides(self):
        lot = {"kind": "lot", "text": "⬡ 900 m²", "x": 0, "y": 0, "w": 90, "h": 24}
        side = {"kind": "edge", "text": "30 m", "x": 10, "y": 0, "w": 40, "h": 18, "span": 200}
        meadow = dict(_area("Meadow", 0, 10, 300, 40), ring=_ring(120, 40, 0, 10))
        self.assertEqual(_room([meadow, side, lot]), ["none", "none", "name"])

    def test_an_areas_name_steps_out_from_under_one_that_came_first(self):
        """F481, V5.13. The outline's area beside the pin lay on the name of
        the yard's own house, and the house had none on the map."""
        lot = {"kind": "lot", "text": "⬡ 517 m²", "x": 0, "y": 0, "w": 90, "h": 24}
        house = dict(_area("🏠 House", 0, 8, 400, 200), ring=_ring(400, 200, 0, 8))
        how, aside = _asides([house, lot], [])
        self.assertEqual(how, ["name", "name"])
        dx, dy = aside[0]
        self.assertTrue(8 + dy - 10 >= 12 or abs(dx) >= 85, (dx, dy))
        self.assertLessEqual(abs(dx) + abs(dy), 30, "no farther than it must")
        # A named thing keeps to where it stands: only an area has ground to
        # step on.
        shed = _object("🏠 Shed", 0, 0, 90)
        self.assertEqual(_asides([shed, lot], [])[0], ["none", "name"])
        # ... and none steps farther than LABEL_ASIDE_PX from its middle.
        crowd = [dict(lot, x=x, y=y) for x in range(-180, 181, 60)
                 for y in range(-120, 121, 20)]
        self.assertEqual(_asides([house] + crowd, [])[0][0], "none")

    def test_the_outlines_area_steps_out_from_under_the_pin(self):
        """The pin of a house lot stands about the lot's middle, on the figure
        a person drew the outline for (V5.13)."""
        lot = {"kind": "lot", "text": "⬡ 389 m²", "w": 74, "h": 24}
        pin = [-12, -41, 13, 0]                      # its point at 0, 0
        for x, y in ((0, 0), (14, -6), (-30, -20), (8, -44), (40, -20)):
            it = dict(lot, x=x, y=y)
            how, aside = _asides([it], [pin])
            self.assertEqual(how, ["name"], (x, y))
            dx, dy = aside[0]
            self.assertTrue(not dx or not dy, "straight across or straight along")
            box = [x + dx - 37, y + dy - 12, x + dx + 37, y + dy + 12]
            self.assertTrue(box[2] <= pin[0] or pin[2] <= box[0]
                            or box[3] <= pin[1] or pin[3] <= box[1], (x, y, dx, dy))
            self.assertLessEqual(abs(dx) + abs(dy), 41, (x, y, dx, dy))
        self.assertEqual(_asides([dict(lot, x=0, y=0)], [pin])[1], [[0, 14]],
                         "just under its point")
        self.assertEqual(_asides([dict(lot, x=0, y=60)], [pin])[1], [[0, 0]])

    def test_an_areas_name_steps_aside_only_on_its_own_ground(self):
        pin = [-12, -41, 13, 0]
        ring = [{"x": -60, "y": -40}, {"x": 60, "y": -40},
                {"x": 60, "y": 40}, {"x": -60, "y": 40}]
        self.assertEqual(_asides([dict(_area("Bed", 0, 0, 120, 80), ring=ring)], [pin]),
                         [["name"], [[0, 12]]])
        low = [dict(p, y=min(p["y"], 6)) for p in ring]
        how, aside = _asides([dict(_area("Bed", 0, 0, 120, 46), ring=low)], [pin])
        self.assertEqual((how, aside), (["none"], [[0, 0]]), "nowhere of its own to go")

    def test_a_name_at_the_widest_of_a_corner_bed_fits_its_arm(self):
        bed = dict(_area("Bed", 0, 0, 200, 200, w=36), size=20000)
        self.assertEqual(_room([dict(bed, room=9.9)]), ["none"], "a line is 20 px")
        self.assertEqual(_room([dict(bed, room=10)]), ["name"])

    def test_the_widest_place_of_an_area(self):
        """``areaSpot``: on the area, and no other place in it farther from its
        edges, whatever its shape and wherever it is drawn."""
        shapes = {"a corner": [(2, 12), (12, 12), (12, 14), (4, 14), (4, 24), (2, 24)],
                  "a wide foot": [(0, 0), (20, 0), (20, 6), (3, 6), (3, 20), (0, 20)],
                  "round a tree": [(0, 0), (9, 0), (9, 9), (0, 9), (0, 7), (7, 7),
                                   (7, 2), (0, 2)]}
        for lat, lng in ((53.5461, -113.4938), (51.0, 4.2)):
            metres = 111320
            across = metres * math.cos(math.radians(lat))
            for name, ring in shapes.items():
                points = [[lat + y / metres, lng + x / across] for x, y in ring]
                got = run_node("\n".join([
                    (_MAP / "11c-label-room.js").read_text(encoding="utf-8"),
                    f"console.log(JSON.stringify(areaSpot({json.dumps(points)})));"]))
                x, y = (got[1] - lng) * across, (got[0] - lat) * metres
                with self.subTest(name, at=(round(x, 2), round(y, 2))):
                    self.assertTrue(in_ring(x, y, ring))
                    best = max(_clear(i / 4, j / 4, ring) for i in range(0, 90)
                               for j in range(0, 100) if in_ring(i / 4, j / 4, ring))
                    self.assertGreater(_clear(x, y, ring), best - 0.03)

    def test_a_beds_name_does_not_stand_on_its_flowers(self):
        """V5.13: over plants it may cover a tenth of the bed and no more."""
        bed = _area("Front bed", 0, 0, 190, 90, w=98, h=26)            # 15 % of it
        under, beside = [[10, 4]], [[80, 30], [-70, 0]]
        self.assertEqual(_room([bed], {"plants": under}), ["none"])
        self.assertEqual(_room([bed], {"plants": beside}), ["name"])
        self.assertEqual(_room([bed]), ["name"], "an empty bed")
        big = _area("Front bed", 0, 0, 380, 180, w=98, h=26)           # 4 %
        self.assertEqual(_room([big], {"plants": under}), ["name"])
        # Only what is planted in: a side's length and the outline's area stay.
        lot = {"kind": "lot", "text": "⬡ 389 m²", "x": 0, "y": 0, "w": 74, "h": 24}
        self.assertEqual(_room([lot], {"plants": under}), ["name"])

    def test_a_name_under_a_scans_number_waits(self):
        tag = [-13, -13, 13, 13]
        self.assertEqual(_asides([_object("🌳 Tree", 0, 0, 90),
                                  _object("🌳 Tree", 400, 0, 90)], [tag])[0],
                         ["none", "name"])

    def test_every_item_gets_an_answer_in_its_place(self):
        items = [_object("💺 Bench", 0, 0, 2), _area("Meadow", 500, 0, 200, 80),
                 {"kind": "line", "text": "Saskatoon", "x": 900, "y": 0, "w": 60, "h": 18,
                  "span": 120, "size": 120}]
        self.assertEqual(_room(items), ["none", "name", "name"])


class TheWiring(unittest.TestCase):
    """Where the chunk is loaded and started, and what it reads off the
    builders. A rename in a builder fails here, not as a map whose labels
    all show again."""

    def test_loaded_after_the_turn_and_before_the_legend(self):
        page = (_ROOT / "html" / "map.html").read_text(encoding="utf-8")
        order = re.findall(r'<script src="(map/[^"]+)"', page)
        at = order.index("map/11c-label-room.js")
        self.assertEqual(order[at - 1], "map/11b-turn.js")
        self.assertEqual(order[at + 1], "map/12-legend.js")

    def test_started_before_the_legend(self):
        """So a zoom gives the labels their room before initLegend's zoomend
        lays the species numbers out round the labels shown."""
        core = (_MAP / "01-core.js").read_text(encoding="utf-8")
        self.assertLess(core.index("initLabelRoom();"), core.index("initLegend();"))

    def test_a_label_is_sized_to_its_words_and_centred(self):
        page = (_ROOT / "html" / "map.html").read_text(encoding="utf-8")
        rule = page[page.index(".pd-room {"):]
        rule = rule[:rule.index("}")]
        for line in ("width: auto !important", "height: auto !important",
                     "margin: 0 !important", "translate: -50% -50%"):
            self.assertIn(line, rule)
        icon = page[page.index(".label-icon-only {"):]
        icon = icon[:icon.index("}")]
        for line in ("background: none", "border: 0", "padding: 0", "font-size: 0"):
            self.assertIn(line, icon)

    def test_what_it_reads_off_the_builders(self):
        features = (_MAP / "05-features.js").read_text(encoding="utf-8")
        yard = (_MAP / "05b-yard.js").read_text(encoding="utf-8")
        boundary = (_MAP / "02-boundary.js").read_text(encoding="utf-8")
        for text in ("className: 'structure-label'", "className: 'shape-label'",
                     '<span class="struct-icon">', "mainLayer._struct = {",
                     "sizeM: sizeM,", "widthM: widthM,", "polygon._shape = {",
                     "areaM2: areaM2,"):
            self.assertIn(text, features)
        # A tree's new icon is a new element, with no event: it asks.
        self.assertIn("scheduleLegend(); scheduleLabelRoom();", features)
        for text in ("className: 'hedgerow-label'", "group._lineMain = mainLine;"):
            self.assertIn(text, yard)
        for text in ("labelsLayer: labelsLayer, areaLabel: areaLabel",
                     "points: pts,", "var midLat = (a[0] + b[0]) / 2;"):
            self.assertIn(text, boundary)


def _chromium():
    from tests.test_scene3d_render import _find_chromium
    return _find_chromium()


@unittest.skipIf(_chromium() is None, "no Chromium binary (set CHROME= to run this gate)")
class OnTheMap(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        cls.m = _run_probe("label_room_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def shown(self, view, text):
        return self.m[view]["shown"][text]

    def test_every_label_drawn_is_given_room(self):
        self.assertTrue(self.m["declared"])
        self.assertEqual(self.m["drawn"], 18)

    def test_far_off_only_the_outlines_area(self):
        far = dict(self.m["far"]["shown"])
        self.assertEqual(far.pop("⬡ 2391 m²"), "name")
        for text, how in far.items():
            self.assertEqual(set(how) if isinstance(how, list) else {how}, {"none"}, text)

    def test_a_short_side_waits_for_a_closer_zoom(self):
        self.assertEqual(self.shown("middling", "60 m"), "name")
        self.assertEqual(self.shown("close", "4.0 m"), "none")
        self.assertEqual(self.shown("closer", "4.0 m"), "name")

    def test_an_area_is_named_where_it_fits(self):
        self.assertEqual(self.shown("middling", "Rain meadow"), "none")
        self.assertEqual(self.shown("close", "Rain meadow"), "name")
        self.assertEqual(self.shown("close", "Garden court"), ["none"] * 4)
        # Closer, one name for the three pieces side by side, and one for the
        # piece in the far corner.
        self.assertEqual(self.shown("closer", "Garden court"), ["name", "name", "none", "none"])
        self.assertEqual(self.m["named_before"], ["gc2"], "the biggest of the three")

    def test_a_planted_areas_name_waits_for_a_closer_zoom(self):
        """V5.13. And comes back when its plants are switched off or go."""
        self.assertEqual(self.m["planted"], {
            "close": "none", "off": "name", "on": "none", "closer": "name",
            "gone": "name"})

    def test_a_bed_round_a_corner_is_named_on_its_own_ground(self):
        """The middle of its box is outside it, and until V5.13 it had no name
        at any zoom: the use test's back beds, both of them round a corner."""
        for view in ("far", "middling"):
            self.assertEqual(self.shown(view, "Corner bed"), "none", view)
        self.assertEqual(self.shown("closer", "Corner bed"), "name")
        x, y = self.m["corner"]["at"]
        self.assertTrue(in_ring(x, y, [(2, 12), (12, 12), (12, 14), (4, 14),
                                       (4, 24), (2, 24)]), (x, y))

    def test_a_trees_crown_is_not(self):
        """The owner's park has a dozen crowns off the city's map with a line
        of words each: the bed's new rule named one more of them."""
        self.assertEqual(self.m["crown"], "none")

    def test_a_dragged_outline_takes_its_name_along(self):
        got = self.m["corner"]
        for axis in (0, 1):
            self.assertAlmostEqual(got["dragged"][axis] - got["at"][axis],
                                   (6, 3)[axis], delta=0.1)

    def test_over_the_photo_an_edge_is_light(self):
        """F481: a bed's dark green edge on a dark lawn could not be found. On
        the photo it is its own colour most of the way to white, a building
        keeps its dashes, what is picked is yellow, and off the photo all is as
        it was."""
        got = self.m["photo"]
        self.assertEqual(got["map"], ["#2e7d32", "#4caf50", "#5d4037"])
        bed, outline, house = got["photo"]
        for edge in (bed, outline):
            light = [int(edge[i:i + 2], 16) for i in (1, 3, 5)]
            self.assertGreater(min(light), 185, edge)
            self.assertEqual(max(light), light[1], "still a green")
        self.assertEqual(house, "#5d4037")
        self.assertEqual(got["drawn_on_it"], bed)
        self.assertEqual(got["picked"], "#fdd835")
        self.assertEqual(got["back"], got["map"])

    def test_objects_by_their_size_on_screen(self):
        self.assertEqual(self.shown("middling", "🏠 Shed"), "none")
        self.assertEqual(self.shown("close", "🏠 Shed"), "icon")
        self.assertEqual(self.shown("closer", "🏠 Shed"), "name")
        self.assertEqual(self.shown("close", "🌳 Bur oak"), "name")
        self.assertEqual(self.shown("close", "💺 Bench"), ["icon", "none", "none"])
        self.assertEqual(self.shown("closer", "💺 Bench"), ["icon", "none", "none"])

    def test_a_hedge_named_along_its_length(self):
        self.assertEqual(self.shown("far", "Saskatoon"), "none")
        self.assertEqual(self.shown("close", "Saskatoon"), "name")

    def test_no_label_covers_another(self):
        for view in ("far", "middling", "close", "closer"):
            self.assertEqual(self.m[view]["overlapping"], 0, view)

    def test_a_label_is_centred_on_what_it_names_and_sized_to_its_words(self):
        for view in ("far", "middling", "close", "closer"):
            at = self.m[view]["placement"]
            self.assertLessEqual(at["off"], 1, view)
            self.assertGreaterEqual(at["narrowest"], 12, view)

    def test_a_pan_changes_nothing(self):
        self.assertTrue(self.m["pan_same"])

    def test_something_drawn_later_is_given_room(self):
        self.assertEqual(self.m["added"], {"pond": "icon", "barrel": "none"})

    def test_a_label_moved_in_place_is_given_room_again(self):
        self.assertEqual(self.m["moved"], {"before": "icon", "after": "none", "overlapping": 0})

    def test_a_tree_switched_to_evergreen_keeps_its_room(self):
        self.assertEqual(self.m["switched"], "name")

    def test_the_pin_does_not_stand_on_the_outlines_area(self):
        """Set down on the label's middle, dragged off it, and taken away."""
        got = self.m["pin"]
        self.assertEqual(got["set"], {"how": "name", "covered": False, "off": got["set"]["off"]})
        self.assertGreater(got["set"]["off"], 5)
        self.assertEqual(got["dragged"], {"how": "name", "covered": False, "off": 0})
        self.assertEqual(got["gone"]["off"], 0)

    def test_the_words_under_a_scans_numbers_wait_until_it_closes(self):
        self.assertEqual(self.m["scan"]["before"], ["name", "name"])
        self.assertEqual(self.m["scan"]["open"], ["none", "none"])
        self.assertEqual(self.m["scan"]["closed"], ["name", "name"])

    def test_a_name_taken_away_passes_to_a_piece_nearby(self):
        self.assertTrue(self.m["named_after"])
        self.assertNotIn("gc2", self.m["named_after"])


if __name__ == "__main__":
    unittest.main()
