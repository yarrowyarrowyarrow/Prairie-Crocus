"""
tests/test_rain_picture.py — the year's rain and snow as one picture (F435,
V5.13): each figure the page's own, the snow on the rain, said aloud, and
nothing where nothing is known.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp  # noqa: E402

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

EDMONTON = (53.5232, -113.4935)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheYear(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = qapp()
        from src.property_data import _climate_normal_rainfall
        cls.normal = _climate_normal_rainfall(*EDMONTON)

    def _card(self, data, width=402):
        from PyQt6.QtWidgets import QVBoxLayout, QWidget
        from src.rain_picture import RainCard
        page = QWidget()
        self.addCleanup(page.deleteLater)
        card = RainCard()
        QVBoxLayout(page).addWidget(card)
        page.resize(width, 400)
        card.show_rain(data)
        page.show()
        self.app.processEvents()
        return card

    def test_each_figure_is_the_normals_own(self):
        card, data = self._card(self.normal), self.normal
        months = card.year.months()
        self.assertEqual([m[0][:3] for m in months], "Jan Feb Mar Apr May Jun "
                         "Jul Aug Sep Oct Nov Dec".split())
        self.assertEqual([m[1] for m in months], data["monthly_rain_mm"])
        self.assertEqual([m[2] for m in months], data["monthly_snow_mm"])
        self.assertIn(f"{data['growing_season_rain_mm']:.0f} mm of rain",
                      card.rain.words.text())
        self.assertIn(f"{data['annual_snow_mm']:.0f} mm of water",
                      card.snow.words.text())
        self.assertIn(f"{data['annual_mm']:.0f} mm, over 30 years",
                      card.why.toolTip())
        self.assertIn(data["source"], card.why.toolTip())

    def test_what_is_estimated_says_about_and_what_is_measured_does_not(self):
        from src.precip_split import add_measured_split
        card = self._card(self.normal)
        for line in (card.rain, card.snow):
            self.assertTrue(line.words.text().startswith("About "))
        self.assertIn("an estimate", card.why.toolTip())
        rain = [0, 0, 2, 14, 45, 87, 92, 69, 41, 14, 2, 0]
        card.show_rain(add_measured_split(
            self.normal, rain, [22, 14, 14, 12, 4, 0, 0, 0, 2, 7, 15, 14]))
        for line in (card.rain, card.snow):
            self.assertNotIn("About", line.words.text())
        self.assertNotIn("an estimate", card.why.toolTip())

    def test_it_says_itself_month_by_month(self):
        year = self._card(self.normal).year
        self.assertIn("January: 22 mm, all of it snow", year.accessibleName())
        june = self.normal["monthly_rain_mm"][5]
        self.assertIn(f"June: {june:.0f} mm of rain", year.accessibleName())
        year.grab()                                       # (drawn: its places)
        said = [words for _rect, words in year._zones]
        self.assertEqual(len(said), 12)
        rain, snow = (self.normal[k][3]
                      for k in ("monthly_rain_mm", "monthly_snow_mm"))
        self.assertEqual(said[3],
                         f"April: {rain + snow:.0f} mm, {snow:.0f} of it snow")

    def test_the_snow_lies_on_the_rain_and_january_is_all_snow(self):
        """Read off the picture: up the middle of a month's column, blue and
        then white, and no blue where it only snows."""
        from PyQt6.QtGui import QColor
        from src import picture_style as ps
        year = self._card(self.normal).year
        drawn = year.grab().toImage()
        scale = drawn.width() / year.width()
        each, foot = year.width() / 12, year.TOP + year.PLOT

        def column(month):
            x, seen = (month - .5) * each, []
            for y in range(foot - 1, year.TOP - 1, -1):
                at = QColor(drawn.pixel(round(x * scale), round(y * scale)))
                for name, colour in (("rain", ps.WATER), ("snow", ps.SNOW)):
                    if at == QColor(colour) and seen[-1:] != [name]:
                        seen.append(name)
            return seen
        self.assertEqual(column(1), ["snow"])
        self.assertEqual(column(4), ["rain", "snow"])
        self.assertEqual(column(7), ["rain"])

    def test_nothing_known_draws_nothing(self):
        card = self._card(None)
        self.assertFalse(card.isVisible())
        for data in ({}, {"monthly_mm": [1, 2, 3]}, {"monthly_mm": [0] * 12}):
            card.show_rain(data)
            self.assertFalse(card.isVisible(), data)
        card.show_rain(self.normal)
        self.assertTrue(card.isVisible())

    def test_a_reading_saved_before_the_snow_was_told_apart(self):
        old = {k: self.normal[k] for k in ("annual_mm", "monthly_mm",
                                           "years_used", "source")}
        card = self._card(old)
        self.assertEqual([m[2] for m in card.year.months()],
                         self.normal["monthly_snow_mm"])

    def test_a_source_is_words_and_never_markup(self):
        """A design's readings are somebody else's file (V4.32)."""
        card = self._card(dict(self.normal, source="<img src=x>"))
        self.assertNotIn("<img", card.why.toolTip())

    def test_its_figures_fit_the_narrowest_panel(self):
        """No figure runs into the next, down to 320 px."""
        from src import picture_style as ps
        from src.pictures import face, width_of
        for width in (320, 402):
            year = self._card(self.normal, width).year
            each = year.width() / 12
            wide = width_of(face(year, ps.SMALL, True), "88")
            self.assertLess(wide + 2, each, width)


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class OnSiteInfo(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = qapp()

    def test_it_stands_under_the_four_lines_and_goes_with_the_pin(self):
        from src.property_data import _climate_normal_rainfall
        from src.site_panel import SitePanel
        panel = SitePanel()
        self.addCleanup(panel.close)
        panel.show()
        self.assertFalse(panel._rain_card.isVisible(), "no pin yet")
        panel.set_pin(*EDMONTON, "", fetch=False)
        panel._on_rainfall(_climate_normal_rainfall(*EDMONTON))
        self.app.processEvents()
        self.assertTrue(panel._rain_card.isVisible())
        self.assertIn("Rain: About 460 mm a year", panel.summary_text())
        self.assertLess(panel._summary_box.y(), panel._rain_card.y())
        self.assertLess(panel._rain_card.y(), panel._details_btn.y())
        panel.clear_pin()
        self.assertFalse(panel._rain_card.isVisible())


if __name__ == "__main__":
    unittest.main()
