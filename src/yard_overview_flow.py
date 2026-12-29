"""
yard_overview_flow.py — the Overview page in the window, and what its buttons
do (OV-2, MD-4; V3.27; docs/homeowner/06-yard-overview.md §8, part 02).

Design principle P6 — see docs/DESIGN_PHILOSOPHY.md.

:func:`install` puts the page first in the Design tab and makes it current; it
refills when it is on screen and after edits (``src/live_refresh.py``, poked by
``follow_design.request_sync``, which every edit, open and undo reaches). It
replaced the Report card, retired in V3.55 (F270).

:func:`run_action` turns a card's target into what its words say: a filter set
on the plant list, Placement › Yard opened on the right kind (Draw › Shape
until V3.72), **its drawing begun when the words say *Draw*** (``draw:bed``,
V5.09, F417: the map had waited, unsaid, for one press more), the fill and swap
dialogs (``src/yard_overview_dialogs.py``), Export PDF, Plan My Yard. A *More
detail* link (MD-4) turns the Advanced tools on and shows the page that
explains the item, and says once a session how to turn them off. The street
item's *See it in 3D* (V3.44, the owner's M2) opens the 3D preview from the
street and **leaves the switch alone** (D1; U21 found the switch disorienting).
"""

from __future__ import annotations

ADVANCED_ON = ("Advanced tools are on. View → Advanced tools turns them off.")

_said_advanced = False


def install(main) -> None:
    """Build the page, put it first in Design and keep it filled."""
    from src.live_refresh import LiveRefresh
    from src.yard_overview_page import OverviewPage
    design = main.analysis_panel
    page = OverviewPage()
    design._tabs.insertTab(0, page, "Overview")
    design._tabs.setCurrentIndex(0)
    page.action_requested.connect(lambda target: run_action(main, target))
    main.overview_page = page
    main._overview_live = LiveRefresh(design, design._tabs,
                                      {page: lambda: fill(main)})
    # Habitat's presses go where the Overview's do (V5.03): a suggestion to
    # its filter or its yard kind, a plant to its page, an animal to its own
    # on Through the year.
    habitat = design._habitat_page
    habitat.action_requested.connect(lambda target: run_action(main, target))
    habitat.plant_requested.connect(lambda pid: _open_plant(main, pid))
    habitat.animal_requested.connect(
        lambda fid: run_action(main, f"page:year:animal:{fid}"))
    design._food.month_opened.connect(lambda month: _month(main, month))


def _month(main, month: int) -> None:
    from src.scene3d_garden_flow import show_month
    show_month(main, month)


def _open_plant(main, plant_id: int) -> None:
    from src.design_review_flow import open_plant
    open_plant(main, plant_id)


def fill(main) -> None:
    """Refill the page from the open design."""
    from src import yard_overview_items as yi
    page = getattr(main, "overview_page", None)
    project = getattr(main, "_project", None)
    if page is None or project is None:
        return
    try:
        items = yi.overview(project)
    except Exception:                                      # noqa: BLE001
        import logging
        logging.getLogger(__name__).exception("overview")
        items = []
    page.show_items(yi.heading(project), items)


def poke(main) -> None:
    live = getattr(main, "_overview_live", None)
    if live is not None:
        live.poke()


def run_action(main, target: str) -> None:
    """Do what a card's button or link says."""
    kind, _, arg = (target or "").partition(":")
    handler = _HANDLERS.get(kind)
    if handler is not None:
        handler(main, arg)


def _advanced(main, which: str) -> None:
    """MD-4: the page that explains the item, with the switch on."""
    global _said_advanced
    from src import advanced_tools, advanced_tools_flow
    from src.keyboard_help import show_panel
    if not advanced_tools.is_on():
        advanced_tools_flow.set_and_apply(main, True)
        act = getattr(main, "_act_advanced", None)
        if act is not None:
            act.setChecked(True)
        if not _said_advanced:
            _said_advanced = True
            main.statusBar().showMessage(ADVANCED_ON, 10000)
    design = main.analysis_panel
    page = {"over_time": getattr(design, "_over_time_page", None)}.get(which)
    if page is not None:
        show_panel(page)


def _page(main, which: str) -> None:
    """A page of the simple app, leaving the Advanced tools as they are:
    Planted, or Through the year (V3.55; the flowers and food items had
    turned the Advanced tools on to reach it as Food), at a month or an
    animal when one was pressed (``year:6``, ``year:animal:12``, V5.03)."""
    from src.keyboard_help import show_panel
    which, _, at = which.partition(":")
    if which == "overview":
        show_panel(main.overview_page)
    elif which == "planted":
        show_panel(main.on_this_design)
    elif which == "year":
        page = main.analysis_panel._food
        show_panel(page)
        if at.isdigit():
            page.open_month(int(at))
        elif at:
            page._on_link(at)


#: The filter each word of a ``plants:`` target sets.
_FACETS = {"blooms_in": "bloom_months", "use": "use", "type": "type"}


def _plants(main, arg: str) -> None:
    """Placement › Plants with the filter the button names:
    ``blooms_in=4,10``, ``use=host_plant``, ``type=tree``."""
    from src.keyboard_help import show_panel
    panel = main.plant_panel
    show_panel(panel)
    if arg == "caterpillars":
        arg = "use=keystone_species"
    which, _, values = arg.partition("=")
    if which in _FACETS:
        panel.picker.set_facet(_FACETS[which],
                               [v for v in values.split(",") if v])


def _yard(main, key: str) -> None:
    """Placement › Yard, with the kind ``key`` chosen (V3.72; it was Draw ›
    Shape's menu), for a button that names a thing: its size or its kind may
    be chosen before it goes on the map. ``building=house`` says which building
    as well."""
    from src.keyboard_help import show_panel
    show_panel(main.yard_palette)
    key, _, what = key.partition("=")
    main.yard_palette.choose(key)
    if what:
        main.yard_palette.set_building(what)


def _export(main, _arg: str) -> None:
    main._on_export_pdf()


def _site(main, _arg: str) -> None:
    main.site_panel.focus_address_search()


def _draw(main, key: str) -> None:
    """The yard's outline, or a kind of the Yard list: the next click on the
    map is its first corner, as the button says."""
    if not key:
        main._enter_boundary_mode()
        return
    _yard(main, key)
    main.yard_palette.start()


def _plan(main, _arg: str) -> None:
    main._on_generate_design()


def _swap(main, arg: str) -> None:
    from src import yard_overview_dialogs
    yard_overview_dialogs.swap(main, int(arg))


def _fill(main, _arg: str) -> None:
    from src import yard_overview_dialogs
    yard_overview_dialogs.fill_gaps(main)


def _view3d(main, view: str) -> None:
    """The 3D preview, looking from ``view`` (the street, for the item that
    asks how it will look from there). No switch is turned."""
    from src.scene3d_window import open_3d_view
    open_3d_view(main, view or "")


_HANDLERS = {"advanced": _advanced, "page": _page, "plants": _plants,
             "yard": _yard, "export": _export, "site": _site,
             "draw": _draw, "plan": _plan, "swap": _swap,
             "fill_gaps": _fill, "view3d": _view3d}
