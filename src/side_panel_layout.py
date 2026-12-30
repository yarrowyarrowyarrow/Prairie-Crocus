"""
side_panel_layout.py — the side panel's tabs, by the question a person brings
(F94, V3.07; completed V3.08).

The V3.05 surface audit counted 26 pages under six tabs and found seven ideas
each split across two to five of them. The owner answered it page by page
(docs/SURFACE_AUDIT.md, the Decision column), and this is the shape that
follows:

    Site       Site Info · Slope · Sun & Shade · Wind · Notes (Features went
               to Placement › Yard › Already here in V3.81)
    Placement  Plants · Communities · Structures
    Design     Overview · Through the year · Planted · Habitat · Over time
               · Water
    Share      Export (Present retired in V3.79, F258)
    Learn      Field Study · Lessons

Sun & Shade and Wind describe the site, not the design. *Placement* is the
owner's name, for the three kinds of thing that go in. *Design* is what the
design is and does: the **Overview** (V3.27), **Through the year**
(``src/food_page.py``: the Bees, Wildlife and Harvest pages and This Month as
one; called Food until V3.55), On This Design's Species and Communities as
**Planted**, **Habitat**, **Over time** (the Timeline and Effort) and Water.
The Report card, On This Design's Stats, was retired in V3.55 (F270). Planning's other page, the design journal,
went to Site's **Notes**, under the site walk's questions. **Share** holds what
leaves the app: the exports (``src/share_panel.py``) with Where to buy from
Site Info beside them; Learn's Present was there until V3.79.

Every panel still builds its own pages and owns what they do; this module only
moves pages between tab widgets after they are built, so nothing about how a
page works moves with it. **Address a page by its widget**
(``keyboard_help.show_panel``), never by its index in a strip: an index is
exactly what this module changes, and three lookups that used one would have
broken.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QScrollArea, QStackedWidget, QTabWidget, QWidget,
)

from src.qt_safety import put_away

#: The top-level tabs, in order.
TOP_TABS = ("Site", "Placement", "Design", "Share", "Learn")

#: Over time's sections, in reading order. This month went to Through the
#: year in V3.55 (F270): one calendar, not two. The yard growing up leads
#: since V5.03 (F408), and what can be done about it follows: when each part
#: goes in (first from V4.37 until then), and the work it takes.
OVER_TIME = ("Year by year", "Planted over the years", "Hours of work")


def tab_owner(page: QWidget):
    """The tab widget ``page`` is a page of, or ``None``."""
    stack = page.parentWidget()
    tabs = stack.parentWidget() if stack is not None else None
    if isinstance(stack, QStackedWidget) and isinstance(tabs, QTabWidget):
        return tabs
    return None


def take_page(page: QWidget) -> str:
    """Take ``page`` out of the tab widget it is in; return its label. The
    strip hides the page as it lets it go: one put in a layout rather than in
    another strip must be shown again, or its heading sits over nothing (the
    first V3.08 build did that to Over time and Notes)."""
    source = tab_owner(page)
    if source is None:
        return ""
    i = source.indexOf(page)
    label = source.tabText(i)
    source.removeTab(i)
    return label


def _discard(widget: QWidget) -> None:
    """Out of its tab widget and out of the window now, deleted later: a
    removed page stays its old stack's child until it is deleted, and the
    window's walks (``accessible_names``, the guards) would still find it."""
    take_page(widget)
    put_away(widget)


def move_page(page: QWidget, to: QTabWidget, index: int,
              label: str = "") -> None:
    """Take ``page`` out of the tab widget it is in and put it in ``to`` at
    ``index``, under its own label unless ``label`` is given."""
    taken = take_page(page)
    to.insertTab(index, page, label or taken)


def placement_tab(main) -> QWidget:
    """Placement: Plants, Communities, Yard."""
    from src.fill_tab_widget import FillTabWidget
    from src.ui_style import inner_tab_stylesheet
    inner = FillTabWidget()
    inner.setDocumentMode(True)
    inner.tabBar().setUsesScrollButtons(False)
    inner.tabBar().setExpanding(True)
    inner.setStyleSheet(inner_tab_stylesheet())
    # "Plants" here is the owner's word: until V3.07 this page was "Browse",
    # because Plants was also the tab it sat under.
    inner.addTab(main.plant_panel, "Plants")
    inner.addTab(main.polyculture_panel, "Communities")
    # Yard (V3.72, the owner's Q1): everything else in a yard, which was
    # Structures here and Draw › Shape on the Draw row.
    inner.addTab(main.yard_palette, "Yard")
    from src import yard_overview
    main.yard_palette.buildings_here = (
        lambda: yard_overview.buildings_here(main._project))
    main.yard_palette.site = lambda: ((main._project or {}).get(
        "properties") or {}).get("site_config")
    main._placement_tabs = inner
    return inner


