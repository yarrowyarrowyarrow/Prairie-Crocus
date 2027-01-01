"""
tests/test_insect_forms.py — every insect has a body of its own (V5.30, F173;
docs/plans/V5.30-insects-with-bodies-of-their-own.md).

Python says which body, colours and length a kind has (``src/insect_forms.py``, and
``src/lep_looks.py`` for butterflies and moths), by name; the viewer builds what the name
says (``html/scene3d/21b-insects.js`` to ``21f-scalewings.js``, and the wings'
``06ca-lepwings.js``). A name the one side uses and the other has not breaks nothing that
anybody is told of: it is a beetle without its stripes, or a wasp in a hoverfly's body. So
the catalogue's insects are all built here, by the viewer's own code under Node (two
seconds for the lot), and the build listens:

* whatever a builder asks a table for and does not find,
* whatever Python says of a look and no builder reads,
* whatever the viewer can draw and no animal wears,

and each is a failure with the name in it. What was built is measured besides: every number a
number, feet on the ground, the head in front, wings on both sides, and no more triangles
than an insect is worth.

A genus nobody has looked at is not a failure: it is drawn as the plainest of its group
(``insect_forms.GROUPS``). A row for a genus the catalogue no longer has is one, for that is
how a bee that is renamed loses its looks.
"""

import json
import os
import pathlib
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tests._support import run_node, skip_without_node, temp_db  # noqa: E402

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_CORE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.core.js"

#: In the order the page loads them, but for 21-critters.js, whose two tables the others add to.
_CHUNKS = ("06c-flyer.js", "06ca-lepwings.js", "07d-figures.js", "21-critters.js", "21b-insects.js",
           "21c-insectforms.js", "21d-crawlers.js", "21e-hoppers.js", "21f-scalewings.js")

#: The tables a name from Python is looked up in.
_TABLES = ("IN_FORMS", "IN_MAKERS", "_IN_LINES", "_IN_BANDS", "IN_CASES", "IN_CLOAKS",
           "IN_LAID", "IN_DOTS", "IN_TINTS", "_IN_PAINT", "IN_FEEL", "IN_POSES",
           "LEP_TOP", "LEP_UNDER")

#: What a builder may ask a table for and not find there, for it draws it another way: a plain
#: winged insect names no maker, a wing marked beneath as it is above asks for the upper side's,
#: a fly's and a wasp's feelers are drawn where the others are asked for, and wings that are
#: folded away are laid by `inScaleWings`, not held in a pose.
_ANOTHER_WAY = {
    "IN_MAKERS": {"undefined"},
    "IN_DOTS": {"undefined"},
    "IN_FEEL": {"stub", "horn"},
    "IN_POSES": {"jet", "side", "wrap", "tee", "roof", "delta"},
    "LEP_UNDER": {"", "undefined", "checker"},
}

#: The body colours every row gives, which a part with a colour of its own covers.
_BASE = {"body", "abdomen"}

#: Which maker builds which kinds.
_MAKES = {"winged": {"bee", "fly", "wasp"}, "lep": {"butterfly", "moth"}, "beetle": {"beetle"},
          "bug": {"bug"}, "crowd": {"bug"}, "ant": {"ant"}, "hopper": {"grasshopper"}}

#: What one may weigh, in triangles and in drawings. There are two dozen in a yard at the most,
#: and a hand-made plant beside them is some thousands.
_TRIANGLES, _DRAWINGS = 7000, 5

