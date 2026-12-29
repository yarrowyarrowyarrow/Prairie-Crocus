"""tests/test_branch_ends.py — the branch ends a crown's picture is taken of, when a
thread built some of them (V5.13, F510; ``html/scene3d/28gc-aheadwoody.js``).

A thread sends a branch end back as the pieces it is photographed from, without its
wood. Where a catkin takes a twig's place that twig's wood has to come out first, so
those ends are the page's own to build. The two lay under one name: a hazel's July,
begun and not used, was found by its September, which asked it for the wood, and the
picture *could not be made ahead* (the 3D's own log, in the use test of December 2026).

Under Node: the thread's chunks and the two that ask, one month after another, with
the thread's answer there at once and never photographed.
"""

import datetime
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node, temp_db  # noqa: E402

temp_db()

from tests.test_quick_scene import HTML, _THREAD  # noqa: E402

#: A shrub that bears catkins among its nuts, one that bears them before its leaves,
#: and one whose catkins hang from its twigs and take no twig's place.
PLANTS = ("corylus cornuta", "salix discolor", "alnus incana")

_ASK = r"""
(async () => {
  const box = await thread();
  for (const f of ['01d-season.js', '22f-spraylook.js']) vm.runInContext(fs.readFileSync(path.join(%s, 'scene3d', f), 'utf8'), box, { filename: f });
  box.YEAR = %s;
  console.log(vm.runInContext(String.raw`(() => {
    globalThis.lastSceneObj = YEAR[7];
    const asked = [], out = [];
    _ahLag = (plan, f) => f(); _ahNow = () => {}; _ahMade = () => true; _ahGeo = () => ({}); cameraReady = () => true; handAsked = (c) => c;
    handPhotograph = () => null;                                         // (there is no card: what is asked is what it would be handed)
    _ahThread = (plan, job) => { if (job.ask.what === 'ends' && !job.has()) job.take(endsGiven(job.ask)); return job; };
    _ahPage = (plan, name, make) => { if (name.startsWith('worn|')) asked.push(make); return {}; };
    const whole = (S) => !!S.worn && S.worn.list.some((w) => w.twig === 'whole'), alike = (S, T) => JSON.stringify(_spHow(S)) === JSON.stringify(_spHow(T));
    YEAR[7].plants.forEach((p, i) => {
      const at = (m) => YEAR[m].plants[i], sp = woodySprigFor(p, 6, 700), geo = { userData: { sprig: sp } }, row = { name: p.species, pairs: [], wrong: [] };
      for (let a = 1; a <= 12; a++) for (let b = 1; b <= 12; b++) {
        const S = _spState(sp, at(a), a), T = _spState(sp, at(b), b);
        if (a === b || whole(S) || !whole(T) || !alike(S, T)) continue;
        row.pairs.push([a, b]); _SP_ENDS.clear();
        for (const m of [a, b]) { _awCrown({}, 'look', geo, { items: [at(m)] }, m); while (asked.length) asked.shift()(); }
        try { _spTake(sp, T); } catch (e) { row.wrong.push([a, b, e.message]); }
        row.left = _SP_ENDS.size;
      }
      out.push(row);
    });
    return JSON.stringify(out);
  })()`, box));
})().catch((e) => { console.error(e); process.exit(1); });
"""


def _year():
    """The plants' scene in each month of a grown year."""
    from src.db.plants import get_all_plants, get_plant, init_db
    from src.scene_contract import build_scene
    from src.taxon_names import binomial
    init_db()
    ids = {binomial(r["scientific_name"]).lower(): r["id"] for r in get_all_plants()}
    yard = {"type": "FeatureCollection", "properties": {}, "features": [
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [-113.4938 + i * 1e-4, 53.5461]},
         "properties": {"element_type": "plant", "plant_id": ids[name], "placed_id": i + 1}}
        for i, name in enumerate(PLANTS)]}
    return {m: build_scene(yard, year=5, get_plant=get_plant, when=datetime.datetime(2026, m, 15, 15)) for m in range(1, 13)}


@skip_without_node
class TheTwoKindsOfBranchEnd(unittest.TestCase):

    def test_one_month_does_not_take_what_a_thread_built_for_another(self):
        rows = run_node(_THREAD + _ASK % (json.dumps(str(HTML)), json.dumps(_year())))
        got = {r["name"].lower(): r for r in rows}
        self.assertEqual(sorted(got), sorted(PLANTS))
        self.assertIn([7, 9], got["corylus cornuta"]["pairs"], "its leaves are as they were in July, and its catkins are out")
        self.assertIn([2, 3], got["salix discolor"]["pairs"], "bare in both, and in bud in the second")
        self.assertEqual(got["alnus incana"]["pairs"], [])
        for name, row in got.items():
            self.assertEqual(row["wrong"], [], name)
        self.assertEqual(got["corylus cornuta"]["left"], 1, "July's are still there for July")


if __name__ == "__main__":
    unittest.main()
