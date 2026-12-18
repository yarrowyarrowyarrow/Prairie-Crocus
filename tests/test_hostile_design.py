"""A design file somebody sends is not trusted (V4.32).

Until V4.32 a ``.perma.geojson`` whose coordinate was a string ran as script in
the map page, and a contour's "colour" went into the page as markup; the map
is a local page that can read local files. Three lines now stand in the way,
and each is held here:

1. ``design_safety.check`` at ``project.load_project``, before a design is
   drawn or remembered;
2. ``map_js._num`` on every coordinate a builder writes into script;
3. the page's own escaping, for the two places a file's words reach markup.

See docs/plans/V4.32-a-design-file-is-not-trusted.md.
"""
import ast
import inspect
import json
import os
import pathlib
import tempfile
import unittest

from src import design_safety, map_js, project, site_photo
from tests._support import parsed, run_node, skip_without_node

_ROOT = pathlib.Path(__file__).resolve().parent.parent
#: What the proof used: closes the call it lands in and starts another.
PAYLOAD = "0);window.__pwned=1;//"
MARKUP = '#000"><img src=x onerror="window.__pwned=1">'


def _design(*features, **site):
    props = {"site_config": site} if site else {}
    return {"type": "FeatureCollection", "properties": props,
            "features": list(features)}


def _plant(lat=53.5, lng=-113.5, **props):
    props.setdefault("element_type", "plant")
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": props}


class TheDoorRefusesWhatIsNotADesign(unittest.TestCase):
    def _refused(self, data):
        with self.assertRaises(design_safety.UnsafeDesign):
            design_safety.check(data)

    def test_a_string_coordinate_is_refused(self):
        self._refused(_design(_plant(lat=PAYLOAD)))
        self._refused(_design(_plant(lng="-113.5")))

    def test_it_is_refused_at_any_depth_of_a_geometry(self):
        ring = [[-113.5, 53.5], [-113.4, 53.5], [-113.4, PAYLOAD], [-113.5, 53.5]]
        self._refused(_design({
            "type": "Feature", "properties": {"element_type": "custom_shape"},
            "geometry": {"type": "Polygon", "coordinates": [ring]}}))

    def test_not_a_place_is_refused(self):
        for bad in (float("nan"), float("inf"), True, None, {"a": 1}):
            with self.subTest(bad=bad):
                self._refused(_design(_plant(lat=bad)))

    def test_the_site_pin_is_held_to_the_same(self):
        self._refused(_design(latitude=PAYLOAD, longitude=-113.5))
        self._refused(_design(latitude=53.5, longitude="x"))
        design_safety.check(_design(latitude=None, longitude=None))

    def test_a_file_that_is_not_a_design_is_refused(self):
        for bad in ([], "x", {"features": "x"}, {"features": ["x"]},
                    {"features": [], "properties": []},
                    {"features": [{"geometry": "x"}]},
                    {"features": [{"properties": "x"}]}):
            with self.subTest(bad=bad):
                self._refused(bad)

    def test_an_honest_design_passes_untouched(self):
        data = _design(_plant(common_name="Wild Bergamot", color="#aa33cc"),
                       _plant(color="green"), latitude=53.5, longitude=-113.5)
        before = json.dumps(data, sort_keys=True)
        self.assertIs(design_safety.check(data), data)
        self.assertEqual(json.dumps(data, sort_keys=True), before)

    def test_the_shipped_examples_pass(self):
        seen = 0
        for path in (_ROOT / "data" / "regions").glob("*/region.json"):
            pack = json.loads(path.read_text(encoding="utf-8"))
            for ex in pack.get("examples") or []:
                feats = ex.get("features")
                if feats:
                    design_safety.check({"features": feats})
                    seen += 1
        self.assertGreater(seen, 0, "no example with features was read")


