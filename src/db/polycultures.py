# Design principle P1 (a generative pattern language — communities as reusable,
# site-responsive patterns) and P3 (relationships matter more than components) —
# see docs/DESIGN_PHILOSOPHY.md.
import collections
import json
import math
from .plants import get_connection, _role_to_layer_functions

# Legacy role names → current ones. Keeps plant communities saved before the
# Native Habitat Designer rename rendering with the new vegetation-layer
# language without forcing a DB migration.
_LEGACY_ROLE_ALIASES = {
    "canopy":              "overstory",
    "dynamic_accumulator": "soil_builder",
    "pest_repellent":      "pest_deterrent",
}


def _normalize_role(role):
    if role and role in _LEGACY_ROLE_ALIASES:
        return _LEGACY_ROLE_ALIASES[role]
    return role


def _parse_functions(raw):
    """Decode the JSON-text `functions` column into a list of strings."""
    if not raw:
        return []
    if isinstance(raw, list):
        return [str(x) for x in raw if x]
    try:
        v = json.loads(raw)
    except (TypeError, ValueError):
        return []
    if isinstance(v, list):
        return [str(x) for x in v if x]
    return []


def _resolve_layer_functions(member_dict):
    """Return (layer, functions_list) for a member dict from any source.

    Accepts a row dict that may have:
      - explicit `layer` and `functions` (preferred),
      - only legacy `role` (derived via _role_to_layer_functions),
      - or no role info at all (returns (None, [])).
    """
    layer = (member_dict.get("layer") or "").strip() or None
    functions = _parse_functions(member_dict.get("functions"))
    if layer is None and not functions:
        # Fall back to the legacy single role.
        role = _normalize_role(member_dict.get("role"))
        layer, functions = _role_to_layer_functions(role)
    return layer, functions


def _derive_role(layer, functions):
    """Pick the legacy single `role` value to persist for back-compat.

    Layer wins over function (overstory > pollinator); falls back to the
    first function, then to "other".
    """
    if layer:
        return layer
    if functions:
        return functions[0]
    return "other"


def community_natural_radius(polyculture) -> float:
    """Return the natural radius of a community in metres.

    Defined as max(sqrt(ox² + oy²)) across members, with a 1 m floor so
    single-member or co-located communities still have a non-zero
    footprint for spacing-as-unit calculations. Used by the row/grid/
    circle "place as unit" path to pre-fill cell spacing.
    """
    members = (polyculture or {}).get("members") or []
    best = 0.0
    for m in members:
        ox = float(m.get("offset_x") or 0.0)
        oy = float(m.get("offset_y") or 0.0)
        r = math.sqrt(ox * ox + oy * oy)
        if r > best:
            best = r
    return max(1.0, best)


def _get_plant_by_name(common_name):
    """Look up a plant by common_name (case-insensitive)."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM plants WHERE LOWER(common_name) = LOWER(?)",
            (common_name,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_all_polycultures(top_level_only=True):
    conn = get_connection()
    try:
        sql = ("SELECT g.*, p.common_name AS center_plant_name "
               "FROM polycultures g LEFT JOIN plants p ON g.center_plant_id = p.id ")
        if top_level_only:
            sql += "WHERE g.parent_id IS NULL "
        sql += "ORDER BY g.name"
        rows = conn.execute(sql).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


# ── Group By facets (community library lenses, V1.88) ────────────────────────
# Derive a single grouping label per top-level community along several
# ecological lenses, computed from its member plants. Used by the Plant
# Communities tab's "Group By" dropdown to bucket the library under category
# folders. Pure data — no Qt.

# Tallest layer wins (a community with an overstory member is a "Canopy" one).
_GROUP_LAYER_ORDER = [
    ("overstory",   "Canopy"),
    ("understory",  "Understory"),
    ("shrub_layer", "Shrub"),
    ("vine",        "Vine"),
    ("herbaceous",  "Herbaceous"),
    ("groundcover", "Groundcover"),
    ("root",        "Root layer"),
]
def _ecoregion_labels() -> dict:
    """Ecoregion key → habitat-facet label, read from the vocabulary (V2.38).

    This used to be a hand-kept copy that had to be remembered separately, and
    a key missing from it did not fail — it silently read "Generalist", which
    is how `moist_mixedgrass` (the most common tag in the catalogue, on 246
    plants) went unlabelled until V2.37. Reading `src.ecoregion` means a region
    added to the polygon file is labelled here for free, and the class of bug
    is gone rather than fixed once.
    """
    try:
        from src.ecoregion import ecoregions
        return {key: name for key, name, _where in ecoregions()}
    except Exception:      # noqa: BLE001 — a label table must never break a query
        return {}


_GROUP_ECOREGION = _ecoregion_labels()
_GROUP_SUN = {
    "full_sun":      "Full Sun",
    "partial_shade": "Partial Shade",
    "full_shade":    "Shade",
}


def _dominant_token(values):
    counts = collections.Counter(v for v in values if v)
    return counts.most_common(1)[0][0] if counts else None


def _csv_tokens(raw):
    return [t.strip() for t in (raw or "").split(",") if t.strip()]


def _community_structure(members) -> str:
    layers = set()
    for m in members:
        layer, _ = _resolve_layer_functions(dict(m))
        if layer:
            layers.add(layer)
    for key, label in _GROUP_LAYER_ORDER:
        if key in layers:
            return label
    return "Unsorted"


def _community_sun(members) -> str:
    suns = []
    for m in members:
        suns += _csv_tokens(m.get("sun"))
    dom = _dominant_token(suns)
    return _GROUP_SUN.get(dom, "Mixed") if dom else "Unknown"


#: The middle of the moisture scale, in a homeowner's words: neither dry nor
#: wet (V3.37). It said "Mesic", the ecologist's word, which the owner found
#: many people do not understand; the plant list's Water filter already says
#: Medium for the same value.
MEDIUM_MOISTURE = "Medium moisture"


def _community_moisture(members) -> str:
    waters = []
    for m in members:
        waters += _csv_tokens(m.get("water"))
    dom = _dominant_token(waters)
    if dom == "low":
        return "Dry"
    if dom in ("medium", "moderate"):
        return MEDIUM_MOISTURE
    if dom == "high":
        return "Wet"
    return "Unknown"


# Ecological function lens — derived from the member plants' permaculture-use
# tags (the `uses` / `plant_uses` junction). Unlike the other facets this is
# *multi-valued*: a community is listed under every function it serves so users
# can browse the library by ecological role (P5/P6 — make ecological value
# legible). Use-key → friendly bucket label, in priority order; rare,
# high-signal keys (keystone, host) come first so the buckets stay meaningful.
# `wildlife_habitat` is deliberately omitted — almost every native carries it,
# so it can't discriminate.
_GROUP_FUNCTION = [
    ("keystone_species", "Keystone Species"),
    ("host_plant",       "Host Community"),
    ("pollinator",       "Pollination"),
    ("bird_food",        "Bird Food"),
    ("nitrogen_fixer",   "Nitrogen / Soil"),
    ("soil_builder",     "Nitrogen / Soil"),
    ("nesting_material", "Shelter / Nesting"),
    ("windbreak",        "Shelter / Windbreak"),
    ("hedge",            "Shelter / Windbreak"),
    ("riparian_filter",  "Water / Riparian"),
    ("aquatic",          "Water / Riparian"),
    ("erosion_control",  "Erosion / Groundcover"),
    ("groundcover",      "Erosion / Groundcover"),
    ("medicinal",        "Medicinal / Useful"),
    ("ornamental",       "Beauty"),
]


def _community_functions(members) -> list:
    """Every ecological function this community serves, in priority order,
    deduped. Multi-valued so the panel can list a community under each function
    bucket. Falls back to ``["Generalist"]`` when no member carries a tag."""
    keys = set()
    for m in members:
        keys.update(_csv_tokens(m.get("use_keys")))
    labels = []
    for key, label in _GROUP_FUNCTION:
        if key in keys and label not in labels:
            labels.append(label)
    return labels or ["Generalist"]


# ── Library index: batched search / filter / sort backbone (V2.13) ──────────
# The Plant Community Library panel used to run one query per community (and
# per variation) on every keystroke; these functions replace that with a few
# batched queries plus pure-Python filtering, and add the multi-facet filter +
# sort dimensions. Pure data — no Qt.

# Public alias for the site→library cross-link: ecoregion key → habitat label.
ECOREGION_LABELS = dict(_GROUP_ECOREGION)

LIBRARY_SORT_KEYS = ("name", "members", "wildlife", "native", "modified",
                     "easiest")


def facet_filter_choices() -> dict:
    """Facet name → ordered list of filter labels for the library's filter
    dropdowns. Labels double as keys. Built from the same tables the facet
    reducers use, so the choices can never drift from the derived values.
    Catch-all labels ("Unsorted"/"Mixed"/"Unknown") are deliberately absent —
    they aren't things a user sets out to find."""
    functions: list = []
    for _key, label in _GROUP_FUNCTION:
        if label not in functions:
            functions.append(label)
    from src.community_regions import FALLBACK_LABELS
    return {
        "sun":       list(_GROUP_SUN.values()),
        "moisture":  ["Dry", MEDIUM_MOISTURE, "Wet"],
        "structure": [label for _key, label in _GROUP_LAYER_ORDER],
        "habitat":   (list(dict.fromkeys(_GROUP_ECOREGION.values()))
                      + list(FALLBACK_LABELS.values())),
        "function":  functions + ["Generalist"],
    }