_BODY = """
// A canvas that takes whatever is painted on it.
const pen = new Proxy({}, {
  get: (t, k) => (k in t ? t[k] : /^create/.test(k) ? () => ({ addColorStop() {} })
    : k === 'getImageData' ? (x, y, w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }) : () => {}),
  set: (t, k, v) => { t[k] = v; return true; } });
const missed = {}, unused = new Set(), unheard = {}, unsaid = new Set(), rows = [];
let now = '', heard = new Set();

// Each table tells what it was asked for and had not, and which of its rows nobody asked for.
for (const [name, table] of Object.entries({ %(tables)s })) {
  for (const k of Object.keys(table)) {
    const v = table[k], id = name + '.' + k;
    unused.add(id);
    Object.defineProperty(table, k, { configurable: true, enumerable: true, get() { unused.delete(id); return v; } });
  }
  Object.setPrototypeOf(table, new Proxy({}, { get(t, k) {
    if (typeof k === 'string') (missed[name] = missed[name] || {})[k] = now;
    return undefined;
  } }));
}
// … and a look, which of its words were read.
const look = inLook;
inLook = (app) => new Proxy(look(app), { get(t, k) { heard.add(k); return t[k]; } });
const paint = lepPaint;
lepPaint = (g, which, under, app, w, h) => paint(g, which, under, new Proxy(app, { get(t, k) { if (typeof k === 'string' && !_LEP_SAYS.includes(k)) unsaid.add(k); return t[k]; } }), w, h);

const v = new THREE.Vector3(), EYE = Math.fround(IN_EYE[0]), APPS = %(apps)s;
for (const [name, app] of APPS) {
  now = name; heard = new Set();
  const g = makeInsect(app), U = g.userData, away = new Set((U.air || []).concat(U.pose ? [] : (U.wings || []).map((w) => w.pivot)));
  for (const k of Object.keys(app.look || {})) if (!heard.has(k)) (unheard[k] = unheard[k] || []).push(name);
  const row = { name, kind: app.kind, form: app.form, of: (IN_FORMS[app.form] || {}).of || 'winged', anim: U.anim, long: U.long, bad: 0, tris: 0, draws: 0, low: 9, x: 0, eye: null, sides: [], folds: (U.folds || []).length, pose: !!U.pose };
  let n = 0, sum = 0, eyes = 0, ez = 0;
  g.updateMatrixWorld(true);
  g.traverse((o) => {
    if (!o.isMesh) return;
    const G = o.geometry, P = G.attributes.position, S = G.attributes.aShine, I = G.index, body = o.name === 'body';
    for (const a of Object.values(G.attributes)) for (const q of a.array) if (!Number.isFinite(q)) row.bad++;
    for (const i of I.array) if (i >= P.count) row.bad++;
    let seen = true; for (let p = o; p; p = p.parent) if (away.has(p)) seen = false;
    if (!seen) return;
    row.tris += I.count / 3; row.draws++;
    for (let i = 0; i < P.count; i++) {
      v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld);
      if (!U.pose || body || o.name === 'legs') row.low = Math.min(row.low, v.y);
      if (!body) continue;
      n++; sum += v.x;
      if (S && S.getX(i) === EYE) { eyes++; ez += v.z; }
    }
  });
  row.x = sum / n; if (eyes) row.eye = ez / eyes;
  for (const w of U.wings || []) {
    const box = new THREE.Box3(); w.pivot.traverse((o) => { if (o.isMesh) box.expandByObject(o, true); });
    row.sides.push([w.sign, (box.min.x + box.max.x) / 2 * w.sign > 0 && !box.isEmpty()]);
  }
  rows.push(row);
}
// A scene that names no form, or one that this viewer has not.
const plain = {}, told = JSON.parse(JSON.stringify(missed));
for (const kind of %(kinds)s) { plain[kind] = [makeInsect({ kind }), makeInsect({ kind, form: 'nobody' })].map((g) => !!(g && g.children.length)); }
// What one flies as, of every butterfly and moth: whose body is in other colours than in the yard?
const flown = [0, []];
for (const [name, app] of APPS) if (app.kind === 'butterfly' || app.kind === 'moth') {
  const worn = new Set(), own = _lepBody(app);
  makeButterflyAvatar(app.kind === 'moth', app, 0).traverse((o) => { if (o.material && o.material.color) worn.add(o.material.color.getHex()); });
  flown[0]++; if (!['thorax', 'abdomen', 'legs', 'feelend'].every((k) => worn.has(new THREE.Color(own[k]).getHex()))) flown[1].push(name);
}
console.log(JSON.stringify({ rows, flown, missed: told, unheard, unused: [...unused], unsaid: [...unsaid], plain, edges: Object.keys(_IN_EDGES).filter((k) => !Object.keys(_IN_BANDS).includes(k)),
  makers: Object.fromEntries(Object.keys(IN_FORMS).map((k) => [k, IN_FORMS[k].of || 'winged'])) }));
"""


def _animals() -> list:
    """Each of the catalogue's animals, with the looks the 3D gives it."""
    from src import scene_wildlife as W
    from src.catalogue_reads import FRESH
    from src.db import plants
    conn = plants.get_connection()
    rows = [dict(r) for r in conn.execute(
        "SELECT * FROM fauna ORDER BY scientific_name")]
    conn.close()
    bees, leps, kinds = FRESH.bee_morphology(), FRESH.lep_morphology(), FRESH.lep_kinds()
    return [(r, W._appearance_for(r, {"bee": bees, "lepidoptera": leps}.get(r["taxon"], {}).get(r["id"]),
                                  lep_kind=kinds.get(r["id"]))) for r in rows]