class WhatIsOnlyOddIsQuietened(unittest.TestCase):
    def test_a_colour_that_is_not_one_is_dropped(self):
        contour = {"type": "Feature",
                   "geometry": {"type": "LineString",
                                "coordinates": [[-113.5, 53.5], [-113.4, 53.5]]},
                   "properties": {"element_type": "contour_line",
                                  "color": MARKUP, "elevation_m": 2}}
        with self.assertLogs(design_safety._log, "WARNING"):
            design_safety.check(_design(contour))
        self.assertNotIn("color", contour["properties"])
        drawn = project.project_to_map_data(_design(contour))["contours"][0]
        self.assertEqual(drawn["color"], "#795548", "the default, not the file's")

    def test_a_nested_colour_is_dropped_too(self):
        feat = _plant(style={"fillColor": "red;background:url(x)"},
                      custom_color="url(javascript:1)")
        with self.assertLogs(design_safety._log, "WARNING"):
            design_safety.check(_design(feat))
        self.assertEqual(feat["properties"]["style"], {})
        self.assertNotIn("custom_color", feat["properties"])

    def test_colours_the_app_writes_are_kept(self):
        for ok in ("#abc", "#aabbcc", "#aabbccdd", "green", "SaddleBrown"):
            self.assertTrue(design_safety.is_colour(ok), ok)
        for bad in ("", "#12", "rgb(1,2,3)", "red;x", '#000"', "a b", 5, None):
            self.assertFalse(design_safety.is_colour(bad), bad)

    def test_a_site_photo_that_is_an_address_is_not_drawn(self):
        for image in ("https://example.org/x.png?id=1", "file:///etc/passwd",
                      "javascript:alert(1)", 7):
            feat = {"type": "Feature", "geometry": None,
                    "properties": {"element_type": "site_photo", "image": image,
                                   "bbox": {}}}
            self.assertIsNone(site_photo.overlay_payload(feat), image)
            with self.assertLogs(design_safety._log, "WARNING"):
                design_safety.check(_design(feat))
            self.assertNotIn("image", feat["properties"])

    def test_an_embedded_site_photo_is_drawn(self):
        feat = {"type": "Feature", "geometry": None,
                "properties": {"element_type": "site_photo",
                               "image": "data:image/jpeg;base64,AAAA"}}
        design_safety.check(_design(feat))
        self.assertEqual(site_photo.overlay_payload(feat)["image"],
                         "data:image/jpeg;base64,AAAA")


class EveryDoorGoesThroughIt(unittest.TestCase):
    def _saved(self, data):
        fd, path = tempfile.mkstemp(suffix=".perma.geojson")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f)
        self.addCleanup(os.remove, path)
        return path

    def test_load_project_refuses_the_file(self):
        with self.assertRaises(ValueError):
            project.load_project(self._saved(_design(_plant(lat=PAYLOAD))))

    def test_load_project_still_opens_an_honest_one(self):
        data = project.load_project(self._saved(_design(_plant())))
        self.assertEqual(len(data["features"]), 1)

    def test_nothing_else_reads_a_design_file(self):
        """``load_project`` is the one reader, so the check is on every door.
        A second ``json.load`` of a design elsewhere would walk round it."""
        text, _ = parsed(_ROOT / "src" / "project.py")
        self.assertIn("design_safety.check(data)", text)
        for name in ("src/permadesign_api.py", "src/mcp_server.py",
                     "src/start_flow.py", "src/app.py",
                     "src/controllers/persistence.py"):
            src, _ = parsed(_ROOT / name)
            self.assertFalse("json.load(" in src,
                             f"{name} reads a file itself: send it through "
                             f"project.load_project")