def get_library_index() -> dict:
    """Return ``{community_id: entry}`` for EVERY community — top-level and
    variations — from three batched queries. Each entry carries what the
    library list needs to search, filter, sort and render tooltips without
    further queries:

      id, name, description, parent_id, modified, children (child ids, A–Z),
      member_count, native_pct (0–100 int over members with known status),
      fauna_count (distinct fauna supported by any member),
      members_brief ([(common_name, role), …] for tooltips),
      search_blob (lowercased name + description + member common & scientific
      names), facets (structure, habitat, sun, moisture, function) — and
      not_around ({place: [common names of members not native around it]},
      F220: a community is native around a place when every member is).
    """
    from src.community_regions import FALLBACK_LABELS, community_regions
    from src.native_here import native_names, places as local_places
    conn = get_connection()
    try:
        comms = conn.execute(
            "SELECT id, name, description, parent_id, modified FROM polycultures"
        ).fetchall()
        member_rows = conn.execute(
            "SELECT gm.id AS mid, gm.polyculture_id AS cid, gm.layer AS layer, "
            "gm.role AS role, gm.functions AS functions, p.ecoregion AS eco, "
            "gm.plant_id AS plant_id, "
            "p.sun_requirement AS sun, p.water_needs AS water, "
            "p.common_name AS common_name, p.scientific_name AS scientific_name, "
            "p.native_to_alberta AS native, p.availability_class AS avail, "
            "GROUP_CONCAT(u.key) AS use_keys "
            "FROM polyculture_members gm "
            "JOIN plants p ON gm.plant_id = p.id "
            "LEFT JOIN plant_uses pu ON pu.plant_id = gm.plant_id "
            "LEFT JOIN uses u ON u.id = pu.use_id "
            "GROUP BY gm.id"
        ).fetchall()
        fauna_rows = conn.execute(
            "SELECT gm.polyculture_id AS cid, COUNT(DISTINCT pf.fauna_id) AS n "
            "FROM polyculture_members gm "
            "JOIN plant_fauna pf ON pf.plant_id = gm.plant_id "
            "GROUP BY gm.polyculture_id"
        ).fetchall()
        from src.community_regions import ranges_by_plant
        ranges = ranges_by_plant(conn)
    finally:
        conn.close()

    members_by_cid: dict = {}
    for r in member_rows:
        members_by_cid.setdefault(r["cid"], []).append(dict(r))
    fauna_by_cid = {r["cid"]: r["n"] for r in fauna_rows}
    local = {key: native_names(key) for key in local_places()}

    index: dict = {}
    for c in comms:
        cid = c["id"]
        ms = members_by_cid.get(cid, [])
        native_known = [m["native"] for m in ms if m.get("native") is not None]
        native_pct = (round(100 * sum(1 for v in native_known if v)
                            / len(native_known)) if native_known else 0)
        blob = [c["name"] or "", c["description"] or ""]
        for m in ms:
            blob.append(m.get("common_name") or "")
            blob.append(m.get("scientific_name") or "")
        regions = community_regions(ms, ranges)
        index[cid] = {
            "id":            cid,
            "name":          c["name"] or "",
            "description":   c["description"] or "",
            "parent_id":     c["parent_id"],
            "modified":      c["modified"] or "",
            "children":      [],
            "member_count":  len(ms),
            # Kinds, since a seeded community plants drifts (V3.59).
            "species_count": len({m.get("plant_id") for m in ms}),
            "member_ids":    [m.get("plant_id") for m in ms],
            "native_pct":    native_pct,
            "fauna_count":   fauna_by_cid.get(cid, 0),
            "members_brief": list(dict.fromkeys(
                (m.get("common_name") or "",
                 _normalize_role(m.get("role")) or "") for m in ms)),
            "search_blob":   " ".join(blob).lower(),
            "not_around":    {key: sorted({m.get("common_name") or ""
                                           for m in ms
                                           if (m.get("scientific_name") or "")
                                           .strip() not in names})
                              for key, names in local.items()},
            # The keys behind facets["habitat"], for a filter on the ecoregion
            # tree (V3.14): the ecoregions every member is recorded in.
            "regions":       regions,
            # Members rarely sold at all (V3.14, scripts/rank_availability.py).
            "hard_to_find":  sorted({m.get("common_name") or "" for m in ms
                                     if m.get("avail") == "rare"}),
            "facets": {
                "structure": _community_structure(ms),
                "habitat":   [_GROUP_ECOREGION.get(k) or FALLBACK_LABELS.get(k)
                              or k for k in regions],
                "sun":       _community_sun(ms),
                "moisture":  _community_moisture(ms),
                "function":  _community_functions(ms),
            },
        }
    for cid, entry in index.items():
        pid = entry["parent_id"]
        if pid is not None and pid in index:
            index[pid]["children"].append(cid)
    for entry in index.values():
        entry["children"].sort(key=lambda i: index[i]["name"].lower())
    return index


def filter_library(index: dict, *, search: str = "", facets=None,
                   native_near: str = "", regions=None) -> dict:
    """Apply search + facet filters over a ``get_library_index()`` result.

    ``regions`` (V3.14) filters on the ecoregion tree's keys, as the plant
    filter does: a ticked ecozone finds a community in any of its ecoregions,
    a subregion one in the ecoregions it lies in (``community_regions.matches``).

    ``native_near`` (F220) keeps only communities whose every member is native
    around that place ("edmonton"): one member from the mountains or the dry
    south and the community is hidden, as the owner asked. An empty community
    has no member to fail and passes. A parent that fails it is not listed even
    as the heading of a variation that passes (it would be selectable and
    placeable there); each passing variation is listed in its own right,
    as ``{"self": True, "children": []}`` under its own id (V3.13).

    Returns ``{top_level_id: {"self": bool, "children": [child_id, …]}}``
    holding only the top-level communities that pass. ``self`` says the parent
    passed on its own; ``children`` lists the variations that passed
    individually — the panel shows every variation when the parent passes,
    or just the passing ones when only a variation matched.

    ``search`` is a case-insensitive substring over name, description and
    member common + scientific names. ``facets`` maps facet name → accepted
    labels; within a facet accepted labels are OR-ed, across facets AND-ed
    (the same semantics as search_plants). The multi-valued "function" facet
    passes on any overlap.
    """
    from src.community_regions import matches
    needle = (search or "").strip().lower()
    active = {k: set(v) for k, v in (facets or {}).items() if v}
    if native_near:
        from src.native_here import places as local_places
        if native_near not in local_places():
            raise ValueError(f"no local list for {native_near!r}")

    def _native(entry) -> bool:
        return not (native_near
                    and (entry.get("not_around") or {}).get(native_near))

    def _passes(entry) -> bool:
        if needle and needle not in entry["search_blob"]:
            return False
        if not _native(entry):
            return False
        if regions and not matches(entry.get("regions"), regions):
            return False
        for name, accepted in active.items():
            val = entry["facets"].get(name)
            if isinstance(val, list):
                if not accepted.intersection(val):
                    return False
            elif val not in accepted:
                return False
        return True

    out: dict = {}
    for cid, entry in index.items():
        if entry["parent_id"] is not None:
            continue
        self_ok = _passes(entry)
        kids_ok = [k for k in entry["children"] if _passes(index[k])]
        if not _native(entry):
            for kid in kids_ok:
                out[kid] = {"self": True, "children": []}
        elif self_ok or kids_ok:
            out[cid] = {"self": self_ok, "children": kids_ok}
    return out