def _named(name: str, chunk: str) -> set:
    """The words in one of the viewer's lists: a set's, or an object's own."""
    found = re.search(r"^const %s = (.*?[})]);" % re.escape(name), (_S3D / chunk).read_text(encoding="utf-8"), re.M | re.S)
    assert found, f"{name} is not in {chunk}"
    if found.group(1).startswith("new Set("):
        return set(re.findall(r"'(\w+)'", found.group(1)))
    flat = re.sub(r"'[^']*'|//[^\n]*", "", found.group(1)[1:-1])
    while "{" in flat:
        flat = re.sub(r"\{[^{}]*\}", "", flat)
    return set(re.findall(r"(\w+):", flat))


class _Catalogue(unittest.TestCase):
    """The catalogue's animals, read once."""
    every: list = []
    animals: list = []          # (its insects)

    @classmethod
    def setUpClass(cls):
        if not _Catalogue.every:
            temp_db()
            from src.db import plants
            plants.init_db()
            _Catalogue.every = _animals()
            _Catalogue.animals = [a for a in _Catalogue.every if a[0]["taxon"] in ("bee", "lepidoptera", "other_insect")]


class TestTheTablesAndTheCatalogue(_Catalogue):
    """Python's side alone."""

    def test_no_row_is_for_nobody(self):
        """A genus renamed or taken out of the catalogue leaves its row behind, and is drawn as
        the plainest of its group from then on."""
        from src import insect_forms, lep_looks
        names = {"bee": set(), "lepidoptera": set(), "other_insect": set()}
        for row, _ in self.animals:
            names[row["taxon"]].add(" ".join(row["scientific_name"].split()[:2]))
        genera = {t: {n.split(" ")[0] for n in of} for t, of in names.items()}
        for what, rows, known in (
                ("insect_forms.GENUS", insect_forms.GENUS, genera["other_insect"]),
                ("insect_forms.SPECIES", insect_forms.SPECIES, names["other_insect"]),
                ("insect_forms.BEES", insect_forms.BEES, genera["bee"]),
                ("insect_forms.CUCKOOS", insect_forms.CUCKOOS, genera["bee"]),
                ("lep_looks.GENUS", lep_looks.GENUS, genera["lepidoptera"]),
                ("lep_looks.SPECIES", lep_looks.SPECIES, names["lepidoptera"])):
            with self.subTest(what):
                self.assertEqual(sorted(set(rows) - known), [], f"{what} has rows for animals the catalogue has not: was one renamed?")

    def test_nobody_has_looked_at_it_yet(self):
        """A new arrival is drawn as the plainest of its group, and each group has one."""
        from src import fauna_body_plan, insect_forms, lep_looks
        for group, kind in fauna_body_plan._KIND.items():
            app = fauna_body_plan.insect_appearance(group, "Novum animal")
            self.assertEqual((app["kind"], app["form"]), (kind, insect_forms.GROUPS[group]["form"]))
            self.assertGreater(app["mm"], 0)
        for kind in ("butterfly", "moth", "skipper"):
            app = lep_looks.look_for("Nova volans", kind)
            self.assertTrue(app.get("form") and app.get("wings") and app["mm"] > 0, (kind, app))
        self.assertEqual(insect_forms.bee_look("Nova")["form"], "bee")

    def test_an_estimate_stays_out_of_the_catalogue(self):
        """P9: the tables are a likeness. Nothing but the 3D reads them."""
        readers = set()
        for path in (pathlib.Path(ROOT) / "src").rglob("*.py"):
            if re.search(r"\b(insect_forms|lep_looks)\b", "\n".join(
                    line for line in path.read_text(encoding="utf-8").splitlines()
                    if re.match(r"\s*(from|import)\b|\s+lep_looks|.*\bimport\b.*(insect_forms|lep_looks)", line))):
                readers.add(path.name)
        self.assertLessEqual(readers, {"scene_wildlife.py", "fauna_body_plan.py"})

    def test_every_kind_has_a_heading_and_a_way_to_go(self):
        """A kind the list beside the picture has no heading for is counted and named nowhere, and
        one that `insectGoes` has no row for flies as a bee does."""
        every = {app["kind"] for _, app in self.every}
        insects = {app["kind"] for _, app in self.animals}
        self.assertEqual(_named("_KIND_LABEL", "19-roster.js"), every)
        self.assertEqual(_named("INSECT_KINDS", "07-wildlife.js"), insects)
        self.assertEqual(_named("GOES", "21h-goings.js"), insects | {"crowd"})