class EveryNumberInTheMapScriptIsANumber(unittest.TestCase):
    #: A placeholder may be a call to one of these and nothing else...
    SAFE_CALLS = {"_num", "_jsstr", "_jsobj", "_jslit", "_jsbool", "int",
                  "float"}
    #: ...or one of these names, each built from the helpers a line above.
    BUILT = {"v", "fit_lit", "color", "group", "community", "color_arg",
             "group_arg", "community_arg"}

    def test_num_refuses_what_is_not_one(self):
        for bad in (PAYLOAD, "53.5,(x=1)", float("nan"), float("inf"), None,
                    True, [1]):
            with self.subTest(bad=bad), self.assertRaises((ValueError, TypeError)):
                map_js._num(bad)
        self.assertEqual(map_js._num(53.5), "53.5")
        self.assertEqual(map_js._num(-113), "-113.0")

    def test_no_builder_writes_a_bare_value_into_script(self):
        _, tree = parsed(_ROOT / "src" / "map_js.py")
        loose = []
        for fn in ast.walk(tree):
            if not isinstance(fn, ast.FunctionDef) or fn.name == "_jsobj":
                continue
            for node in ast.walk(fn):
                if not isinstance(node, ast.FormattedValue):
                    continue
                v = node.value
                if isinstance(v, ast.Call) and getattr(v.func, "id", "") in self.SAFE_CALLS:
                    continue
                if isinstance(v, ast.Name) and v.id in self.BUILT:
                    continue
                if isinstance(v, ast.Call) and ast.unparse(v) in (
                        "json.dumps(token)", "', '.join(args)"):
                    continue
                if isinstance(v, ast.IfExp):     # -1 if x is None else int(x)
                    continue
                loose.append(f"{fn.name}:{node.lineno} {{{ast.unparse(v)}}}")
        self.assertEqual(loose, [], "wrap a number in _num() or int(), a "
                                    "string in _jsstr(), an object in _jsobj()")

    def test_every_builder_that_takes_a_place_refuses_a_string(self):
        places = {"lat", "lng", "from_lat", "from_lng", "to_lat", "to_lng"}
        tried = 0
        for name, fn in inspect.getmembers(map_js, inspect.isfunction):
            params = inspect.signature(fn).parameters
            for bad in places & set(params):
                kwargs = {}
                for p, spec in params.items():
                    if p == bad:
                        kwargs[p] = PAYLOAD
                    elif p in places:
                        kwargs[p] = 53.5
                    elif spec.default is inspect.Parameter.empty:
                        kwargs[p] = {"plant_id": 1, "zoom": 14}.get(
                            p, {} if "def" in p or "data" in p else "x")
                with self.subTest(builder=name, bad=bad):
                    with self.assertRaises((ValueError, TypeError)):
                        fn(**kwargs)
                    tried += 1
        self.assertGreaterEqual(tried, 20, "the builders were not found")


@skip_without_node
class ThePageEscapesWhatAFileWrote(unittest.TestCase):
    def test_a_contour_label_takes_only_a_colour(self):
        text = (_ROOT / "html" / "map" / "06-overlays.js").read_text(encoding="utf-8")
        strip = "String(color).replace(/[^#\\w]/g, '')"
        self.assertEqual(text.count("color:' + " + strip), 2,
                         "both contour labels strip the colour they are given")
        self.assertNotIn("color:' + color + '", text)
        out = run_node(
            "const color = %s;\nconsole.log(JSON.stringify(%s));"
            % (json.dumps(MARKUP), strip))
        self.assertRegex(out, r"^[#\w]*$")

    def test_escH_is_safe_inside_an_attribute(self):
        text = (_ROOT / "html" / "map" / "03-plants.js").read_text(encoding="utf-8")
        start = text.index("function escH(s)")
        body = text[start:text.index("\n    }", start) + 6]
        out = run_node(
            "const document = {createElement: () => ({set textContent(v) {"
            " this.innerHTML = v.replace(/&/g,'&amp;').replace(/</g,'&lt;')"
            ".replace(/>/g,'&gt;'); }})};\n" + body +
            "\nconsole.log(JSON.stringify(escH(%s)));" % json.dumps(MARKUP))
        for ch in '<>"\'':
            self.assertNotIn(ch, out)

    def test_the_3d_tip_writes_text_not_markup(self):
        text = (_ROOT / "html" / "scene3d" / "01-core.js").read_text(encoding="utf-8")
        start = text.index("const hit = scenePick(ev.clientX, ev.clientY);")
        tip = text[start:text.index("tip.innerHTML = html;", start)]
        for raw in ("+ info.name +", "' ' + info.on ", "+ info.beat +",
                    "+ info.size +", "html = hit.name"):
            self.assertNotIn(raw, tip)
        self.assertGreaterEqual(tip.count("esc("), 5)


if __name__ == "__main__":
    unittest.main()
