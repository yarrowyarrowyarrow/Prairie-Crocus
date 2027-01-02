"""
on_this_design_panel.py — what is on the design: the planted lists.

Split out of ``src/plant_panel.py`` in Chunk 4 of the strengthening plan.
Pure structural move: ``OnThisDesignPanel`` is now standalone and lives
beside the plant browser instead of inside it.

Two sub-tabs:
  • Species — species → count (driven by PlantPanel._placed_counts).
  • Communities — community-name → instance count + member count.

**Since V3.07 they sit in the Design tab** (``src/side_panel_layout.py``) as
**Planted**. The third, Stats, was the Design tab's **Report card** from V3.07
and was retired in V3.55 (F270, the owner's answer to the Design tab's review):
the Overview says its cost and signs of care, Habitat its score, and its *Where
to grow next* moved to Habitat as *What would raise it*. Since V5.03 a row is
drawn (``planted_rows``): its photograph, its count, who it feeds and its own
twelve months, the same facts its text carries. Until V3.07 all three were under
Plants › On This Design, "the best page in the app, three levels deep, under a
tab named for browsing plants" (the V3.05 surface audit).

App.py owns the instance and drives both inputs:
``set_plants_counts(plant_panel._placed_counts, the design's plants)`` whenever
the Plants tab signals ``placed_counts_changed``; ``set_design_data(enriched)``
inside ``_sync_planning_panel`` for Communities.

**A plant the catalogue has lost** keeps its name in the design and is number 0
(``src/design_plants.py``), so counting by number made one row of all of them,
"Plant #0 ×5" (V5.48, F430). Each kind has its own row and its name, said to be
*not in the catalogue*; its number there is below nought, as
``design_plants.told_apart`` gives it to the shopping list and the drawings. It
is offered what can be done with it: no library page, and no substitute.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QComboBox, QHBoxLayout, QListWidget, QListWidgetItem, QMenu, QSizePolicy,
    QVBoxLayout, QWidget,
)

from src import planted_rows as rows_of
from src.design_cards import text
from src.design_plants import told_apart
from src.photo_tiles import PhotoCredits, credit, plant_rows, plant_tile
from src.pictures import plain
from src.plant_list_view import _RESULTS_LIST_STYLE

#: The rows draw their own padding (``planted_rows``).
_LIST_STYLE = _RESULTS_LIST_STYLE.replace("padding: 3px 6px;", "padding: 0;")


def _activate_on_keys(view: QListWidget, handler) -> None:
    """Enter or Space on a row does what a click does. Until V3.02 these lists
    were ``NoFocus``, so a keyboard could not reach the design's own contents;
    the Menu key opens a row's menu at the row, as a right-click does."""
    def run():
        item = view.currentItem()
        if item is not None:
            handler(item)
    for key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
        QShortcut(QKeySequence(key), view,
                  context=Qt.ShortcutContext.WidgetShortcut, activated=run)