@skip_without_node
class TestEveryInsectIsBuilt(_Catalogue):
    """The viewer's side, with the animals of Python's."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        looks = {}
        for row, app in cls.animals:                # (what differs only in how long it is, is built once)
            bare = {k: v for k, v in app.items() if k not in ("mm", "size", "body_length_mm")}
            looks.setdefault(json.dumps(bare, sort_keys=True), (row["scientific_name"], bare))
        cls.looks = list(looks.values())
        kinds = sorted({app["kind"] for _, app in cls.animals})
        code = "".join((_S3D / name).read_text(encoding="utf-8") for name in _CHUNKS)
        body = _BODY % {"tables": ", ".join(_TABLES), "apps": json.dumps(cls.looks), "kinds": json.dumps(kinds)}
        cls.out = run_node(
            "(async () => {\nconst THREE = await import(%s);\nconst document = { createElement: () => ({ getContext: () => pen }) };\n%s\n%s\n"
            "})().catch((e) => { console.error(e); process.exit(1); });" % (json.dumps(_CORE.as_uri()), code, body))

    def test_every_name_is_known(self):
        """What a builder asked a table for and did not find."""
        missed = {t: set(names) - _ANOTHER_WAY.get(t, set()) for t, names in self.out["missed"].items()}
        missed["_IN_LINES"] = {k for k in missed.get("_IN_LINES", ()) if "," not in k}          # (a line given as its points)
        cloaks, laid = missed.pop("IN_CLOAKS", set()), missed.pop("IN_LAID", set())             # (a bug's mark is the one or the other)
        missed["marks"] = cloaks & laid
        self.assertEqual({t: sorted(names) for t, names in missed.items() if names}, {},
                         "Python gives a look a name that the viewer has no drawing for")
        self.assertEqual(self.out["edges"], [], "an edge for bands that are in no table")

    def test_every_word_of_a_look_is_read(self):
        """What Python says of an insect and no builder asks for."""
        unheard = {k: names[:5] for k, names in self.out["unheard"].items() if k not in _BASE}
        self.assertEqual(unheard, {}, "said of these, and drawn on nobody")
        self.assertEqual(self.out["unsaid"], [], "painted on a wing and not in _LEP_SAYS: two looks would share one sheet")

    def test_every_drawing_is_worn(self):
        """What the viewer can draw and no animal has."""
        self.assertEqual(sorted(set(self.out["unused"]) - {"IN_MAKERS.winged"}), [], "nobody in the catalogue wears these")

    def test_a_name_nobody_knows_is_still_an_insect(self):
        """An older scene that names no body, and a newer one that names one this viewer has not."""
        self.assertEqual(self.out["plain"], {kind: [True, True] for kind in self.out["plain"]})
        self.assertGreater(len(self.out["plain"]), 8)

    def test_each_is_built_by_its_own_kind_of_builder(self):
        from src import insect_forms
        wrong = [(r["name"], r["kind"], r["form"]) for r in self.out["rows"] if r["kind"] not in _MAKES[r["of"]]]
        self.assertEqual(wrong, [])
        makers = self.out["makers"]
        self.assertEqual({f for f, of in makers.items() if of == "crowd"}, set(insect_forms.CROWDS))
        for name in ("_HOVERS", "_HANGS"):
            self.assertLessEqual(_named(name, "21h-goings.js"), set(makers), name)

    def test_what_one_flies_as_is_the_same_animal(self):
        """Until V5.30 one brown was every butterfly's body there, and another every moth's."""
        flew, other = self.out["flown"]
        self.assertGreater(flew, 200)
        self.assertEqual(other, [], "flown in other colours than it has in the yard")

    def test_what_was_built(self):
        """Every number a number, feet on the ground, the head in front, a wing on each side."""
        self.assertGreater(len(self.out["rows"]), 600)
        faults = []
        for r in self.out["rows"]:
            crowd, flies = r["of"] == "crowd", r["of"] not in ("crowd", "ant")
            if r["bad"]:
                faults.append(f"{r['name']} ({r['form']}): {r['bad']} numbers that are none")
                continue
            for bad, what in (
                    (r["tris"] > _TRIANGLES or r["draws"] > _DRAWINGS, f"{r['tris']} triangles in {r['draws']} drawings"),
                    (not -0.015 < r["low"] < 0.015, f"its lowest point {r['low']:.3f} of its length from what it stands on"),
                    (not 0.75 < r["long"]["z"] < 1.1, f"{r['long']['z']:.2f} long, and it is drawn to its size as if it were one"),
                    (not crowd and abs(r["x"]) > 0.01, f"its middle {r['x']:.3f} to one side"),
                    (not crowd and (r["eye"] is None or r["eye"] >= 0), "its eyes behind its middle, or none"),
                    (r["sides"] != ([[-1, True], [1, True]] if flies else []), f"its wings {r['sides']}")):
                if bad:
                    faults.append(f"{r['name']} ({r['form']}): {what}")
        self.assertEqual(faults, [])


if __name__ == "__main__":
    unittest.main()