def over_time_page(main) -> QScrollArea:
    """Design › Over time: how the design grows year by year, when each part
    of it goes in, and the work each year takes, as one page in that order.
    They were Planning's Timeline and Effort, with Design › This Month first
    until V3.55; the owner merged them ("Through the years")."""
    from src.design_cards import Page
    from src.planting_years_panel import PlantingYears
    planning = main.planning_panel
    main.planting_years_section = years = PlantingYears(main)
    grows, hours = planning._timeline_page, planning._maint_page
    grows.project = lambda: main._project
    page = Page("Over time")
    page.sections = dict(zip(OVER_TIME, (grows, years, hours)))
    for part in page.sections.values():
        take_page(part)
        page.add(part)
        part.show()             # a strip hides the page it gives up
    page.col.addStretch(1)

    def to_the_years():
        page.ensureWidgetVisible(years, 0, 8)
        years.years.setFocus()
    hours.split_asked.connect(to_the_years)
    return page


def water_page(main) -> QWidget:
    """Design › Water, told where the design is and how to put what it asks
    for in the hand: *Place the downspouts* had opened Placement › Yard on the
    downspout, and the clicks on the house that followed placed none (F469)."""
    from src import yard_kinds, yard_overview_flow
    page = main.planning_panel._water_page
    page.project = lambda: main._project
    of = {k.water: k.key for k in yard_kinds.KINDS if k.water}
    page.place_asked.connect(
        lambda asks: yard_overview_flow.run_action(main, f"draw:{of[asks]}"))
    return page


def arrange(main) -> list:
    """Move the pages into place and return ``[(widget, label)]`` for the top
    level, in :data:`TOP_TABS` order. Called once, after every panel is
    built."""
    from src.share_panel import SharePanel
    site, design = main.site_panel, main.analysis_panel
    planning, learn = main.planning_panel, main.learn_panel

    # Site: the two pages that describe the site, after Slope; the design
    # journal and the map's notes under the site walk, on Notes.
    at = site._tabs.indexOf(site.slope_page) + 1
    move_page(design._sun_page, site._tabs, at)
    move_page(design._wind_page, site._tabs, at + 1)
    take_page(planning._notes_page)
    site._journal_slot.layout().addWidget(planning._notes_page)
    planning._notes_page.show()
    site._tabs.setCurrentWidget(site.info_page)

    # Design: the year first (the owner: the month by month "is far and away
    # the most useful information"), then what is planted, then what the
    # design does in depth: Habitat is its own, Over time and Water came from
    # Planning. The Overview goes in front below (V3.27).
    move_page(design._food, design._tabs, 0, "Through the year")
    design._tabs.insertTab(1, main.on_this_design, "Planted")
    over_time = over_time_page(main)
    design._tabs.addTab(over_time, "Over time")
    move_page(water_page(main), design._tabs, design._tabs.count())
    design._over_time_page = over_time
    design._tabs.setCurrentIndex(0)
    # Overview first (V3.27, OV-2).
    from src import yard_overview_flow
    yard_overview_flow.install(main)
    # Effort and Water fill themselves when on screen (src/live_refresh.py);
    # they are on screen in Design now.
    planning._live.move_to(design, design._tabs, {
        over_time: lambda: (planning._timeline_page.refresh(),
                            main.planting_years_section.refresh(),
                            planning._calc_maintenance()),
        planning._water_page: planning._calc_water,
    })
    # Every page of Planning has gone: the panel stays, unseen, as the owner
    # of their state and signals. Its empty strip goes, or it lingers in the
    # window as a container with nothing in it and no name.
    _discard(planning._tabs)
    planning._tabs = None
    planning.hide()

    # Share: the exports and where to buy. The narrated tour went in V3.79
    # (F258, the owner); its script stays for the 3D stills and the API.
    share = SharePanel(main)
    share.add_to_export(site._nursery_box)
    share._tabs.setCurrentIndex(0)
    main.share_panel = share

    return [(site, "Site"), (placement_tab(main), "Placement"),
            (design, "Design"), (share, "Share"), (learn, "Learn")]