class OnThisDesignPanel(QWidget):
    """What is placed, in two lists:

    - **Species**: a row for each kind and how many there are;
    - **Communities**: a row for each and how many times it is on the map.

    V2.13: the lists are an instrument, not a readout — clicking a species
    or community row locates it on the map, and the species context menu
    selects / removes / opens it in the Plant Library. The panel only emits;
    app.py wires the signals to ``design_review_flow``."""

    species_focus_requested = pyqtSignal(int)            # click → select+zoom
    species_select_requested = pyqtSignal(int)           # ctx: select on map
    species_remove_requested = pyqtSignal(int)           # ctx: remove all (confirmed downstream)
    species_show_in_library_requested = pyqtSignal(int)  # ctx: Plant Library
    species_substitute_requested = pyqtSignal(int)       # ctx: the nursery is out (F91)
    community_focus_requested = pyqtSignal(str)          # click → zoom to members

    def __init__(self, parent=None):
        super().__init__(parent)
        # Latest enriched snapshot, as set_design_data last had it.
        self._latest_enriched: list[dict] = []
        # What each plant feeds (src/what_it_feeds.py), by plant id, and what
        # each community's members feed between them, by their ids: neither
        # changes while the app runs, and these lists redraw on every edit.
        self._food_of: dict = {}
        self._group_food: dict = {}
        self._row_of: dict = {}          # plant id -> its catalogue row
        self._counts: dict = {}
        self._lost: dict = {}            # a lost kind's number -> its name

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(2)
        from src.fill_tab_widget import FillTabWidget
        self._tabs = FillTabWidget()
        # Third level in the tree (Design › Planted › here since V3.07), so it
        # takes the quietest tab style. This strip used to invent a boxed look of its
        # own, which made the deepest level the loudest of the three.
        from src.ui_style import leaf_tab_stylesheet
        self._tabs.setStyleSheet(leaf_tab_stylesheet())
        root.addWidget(self._tabs)

        # Plants sub-tab
        plants_widget = QWidget()
        pl = QVBoxLayout(plants_widget)
        pl.setContentsMargins(4, 4, 4, 2)
        pl.setSpacing(4)
        top = QHBoxLayout()
        self._plants_count_label = text("None placed yet", "strong")
        top.addWidget(self._plants_count_label, 1)
        self._sort = QComboBox()
        for key, words in rows_of.SORTS:
            self._sort.addItem(words, key)
        self._sort.setAccessibleName("Order of the plants")
        self._sort.setToolTip("Which plants come first")
        self._sort.currentIndexChanged.connect(self._fill_plants)
        top.addWidget(self._sort)
        pl.addLayout(top)
        self._plants_list = self._list("Species in this design")
        self._plants_list.setToolTip(
            "Click a species to select and frame it on the map;\n"
            "right-click for select / remove / open in Plant Library.")
        self._plants_list.itemClicked.connect(self._on_plant_row_clicked)
        _activate_on_keys(self._plants_list, self._on_plant_row_clicked)
        self._plants_list.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu)
        self._plants_list.customContextMenuRequested.connect(
            self._on_plant_row_menu)
        self._months = rows_of.MonthsHeader(
            self._plants_list, "flowers above, fruit below")
        pl.addWidget(self._months)
        pl.addWidget(self._plants_list, 1)
        self._credits = PhotoCredits(
            lambda: [plant_tile(self._row_of[p]) for p in self._counts
                     if self._row_of.get(p)], high=140)
        pl.addWidget(self._credits)
        # "Species", not "Plants" — see the note in app.py's inner tab strip.
        self._tabs.addTab(plants_widget, "Species")

        # Communities sub-tab
        communities_widget = QWidget()
        cl = QVBoxLayout(communities_widget)
        cl.setContentsMargins(4, 4, 4, 2)
        cl.setSpacing(4)
        self._communities_count_label = text("No communities placed yet",
                                             "strong")
        cl.addWidget(self._communities_count_label)
        self._communities_list = self._list("Communities in this design")
        self._communities_list.setToolTip(
            "Click a community to frame its placed members on the map.")
        self._communities_list.itemClicked.connect(
            self._on_community_row_clicked)
        _activate_on_keys(self._communities_list, self._on_community_row_clicked)
        cl.addWidget(rows_of.MonthsHeader(self._communities_list,
                                          "flowers above, fruit below"))
        cl.addWidget(self._communities_list, 1)
        self._tabs.addTab(communities_widget, "Communities")
        self._show_strip(False)

    def _show_strip(self, on: bool) -> None:
        """Two lists only where there are two: a design with no community in
        it has nothing to choose between."""
        if not on:
            self._tabs.setCurrentIndex(0)
        self._tabs.tabBar().setVisible(on)

    def _list(self, name: str) -> QListWidget:
        """A list whose rows ``planted_rows`` draws. An item's text is every
        word the drawing stands for, for a screen reader."""
        view = QListWidget()
        view.setMinimumHeight(60)
        view.setStyleSheet(_LIST_STYLE)
        view.setAccessibleName(name)
        view.setResizeMode(QListWidget.ResizeMode.Adjust)
        view.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        view.setVerticalScrollMode(QListWidget.ScrollMode.ScrollPerPixel)
        view.setUniformItemSizes(True)
        view.setMouseTracking(True)
        view.setItemDelegate(rows_of.RowPainter(view))
        view.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Expanding)
        return view

    def _eater_lines(self, plant_ids) -> dict:
        """``{plant_id: "feeds 12: … · flowers Jul–Aug"}`` (V3.08: the
        owner's "what eats this when", under each species)."""
        from src.what_it_feeds import eaters_line, plant_food
        need = [p for p in plant_ids if p not in self._food_of]
        if need:
            try:
                found = plant_food(need)
            except Exception:  # noqa: BLE001 — the rows still name the plants
                return {}
            for pid in need:
                self._food_of[pid] = found.get(pid)
        return {pid: eaters_line(self._food_of[pid]) for pid in plant_ids
                if self._food_of.get(pid) is not None}

    def _group_line(self, plant_ids) -> str:
        """One line for a community: what its members feed between them, each
        animal once, and when."""
        from src.what_it_feeds import eaters_line, together
        key = frozenset(plant_ids)
        if key not in self._group_food:
            try:
                self._group_food[key] = together(key)
            except Exception:  # noqa: BLE001
                return ""
        return eaters_line(self._group_food[key])

    # ── Plants sub-tab ────────────────────────────────────────────────

    def _rows_for(self, plant_ids) -> None:
        """Remember these plants' catalogue rows: they do not change while the
        app runs, and these lists redraw on every edit."""
        need = [p for p in plant_ids if p not in self._row_of]
        if need:
            self._row_of.update(plant_rows(need))

    def set_plants_counts(self, counts: dict, placed=()):
        """How many there are of each plant, by its number. ``placed``, the
        design's plants, tells the kinds the catalogue has lost apart: every
        one of those is number 0."""
        counts = {int(pid): n for pid, n in (counts or {}).items()}
        self._lost = {}
        for p in told_apart(placed):
            pid = p.get("plant_id") or 0
            if pid < 0:
                self._lost.setdefault(pid, str(p["common_name"]))
                counts[pid] = counts.get(pid, 0) + 1
                counts[0] = counts.get(0, 0) - 1
        self._counts = {pid: n for pid, n in counts.items() if n > 0}
        self._fill_plants()

    def _fill_plants(self, *_):
        counts = self._counts
        self._plants_list.clear()
        self._sort.setEnabled(len(counts) > 1)
        if not counts:
            self._credits.fill()
            self._plants_count_label.setText("None placed yet")
            return
        known = [pid for pid in counts if pid > 0]
        self._rows_for(known)
        lines = self._eater_lines(known)
        kinds = [(pid, n, (self._row_of.get(pid) or {}).get("common_name")
                  or self._lost.get(pid) or f"Plant #{pid}",
                  self._food_of.get(pid))
                 for pid, n in counts.items()]
        for pid, n, name, food in rows_of.order(
                kinds, self._sort.currentData() or "most"):
            row = self._row_of.get(pid) or {}
            tile = plant_tile(row)
            note = "not in the catalogue" if pid in self._lost else ""
            line = note or lines.get(pid)
            item = QListWidgetItem(f"{name}  ×{n}"
                                   + (f"\n{line}" if line else ""))
            item.setData(Qt.ItemDataRole.UserRole, pid)
            item.setData(rows_of.ROW_ROLE, rows_of.row_of(
                name, f"×{n:,}", (tile,), food,
                [(rows_of.colour_of(row), (food or {}).get("bloom"))], note))
            said = credit(tile)
            item.setToolTip(plain(item.text() + (
                f"\nPhotograph {said}" if said else "")))
            self._plants_list.addItem(item)
        total = sum(counts.values())
        self._plants_count_label.setText(
            f"{total:,} plant{'s' if total != 1 else ''} of "
            f"{len(counts)} kind{'s' if len(counts) != 1 else ''}")
        self._credits.fill()

    # ── Row interactions (V2.13) ──────────────────────────────────────

    def _on_plant_row_clicked(self, item: QListWidgetItem):
        pid = item.data(Qt.ItemDataRole.UserRole)
        if pid is not None:
            self.species_focus_requested.emit(int(pid))

    def _on_plant_row_menu(self, pos):
        item = self._plants_list.itemAt(pos)
        if item is None:
            return
        pid = item.data(Qt.ItemDataRole.UserRole)
        if pid is None:
            return
        pid = int(pid)
        # One the catalogue has lost has no page there, and nothing is known of
        # it to find another by (F430).
        known = bool(self._row_of.get(pid))
        menu = QMenu(self._plants_list)
        act_focus = menu.addAction("Zoom to on map")
        act_select = menu.addAction("Select on map")
        act_library = known and menu.addAction("Show in Plant Library")
        menu.addSeparator()
        # F91. Placed next to Remove because it belongs to the same moment: you
        # are about to lose this plant — the nursery is out, or it is over
        # budget — and the question is what to put there instead.
        act_sub = known and menu.addAction("Find a substitute…")
        act_remove = menu.addAction("Remove all from design…")
        chosen = menu.exec(self._plants_list.mapToGlobal(pos))
        if chosen is act_focus:
            self.species_focus_requested.emit(pid)
        elif chosen is act_select:
            self.species_select_requested.emit(pid)
        elif chosen is act_library:
            self.species_show_in_library_requested.emit(pid)
        elif chosen is act_sub:
            self.species_substitute_requested.emit(pid)
        elif chosen is act_remove:
            self.species_remove_requested.emit(pid)

    def _on_community_row_clicked(self, item: QListWidgetItem):
        name = item.data(Qt.ItemDataRole.UserRole)
        if name:
            self.community_focus_requested.emit(str(name))

    # ── Communities sub-tab ──────────────────────────────────

    def _community_row(self, name: str, places: int, members: int,
                       species) -> rows_of.Row:
        """A community's row: four of its plants, and its months together."""
        self._rows_for(species)
        self._eater_lines(species)
        plants = [self._row_of[p] for p in sorted(species)
                  if self._row_of.get(p)]
        plants.sort(key=lambda r: not r.get("image_url"))
        return rows_of.row_of(
            name, f"×{places} · {members} plant{'s' if members != 1 else ''}",
            [plant_tile(r) for r in plants],
            self._group_food.get(frozenset(species)),
            [(rows_of.colour_of(r),
              (self._food_of.get(r["id"]) or {}).get("bloom"))
             for r in plants])

    def set_design_data(self, enriched: list[dict]):
        """Refresh the Communities sub-tab from the full enriched
        list of placed-plant features. Each entry should carry at least
        ``plant_id`` and (for community grouping) ``polyculture_name`` +
        ``polyculture_center_lat`` / ``polyculture_center_lng``."""
        self._latest_enriched = list(enriched or [])
        self._refresh_communities(enriched or [])

    def _refresh_communities(self, enriched: list[dict]):
        self._communities_list.clear()
        # Group by community name; count distinct (centre lat, centre lng)
        # pairs per name to get instance count, plus total member count.
        from collections import defaultdict
        instances: dict[str, set] = defaultdict(set)
        member_counts: dict[str, int] = defaultdict(int)
        species: dict[str, set] = defaultdict(set)
        for p in enriched:
            name = (p.get("polyculture_name") or "").strip()
            if not name:
                continue
            clat = p.get("polyculture_center_lat")
            clng = p.get("polyculture_center_lng")
            key = (round(float(clat), 6), round(float(clng), 6)) if (
                clat is not None and clng is not None
            ) else p.get("placement_group_id")
            instances[name].add(key)
            member_counts[name] += 1
            if p.get("plant_id") is not None:
                species[name].add(int(p["plant_id"]))
        self._show_strip(bool(instances))
        if not instances:
            self._communities_count_label.setText("No communities placed yet")
            return
        for name in sorted(instances.keys(), key=str.lower):
            n_inst = len(instances[name])
            n_mem = member_counts[name]
            line = self._group_line(species[name]) if species[name] else ""
            item = QListWidgetItem(
                f"{name}: {n_inst} instance{'s' if n_inst != 1 else ''}"
                f", {n_mem} member{'s' if n_mem != 1 else ''}"
                + (f"\n{line}" if line else "")
            )
            item.setData(Qt.ItemDataRole.UserRole, name)
            item.setData(rows_of.ROW_ROLE, self._community_row(
                name, n_inst, n_mem, species[name]))
            item.setToolTip(plain(item.text()))
            self._communities_list.addItem(item)
        total_inst = sum(len(v) for v in instances.values())
        n = len(instances)
        self._communities_count_label.setText(
            f"{n} communit{'ies' if n != 1 else 'y'}, in {total_inst} "
            f"place{'s' if total_inst != 1 else ''}")