def hard_to_find_share() -> dict:
    """``{community_id: share of its members rarely sold at all}`` (V3.14),
    for the offline generator's pick. One query."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT gm.polyculture_id AS cid, COUNT(*) AS n, "
            "SUM(p.availability_class = 'rare') AS rare "
            "FROM polyculture_members gm JOIN plants p ON p.id = gm.plant_id "
            "GROUP BY gm.polyculture_id").fetchall()
    finally:
        conn.close()
    return {r["cid"]: (r["rare"] or 0) / r["n"] for r in rows if r["n"]}


def sort_community_ids(index: dict, ids, key: str = "name",
                       place: str = "") -> list:
    """Order ``ids`` by a library sort key: ``best`` (Best picks first, PR-9:
    the members' mean Impact from ``src.plant_priority``, a community with a
    member off ``place``'s local list after every one without) · ``name`` ·
    ``members`` (most members first) · ``wildlife`` (most distinct fauna
    supported) · ``native`` (highest native %) · ``modified`` (most recent) ·
    ``easiest`` (smallest share of members rarely sold, V3.14).
    Numeric sorts tie-break alphabetically; unknown keys fall back to name."""
    def _name(i):
        return index[i]["name"].lower()

    if key == "best":
        from src.plant_priority import impact_by_id          # noqa: PLC0415
        impact = impact_by_id()

        def mean(i):
            vals = [impact.get(int(p), 0) for p in
                    index[i].get("member_ids") or () if p is not None]
            return sum(vals) / len(vals) if vals else 0.0
        return sorted(ids, key=lambda i: (
            bool(place and (index[i].get("not_around") or {}).get(place)),
            -mean(i), _name(i)))
    if key == "easiest":
        return sorted(ids, key=lambda i: (
            len(index[i].get("hard_to_find") or ())
            / max(1, index[i]["member_count"]), _name(i)))
    if key == "members":
        return sorted(ids, key=lambda i: (-index[i]["member_count"], _name(i)))
    if key == "wildlife":
        return sorted(ids, key=lambda i: (-index[i]["fauna_count"], _name(i)))
    if key == "native":
        return sorted(ids, key=lambda i: (-index[i]["native_pct"], _name(i)))
    if key == "modified":
        # ISO-ish SQLite timestamps sort lexicographically; stable two-pass
        # keeps the alphabetical tie-break while newest-first wins overall.
        by_name = sorted(ids, key=_name)
        return sorted(by_name, key=lambda i: index[i]["modified"], reverse=True)
    return sorted(ids, key=_name)


def get_polyculture_by_name(name: str):
    """Look up a top-level or variation polyculture by exact name. Returns
    the raw row dict (no members) or ``None`` if no match. Used by the
    Plants-tab Save-as-Community flow to detect name collisions before
    creating a new community."""
    if not name:
        return None
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM polycultures WHERE name = ? LIMIT 1",
            (name,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_polyculture_by_id(polyculture_id):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT g.*, p.common_name AS center_plant_name "
            "FROM polycultures g LEFT JOIN plants p ON g.center_plant_id = p.id "
            "WHERE g.id = ?",
            (polyculture_id,),
        ).fetchone()
        if not row:
            return None
        polyculture = dict(row)
        members = conn.execute(
            "SELECT gm.*, p.common_name, p.plant_type, p.scientific_name "
            "FROM polyculture_members gm JOIN plants p ON gm.plant_id = p.id "
            "WHERE gm.polyculture_id = ? ORDER BY gm.id",
            (polyculture_id,),
        ).fetchall()
        member_dicts = []
        for m in members:
            md = dict(m)
            md["role"] = _normalize_role(md.get("role"))
            layer, functions = _resolve_layer_functions(md)
            md["layer"] = layer
            md["functions"] = functions
            member_dicts.append(md)
        polyculture["members"] = member_dicts
        return polyculture
    finally:
        conn.close()


def create_polyculture(name, description, center_plant_id, parent_id=None, *,
                        problem=None, context=None, forces=None, solution=None,
                        origin="user"):
    """Create a polyculture row.

    ``problem`` / ``context`` / ``forces`` / ``solution`` are the authored
    Alexander pattern-language fields (schema v27, F4); they are optional so
    user-created communities (which only fill name + description) keep working.

    ``origin`` (schema v46) marks provenance: the default ``"user"`` is the
    protected value — only ``seed_example_polycultures`` passes ``"seed"``,
    and only ``origin='seed'`` rows are wiped by the schema-bump reseed.
    """
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO polycultures "
            "(name, description, center_plant_id, parent_id, "
            " problem, context, forces, solution, origin) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (name, description, center_plant_id, parent_id,
             problem, context, forces, solution, origin),
        )
        polyculture_id = cur.lastrowid
        conn.commit()
        return polyculture_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_polyculture_children(parent_id):
    """Get all variation polycultures under a parent polyculture."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT g.*, p.common_name AS center_plant_name "
            "FROM polycultures g LEFT JOIN plants p ON g.center_plant_id = p.id "
            "WHERE g.parent_id = ? ORDER BY g.name",
            (parent_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def add_polyculture_member(polyculture_id, plant_id, role, offset_x, offset_y,
                            notes="", layer=None, functions=None):
    if plant_id is None:
        raise ValueError("plant_id must not be None")
    # If caller supplied only `role`, derive layer/functions from it so the
    # new columns aren't left blank for newly-seeded data.
    if layer is None and functions is None:
        layer, functions = _role_to_layer_functions(_normalize_role(role))
    functions = functions or []
    # Keep `role` populated for back-compat readers.
    role = role or _derive_role(layer, functions)
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO polyculture_members "
            "(polyculture_id, plant_id, role, layer, functions, offset_x, offset_y, notes) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (polyculture_id, plant_id, role, layer,
             json.dumps(list(functions)), offset_x, offset_y, notes),
        )
        conn.execute(
            "UPDATE polycultures SET modified = datetime('now') WHERE id = ?", (polyculture_id,)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def replace_polyculture_members(polyculture_id, members):
    """Atomically swap the member set of a polyculture.

    ``members`` is a list of dicts with keys ``plant_id``, ``offset_x``,
    ``offset_y``, optional ``layer`` (single vegetation layer) and
    optional ``functions`` (list of ecological-function tags). Legacy
    callers that pass only ``role`` are still supported — the layer and
    functions are derived from the role on the fly.
    """
    conn = get_connection()
    try:
        conn.execute(
            "DELETE FROM polyculture_members WHERE polyculture_id = ?",
            (polyculture_id,),
        )
        for m in members or []:
            plant_id = m.get("plant_id")
            if plant_id is None:
                continue
            layer = m.get("layer")
            functions = m.get("functions")
            if layer is None and functions is None:
                layer, functions = _role_to_layer_functions(
                    _normalize_role(m.get("role"))
                )
            functions = list(functions or [])
            role = m.get("role") or _derive_role(layer, functions)
            conn.execute(
                "INSERT INTO polyculture_members "
                "(polyculture_id, plant_id, role, layer, functions, "
                " offset_x, offset_y, notes) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    polyculture_id,
                    plant_id,
                    role,
                    layer,
                    json.dumps(functions),
                    float(m.get("offset_x") or 0.0),
                    float(m.get("offset_y") or 0.0),
                    m.get("notes", "") or "",
                ),
            )
        conn.execute(
            "UPDATE polycultures SET modified = datetime('now') WHERE id = ?",
            (polyculture_id,),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_polyculture(polyculture_id):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM polyculture_members WHERE polyculture_id = ?", (polyculture_id,))
        conn.execute("DELETE FROM polycultures WHERE id = ?", (polyculture_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def update_polyculture(polyculture_id, name=None, description=None, *,
                       problem=None, context=None, forces=None, solution=None):
    """Update editable polyculture fields. Any argument left ``None`` is
    untouched; pass the pattern-language fields (problem/context/forces/
    solution) to edit the authored Alexander framing (schema v27, F4)."""
    conn = get_connection()
    try:
        updates = {
            "name": name, "description": description,
            "problem": problem, "context": context,
            "forces": forces, "solution": solution,
        }
        for col, val in updates.items():
            if val is not None:
                conn.execute(
                    f"UPDATE polycultures SET {col} = ? WHERE id = ?",
                    (val, polyculture_id),
                )
        conn.execute(
            "UPDATE polycultures SET modified = datetime('now') WHERE id = ?", (polyculture_id,)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def duplicate_polyculture(polyculture_id, as_variation=False):
    """Duplicate a polyculture. If as_variation=True, create it as a child variation.

    The polyculture row and all member rows are written in a single transaction so
    a mid-operation failure cannot leave behind a half-populated polyculture.
    """
    polyculture = get_polyculture_by_id(polyculture_id)
    if not polyculture:
        return None

    if as_variation:
        children = get_polyculture_children(polyculture_id)
        var_num = len(children) + 1
        new_name = f"Variation {var_num}"
        parent_id = polyculture_id
    else:
        new_name = f"{polyculture['name']} (copy)"
        parent_id = polyculture.get("parent_id")

    members = polyculture.get("members", [])
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO polycultures (name, description, center_plant_id, parent_id) "
            "VALUES (?, ?, ?, ?)",
            (new_name, polyculture["description"], polyculture["center_plant_id"], parent_id),
        )
        new_id = cur.lastrowid
        for m in members:
            layer = m.get("layer")
            functions = m.get("functions")
            if layer is None and functions is None:
                layer, functions = _role_to_layer_functions(
                    _normalize_role(m.get("role"))
                )
            functions = list(functions or [])
            role = m.get("role") or _derive_role(layer, functions)
            conn.execute(
                "INSERT INTO polyculture_members "
                "(polyculture_id, plant_id, role, layer, functions, "
                " offset_x, offset_y, notes) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (new_id, m["plant_id"], role, layer,
                 json.dumps(functions),
                 m["offset_x"], m["offset_y"], m.get("notes", "")),
            )
        conn.commit()
        return new_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def export_polyculture(polyculture_id):
    polyculture = get_polyculture_by_id(polyculture_id)
    if not polyculture:
        return None
    data = {
        "name": polyculture["name"],
        "description": polyculture["description"] or "",
        # Authored pattern-language fields (schema v27, F4) — round-tripped so a
        # shared community keeps its problem/context/forces/solution framing.
        "problem": polyculture.get("problem") or "",
        "context": polyculture.get("context") or "",
        "forces": polyculture.get("forces") or "",
        "solution": polyculture.get("solution") or "",
        "members": [],
    }
    for m in polyculture.get("members", []):
        data["members"].append(
            {
                "common_name": m["common_name"],
                "role": m["role"] or "",
                "layer": m.get("layer") or "",
                "functions": list(m.get("functions") or []),
                "offset_x": m["offset_x"],
                "offset_y": m["offset_y"],
            }
        )
    return data


def import_polyculture(data):
    warnings = []
    center_plant_id = None

    # Find center plant (offset 0,0 or first member)
    for m in data.get("members", []):
        if m.get("offset_x", 0) == 0 and m.get("offset_y", 0) == 0:
            plant = _get_plant_by_name(m["common_name"])
            if plant:
                center_plant_id = plant["id"]
            break

    polyculture_id = create_polyculture(
        data.get("name", "Imported community"),
        data.get("description", ""),
        center_plant_id,
        problem=data.get("problem") or None,
        context=data.get("context") or None,
        forces=data.get("forces") or None,
        solution=data.get("solution") or None,
    )

    for m in data.get("members", []):
        plant = _get_plant_by_name(m["common_name"])
        if plant:
            layer = m.get("layer") or None
            functions = m.get("functions")
            if isinstance(functions, str):
                functions = _parse_functions(functions)
            add_polyculture_member(
                polyculture_id,
                plant["id"],
                m.get("role", ""),
                m.get("offset_x", 0),
                m.get("offset_y", 0),
                layer=layer,
                functions=functions,
            )
        else:
            warnings.append(f"Plant not found: {m['common_name']}")

    return polyculture_id, warnings


#: What each ready-made community says of itself, by its name: ``about`` (its
#: description), and ``good_for`` and ``how`` (the two lines of its card).
#: ``plan_words`` are read by :func:`plan_words` and never shown (V5.28).
def _community_words() -> dict:
    from src.resources import resource_path                # noqa: PLC0415
    with open(resource_path("data/community_words.json"), encoding="utf-8") as f:
        return json.load(f)["communities"]


_WORDS = _community_words()


def plan_words(name: str) -> str:
    """The words Plan My Yard goes by, beside a community's name and
    description, when it matches one to a goal or a region: those a shorter
    description no longer says, so that shortening it moved no plan."""
    return " ".join((_WORDS.get(name or "") or {}).get("plan_words") or ())


# ── Example polyculture presets ────────────────────────────────────────────────────

EXAMPLE_POLYCULTURES = [
    {
        # Centred on an apple until V2.80, when the fruit cultivars left the
        # catalogue with the nativity work. Chokecherry is the native fruit
        # tree at the same scale and keeps the guild's shape: a small tree at
        # the centre with support plants filling the layers under it.
        "name": "Chokecherry Community",
        "members": [
            # (common_name, role, offset_x, offset_y)
            ("Chokecherry",           "overstory",       0,    0),
            ("Stinging Nettle",       "soil_builder",    1.5,  0.8),
            ("Nodding Onion",         "pest_deterrent", -1.2,  1.0),
            ("Wild Vetch",            "nitrogen_fixer",  0,    1.5),
            ("Boreal Yarrow",                "pollinator",      1.0, -1.2),
            ("Wild Strawberry",       "groundcover",    -0.8, -1.0),
        ],
        "variations": [
            {
                "name": "Shade-Tolerant",
                "members": [
                    ("Chokecherry",              "overstory",       0,    0),
                    ("Stinging Nettle",          "soil_builder",    1.5,  0.8),
                    ("Wild Mint",                "pest_deterrent", -1.2,  1.0),
                    ("Canada Milk Vetch",        "nitrogen_fixer",  0,    1.5),
                    ("Wild Gooseberry",          "understory",      1.0, -1.2),
                    ("Bearberry",                "groundcover",    -0.8, -1.0),
                ],
            },
        ],
    },
    {
        "name": "Saskatoon Berry Community",
        "members": [
            ("Saskatoon Berry",          "overstory",       0,    0),
            ("Canada Milk Vetch",           "nitrogen_fixer",  1.0,  0.5),
            ("Boreal Yarrow",                   "soil_builder",   -0.8,  0.8),
            ("Wild Strawberry",          "groundcover",     0.5, -0.8),
            ("Nodding Onion",            "pest_deterrent", -0.5, -0.6),
            ("Wild Bergamot", "pollinator",      0.8, -0.5),
        ],
        "variations": [
            {
                "name": "Berry Focus",
                "members": [
                    ("Saskatoon Berry",   "overstory",       0,    0),
                    ("Canada Milk Vetch",    "nitrogen_fixer",  1.0,  0.5),
                    ("Wild Gooseberry",   "understory",     -0.8,  0.8),
                    ("Wild Strawberry",   "groundcover",     0.5, -0.8),
                    ("Wild Red Currant",  "understory",     -0.5, -0.6),
                    ("Boreal Yarrow",            "pollinator",      0.8, -0.5),
                ],
            },
        ],
    },
    # ── Saskatchewan Moist/Mixed Grassland communities (V2.16) ────────────────────
    # ── Edmonton-specific polycultures designed for Zone 3-4 ──────────────────────
    {
        # Named for a cultivated sour cherry until V2.80. Pin cherry is the
        # native cherry of this ground, so the community keeps both its
        # identity and its shape.
        "name": "Pin Cherry Community",
        "members": [
            ("Pin Cherry",                "overstory",       0,    0),
            ("Stinging Nettle",           "soil_builder",    1.8,  0),
            ("Nodding Onion",             "pest_deterrent", -1.0,  1.2),
            ("Wild Vetch",                "nitrogen_fixer",  0,    2.0),
            ("Wild Bergamot",  "pollinator",     -1.5, -1.0),
            ("Wild Strawberry",           "groundcover",     1.0, -1.5),
            ("Prairie Sage",              "pest_deterrent",  0,   -1.3),
        ],
        "variations": [
            {
                "name": "Native Understory",
                "members": [
                    ("Pin Cherry",                "overstory",       0,    0),
                    ("Boreal Yarrow",                    "soil_builder",    1.8,  0),
                    ("Nodding Onion",             "pest_deterrent", -1.0,  1.2),
                    ("Canada Milk Vetch",            "nitrogen_fixer",  0,    2.0),
                    ("Wild Bergamot",  "pollinator",     -1.5, -1.0),
                    ("Wild Strawberry",           "groundcover",     1.0, -1.5),
                    ("Wild Bergamot",             "pollinator",      0,   -1.3),
                ],
            },
        ],
    },
    {
        "name": "Prairie Pollinator Garden",
        "members": [
            ("Wild Bergamot",  "pollinator",          0,    0),
            ("Blanketflower",             "pollinator",          0.8,  0.5),
            ("Ascending Milkvetch",       "nitrogen_fixer",     -0.7,  0.6),
            ("Late Goldenrod",          "pollinator",          0.5, -0.8),
            ("Smooth Aster",              "pollinator",         -0.8, -0.5),
            ("Prairie Crocus",            "pollinator",          0,    0.9),
            ("Rough Fescue",              "other",              -0.5, -0.9),
        ],
        "variations": [
            {
                "name": "Tall Prairie Meadow",
                # V2.75: "Giant Sunflower" (Helianthus giganteus) anchored the
                # centre and is an eastern species that was never native here
                # (data/excluded_taxa.json). The centre of this variation is
                # the tallest plant in it, so Maximilian moves in from (0.8,
                # 0.5) — at 2.5 m it is now the tallest — and Nuttall's
                # Sunflower, the prairie's own tall sunflower, takes the slot
                # it left. The description is edited too: a community whose
                # prose names a plant its member list no longer contains is
                # the drift V2.74 went looking for.
                "members": [
                    ("Stiff Sunflower (Rhombic-leaved Sunflower)",      "pollinator",          0,    0),
                    ("Nuttall's Sunflower",       "pollinator",          0.8,  0.5),
                    ("Meadow Blazingstar",        "pollinator",         -0.7,  0.6),
                    ("Slender Blue Beardtongue",   "pollinator",          0.5, -0.8),
                    ("Wild Blue Flax",            "pollinator",         -0.8, -0.5),
                    ("Canada Milk Vetch",         "nitrogen_fixer",      0,    0.9),
                    ("Canada Wild Rye",               "other",              -0.5, -0.9),
                ],
            },
        ],
    },
    {
        "name": "Boreal Shade Community",
        "members": [
            ("White Spruce",                    "overstory",              0,    0),
            ("Highbush Cranberry",              "understory",          2.5,  1.0),
            ("Wild Sarsaparilla",               "other",              -1.5,  1.5),
            ("Bunchberry",                      "groundcover",         1.0, -1.5),
            ("Twinflower",                      "groundcover",        -1.0, -1.8),
            ("Star-flowered Solomon's Seal",    "other",               1.8,  1.8),
            ("Wild Lily-of-the-valley",         "groundcover",        -2.0, -0.5),
        ],
        "variations": [
            {
                "name": "Edible Boreal Understory",
                "members": [
                    ("White Spruce",              "overstory",              0,    0),
                    ("Low-bush Cranberry",        "understory",          2.5,  1.0),
                    ("Red Osier Dogwood",         "understory",         -2.0,  1.5),
                    ("Labrador Tea",              "other",               1.0, -1.5),
                    ("Wild Mint",                 "groundcover",        -1.0, -1.8),
                    ("Wild Sarsaparilla",         "other",               1.8,  1.8),
                    ("Bog Cranberry",             "groundcover",        -2.0, -0.5),
                ],
            },
        ],
    },
    {
        "name": "Aromatic Herb Circle",
        # Six, not seven. The seventh member was "Bee Balm (Wild Bergamot)",
        # the garden file's duplicate row for Monarda fistulosa, so the circle
        # had always been six species with one of them planted twice under two
        # names. V2.80 consolidated the rows, which made the duplication
        # visible.
        "members": [
            ("Wild Bergamot",             "pollinator",      0,    0),
            ("Boreal Yarrow",             "soil_builder",    0.8,  0.5),
            ("Wild Mint",                 "pest_deterrent", -0.7,  0.7),
            ("Giant Hyssop",              "pollinator",      0.5, -0.8),
            ("Nodding Onion",          "other",          -0.8, -0.3),
        ],
        "variations": [
            {
                # Renamed from "First Nations Medicine Wheel" (V1.37).
                # The original name and description framed the design as
                # Indigenous traditional knowledge, which it isn't ours
                # to claim or distribute. The plant list is unchanged —
                # these are real native prairie species hardy in Zone 3 —
                # but the framing is now strictly horticultural.
                "name": "Native Prairie Aromatics",
                "members": [
                    ("Wild Bergamot",             "pollinator",      0,    0),
                    ("Sweetgrass",                "other",           0.8,  0.5),
                    ("Prairie Sage",              "pest_deterrent", -0.7,  0.7),
                    ("Rat Root",                  "other",           0.5, -0.8),
                    ("Wild Licorice",             "other",          -0.8, -0.3),
                    ("Seneca Snakeroot",          "other",           0.3,  0.9),
                    ("Boreal Yarrow",                    "soil_builder",   -0.4, -0.8),
                ],
            },
        ],
    },
    {
        "name": "Native Berry Hedge",
        "members": [
            ("Saskatoon Berry",           "overstory",       0,    0),
            ("Chokecherry",               "understory",      0,    3.0),
            ("Wild Gooseberry",           "understory",      0,    1.5),
            ("Wild Raspberry",            "understory",      0.8,  0.8),
            ("Prickly Wild Rose",         "other",           0.8,  2.2),
            ("Canada Milk Vetch",            "nitrogen_fixer",  0.5,  3.8),
            ("Late Goldenrod",          "pollinator",     -0.5,  1.0),
        ],
        "variations": [
            {
                "name": "Wildlife Corridor Hedge",
                "members": [
                    ("Highbush Cranberry",        "overstory",              0,    0),
                    ("Round-leaved Hawthorn",            "understory",          0,    3.0),
                    ("Canada Buffaloberry",       "nitrogen_fixer",      0,    1.5),
                    ("Western Snowberry",         "understory",          0.8,  0.8),
                    ("Silverberry",               "windbreak",           0.8,  2.2),
                    ("Beaked Hazelnut",           "understory",         -0.5,  3.8),
                    ("Wild Bergamot",  "pollinator",         -0.5,  1.0),
                ],
            },
        ],
    },
    # ── Habitat-focused communities (designed around Habitat Value Score + forage) ───
    {
        "name": "Keystone Pollinator Mound",
        "members": [
            ("Trembling Aspen",            "overstory",       0,     0),
            ("Pussy Willow",               "shrub_layer",     2.5,   1.2),
            ("Sandbar Willow",             "shrub_layer",    -2.2,   1.5),
            ("Pin Cherry",                 "understory",      2.0,  -2.0),
            ("Late Goldenrod",           "herbaceous",     -1.5,  -1.8),
            ("Smooth Aster",               "herbaceous",      1.0,  -1.0),
            ("Stiff Sunflower (Rhombic-leaved Sunflower)",       "pollinator",      0.0,  -2.5),
        ],
    },
    {
        "name": "Caterpillar Host Garden",
        "members": [
            ("Pussy Willow",               "shrub_layer",     0,     0),
            ("Sandbar Willow",             "shrub_layer",     2.5,   1.5),
            ("Oval-leaf Milkweed",         "herbaceous",      1.5,  -1.5),
            ("Smooth Aster",               "herbaceous",     -1.5,  -1.0),
            ("Blue Columbine",      "herbaceous",      1.0,   1.8),
            ("Early Blue Violet",          "groundcover",    -1.0,  -2.0),
        ],
    },
    {
        "name": "Songbird Berry Patch",
        "members": [
            ("Saskatoon Berry",            "shrub_layer",     0,     0),
            ("Chokecherry",                "understory",      2.5,   1.5),
            ("Wild Raspberry",             "shrub_layer",    -2.0,   1.5),
            ("Highbush Cranberry",         "shrub_layer",     2.0,  -2.0),
            ("Common Snowberry",           "shrub_layer",    -2.0,  -1.5),
            ("Prickly Wild Rose",          "shrub_layer",     1.0,  -2.5),
            ("Canada Buffaloberry",        "nitrogen_fixer", -1.5,   2.0),
            ("Wild Strawberry",            "groundcover",     0.5,  -1.0),
        ],
    },
    {
        "name": "Continuous Bloom Pollinator Strip",
        "members": [
            ("Pussy Willow",               "shrub_layer",     0,     0),
            ("Prairie Crocus",             "herbaceous",      1.5,   1.0),
            ("Wild Strawberry",            "groundcover",    -1.0,   1.2),
            ("Golden Bean",                "nitrogen_fixer",  1.8,  -1.0),
            ("Wild Bergamot",   "pollinator",     -1.5,  -0.5),
            ("Meadow Blazingstar",         "pollinator",      0.5,  -1.8),
            ("Late Goldenrod",           "pollinator",     -2.0,   0.5),
            ("Smooth Aster",               "pollinator",      2.0,   1.8),
        ],
    },
    {
        "name": "Native Edible Garden",
        "members": [
            ("Saskatoon Berry",            "shrub_layer",     0,     0),
            ("Chokecherry",                "understory",      2.5,   1.2),
            ("Pin Cherry",                 "understory",     -2.0,   1.5),
            ("Wild Raspberry",             "shrub_layer",     1.5,  -1.5),
            ("Highbush Cranberry",         "shrub_layer",    -1.8,  -1.5),
            ("Beaked Hazelnut",            "shrub_layer",     2.5,  -0.5),
            ("Wild Strawberry",            "groundcover",     0.0,  -2.2),
        ],
    },
    {
        "name": "Aspen Parkland Edge",
        "members": [
            ("Trembling Aspen",            "overstory",       0,     0),
            ("Chokecherry",                "understory",      3.0,   1.5),
            ("Saskatoon Berry",            "shrub_layer",    -2.5,   1.5),
            ("Beaked Hazelnut",            "shrub_layer",     2.0,  -2.0),
            ("Late Goldenrod",           "herbaceous",     -2.0,  -1.5),
            ("Smooth Aster",               "herbaceous",      1.0,  -2.5),
            ("Wild Strawberry",            "groundcover",     0.0,   2.5),
        ],
    },
    {
        "name": "Boreal Woodland Floor",
        "members": [
            ("White Spruce",               "overstory",       0,     0),
            ("Beaked Hazelnut",            "shrub_layer",     2.5,   1.5),
            ("Bunchberry",                 "groundcover",    -1.5,   1.2),
            ("Twinflower",                 "groundcover",     1.5,  -1.0),
            ("Bog Cranberry",              "groundcover",    -1.0,  -1.5),
            ("Wild Strawberry",            "groundcover",     0.5,   2.0),
            ("Wild Lily-of-the-valley",    "groundcover",    -2.0,  -0.5),
        ],
    },
    {
        "name": "Riparian Willow Thicket",
        "members": [
            ("Pussy Willow",               "overstory",       0,     0),
            ("Sandbar Willow",             "shrub_layer",     2.5,   1.5),
            ("Red Osier Dogwood",          "shrub_layer",    -2.0,   1.5),
            ("Highbush Cranberry",         "shrub_layer",     2.0,  -2.0),
            ("Oval-leaf Milkweed",             "herbaceous",     -1.5,  -1.5),
            ("Fireweed",                   "herbaceous",      1.0,  -1.0),
            ("Wild Strawberry",            "groundcover",     0.0,   2.5),
        ],
    },
    # ── Lawn-to-habitat starter communities (P1) ──────────────────────────────
    # Ready-to-place AB starters for the three most common conversions; named to
    # match how people describe the project ("a boulevard strip", "a meadow
    # patch", "a shelterbelt"). All members are confirmed native catalogue rows.
    {
        "name": "Boulevard Pollinator Strip",
        "members": [
            ("Wild Bergamot",          "pollinator",      0,    0),
            ("Blanketflower",          "pollinator",      1.0,  0.6),
            ("Hairy Golden Aster",     "pollinator",     -1.0,  0.6),
            ("Ascending Milkvetch",    "nitrogen_fixer",  0.0, -0.8),
            ("Blue Grama Grass",       "groundcover",     1.2, -0.6),
            ("Prairie Goldenrod",      "pollinator",     -1.2, -0.5),
        ],
    },
    {
        "name": "Backyard Meadow Patch",
        "members": [
            ("Canada Wild Rye",    "matrix_grass",    0,    0),
            ("Rocky Mountain Fescue", "matrix_grass",    1.2,  0.8),
            ("Meadow Blazingstar", "pollinator",     -1.0,  0.8),
            ("Blanketflower",      "pollinator",      1.0, -0.8),
            ("Canada Milk Vetch",     "nitrogen_fixer", -1.1, -0.7),
            ("Wild Strawberry",    "groundcover",     0.2,  1.3),
        ],
    },
    {
        "name": "Hedgerow Shelterbelt",
        "members": [
            ("Trembling Aspen",     "overstory",       0,    0),
            ("Chokecherry",         "shrub_layer",     2.5,  0.4),
            ("Saskatoon Berry",     "shrub_layer",    -2.5,  0.4),
            ("Canada Buffaloberry", "nitrogen_fixer",  4.5, -0.4),
            ("Highbush Cranberry",  "shrub_layer",    -4.5, -0.4),
            ("Common Snowberry",    "groundcover",     0.0, -1.2),
        ],
    },
    # ── Ecosystem-function & niche communities (full retail-native coverage) ──
    {
        "name": 'Parkland Berry Thicket',
        "members": [
            ("Round-leaved Hawthorn", 'shrub_layer', 0.0, 0.0),
            ("Wild Gooseberry", 'shrub_layer', 1.5, 0.0),
            ('Northern Black Currant', 'shrub_layer', 1.1, 1.8),
            ('Bristly Black Currant', 'shrub_layer', -0.7, 1.3),
            ("Wild Raspberry", 'shrub_layer', -2.1, 0.0),
            ('Velvet-leaf Blueberry', 'shrub_layer', -0.8, -1.3),
            ("Woods' Rose", 'shrub_layer', 1.1, -1.8),
        ],
    },
    {
        "name": 'Parkland Woodland Wildflowers',
        "members": [
            ('Paper Birch', 'overstory', 0.0, 0.0),
            ("False Solomon's Seal", 'herbaceous', 1.5, 0.0),
            ('Smooth Sweet Cicely', 'soil_builder', 1.1, 1.8),
            ('Western Canada Violet', 'pollinator', -0.7, 1.3),
            ('White Geranium', 'pollinator', -2.1, 0.0),
            ('Sweet-scented Bedstraw', 'groundcover', -0.8, -1.3),
            ('Wild Vetch', 'vine', 1.1, -1.8),
            # V3.05 (F199): native by VASCAN, and in no community until now.
            ('Tall Anemone (Thimbleweed)', 'pollinator', -2.2, 1.5),
        ],
    },
    {
        "name": 'Parkland Goldenrod & Aster Bank',
        "members": [
            ('Late Goldenrod', 'pollinator', 0.0, 0.0),
            ('Prairie Goldenrod', 'pollinator', 1.5, 0.0),
            ('Stiff Goldenrod', 'pollinator', 1.3, 1.6),
            ('Showy Aster', 'pollinator', -0.3, 1.5),
            ('Arctic Aster', 'pollinator', -1.9, 0.9),
            ('Spreading Dogbane', 'pollinator', -1.4, -0.7),
            ('Roadside Agrimony (Woodland Agrimony)', 'pollinator', -0.5, -2.0),
            ('Flat-topped Goldenrod', 'pollinator', 0.9, -1.2),
        ],
    },
    {
        "name": 'Parkland Sunny Meadow',
        "members": [
            ("Stiff Sunflower (Rhombic-leaved Sunflower)", 'pollinator', 0.0, 0.0),
            ("Nuttall's Sunflower", 'pollinator', 1.5, 0.0),
            ("Boreal Yarrow", 'pollinator', 1.5, 1.5),
            ('Evening Primrose', 'pollinator', 0.0, 1.5),
            ('Harebell', 'pollinator', -1.5, 1.5),
            ('Blue-eyed Grass', 'pollinator', -1.5, 0.0),
            ('Heart-leaved Alexanders (Golden Alexanders)', 'pollinator', -1.5, -1.5),
            ('Philadelphia Fleabane', 'pollinator', -0.0, -1.5),
            ('Strawberry Spinach', 'soil_builder', 1.5, -1.5),
        ],
    },
    {
        "name": 'Parkland Conifer Edge',
        "members": [
            ("White Spruce", 'overstory', 0.0, 0.0),
            ('Common Juniper', 'shrub_layer', 1.5, 0.0),
            ('Creeping Juniper', 'groundcover', 1.1, 1.8),
            ("Northern Black Currant", 'shrub_layer', -0.7, 1.3),
            ('Prickly Wild Rose', 'shrub_layer', -2.1, 0.0),
            ('Shrubby Cinquefoil', 'shrub_layer', -0.8, -1.3),
            ('Silverberry', 'shrub_layer', 1.1, -1.8),
        ],
    },
    {
        "name": 'Moist Parkland Hollow',
        "members": [
            ('Balsam Poplar', 'overstory', 0.0, 0.0),
            ('Joe-Pye Weed', 'pollinator', 1.5, 0.0),
            ('Saline Shooting Star', 'pollinator', 1.1, 1.8),
            ("Smooth Fleabane (Streamside Fleabane)", 'pollinator', -0.7, 1.3),
            ('Blue Columbine', 'pollinator', -2.1, 0.0),
            ("Palmate-leaved Coltsfoot", 'herbaceous', -0.8, -1.3),
            ('Common Horsetail', 'soil_builder', 1.1, -1.8),
        ],
    },
    {
        "name": 'Parkland Groundcover Carpet',
        "members": [
            ('Canada Anemone', 'groundcover', 0.0, 0.0),
            ('Dewberry', 'groundcover', 1.5, 0.0),
            ('Field Chickweed', 'groundcover', 1.1, 1.8),
            ('Silverweed', 'groundcover', -0.7, 1.3),
            ('Tall Showy Yarrow', 'pollinator', -2.1, 0.0),
            ('Twining Honeysuckle (Limber Honeysuckle)', 'vine', -0.8, -1.3),
            ('Slender Cinquefoil (Graceful Cinquefoil)', 'pollinator', 1.1, -1.8),
        ],
    },
    {
        "name": 'Boreal Conifer Understory',
        "members": [
            ('Jack Pine', 'overstory', 0.0, 0.0),
            ("Velvet-leaf Blueberry", 'shrub_layer', 1.5, 0.0),
            ('Skunk Currant', 'shrub_layer', 1.3, 1.6),
            ('Dwarf Raspberry', 'groundcover', -0.3, 1.5),
            ('Pink Pyrola', 'groundcover', -1.9, 0.9),
            ("Bishop's Cap", 'groundcover', -1.4, -0.7),
            ('Showy Aster', 'pollinator', -0.5, -2.0),
            ('Northern Bedstraw', 'pollinator', 0.9, -1.2),
        ],
    },
    {
        "name": 'Boreal Peavine & Aster Thicket',
        "members": [
            ('Cream-Coloured Peavine', 'vine', 0.0, 0.0),
            ('Purple Peavine', 'vine', 1.5, 0.0),
            ("Lindley's Aster", 'pollinator', 1.3, 1.6),
            ('Large-leaved Avens', 'pollinator', -0.3, 1.5),
            ('Yellow Avens', 'pollinator', -1.9, 0.9),
            ('Narrow-leaved Hawkweed', 'pollinator', -1.4, -0.7),
            ('Rough-fruited Fairy Bells', 'herbaceous', -0.5, -2.0),
            ('Alpine Hedysarum (Bear Root)', 'nitrogen_fixer', 0.9, -1.2),
        ],
    },
    {
        "name": 'Boreal Bog Edge',
        "members": [
            ('Black Spruce', 'overstory', 0.0, 0.0),
            ('Tamarack', 'understory', 1.5, 0.0),
            ("Velvet-leaf Blueberry", 'shrub_layer', 1.1, 1.8),
            ('Labrador Tea', 'shrub_layer', -0.7, 1.3),
            ('Bog Cranberry', 'groundcover', -2.1, 0.0),
            ("Northern Black Currant", 'shrub_layer', -0.8, -1.3),
            ('Marsh Cinquefoil', 'pollinator', 1.1, -1.8),
        ],
    },
    {
        "name": 'Dry Prairie Wildflower Tapestry',
        "members": [
            ('Blanketflower', 'pollinator', 0.0, 0.0),
            ('Gumweed', 'pollinator', 1.5, 0.0),
            ('Hairy Golden Aster', 'pollinator', 1.1, 1.8),
            ('Wild Blue Flax', 'pollinator', -0.7, 1.3),
            ("Three Flowered Avens (Prairie Smoke, Old Man's Whiskers)", 'pollinator', -2.1, 0.0),
            ('Slender Blue Beardtongue', 'pollinator', -0.8, -1.3),
            ("Many-flowered Aster (Tufted White Prairie Aster)", 'pollinator', 1.1, -1.8),
        ],
    },
    {
        "name": 'Prairie Spring Ephemerals',
        "members": [
            ('Prairie Buttercup', 'pollinator', 0.0, 0.0),
            ('Cut-leaved Anemone', 'pollinator', 1.5, 0.0),
            ("Meadow Arnica", 'pollinator', 1.1, 1.8),
            ('Long-fruited Anemone', 'pollinator', -0.7, 1.3),
            ("Western Canada Violet", 'pollinator', -2.1, 0.0),
            ("Prairie Crocus", 'pollinator', -0.8, -1.3),
            ('Pale Agoseris', 'pollinator', 1.1, -1.8),
        ],
    },
    {
        "name": 'Prairie Grassland Forbs',
        "members": [
            ("Purple Avens (Water Avens)", 'pollinator', 0.0, 0.0),
            ("Philadelphia Fleabane", 'pollinator', 1.5, 0.0),
            ("Slender Cinquefoil (Graceful Cinquefoil)", 'pollinator', 1.5, 1.5),
            ('Tall Cinquefoil', 'pollinator', 0.0, 1.5),
            ('Field Pussytoes', 'groundcover', -1.5, 1.5),
            ('Small-leaved Everlasting (Small-leaved Pussytoes)', 'groundcover', -1.5, 0.0),
            ('Veiny Meadow-Rue', 'pollinator', -1.5, -1.5),
            ("Meadow Arnica", 'pollinator', -0.0, -1.5),
            ("Three Flowered Avens (Prairie Smoke, Old Man's Whiskers)", 'pollinator', 1.5, -1.5),
        ],
    },
    {
        "name": 'Riparian Willow & Alder Grove',
        "members": [
            ("Bebb's Willow", 'overstory', 0.0, 0.0),
            ('Pussy Willow', 'shrub_layer', 1.5, 0.0),
            ('Basket Willow', 'shrub_layer', 1.1, 1.8),
            ("Sandbar Willow", 'shrub_layer', -0.7, 1.3),
            ('Green Alder', 'shrub_layer', -2.1, 0.0),
            ('Thinleaf Alder', 'shrub_layer', -0.8, -1.3),
            ('Water Birch', 'understory', 1.1, -1.8),
        ],
    },
    {
        "name": 'Streambank Stabilizer Strip',
        "members": [
            ('Wild Black Currant', 'shrub_layer', 0.0, 0.0),
            ('Bracted Honeysuckle', 'shrub_layer', 1.5, 0.0),
            ("Sandbar Willow", 'shrub_layer', 1.5, 1.5),
            ("Northern Black Currant", 'shrub_layer', 0.0, 1.5),
            ('American Brooklime', 'herbaceous', -1.5, 1.5),
            ('Palmate-leaved Coltsfoot', 'soil_builder', -1.5, 0.0),
            ("Dwarf Raspberry", 'groundcover', -1.5, -1.5),
            ('Ostrich Fern', 'other', -0.0, -1.5),
            ('Stinging Nettle', 'nitrogen_fixer', 1.5, -1.5),
        ],
    },
    {
        "name": 'Wet Meadow Asters',
        # "Wet Meadow Aster & Monkeyflower" until V3.59: neither monkeyflower
        # is native around Edmonton, so both went and the name with them.
        "members": [
            ('Marsh Aster', 'pollinator', 0.0, 0.0),
            ('Purple-stemmed Tall Aster (Swamp Aster)', 'pollinator', 1.5, 0.0),
            ('Western Willow Aster', 'pollinator', 1.1, 1.8),
            ('Willow Aster', 'pollinator', -0.7, 1.3),
            ('Greater Northern Aster', 'pollinator', -2.1, 0.0),
            # V3.05 (F199): native by VASCAN, and in no community until now.
            ('Flat-topped White Aster', 'pollinator', -2.2, 1.5),
        ],
    },
    {
        "name": 'Marsh Margin Forbs',
        "members": [
            ('Marsh Marigold', 'pollinator', 0.0, 0.0),
            ('Marsh Hedge Nettle', 'pollinator', 1.5, 0.0),
            ('Marsh Skullcap', 'pollinator', 1.3, 1.6),
            ('Purple Avens (Water Avens)', 'pollinator', -0.3, 1.5),
            ('Fringed Loosestrife', 'pollinator', -1.9, 0.9),
            ('Marsh Violet', 'groundcover', -0.5, -2.0),
            ("Ledingham's False Dragonhead", 'pollinator', 0.9, -1.2),
        ],
    },
    {
        "name": 'Pond & Aquatic Edge',
        "members": [
            ("Broad-leaved Water-plantain", 'other', 0.0, 0.0),
            ('Arum-leaved Arrowhead', 'other', 1.5, 0.0),
            ('Yellow Pond-lily', 'other', 1.5, 1.5),
            ('Buckbean', 'other', 0.0, 1.5),
            ('Water Arum (Wild Calla)', 'pollinator', -1.5, 1.5),
            ('Giant Bur-reed', 'other', -1.5, 0.0),
            ("Common Mare's-tail", 'other', -1.5, -1.5),
            ('Water Parsnip', 'other', -0.0, -1.5),
            ('Water Smartweed', 'pollinator', 1.5, -1.5),
        ],
    },
    {
        "name": 'Open Water Submergents',
        "members": [
            ('Spiked Water-milfoil', 'other', 1.5, 0.0),
            ('Sago Pondweed', 'other', 1.3, 1.6),
            ('Common Bladderwort', 'other', -0.3, 1.5),
            ('Floating Marsh-marigold', 'other', -1.9, 0.9),
            ('Swamp Horsetail', 'other', -1.4, -0.7),
            ('Broad-leaved Water-plantain', 'other', -0.5, -2.0),
            ('Ivy-leaved Duckweed', 'other', 0.9, -1.2),
        ],
    },
    {
        "name": 'Wet Meadow Sunflower Patch',
        "members": [
            ("Nuttall's Sunflower", 'pollinator', 0.0, 0.0),
            ("Hooded Ladies' Tresses", 'pollinator', 1.5, 0.0),
            ('Leafy Arnica', 'pollinator', 0.6, 2.0),
            ('Smooth Fleabane (Streamside Fleabane)', 'pollinator', -1.2, 0.9),
            ('Tall Meadow Rue', 'pollinator', -1.7, -1.2),
            ('Marsh Hedge Nettle', 'pollinator', 0.5, -1.4),
        ],
    },
    {
        "name": 'Fritillary Violet Carpet',
        "members": [
            ('Early Blue Violet', 'groundcover', 0.0, 0.0),
            ('Western Canada Violet', 'pollinator', 0.6, 2.0),
            ("Wild Bergamot", 'pollinator', -1.2, 0.9),
            ('Marsh Violet', 'groundcover', -1.7, -1.2),
            ('Woodland Strawberry', 'groundcover', 0.5, -1.4),
        ],
    },
    # ── The trees promoted in V2.87 (F161) ───────────────────────────────────
    # Every retail native belongs to a seeded community (TestCommunityCoverage),
    # and these three give the new trees theirs. The juniper slope carries no
    # saskatoon, hawthorn or mountain-ash, and the hawthorn thicket no juniper:
    # juniper is the alternate host of the Gymnosporangium rusts that spot
    # their fruit (F169).
    {
        "name": 'Coulee Hawthorn Thicket',
        "members": [
            ('Round-leaved Hawthorn', 'overstory', 0.0, 0.0),
            ('Chokecherry', 'shrub_layer', 2.5, 1.0),
            ('Prairie Rose', 'shrub_layer', -2.5, 1.0),
            ('Western Snowberry', 'shrub_layer', 0.0, -2.5),
            ('Silverberry', 'nitrogen_fixer', 3.0, -1.5),
            ('Golden Bean', 'pollinator', -2.0, -1.5),
            ('Smooth Aster', 'pollinator', 1.0, 2.5),
        ],
    },
    # ── Communities of the Edmonton region (F221, V3.12) ─────────────────────
    # The owner's ask: "generate some more local to edmonton plant communities".
    # Of the 71 communities before these, one had every member on the Edmonton
    # list. Each of these is built only from DOCUMENTED species (three or more
    # herbarium collections within 50 km, src/local_flora.py), so a review that
    # settles the borderline species cannot take one off the list;
    # tests/test_edmonton_communities.py holds them to it.
    {
        "name": "Edmonton Aspen Grove",
        "members": [
            ("Trembling Aspen", "overstory", 0.0, 0.0),
            ("Beaked Hazelnut", "understory", 2.5, 1.0),
            ("Low-bush Cranberry", "shrub_layer", -2.0, 1.5),
            ("Prickly Wild Rose", "shrub_layer", 1.0, -2.5),
            ("Wild Sarsaparilla", "herbaceous", -1.5, -1.0),
            ("Tall Lungwort (Blue Bells)", "pollinator", 1.5, 1.8),
            ("Cream-Coloured Peavine", "nitrogen_fixer", -0.8, 2.2),
            ("Wild Lily-of-the-valley", "groundcover", 0.5, -1.2),
        ],
    },
    {
        "name": "Edmonton River Valley Spruce",
        "members": [
            ("White Spruce", "overstory", 0.0, 0.0),
            ("Paper Birch", "understory", 3.0, 1.0),
            ("Red Osier Dogwood", "shrub_layer", -2.5, 1.5),
            ("Bracted Honeysuckle", "shrub_layer", 1.5, -2.5),
            ("Wild Red Currant", "shrub_layer", -1.5, -2.0),
            ("Palmate-leaved Coltsfoot", "herbaceous", 2.0, 2.2),
            ("Bishop's Cap", "groundcover", -0.8, 1.2),
            ("Twinflower", "groundcover", 1.0, -1.0),
        ],
    },
    {
        "name": "Edmonton Fescue Slope",
        "members": [
            ("Rough Fescue", "herbaceous", 0.0, 0.0),
            ("Western Porcupine Grass", "herbaceous", 1.0, 0.6),
            ("June Grass", "herbaceous", -0.9, 0.8),
            ("Prairie Crocus", "pollinator", 0.4, -0.9),
            ("Prairie Sagewort", "groundcover", -1.1, -0.5),
            ("Harebell", "pollinator", 0.9, -0.4),
            ("Prairie Goldenrod", "pollinator", -0.4, 1.3),
            ("Blanketflower", "pollinator", 1.3, 1.1),
        ],
    },
    {
        "name": "Edmonton Slough Margin",
        "members": [
            ("Basket Willow", "shrub_layer", 0.0, 0.0),
            ("Bluejoint Reed Grass", "herbaceous", 1.8, 0.8),
            ("Water Sedge", "herbaceous", -1.6, 1.0),
            ("Purple-stemmed Tall Aster (Swamp Aster)", "pollinator", 1.2, -1.5),
            ("Marsh Skullcap", "herbaceous", -0.8, -1.4),
            ("Wild Mint", "groundcover", 0.4, 1.6),
            ("Flat-topped Goldenrod", "pollinator", -1.8, -0.6),
            ("Marsh Hedge Nettle", "herbaceous", 2.0, -0.4),
        ],
    },
    {
        "name": "Edmonton Berry Thicket",
        "members": [
            ("Saskatoon Berry", "shrub_layer", 0.0, 0.0),
            ("Chokecherry", "understory", 2.5, 1.2),
            ("Western Snowberry", "shrub_layer", -1.8, 1.4),
            ("Woods' Rose", "shrub_layer", 1.2, -1.9),
            ("Canada Buffaloberry", "nitrogen_fixer", -2.2, -1.0),
            ("Twining Honeysuckle (Limber Honeysuckle)", "vine", 0.6, 1.8),
            ("Smooth Aster", "pollinator", -0.5, -1.6),
            ("Wild Strawberry", "groundcover", 1.6, 0.2),
        ],
    },
    {
        "name": "Edmonton Pollinator Meadow",
        "members": [
            ("Meadow Blazingstar", "pollinator", 0.0, 0.0),
            ("Giant Hyssop", "pollinator", 1.0, 0.6),
            ("Smooth Aster", "pollinator", -1.0, 0.7),
            ("Stiff Goldenrod", "pollinator", 0.5, -1.0),
            ("Prairie Crocus", "pollinator", -0.6, -0.9),
            ("Heart-leaved Alexanders (Golden Alexanders)", "herbaceous",
             1.3, -0.5),
            ("Oval-leaf Milkweed", "pollinator", -1.4, -0.2),
            ("June Grass", "herbaceous", 0.2, 1.3),
        ],
    },
    {
        "name": "Edmonton Marsh Edge",
        "members": [
            ("Cattail", "herbaceous", 0.0, 0.0),
            ("Giant Bur-reed", "herbaceous", 1.5, 0.8),
            ("Arum-leaved Arrowhead", "herbaceous", -1.2, 1.0),
            ("Water Parsnip", "herbaceous", 0.8, -1.4),
            ("Swamp Horsetail", "herbaceous", -1.5, -0.6),
            ("Small-fruited Bulrush", "herbaceous", 1.9, -0.3),
            ("Water Arum (Wild Calla)", "groundcover", -0.4, -1.6),
            ("Marsh Marigold", "groundcover", 0.3, 1.7),
        ],
    },
    # ── Communities of plants people can buy (V3.14) ─────────────────────────
    # The owner: "focus the plant communities on some popular plants". Each
    # member is sold by garden centres or native nurseries (none is rare in the
    # trade, scripts/rank_availability.py), native around Edmonton, and
    # recorded in Aspen Parkland. The "Easy" in each name is what the
    # Budget-friendly goal's community hint matches (src/design_goals.py).
    {
        "name": "Easy Pollinator Border",
        "members": [
            ("Shrubby Cinquefoil", "shrub_layer", 0.0, 0.0),
            ("Wild Bergamot", "pollinator", 1.2, 0.6),
            ("Giant Hyssop", "pollinator", -1.1, 0.8),
            ("Blanketflower", "pollinator", 0.8, -1.1),
            ("Smooth Aster", "pollinator", -0.9, -1.0),
            ("Harebell", "herbaceous", 1.6, -0.3),
            ("Prairie Crocus", "pollinator", -1.6, 0.0),
            ("Wild Blue Flax", "herbaceous", 0.2, 1.5),
        ],
    },
    {
        "name": "Easy Berry Hedge",
        "members": [
            ("Saskatoon Berry", "shrub_layer", 0.0, 0.0),
            ("Chokecherry", "understory", 2.6, 0.8),
            ("Highbush Cranberry", "shrub_layer", -2.4, 0.9),
            ("Red Osier Dogwood", "shrub_layer", 1.4, -2.0),
            ("Common Snowberry", "shrub_layer", -1.2, -1.8),
            ("Silverberry", "nitrogen_fixer", 3.0, -1.2),
            ("Canada Buffaloberry", "nitrogen_fixer", -3.0, -0.8),
        ],
    },
    {
        "name": "Easy Shady Corner",
        "members": [
            ("Paper Birch", "overstory", 0.0, 0.0),
            ("Red Osier Dogwood", "shrub_layer", 2.2, 1.0),
            ("Highbush Cranberry", "shrub_layer", -2.0, 1.2),
            ("Ostrich Fern", "herbaceous", 1.0, -1.6),
            ("Tall Lungwort (Blue Bells)", "pollinator", -1.2, -1.4),
            ("Woodland Strawberry", "groundcover", 1.8, -0.4),
            ("Wild Lily-of-the-valley", "groundcover", -0.4, 1.9),
        ],
    },
    {
        "name": "Easy Dry Slope",
        "members": [
            ("Creeping Juniper", "groundcover", 0.0, 0.0),
            ("Bearberry", "groundcover", 1.8, 0.6),
            ("Prairie Crocus", "pollinator", -1.2, 0.9),
            ("Three Flowered Avens (Prairie Smoke, Old Man's Whiskers)",
             "pollinator", 0.9, -1.1),
            ("Boreal Yarrow", "pollinator", -0.8, -1.2),
            ("Harebell", "herbaceous", 1.4, 1.5),
            ("Pink Pussytoes", "herbaceous", -1.8, -0.2),
            ("Prairie Sagewort", "herbaceous", 0.3, 1.8),
        ],
    },
    {
        "name": "Easy Rain Garden",
        "members": [
            ("Red Osier Dogwood", "shrub_layer", 0.0, 0.0),
            ("Joe-Pye Weed", "pollinator", 1.5, 0.6),
            ("Purple-stemmed Tall Aster (Swamp Aster)", "pollinator", -1.4, 0.8),
            ("Wild Mint", "herbaceous", 0.8, -1.2),
            ("Fringed Loosestrife", "herbaceous", -0.9, -1.1),
            ("Marsh Marigold", "groundcover", 0.1, 1.6),
        ],
    },
]


for _top in EXAMPLE_POLYCULTURES:
    for _one in [_top, *(_top.get("variations") or ())]:
        _one["description"] = _WORDS[_one["name"]]["about"]


def seed_example_polycultures():
    """Create the shipped example polycultures if they aren't present.
    Safe to call multiple times. Counts only ``origin='seed'`` rows
    (schema v46) — user-authored communities neither block the examples
    from seeding nor get touched by it."""
    conn = get_connection()
    try:
        count = conn.execute("SELECT COUNT(*) FROM polycultures "
                             "WHERE origin = 'seed'").fetchone()[0]
        if count > 0:
            return  # Examples already seeded
    finally:
        conn.close()

    def _seed_one(poly_def, parent_id=None):
        center_name = poly_def["members"][0][0]
        center_plant = _get_plant_by_name(center_name)
        center_id = center_plant["id"] if center_plant else None
        # Its words are data/community_words.json's, kept apart from the
        # members' layout above.
        text = _WORDS[poly_def["name"]]
        poly_id = create_polyculture(
            poly_def["name"], poly_def["description"], center_id,
            parent_id=parent_id,
            context=text.get("good_for"), solution=text.get("how"),
            origin="seed",
        )
        # Laid out by rule since V3.59 (src/community_layout.py): drifts by
        # kind, nothing out of sight, largest first. The offsets typed beside
        # each member are no longer read: they put one plant of each species
        # under a tree whose circle hid most of them.
        from src.community_layout import lay_out           # noqa: PLC0415
        laid = lay_out([(n, role) for n, role, _x, _y in poly_def["members"]])
        conn = get_connection()                  # one write a community
        try:
            for m in laid:
                layer, functions = _role_to_layer_functions(
                    _normalize_role(m["role"]))
                conn.execute(
                    "INSERT INTO polyculture_members (polyculture_id, plant_id, "
                    "role, layer, functions, offset_x, offset_y, notes) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, '')",
                    (poly_id, m["plant_id"],
                     m["role"] or _derive_role(layer, functions or []), layer,
                     json.dumps(list(functions or [])), m["offset_x"],
                     m["offset_y"]))
            conn.commit()
        finally:
            conn.close()
        return poly_id

    for polyculture_def in EXAMPLE_POLYCULTURES:
        polyculture_id = _seed_one(polyculture_def)
        # Create variations as child polycultures
        for var_def in polyculture_def.get("variations", []):
            _seed_one(var_def, parent_id=polyculture_id)
