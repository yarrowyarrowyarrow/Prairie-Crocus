"""
tests/test_bed_on_lawn.py — a bed says whether it is on lawn now (V3.82, F292).

The owner (V3.77): "Lawn conversion seems almost useless as it doesn't tie
into any other planting info." Of its five kinds only two meant anything: the
lawn to convert (the sod comes off first, which the site prep sheet, the
conversion schedule and the lawn contrast read) and the wild ground to keep.
The owner's D3: retire the group; a bed asks what is there now; the remnant
moves to For wildlife. These hold what the bed's answer feeds, and that a bed
from before V3.82, which has no answer, is read as it always was.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import yard_kinds as Y  # noqa: E402
from src.lawn_zones import conversion_summary  # noqa: E402

_RING = [[-113.5, 53.5], [-113.4999, 53.5], [-113.4999, 53.5001],
         [-113.5, 53.5]]


def _bed(area, now=None):
    props = Y.drawn_props("bed", **({"now": now} if now else {"now": ""}))
    props["area_m2"] = area
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [_RING]},
            "properties": props}


class TheBedsAnswer(unittest.TestCase):
    def test_a_new_bed_asks_and_starts_on_lawn(self):
        opt = Y.option(Y.BY_KEY["bed"], "now")
        self.assertEqual([v for v, _w in opt.choices], ["lawn", "bare"])
        self.assertEqual(Y.drawn_props("bed")["now"], "lawn")

    def test_the_group_is_gone_and_the_remnant_is_for_wildlife(self):
        heads = dict(Y.PALETTE)
        self.assertNotIn("Lawn conversion", heads)
        self.assertIn("remnant", heads["For wildlife"])
        self.assertEqual(Y.BY_KEY["remnant"].words, "Wild ground to keep")
        for gone in ("lawn_to_convert", "restoration_1", "restoration_3",
                     "established"):
            self.assertNotIn(gone, Y.BY_KEY)

    def test_beds_on_lawn_are_the_lawn_to_convert(self):
        s = conversion_summary([_bed(20.0, "lawn"), _bed(8.0, "bare"),
                                _bed(5.0)])
        self.assertEqual(s["lawn_remaining_m2"], 20.0)
        self.assertEqual(s["beds_on_lawn_m2"], 20.0)
        self.assertEqual(s["bare_beds_m2"], 8.0)
        self.assertEqual(s["by_stage"]["lawn"], 20.0)

    def test_the_schedule_and_the_contrast_read_it(self):
        from src.conversion_plan import build_conversion_schedule
        from src.lawn_zones import lawn_counterfactual
        s = conversion_summary([_bed(30.0, "lawn")])
        sched = build_conversion_schedule([], summary=s,
                                          get_plant=lambda pid: {})
        text = " ".join(" ".join(st.tasks) for st in sched.stages)
        self.assertIn("Remove or smother the turf over ~30 m²", text)
        self.assertEqual(lawn_counterfactual(50, s)["area_m2"], 30.0)


class TheSitePrep(unittest.TestCase):
    def _prep(self, features, bed_area):
        from src.site_prep import build_site_prep
        return build_site_prep({}, [], bed_area_m2=bed_area,
                               lawn_summary=conversion_summary(features))

    def test_only_beds_on_lawn_are_cleared(self):
        prep = self._prep([_bed(20.0, "lawn"), _bed(10.0, "bare")], 30.0)
        self.assertEqual(prep.lawn_line, "About 20 m² to clear")

    def test_bare_beds_have_nothing_to_clear(self):
        prep = self._prep([_bed(10.0, "bare")], 10.0)
        self.assertIn("Nothing to clear", prep.lawn_line)
        self.assertEqual(prep.steps[0].title, "Nothing to clear first")

    def test_a_bed_from_before_v3_82_is_cleared_as_it_was(self):
        prep = self._prep([_bed(12.0)], 12.0)
        self.assertEqual(prep.lawn_line, "About 12 m² to clear")


if __name__ == "__main__":
    unittest.main()
