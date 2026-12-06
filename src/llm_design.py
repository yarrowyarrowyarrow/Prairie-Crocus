"""
llm_design.py — Prompt-driven design generation via a local LLM.

This is the "give it a sentence, get a starting design" path. It talks to
any OpenAI-compatible chat-completions endpoint — by default a local
`Ollama <https://ollama.com>`_ server at ``http://localhost:11434/v1`` —
so it runs fully offline with no API key and no extra dependencies (stdlib
``urllib`` only, matching :mod:`src.property_data` / :mod:`src.terrain`).

Division of labour: the LLM does the *ecological selection* it is good at
(which species, which communities, which habitat structures suit the
brief) and returns a compact JSON spec. Python does the *geometry* —
resolving names/queries to catalogue ids and laying everything out on the
map — so coordinates are always valid regardless of how good the model is
at arithmetic. The result is a normal :class:`~src.permadesign_api.Project`
the user can open in the GUI and refine by hand.

Nothing here imports Qt; it drives the headless facade in
:mod:`src.permadesign_api`.
"""

from __future__ import annotations

import json
import math
import os
import re
import urllib.error
import urllib.request
from typing import Any, Callable, Optional

from src.errors import LLMError
from src.pond_planting import seat_water, split_water

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3.2"
from src.http_utils import _USER_AGENT  # one identity (V3.31, FN-6)  # noqa: E402
_TIMEOUT = 120.0
# Grid cell size (metres) between placed items in the generated layout. Wide
# enough that adjacent communities don't overlap; the user fine-tunes after.
_SPACING_M = 6.0

# Plant search filters we forward to query_plants. Anything else the model
# emits is dropped so a hallucinated filter name can't crash search_plants.
_ALLOWED_FILTERS = {
    "query", "plant_type", "sun_req", "water_needs", "zone",
    "native_only", "edible_only", "fruit_to_pick", "perennial_only",
    "pollinator_only",
    "host_plant_only", "keystone_only", "bird_food_only", "ab_ecoregion",
    "max_unit_price", "common_only",
    "host_for_fauna_id", "supports_fauna_id", "supports_specialist",
    "soil_ph", "moisture",
}

_SYSTEM_PROMPT = """\
You are a landscape design assistant for Prairie Crocus, a tool for native-plant
habitat gardens in Alberta and the Canadian prairies. Given a design brief,
respond with ONLY a single JSON object (no prose, no markdown fences) of this
shape:

{
  "summary": "one sentence describing the design",
  "plants": [
    {"query": "wild bergamot", "quantity": 7, "layout": "scatter"},
    {"query": "saskatoon", "quantity": 5, "layout": "row"}
  ],
  "plant_mixes": [
    {"plants": [{"query": "blue grama grass", "weight": 3},
                {"query": "gaillardia", "weight": 1}],
     "quantity": 24, "layout": "drift"}
  ],
  "communities": [
    {"query": "pollinator", "count": 2, "layout": "scatter"}
  ],
  "community_mixes": [
    {"communities": [{"query": "meadow", "weight": 2},
                     {"query": "aromatic", "weight": 1}],
     "count": 3}
  ],
  "structures": [
    {"structure_id": "bee_hotel"}
  ]
}

Rules:
- "plants[].query" is a free-text search run against the plant database;
  use plain plant names or descriptive terms. "quantity" is a positive
  integer (default 1). Prefer names from the PLANT PALETTE below — those are
  real, in-stock, site-appropriate species.
- "plants[].layout" (optional) is how that GROUP is arranged on the ground:
  "row" for hedges, screens and bed edges; "grid" for evenly-spaced trees or a
  formal block; "circle" for a feature specimen or herb circle; "drift" for a
  flowing, naturalistic sweep of grasses/forbs (the preferred look for a meadow);
  "scatter" for loosely-spread accents. Choose the layout that suits the plant's
  role; omit it to let the app pick by growth habit.
- "plant_mixes" (optional) interleaves 2–4 species through ONE stand — a
  seed-mix look (matrix grass + flowering forbs is the classic meadow).
  "weight" sets the ratio (3:1 = three of the first per one of the second);
  "quantity" is the TOTAL plants in the stand. Use a mix when species should
  mingle; use separate "plants" entries when each species should hold its
  own ground.
- Use generous quantities and several groups so the planting FILLS the
  available space (see the planting target below) rather than leaving the lot
  mostly bare.
- "communities[].query" must loosely match one of the AVAILABLE COMMUNITIES
  listed below. Choose communities whose description suits the SITE
  CONDITIONS (e.g. a riparian/willow community for wet ground, a mixedgrass
  or aromatic community for a dry sunny site, a boreal/shade community for
  shade). "count" (optional, 1–6) repeats the community that many times —
  e.g. three willow pockets along a wet edge; "layout" (optional) arranges
  the repeats ("row" / "grid" / "circle" / "scatter").
- "community_mixes" (optional) scatters SEVERAL community types across the
  site in one gesture — "count" total pockets, each pocket one community
  chosen by "weight" ratio. Use it for a mosaic (meadow + shrub island +
  herb circle) instead of listing each community separately.
- "structures[].structure_id" must be one of the AVAILABLE STRUCTURE IDS
  listed below. Match structures to the site: pond / swale / rain_garden for
  low or wet ground, bee_hotel / native_bee_log in sun, brush_pile / snag for
  cover.
- MATCH PLANTS TO THE SITE CONDITIONS: shade-tolerant plants for shaded
  spots, moisture-loving / aquatic plants for wet or low ground, drought-
  tolerant plants for dry slopes, and species whose hardiness and ecoregion
  suit the site.
- Favour native, pollinator-supporting, prairie-hardy species.
- USE THE FULL VOCABULARY: for any meadow / naturalistic / lawn-conversion
  brief include at least one "plant_mixes" stand (matrix grass + forbs);
  when two or more communities suit the site, prefer one "community_mixes"
  mosaic over separate single communities; give hedges/screens a "row" and
  repeated feature pockets a "count".
- Include at least a few plants. Omit a section by giving an empty list.
"""


# ── HTTP (stdlib urllib, OpenAI-compatible POST) ─────────────────────────────

def _http_post_json(url: str, payload: dict, timeout: float) -> dict:
    """POST ``payload`` as JSON, return parsed JSON. Raises LLMError on any
    transport / decode failure (unlike the GET helpers elsewhere, generation
    must surface the failure rather than silently degrade)."""
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": _USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise LLMError(
            f"could not reach LLM endpoint {url}: {getattr(exc, 'reason', exc)} "
            f"— is a local server (e.g. Ollama) running?"
        ) from exc
    except Exception as exc:  # noqa: BLE001 — any transport error is an LLMError
        raise LLMError(f"LLM request to {url} failed: {exc}") from exc
    try:
        return json.loads(raw)
    except (ValueError, json.JSONDecodeError) as exc:
        raise LLMError(f"LLM endpoint returned non-JSON: {raw[:200]!r}") from exc


# ── Client ───────────────────────────────────────────────────────────────────

class LLMClient:
    """Thin OpenAI-compatible chat client.

    Resolution order for endpoint/model: explicit arg → ``PERMADESIGN_LLM_*``
    env var → ``~/.permadesign_config.json`` (``llm_endpoint`` / ``llm_model``)
    → built-in default (local Ollama).
    """

    def __init__(self, endpoint: Optional[str] = None,
                 model: Optional[str] = None, timeout: float = _TIMEOUT):
        cfg: dict = {}
        try:
            from src.settings import load_config
            cfg = load_config() or {}
        except Exception:  # noqa: BLE001 — config is best-effort
            cfg = {}
        self.endpoint = (
            endpoint or os.environ.get("PERMADESIGN_LLM_ENDPOINT")
            or cfg.get("llm_endpoint") or DEFAULT_ENDPOINT
        ).rstrip("/")
        self.model = (
            model or os.environ.get("PERMADESIGN_LLM_MODEL")
            or cfg.get("llm_model") or DEFAULT_MODEL
        )
        self.timeout = timeout

    def _completions_url(self) -> str:
        if self.endpoint.endswith("/chat/completions"):
            return self.endpoint
        return self.endpoint + "/chat/completions"

    def chat(self, messages: list[dict], *, temperature: float = 0.2) -> str:
        """Run one chat completion; return the assistant message text."""
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "temperature": temperature,
        }
        data = _http_post_json(self._completions_url(), payload, self.timeout)
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError(f"unexpected LLM response shape: {data!r}") from exc

    def generate_spec(self, prompt: str, context: dict,
                      extra_hints: Optional[list] = None) -> dict:
        """Ask the model for a design spec and parse it into a dict.

        ``extra_hints`` (design-goal guidance) are appended to the brief."""
        content = self.chat(_build_messages(prompt, context, extra_hints))
        return _parse_spec_json(content)

    def revise_spec(self, prompt: str, context: dict, first_spec: dict,
                    critique: list,
                    extra_hints: Optional[list] = None) -> dict:
        """One evaluate→revise round (V1.62): show the model the spec it
        produced plus the habitat-score critique of the placed result, and
        ask for an improved complete spec in the same format. The caller
        re-validates, re-places, and only adopts the revision when the
        habitat score actually improves."""
        messages = _build_messages(prompt, context, extra_hints)
        messages.append({"role": "assistant",
                         "content": json.dumps(first_spec)})
        messages.append({"role": "user", "content": (
            "Your design was placed on the site and evaluated with the "
            "Habitat Value Score. Issues found:\n- "
            + "\n- ".join(str(c) for c in critique)
            + "\n\nReturn an improved COMPLETE design spec in the exact "
              "same JSON format (not a diff). Keep what already works; "
              "fix the issues by adding species or communities that close "
              "the gaps, and drop anything that doesn't serve the goals."
        )})
        return _parse_spec_json(self.chat(messages))


def _fauna_digest(limit_per_taxon: int = 4) -> str:
    """A compact, prompt-friendly summary of native fauna the catalogue can
    support, grouped by taxon — grounds the model toward designing for real
    species (the plant_fauna junction, schema v20). Empty string on any error."""
    try:
        from src.db.fauna import list_fauna
        rows = list_fauna()
    except Exception:  # noqa: BLE001 — context enrichment is best-effort
        return ""
    by_taxon: dict[str, list] = {}
    for r in rows:
        nm = r.get("common_name") or r.get("scientific_name")
        if nm:
            by_taxon.setdefault(r.get("taxon", "other"), []).append(nm)
    label = {"lepidoptera": "butterflies/moths", "bird": "birds", "bee": "bees",
             "other_insect": "other beneficial insects", "mammal": "mammals"}
    parts = []
    for taxon, names in by_taxon.items():
        sample = ", ".join(names[:limit_per_taxon])
        if sample:
            parts.append(f"{label.get(taxon, taxon)}: {sample}")
    if not parts:
        return ""
    return ("NATIVE FAUNA the catalogue can support (favour plants that feed or "
            "host these): " + "; ".join(parts))


# ── Site-fit + catalogue context (V1.48) ─────────────────────────────────────

def _site_filters(site_config: Optional[dict]) -> dict:
    """Derive the baseline ``search_plants`` filters that bind a design to the
    measured site: hardiness zone and ecoregion. Empty dict when the site is
    unknown. These are applied *under* the model's own plant queries so even a
    vague request is constrained to site-fit species. **Not the soil pH since
    V3.79** (F201, the owner: "Never hide by pH; rank only"): it orders the
    pool instead (:func:`_soil_ph`, ``site_fit.soil_first``)."""
    sc = site_config or {}
    out: dict = {}
    zone = sc.get("hardiness_zone")
    if isinstance(zone, (int, float)):
        out["zone"] = int(zone)
    eco = sc.get("ecoregion_key")
    if eco:
        # Along the lineage, as the plant panel has matched since V2.68: a
        # species whose evidence was never finer than the ecozone is unknown
        # for this ecoregion, not absent from it (V2.86). Only species with no
        # occurrence-derived rows are affected -- the derived rows supersede
        # the column in `search_plants` -- and those are exactly the ones a
        # literal match hid: a tree promoted from `plants_pending_flora.json`
        # before its GBIF run was otherwise never offered anywhere.
        from src.ecoregion_tree import expand_for_filter      # noqa: PLC0415
        out["ab_ecoregion"] = expand_for_filter([str(eco)])
    # Native to the province the yard is in (V2.85, F154). Nativity has been
    # recorded per province since V2.80, but the generator kept filtering on
    # the Alberta flag wherever the pin was: an Edmonton yard could be handed a
    # Saskatchewan-only native (Bur Oak did), and a Regina yard could never get
    # one. Outside the two provinces there is nothing to say, and the caller's
    # old default stands.
    if sc.get("latitude") is not None and sc.get("longitude") is not None:
        from src.site_fit import province_at                  # noqa: PLC0415
        prov = province_at(sc["latitude"], sc["longitude"])
        if prov:
            out["native_province"] = prov
    return out


def _with_local(site_filters: dict, goals, site_config=None) -> dict:
    """``site_filters`` plus the local list when its goal is ticked (F220,
    V3.12): the pin's pack's list since V3.24 (ED-3, EDF-3), and none for a
    pin outside every pack, where Edmonton's list had applied wherever the
    pin was.

    Folded in once, here, because ``site_filters`` already reaches every step
    that chooses a plant: the pool, the AI's palette, the communities and the
    critic's repairs. V2.85 had to make the province reach each of those
    separately, after Bur Oak arrived by community and a Saskatchewan yard's
    April bloom by repair.
    """
    from src.design_goals import filters_for_goals
    near = (filters_for_goals(goals, site_config) or {}).get("native_near")
    return {**(site_filters or {}), "native_near": near} if near else (
        site_filters or {})


def _local_only(site_filters: dict) -> dict:
    """The Edmonton list alone, for the last-resort searches that drop every
    other site filter: widening must not undo the user's own choice (F220)."""
    near = (site_filters or {}).get("native_near")
    return {"native_near": near} if near else {}


def _native_default(site_filters: dict) -> dict:
    """The native requirement to use when nothing else asks for one: the yard's
    province when it is known, the legacy Alberta flag when it is not."""
    return {} if "native_province" in (site_filters or {}) else {
        "native_only": True}


def _without_superseded_native(filters: dict) -> dict:
    """``filters`` minus ``native_only`` when ``native_province`` is present.

    ``native_only`` is the Alberta flag. Ticking the "native plants" goal, or a
    model that asks for natives, means native *here*, and on a Saskatchewan
    pin the Alberta flag would silently exclude that province's own natives.
    """
    if "native_province" in filters and "native_only" in filters:
        filters = {k: v for k, v in filters.items() if k != "native_only"}
    return filters


def _site_conditions_line(site_config: Optional[dict]) -> str:
    """A compact, human-readable SITE CONDITIONS summary for the prompt — every
    measured field we have, not just lat/lng/zone. Empty string when nothing
    beyond coordinates is known."""
    sc = site_config or {}
    bits: list[str] = []
    if sc.get("hardiness_zone") is not None:
        bits.append(f"hardiness zone {sc['hardiness_zone']}")
    if sc.get("ecoregion_label") or sc.get("ecoregion_key"):
        bits.append(f"ecoregion {sc.get('ecoregion_label') or sc['ecoregion_key']}")
    if isinstance(sc.get("gdd5_mean"), (int, float)):
        bits.append(f"GDD5 ~{sc['gdd5_mean']:.0f}")
    if isinstance(sc.get("frost_free_days"), (int, float)):
        bits.append(f"{sc['frost_free_days']:.0f} frost-free days")
    if isinstance(sc.get("annual_rainfall_mm"), (int, float)):
        bits.append(f"{sc['annual_rainfall_mm']:.0f} mm annual rain")
    if isinstance(sc.get("slope_pct"), (int, float)):
        asp = sc.get("aspect")
        bits.append(f"slope {sc['slope_pct']:.0f}%"
                    + (f" facing {asp}" if asp else ""))
    if isinstance(sc.get("soil_ph"), (int, float)):
        tex = sc.get("soil_texture")
        bits.append(f"soil pH {sc['soil_ph']:.1f}"
                    + (f" ({tex})" if tex else ""))
    return "SITE CONDITIONS: " + "; ".join(bits) + "." if bits else ""


def _plant_palette(query_plants, site_filters: dict,
                   limit_per_group: int = 8, site=None,
                   area_m2: float = 0.0) -> str:
    """A compact, catalogue-real plant palette grouped by type, restricted to
    site-fit natives — grounds the model so it stops inventing names that get
    snapped to whatever search finds. Best-effort: empty string on any error."""
    try:
        rows = query_plants(**_native_default(site_filters), **site_filters)
    except Exception:  # noqa: BLE001 — context enrichment is best-effort
        try:
            rows = query_plants(native_only=True, **_local_only(site_filters))
        except Exception:  # noqa: BLE001
            return ""
    # The model sees the first `limit_per_group` of each type, so the order is
    # the recommendation (V2.85): nothing too big for the site, and plants
    # recorded near it first. Catalogue order was alphabetical.
    rows = _fits_the_area(rows, area_m2)
    priority = _priority(site)
    if site:
        from src.site_fit import locality_rank
        rows = sorted(rows, key=lambda r: (priority(r)[0], -locality_rank(
            r.get("scientific_name") or "", site[0], site[1]))
            + priority(r)[1:])
    else:
        rows = sorted(rows, key=priority)
    groups: dict[str, list[str]] = {}
    for r in rows:
        nm = r.get("common_name")
        if nm:
            groups.setdefault(r.get("plant_type", "other"),
                              []).append(_palette_entry(r))
    order = ["tree", "shrub", "herb", "grass", "sedge", "rush",
             "groundcover", "vine", "root", "fern", "aquatic"]
    parts = []
    for ptype in order + [g for g in groups if g not in order]:
        names = groups.get(ptype)
        if names:
            parts.append(f"{ptype}: " + "; ".join(names[:limit_per_group]))
    if not parts:
        return ""
    return ("PLANT PALETTE (site-fit natives — prefer these; "
            "H=height W=spread cm, sun/water/bloom/pH):\n  "
            + "\n  ".join(parts))


def _palette_entry(r: dict) -> str:
    """Compact per-plant detail line: ``Name (H120×W90, full_sun, low, Jun–Aug,
    pH6–8)`` — only the fields present, so the model can match plants to the
    site without a second lookup. Values are abbreviated to bound prompt size."""
    nm = r.get("common_name", "?")
    bits = []

    def _cm(v):
        try:
            return f"{int(round(float(v) * 100))}"
        except (TypeError, ValueError):
            return ""
    h = _cm(r.get("mature_height_meters") or r.get("mature_height_m"))
    w = _cm(r.get("mature_canopy_m") or r.get("spacing_meters")
            or r.get("spacing_m"))
    if h or w:
        bits.append(f"H{h or '?'}×W{w or '?'}")
    if r.get("sun_requirement"):
        bits.append(str(r["sun_requirement"]))
    if r.get("water_needs"):
        bits.append(str(r["water_needs"]))
    if r.get("bloom_period"):
        bits.append(str(r["bloom_period"]))
    lo, hi = r.get("soil_ph_min"), r.get("soil_ph_max")
    if lo or hi:
        bits.append(f"pH{lo or '?'}-{hi or '?'}")
    return f"{nm} ({', '.join(bits)})" if bits else nm


def _existing_features_note(project_dict: dict) -> str:
    """One-line summary of marked/imported existing trees & buildings so the
    model knows to design around them (they're also enforced as keep-out).
    Empty when there are none."""
    n_tree = n_bldg = 0
    for f in (project_dict or {}).get("features", []) or []:
        props = f.get("properties") or {}
        et = props.get("element_type")
        if et == "existing_tree":
            n_tree += 1
        elif et == "existing_building":
            n_bldg += 1
        elif et == "canopy_footprint" and props.get("cast_shade"):
            # V1.58: OSM buildings + hand-drawn building/canopy perimeters import
            # as shade-casting canopy_footprint polygons rather than points.
            n_bldg += 1
    if not (n_tree or n_bldg):
        return ""
    bits = []
    if n_tree:
        bits.append(f"{n_tree} existing tree" + ("s" if n_tree != 1 else ""))
    if n_bldg:
        bits.append(f"{n_bldg} building" + ("s" if n_bldg != 1 else ""))
    return ("EXISTING ON SITE (avoid planting on top of these): "
            + ", ".join(bits) + ".")


def _zones_note(elev, zones) -> str:
    """One-line wet/dry/shaded cell tally from the micro-zoning, so the model
    knows the site has distinct sub-areas to design into. Empty when zoning is
    unavailable."""
    if not zones:
        return ""
    from collections import Counter
    counts = Counter(zones.values())
    from src import zoning
    parts = []
    for key, label in ((zoning.WET, "wet/low"), (zoning.DRY, "dry/high"),
                       (zoning.SHADED, "shaded")):
        if counts.get(key):
            parts.append(f"{label}: {counts[key]} cells")
    if not parts:
        return ""
    return "SITE ZONES (place matching plants in each): " + "; ".join(parts) + "."


def _community_digest(limit: int = 14) -> str:
    """Per-community one-liner: name — first sentence of description
    [key members]. Replaces the names-only list so the model can choose a
    community by scenario. Best-effort: empty string on any error."""
    try:
        from src.permadesign_api import list_polycultures
        from src.db.polycultures import get_polyculture_by_id
        comms = list_polycultures()
    except Exception:  # noqa: BLE001
        return ""
    parts = []
    for c in comms[:limit]:
        name = c.get("name")
        if not name:
            continue
        desc = (c.get("description") or "").strip()
        first = desc.split(". ")[0].strip().rstrip(".") if desc else ""
        members = []
        try:
            full = get_polyculture_by_id(c["id"]) if c.get("id") else None
            # Each kind once: a seeded community plants drifts (V3.59).
            members = list(dict.fromkeys(
                m.get("common_name") for m in (full or {}).get("members", [])
                if m.get("common_name")))[:4]
        except Exception:  # noqa: BLE001
            members = []
        line = f"- {name}"
        if first:
            line += f" — {first}"
        if members:
            line += f" [members: {', '.join(members)}]"
        parts.append(line)
    if not parts:
        return ""
    return "AVAILABLE COMMUNITIES:\n" + "\n".join(parts)


def _structure_digest() -> str:
    """Per-structure siting hint: ``id (Name): <first sentence of
    description>``. Best-effort: empty string on any error."""
    try:
        from src.permadesign_api import list_structures
        structs = list_structures()
    except Exception:  # noqa: BLE001
        return ""
    parts = []
    for s in structs:
        sid = s.get("id")
        if not sid:
            continue
        name = s.get("name") or sid
        desc = (s.get("description") or "").strip()
        first = desc.split(". ")[0].strip() if desc else ""
        parts.append(f"- {sid} ({name})" + (f": {first}" if first else ""))
    if not parts:
        return ""
    return "AVAILABLE STRUCTURE IDS:\n" + "\n".join(parts)


def _build_messages(prompt: str, context: dict,
                    extra_hints: Optional[list] = None) -> list[dict]:
    lines = [_SYSTEM_PROMPT, ""]

    # Rich digests when present (V1.48); fall back to the bare name/id lists.
    comm = context.get("community_digest")
    if comm:
        lines.append(comm)
    else:
        names = context.get("community_names") or []
        lines.append("AVAILABLE COMMUNITIES: " + ", ".join(names) if names
                     else "AVAILABLE COMMUNITIES: (none)")

    struct = context.get("structure_digest")
    if struct:
        lines.append(struct)
    else:
        sids = context.get("structure_ids") or []
        lines.append("AVAILABLE STRUCTURE IDS: " + ", ".join(str(s) for s in sids)
                     if sids else "AVAILABLE STRUCTURE IDS: (none)")

    site = context.get("site") or {}
    cond = context.get("site_conditions") or _site_conditions_line(site)
    if cond:
        lines.append(cond)
    if context.get("zones_note"):
        lines.append(context["zones_note"])
    if context.get("existing_note"):
        lines.append(context["existing_note"])
    if site.get("latitude") is not None and site.get("longitude") is not None:
        lines.append(f"SITE LOCATION: lat {site['latitude']}, "
                     f"lng {site['longitude']}")

    palette = context.get("plant_palette")
    if palette:
        lines.append(palette)

    if context.get("shade_note"):
        lines.append(context["shade_note"])
    if context.get("fauna_note"):
        lines.append(context["fauna_note"])
    if extra_hints:
        lines.append("DESIGN GOALS (honour these): " + " ".join(extra_hints))
    return [
        {"role": "system", "content": "\n".join(lines)},
        {"role": "user", "content": str(prompt)},
    ]


def _parse_spec_json(content: Any) -> dict:
    """Pull a JSON object out of an LLM message, tolerating ``` fences and
    surrounding prose."""
    if not isinstance(content, str) or not content.strip():
        raise LLMError("LLM returned empty content")
    text = content.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text).strip()
    try:
        return json.loads(text)
    except (ValueError, json.JSONDecodeError):
        pass
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except (ValueError, json.JSONDecodeError) as exc:
            raise LLMError(f"could not parse design spec JSON: {exc}") from exc
    raise LLMError("LLM response did not contain a JSON object")


# ── Spec → Project ───────────────────────────────────────────────────────────

def _validate_spec(spec: Any) -> None:
    if not isinstance(spec, dict):
        raise LLMError("design spec must be a JSON object")
    for key in ("plants", "plant_mixes", "communities", "community_mixes",
                "structures"):
        if key in spec and not isinstance(spec[key], list):
            raise LLMError(f"design spec field '{key}' must be a list")
    if not (spec.get("plants") or spec.get("communities")
            or spec.get("plant_mixes") or spec.get("community_mixes")):
        raise LLMError("design spec contains no plants or communities")


def _coerce_qty(value: Any) -> int:
    try:
        q = int(value)
    except (TypeError, ValueError):
        return 1
    return q if q >= 1 else 1


def _clean_filters(filters: dict) -> dict:
    return {k: v for k, v in filters.items() if k in _ALLOWED_FILTERS}


def _resolve_plants(entries: list, query_plants,
                    goal_filters: Optional[dict] = None) -> list[tuple[int, int]]:
    """Map each spec plant entry to ``(plant_id, quantity)`` via the catalogue.
    Entries that resolve to nothing are skipped.

    ``goal_filters`` (the hard filters for the user's selected design goals,
    e.g. ``{"native_only": True}``) are merged *under* any per-entry filters and
    the entry's text query, so a goal binds even when the model omits it. If the
    goal-narrowed search finds nothing for a named plant we retry the bare text
    query, so an explicitly requested species is never silently dropped — the
    goal-satisfaction check in :func:`_apply_goal_feedback` flags any shortfall."""
    goal_filters = goal_filters or {}
    out: list[tuple[int, int, str]] = []
    for e in entries:
        if not isinstance(e, dict):
            continue
        qty = _coerce_qty(e.get("quantity", 1))
        layout = str(e.get("layout") or "").strip().lower()
        term = str(e.get("query") or e.get("common_name")
                   or e.get("name") or "").strip()
        raw_filters = e.get("filters")
        entry_filters = (_clean_filters(raw_filters)
                         if isinstance(raw_filters, dict) else {})
        base = _without_superseded_native({**goal_filters, **entry_filters})

        # Try most specific first, then progressively relax -- except the
        # owner's local list (F220): "Edmonton natives only" is the user's own
        # choice, not a site guess, and a bare retry would let a model that
        # names Bur Oak plant it.
        keep = ({"native_near": base["native_near"]}
                if base.get("native_near") else {})
        attempts: list[dict] = []
        if term:
            attempts.append({**base, "query": term})
            if base:  # goals/entry-filters present — allow a bare-term retry
                attempts.append({"query": term, **keep})
        elif base:
            attempts.append(base)

        results: list[dict] = []
        for kw in attempts:
            try:
                results = query_plants(**kw)
            except Exception:  # noqa: BLE001 — try the next, less specific form
                results = []
            if results:
                break
        if results:
            # (plant_id, quantity, layout) — layout is "" when the model didn't
            # request one; _place_within_boundary fills a habit-based default.
            out.append((results[0]["id"], qty, layout))
    return out


def _one_community_id(entry, by_name: dict) -> Optional[int]:
    """Resolve one spec entry (dict or bare string) to a community id —
    exact name match first, then loose substring either way."""
    term = ""
    if isinstance(entry, dict):
        term = str(entry.get("query") or entry.get("name") or "").strip().lower()
    elif isinstance(entry, str):
        term = entry.strip().lower()
    if not term:
        return None
    cid = by_name.get(term)
    if cid is None:
        for nm, nid in by_name.items():
            if term in nm or nm in term:
                cid = nid
                break
    return cid


def _community_index(communities: list[dict]) -> dict:
    return {c["name"].lower(): c["id"]
            for c in communities if c.get("name") and c.get("id") is not None}


def _clean_layout(value) -> str:
    """Validate a spec layout name against the canonical pattern set —
    anything unrecognized becomes '' (let placement pick)."""
    from src import layout as _layout
    name = str(value or "").strip().lower()
    return name if name in _layout.LAYOUTS else ""


def _coerce_weight(value) -> int:
    try:
        return max(1, min(99, int(value)))
    except (TypeError, ValueError):
        return 1


# How many repeats of one community / pockets in one mix the spec may ask
# for. Communities are big multi-plant footprints — the cap keeps a
# hallucinated "count": 400 from carpeting the lot.
_MAX_COMMUNITY_COUNT = 6
_MAX_MIX_POCKETS = 12


def _resolve_communities(entries: list, communities: list[dict]) -> list[dict]:
    """Spec ``communities`` entries → placement groups
    ``{"id", "count", "layout"}``. Unmatched entries drop (same contract as
    plant resolution); a bare string or count-less dict is one instance."""
    by_name = _community_index(communities)
    out: list[dict] = []
    for e in entries:
        cid = _one_community_id(e, by_name)
        if cid is None:
            continue
        count, layout = 1, ""
        if isinstance(e, dict):
            try:
                count = max(1, min(_MAX_COMMUNITY_COUNT,
                                   int(e.get("count") or 1)))
            except (TypeError, ValueError):
                count = 1
            layout = _clean_layout(e.get("layout"))
        out.append({"id": cid, "count": count, "layout": layout})
    return out


def _resolve_community_mixes(entries: list,
                             communities: list[dict]) -> list[dict]:
    """Spec ``community_mixes`` → ``{"members": [(cid, weight)], "count",
    "layout"}``. A mix needs ≥2 resolved member types — a one-community
    "mix" folds down to a plain community group at the caller. Mixes whose
    members all fail to resolve drop entirely."""
    by_name = _community_index(communities)
    out: list[dict] = []
    for e in entries:
        if not isinstance(e, dict):
            continue
        members: list[tuple[int, int]] = []
        seen: set[int] = set()
        for m in (e.get("communities") or e.get("members") or []):
            cid = _one_community_id(m, by_name)
            if cid is None or cid in seen:
                continue
            seen.add(cid)
            weight = _coerce_weight(m.get("weight") if isinstance(m, dict)
                                    else 1)
            members.append((cid, weight))
        if not members:
            continue
        try:
            count = max(1, min(_MAX_MIX_POCKETS, int(e.get("count") or 0)))
        except (TypeError, ValueError):
            count = 0
        if count < 1:
            count = max(2, len(members))   # sensible default: one per type
        out.append({"members": members, "count": count,
                    "layout": _clean_layout(e.get("layout"))})
    return out


def _resolve_plant_mixes(entries: list, query_plants,
                         goal_filters: Optional[dict]) -> list[dict]:
    """Spec ``plant_mixes`` → ``{"members": [(plant_id, weight)],
    "quantity", "layout"}``. Members resolve through the same catalogue
    search as ``plants`` entries (so goal filters and the bare-term retry
    apply); a mix keeps only resolved members and drops entirely when
    fewer than one survives."""
    out: list[dict] = []
    for e in entries:
        if not isinstance(e, dict):
            continue
        raw_members = e.get("plants") or e.get("members") or []
        resolved: list[tuple[int, int]] = []
        seen: set[int] = set()
        for m in raw_members:
            if isinstance(m, str):
                m = {"query": m}
            if not isinstance(m, dict):
                continue
            # Reuse the single-entry plant resolution (goal filters + the
            # bare-term retry apply); read the plant id back off the item.
            items = _resolve_plants([m], query_plants, goal_filters)
            if not items:
                continue
            pid = items[0][0]
            if pid in seen:
                continue
            seen.add(pid)
            resolved.append((pid, _coerce_weight(m.get("weight"))))
        if not resolved:
            continue
        # Cap the stand: mixes bypass the density expansion, so a
        # hallucinated quantity must not carpet the lot on its own.
        qty = min(_coerce_qty(e.get("quantity") or e.get("qty")
                              or (4 * len(resolved))), 60)
        out.append({"members": resolved, "quantity": qty,
                    "layout": _clean_layout(e.get("layout"))})
    return out


def _expected_mix_counts(members: list[tuple[int, int]],
                         total: int) -> dict[int, int]:
    """Deterministic per-member instance counts for ``total`` placements —
    the exact split ``assign_species`` will produce (largest-deficit over
    weights), used for budget math before placement."""
    from src.polyculture import assign_species
    items = [{"id": mid, "weight": w} for mid, w in members]
    assignments = assign_species([(0.0, 0.0)] * max(0, int(total)), items,
                                 "even_split")
    counts: dict[int, int] = {}
    for a in assignments:
        counts[a["id"]] = counts.get(a["id"], 0) + 1
    return counts


def _trim_spec_to_budget(p_items, p_mixes, c_groups, c_mixes, budget):
    """One money rule for BOTH generation paths (LLM and offline).

    Keeps the design within budget *before* placement (no project-removal
    API needed): cost the atomic communities first (every repeat and every
    expected mix pocket), dropping community groups/mixes lowest-ranked-
    first when they alone blow the budget (only while plants remain to
    carry the design); then trim individual plants; then drop whole plant
    mixes (never trim inside one — that would skew its ratios) until the
    remainder fits. Returns ``(p_items, p_mixes, c_groups, c_mixes,
    n_dropped)``."""
    if not budget or budget <= 0:
        return p_items, p_mixes, c_groups, c_mixes, 0
    from src.sourcing import estimate_cost, polyculture_cost, trim_to_budget

    def _communities_mid_cost() -> float:
        expanded = [g["id"] for g in c_groups for _ in range(g["count"])]
        for mix in c_mixes:
            for cid, n in _expected_mix_counts(
                    mix["members"], mix["count"]).items():
                expanded.extend([cid] * n)
        lo, hi = polyculture_cost(expanded)
        return (lo + hi) / 2.0

    dropped = 0
    cmid = _communities_mid_cost()
    while cmid > budget and (p_items or p_mixes) and (c_groups or c_mixes):
        if c_mixes:
            c_mixes = c_mixes[:-1]      # drop lowest-priority first
        else:
            c_groups = c_groups[:-1]
        dropped += 1
        cmid = _communities_mid_cost()
    if cmid > budget and (p_items or p_mixes):
        c_groups, c_mixes = [], []
        cmid = 0.0

    p_items, n = trim_to_budget(p_items, max(budget - cmid, 0.0))
    dropped += n
    plo, phi = estimate_cost([(pid, q) for pid, q, *_ in p_items])
    remaining = max(budget - cmid - (plo + phi) / 2.0, 0.0)
    while p_mixes:
        pairs = [(pid, n) for mix in p_mixes
                 for pid, n in _expected_mix_counts(
                     mix["members"], mix["quantity"]).items()]
        mlo, mhi = estimate_cost(pairs)
        if (mlo + mhi) / 2.0 <= remaining:
            break
        p_mixes = p_mixes[:-1]          # drop whole mixes, newest first
        dropped += 1
    return p_items, p_mixes, c_groups, c_mixes, dropped


def _resolve_structures(entries: list, structures: list[dict]) -> list[str]:
    valid = {s.get("id") for s in structures}
    out: list[str] = []
    for e in entries:
        sid = None
        if isinstance(e, dict):
            sid = e.get("structure_id") or e.get("id")
        elif isinstance(e, str):
            sid = e
        if sid in valid:
            out.append(sid)
    return out


def _design_center(boundary, site_config) -> Optional[tuple[float, float]]:
    if boundary:
        lats = [p[0] for p in boundary]
        lngs = [p[1] for p in boundary]
        return (sum(lats) / len(lats), sum(lngs) / len(lngs))
    sc = site_config or {}
    lat, lng = sc.get("latitude"), sc.get("longitude")
    if lat is not None and lng is not None:
        return (float(lat), float(lng))
    return None


def _grid_positions(center_lat: float, center_lng: float, n: int,
                    spacing_m: float = _SPACING_M) -> list[tuple[float, float]]:
    """Lay out ``n`` items on a square grid centred on the site, converting
    metre offsets to degrees with the local cos-lat projection."""
    if n <= 0:
        return []
    cols = max(1, int(math.ceil(math.sqrt(n))))
    cos_lat = math.cos(center_lat * math.pi / 180) or 1e-9
    positions = []
    for i in range(n):
        row, col = divmod(i, cols)
        dx = (col - (cols - 1) / 2.0) * spacing_m
        dy = (row - (cols - 1) / 2.0) * spacing_m
        positions.append((
            center_lat + dy / 111320.0,
            center_lng + dx / (111320.0 * cos_lat),
        ))
    return positions


# ── Boundary-aware placement (V1.48) ─────────────────────────────────────────

def _boundary_polygon(boundary) -> Optional[list]:
    """Convert a boundary given as a list of ``(lat, lng)`` tuples (the form
    ``controllers/generation.py:_current_boundary`` produces) into a GeoJSON
    polygon ``[[ [lng,lat], ... ]]`` for :func:`src.geometry.point_in_polygon`.
    Returns ``None`` for a degenerate boundary."""
    if not boundary or len(boundary) < 3:
        return None
    ring = [[float(p[1]), float(p[0])] for p in boundary]  # (lat,lng) → [lng,lat]
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    return [ring]


def _inside_boundary(boundary, lat: float, lng: float) -> bool:
    """True when ``(lat, lng)`` is inside the boundary polygon (or there is no
    usable boundary). Thin wrapper over :func:`src.geometry.point_in_polygon`."""
    poly = _boundary_polygon(boundary)
    if poly is None:
        return True
    from src.geometry import point_in_polygon
    return point_in_polygon(lat, lng, poly)


def grid_cells_in_boundary(boundary, spacing_m: float = _SPACING_M,
                           phase: tuple = (0.5, 0.5)
                           ) -> list[tuple[float, float]]:
    """All grid-cell centres (at ``spacing_m``) that fall strictly inside the
    boundary polygon, row-major from the NW corner. The unit of "how many
    plants fit" for trim-to-fit, and the position pool for clipped placement.
    Empty list for a degenerate boundary. ``phase`` is where in its cell the
    first point sits (a plan's variant moves it, V3.29)."""
    poly = _boundary_polygon(boundary)
    if poly is None:
        return []
    from src.geometry import ring_bbox
    min_lat, min_lng, max_lat, max_lng = ring_bbox(poly[0])
    mid_lat = (min_lat + max_lat) / 2.0
    cos_lat = math.cos(mid_lat * math.pi / 180) or 1e-9
    dlat = spacing_m / 111320.0
    dlng = spacing_m / (111320.0 * cos_lat)
    if dlat <= 0 or dlng <= 0:
        return []
    from src.geometry import point_in_polygon
    cells: list[tuple[float, float]] = []
    # Start half a step in so cells sit inside rather than on the edge.
    lat = max_lat - dlat * phase[0]
    while lat > min_lat:
        lng = min_lng + dlng * phase[1]
        while lng < max_lng:
            if point_in_polygon(lat, lng, poly):
                cells.append((lat, lng))
            lng += dlng
        lat -= dlat
    return cells


def positions_in_boundary(boundary, n: int, center: tuple[float, float],
                          spacing_m: float = _SPACING_M,
                          phase: tuple = (0.5, 0.5)
                          ) -> list[tuple[float, float]]:
    """Up to ``n`` placement positions that are guaranteed inside ``boundary``.
    Falls back to the unclipped centred grid around ``center`` when no usable
    boundary is supplied (pin-only designs keep today's behaviour)."""
    cells = grid_cells_in_boundary(boundary, spacing_m, phase)
    if cells:
        return cells[:n]
    return _grid_positions(center[0], center[1], n, spacing_m)


def community_fits(boundary, center: tuple[float, float], radius_m: float
                   ) -> bool:
    """True when a community of the given natural radius, placed at ``center``,
    fits inside the boundary — tested by sampling the radius circle's compass
    points (so the expanded members don't spill outside). Always True when there
    is no boundary to respect."""
    poly = _boundary_polygon(boundary)
    if poly is None:
        return True
    from src.geometry import point_in_polygon
    if not point_in_polygon(center[0], center[1], poly):
        return False
    cos_lat = math.cos(center[0] * math.pi / 180) or 1e-9
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        dlat = (radius_m * math.cos(rad)) / 111320.0
        dlng = (radius_m * math.sin(rad)) / (111320.0 * cos_lat)
        if not point_in_polygon(center[0] + dlat, center[1] + dlng, poly):
            return False
    return True


def generate_design(prompt: str, *, site_config: Optional[dict] = None,
                    boundary: Optional[list] = None,
                    name: str = "Generated Design",
                    client: Optional[LLMClient] = None,
                    endpoint: Optional[str] = None,
                    model: Optional[str] = None,
                    goals: Optional[list] = None,
                    budget: Optional[float] = None,
                    fauna_ids: Optional[list] = None,
                    match_site: bool = True,
                    density: str = "balanced",
                    existing_features: Optional[list] = None,
                    revise: bool = True):
    """Generate a :class:`~src.permadesign_api.Project` from a prompt.

    The site location comes from ``boundary`` (centroid) or
    ``site_config['latitude'/'longitude']`` — one is required, since placed
    geometry needs an anchor. ``client`` can be injected (tests pass a fake);
    otherwise an :class:`LLMClient` is built from ``endpoint``/``model``/env/
    config.

    ``goals`` is a list of design-goal keys from :mod:`src.design_goals`
    (e.g. ``["native_only", "food_producing"]``): each goal's hard filters
    narrow plant selection and its hint is appended to the LLM brief (the
    hybrid path). Unbacked goals, and hard goals nothing placed satisfies, are
    reported in the returned project's ``properties.generation_warnings``.

    ``revise=True`` (default) runs one evaluate→revise round: the placed
    design is scored with the Habitat Value Score, the concrete issues are
    fed back to the model, and its revised spec is re-placed — adopted only
    when the score improves (see :mod:`src.design_critic`). The
    deterministic critic repairs (keystone / host / bloom-gap fills) run
    either way.

    Raises:
        LLMError: endpoint unreachable, response unparseable, the spec is
            malformed/empty, or no site location was supplied.
    """
    from src.permadesign_api import (
        Project, query_plants, list_polycultures, list_structures,
    )

    if not prompt or not str(prompt).strip():
        raise LLMError("prompt is empty")

    center = _design_center(boundary, site_config)
    if center is None:
        raise LLMError(
            "no site location: pass a boundary or site_config with "
            "'latitude' and 'longitude'"
        )

    if client is None:
        client = LLMClient(endpoint=endpoint, model=model)

    # Micro-zoning + keep-out are computed up front so they inform BOTH the
    # prompt (the model designs into the wet/dry/shaded zones and around
    # existing features) and placement. project_for_ctx carries any marked
    # existing trees/buildings the user/site already has.
    project_ctx = Project.create(name, site_config=site_config, boundary=boundary)
    from src.exclusion import keepout_areas, fill_regions
    elev, zones, pzone, szone, cell_env_map = _zone_context(
        boundary, site_config, project_ctx.as_dict() if match_site else None,
        existing_features)
    # F5: fold the user's existing drawn layer (existing trees/buildings,
    # existing-remnant + hardscape zones, restoration fill zones) into the
    # context so it both informs the prompt and steers placement.
    _ctx_dict = {"features": (project_ctx.as_dict().get("features") or [])
                 + (existing_features or [])}
    keepout = keepout_areas(_ctx_dict)
    fills = fill_regions(_ctx_dict)

    structures = list_structures()
    site_filters = _with_local(_site_filters(site_config), goals, site_config)
    area_m2 = _boundary_area_m2(boundary)
    communities = _communities_for_site(list_polycultures(), site_filters,
                                        area_m2)
    context = {
        "community_names": [c.get("name") for c in communities if c.get("name")],
        "structure_ids": [s.get("id") for s in structures if s.get("id")],
        "community_digest": _community_digest(),
        "structure_digest": _structure_digest(),
        "site": dict(site_config or {}),
        "site_conditions": _site_conditions_line(site_config),
        "zones_note": _zones_note(elev, zones),
        "existing_note": _existing_features_note(_ctx_dict),
        "plant_palette": _plant_palette(query_plants, site_filters,
                                        site=center, area_m2=area_m2),
        "fauna_note": _fauna_digest(),
    }

    from src.design_goals import filters_for_goals, hints_for_goals
    # Bind plant selection to the measured site (zone/ecoregion/soil pH) on top
    # of the goal filters, so even a vague LLM query stays site-appropriate.
    goal_filters = {**site_filters,
                    **(filters_for_goals(goals, site_config) or {})}

    hints = hints_for_goals(goals, site_config)
    if budget and budget > 0:
        hints = hints + [
            f"The total plant budget is about ${budget:.0f} CAD — favour "
            "common, lower-cost native species and avoid large specimen trees."
        ]
    fauna_names = _fauna_names(fauna_ids)
    if fauna_names:
        hints = hints + [
            "Prioritise plants that feed or host these species: "
            + ", ".join(fauna_names) + "."
        ]
    # Density target — tell the model roughly how many plantings fill the space
    # (placement also expands deterministically, so this is guidance not a hard
    # contract).
    cap = _planting_capacity(boundary, keepout)
    frac = _DENSITY_FRACTION.get((density or "").lower())
    if cap and frac:
        hints = hints + [
            f"Aim for roughly {min(int(cap * frac), _density_ceiling(frac))} "
            f"total plantings to fill the space at a {density} density."
        ]

    def _realize(spec_dict, into_project=None):
        """Resolve a spec against the catalogue and place it. Returns
        ``(project, budget_dropped)``; raises LLMError when nothing in the
        spec matched. Placement is deterministic, so realizing a revised
        spec is cheap — only the LLM round costs anything."""
        p_items = _resolve_plants(spec_dict.get("plants") or [],
                                  query_plants, goal_filters)
        p_mixes = _resolve_plant_mixes(spec_dict.get("plant_mixes") or [],
                                       query_plants, goal_filters)
        c_groups = _resolve_communities(spec_dict.get("communities") or [],
                                        communities)
        c_mixes = _resolve_community_mixes(
            spec_dict.get("community_mixes") or [], communities)
        s_items = _resolve_structures(spec_dict.get("structures") or [],
                                      structures)
        # A "mix" with one surviving member type is just a repeated
        # community / a plain plant group — fold it down so placement has
        # one code path per real concept.
        for mix in list(c_mixes):
            if len(mix["members"]) == 1:
                c_mixes.remove(mix)
                c_groups.append({
                    "id": mix["members"][0][0],
                    "count": min(mix["count"], _MAX_COMMUNITY_COUNT),
                    "layout": mix["layout"],
                })
        for mix in list(p_mixes):
            if len(mix["members"]) == 1:
                p_mixes.remove(mix)
                p_items.append((mix["members"][0][0], mix["quantity"],
                                mix["layout"]))

        p_items, p_mixes, c_groups, c_mixes, dropped = _trim_spec_to_budget(
            p_items, p_mixes, c_groups, c_mixes, budget)

        if not p_items and not c_groups and not p_mixes and not c_mixes:
            raise LLMError(
                "generated design had no plants or communities that "
                "matched the catalogue"
            )

        proj = into_project if into_project is not None else Project.create(
            name, site_config=site_config, boundary=boundary)
        # F185: water plants and pond communities are seated in a pond after
        # the rest is placed, since the pond is placed last.
        p_items, p_mixes, c_groups, c_mixes, water, pond_comms = split_water(
            p_items, p_mixes, c_groups, c_mixes)
        p_items = _apply_density(p_items, boundary, density, keepout)
        _place_within_boundary(proj, p_items, c_groups, s_items,
                               boundary, center,
                               elev=elev, zones=zones,
                               plant_zone_for=pzone,
                               structure_zone_for=szone,
                               keepout=keepout,
                               cell_env_map=cell_env_map,
                               fill_regions=fills,
                               community_mixes=c_mixes,
                               plant_mixes=p_mixes)
        for msg in seat_water(proj, water, pond_comms,
                              _pond_seats(proj, existing_features)):
            _add_warning(proj, msg, _water_code(msg))
        return proj, dropped

    spec = client.generate_spec(prompt, context, extra_hints=hints)
    _validate_spec(spec)
    # Round 1 reuses the project built up front (zoning + keep-out were
    # already computed for the prompt).
    project, budget_dropped = _realize(spec, into_project=project_ctx)

    # ── Evaluate → revise → re-place (V1.62) ────────────────────────────
    # Score the placed design with the same Habitat Value Score the
    # Analysis panel shows, hand the model its own spec + the concrete
    # issues, and re-place its revision. The revision is adopted ONLY if
    # the score actually improves, so the loop can never make a design
    # worse by our own metric.
    from src.design_critic import (
        apply_repairs, critique_lines, evaluate_design,
    )
    revise_fn = getattr(client, "revise_spec", None)
    if revise and revise_fn is not None:
        eval1 = evaluate_design(project)
        issues = critique_lines(eval1) if eval1 else []
        if issues:
            try:
                spec2 = revise_fn(prompt, context, spec, issues,
                                  extra_hints=hints)
                _validate_spec(spec2)
                project2, dropped2 = _realize(spec2)
                eval2 = evaluate_design(project2)
                if (eval2 and eval1
                        and eval2.get("total", 0) > eval1.get("total", 0)):
                    project, budget_dropped = project2, dropped2
                    _add_warning(project,
                                 "Design revised after evaluation — "
                                 f"Habitat Score {eval1['total']} → "
                                 f"{eval2['total']}.", "revised")
            except Exception:  # noqa: BLE001 — revision is opportunistic;
                pass           # any failure keeps the valid round-1 design

    # Deterministic backstop for whichever round won: mend the most
    # impactful remaining gaps straight from the catalogue, in open ground.
    scoped = _site_scoped_query(query_plants, site_filters, area_m2, center,
                                _soil_ph(site_config))
    ponds = _plant_the_ponds(project, existing_features, scoped, center)
    from src import plan_cover
    _plant_rain_gardens(project, existing_features, scoped(**goal_filters),
                        lambda: scoped(**_native_default(site_filters)),
                        plan_cover.target_for(density))
    ground = _open_ground(project, boundary, center, keepout, fills,
                          cell_env_map)
    for msg in apply_repairs(project, scoped, ground.spot_for):
        _add_warning(project, msg, "repair")

    _apply_goal_feedback(project, goals, scoped, center, boundary,
                         site_config=site_config,
                         spot=ground.spot_for, pond=ponds)
    _apply_fauna_feedback(project, fauna_ids, scoped, center, boundary,
                          spot=ground.spot_for, pond=ponds)
    _note_shade(project, _fit_to_shade(project, existing_features,
                                       lambda: scoped(**goal_filters),
                                       _with_rain_gardens(existing_features)))
    _record_budget_note(project, project.placed_plants, budget, budget_dropped)
    _note_vines_without_support(project, existing_features)
    _note_hard_to_find(project)
    return project


def _zone_context(boundary, site_config, project_dict, features=None):
    """Build the Tier-2 micro-zoning context for placement, or all-``None`` when
    zoning is disabled (``project_dict is None``) or unavailable (no grid,
    offline). Returns ``(elev, zones, plant_zone_for, structure_zone_for,
    cell_env_map)`` where ``cell_env_map`` is a ``{(lat,lng): CellEnv}`` dict
    for scored placement (``None`` on any failure).

    Best-effort and side-effect-free: any failure degrades to property-wide
    placement (the Tier-1 path), which already keeps everything in-boundary.
    ``features``: the person's drawn features (the house, its downspouts),
    which the wet ground is routed round and fed by (V3.87, F297)."""
    if project_dict is None:
        return (None, None, None, None, None)
    try:
        from src import zoning, shade
        from src import terrain as _terrain
        from src.placement_score import build_cell_env_map

        # The fine heights where there are any, the coarse model elsewhere
        # (V3.86, F295: until then the coarse model, even in Edmonton).
        elev = zoning.plan_elevation_grid(boundary, site_config)
        if not elev:
            return (None, None, None, None, None)
        shade_g = shade.shade_grid_for_design(project_dict, elev)
        # Where the water gathers round what stands on the ground, with the
        # roofs' water at the downspouts (V3.87, F297).
        drawn = list(project_dict.get("features") or []) + list(features
                                                                 or [])
        wet = (zoning._fine_wet(elev, drawn, boundary)
               if elev.get("fine") else None)
        zones = zoning.classify_zones(elev, shade_g, wet=wet)
        if not zones:
            return (None, None, None, None, None)

        def plant_zone_for(plant_id):
            try:
                from src.db.plants import get_plant
                return zoning.preferred_zone_for_plant(get_plant(plant_id) or {})
            except Exception:  # noqa: BLE001
                return None

        # Build scored cell map: slope + aspect extend the coarse zone routing
        # with continuous microsite signals (S-facing drier, steep = poor for
        # trees, etc.).  Best-effort — falls back to None on any failure.
        cell_env_map = None
        try:
            slope_g = _terrain.compute_slope_grid(elev)
            aspect_g = _terrain.compute_aspect_grid(elev)
            spacing = _anchor_spacing_m(boundary)
            cells = grid_cells_in_boundary(boundary, spacing)
            if cells:
                cell_env_map = build_cell_env_map(
                    cells, shade_g, elev, slope_g, aspect_g, spacing_m=spacing)
        except Exception:  # noqa: BLE001
            cell_env_map = None
        if cell_env_map and elev.get("fine"):
            cell_env_map = _moisture_from_zones(cell_env_map, elev, zones,
                                                wet)

        return (elev, zones, plant_zone_for,
                zoning.preferred_zone_for_structure, cell_env_map)
    except Exception:  # noqa: BLE001 — zoning is best-effort
        return (None, None, None, None, None)


def _moisture_from_zones(cell_env_map: dict, elev: dict, zones: dict,
                         wet: Optional[set] = None) -> dict:
    """On the fine heights (V3.86, F295) a scored cell's moisture is the
    zones': wet where the ground's water gathers, dry on a steep high slope,
    level everywhere else. The score reads moisture as ``1 -
    elevation_pct`` (``placement_score._moisture_match``), which on the
    coarse model is the cell's height across the grid; on a lot graded to
    drain that would make the low end of an even slope wet."""
    from dataclasses import replace
    from src import zoning
    from src.placement_score import _latlng_to_rc
    if wet is None:
        wet = zoning._fine_wet(elev)
    out = {}
    for (lat, lng), env in cell_env_map.items():
        rc = _latlng_to_rc(lat, lng, elev)
        pct = (0.0 if rc in wet else 1.0 if zones.get(rc) == zoning.DRY
               else 0.5)
        out[(lat, lng)] = replace(env, elevation_pct=pct)
    return out


def _note_heights(project, elev, zones, boundary) -> None:
    """Say in the Design notes which heights the wet and dry ground was read
    from, when they were the fine ones (V3.86, F295)."""
    if not elev or not elev.get("fine"):
        return
    from src import site_heights, zoning
    if elev.get("flat") or elev.get("source") == site_heights.FLAT_SOURCE:
        _add_warning(project, f"The ground's heights ({elev.get('source')}) "
                     "put this yard within half a metre of level, so no spot "
                     "was planted as wet or dry by its height.",
                     "heights_level")
        return
    pos = zoning.zone_positions(elev, zones or {}, boundary)
    wet, dry = len(pos.get(zoning.WET) or []), len(pos.get(zoning.DRY) or [])
    res = elev.get("resolution_m")
    _add_warning(
        project, f"Wet and dry ground read from {elev.get('source')}"
        + (f" every {res:g} m" if res else "") + f": {wet} spots where "
        f"water stands or gathers, {dry} on a steep high slope.",
        "heights_fine", wet=wet, dry=dry)


def _add_warning(project, message: str, code: str = "", **fields) -> None:
    """Append a one-off message to ``properties.generation_warnings``, and its
    ``code`` with the fields its simple words need to ``generation_notes``
    (V3.29, PY-8: :mod:`src.plan_notes` is the table of codes)."""
    props = project.as_dict().setdefault("properties", {})
    props.setdefault("generation_warnings", []).append(message)
    props.setdefault("generation_notes", []).append(
        dict(fields, code=code or "note"))


def _water_code(message: str) -> str:
    """``seat_water``'s two notes: nothing to seat them in, or no room."""
    return "no_pond" if message.startswith("Left out") else "pond_full"


def _fit_to_shade(project, existing_features, pool, refuse=None) -> dict:
    """F264 (V3.52): a plant the house or a tree already here would shade out
    becomes a kind that takes the shade, where it stands
    (:mod:`src.plan_shade`, which asks the 3D preview's own shade model).
    Returns what it did, for :func:`_note_shade`; ``{}`` on any failure."""
    try:
        from src import plan_shade
        return plan_shade.fit(project, existing_features,
                              pool() if callable(pool) else pool,
                              refuse=refuse)
    except Exception:  # noqa: BLE001 — shade-fitting must never break a design
        return {}


def _note_shade(project, *done) -> None:
    """One note for every :func:`_fit_to_shade` of a plan."""
    from src import plan_shade
    fields = plan_shade.note_fields(plan_shade.merged(*done))
    if fields["names"]:
        _add_warning(project,
                     f"Where {fields['what']} shades the ground for much of "
                     "the day, plants that take shade were chosen instead: "
                     + ", ".join(fields["names"]) + ".",
                     "shade_swap", what=fields["what"], names=fields["names"])
    if fields["left"]:
        _add_warning(project,
                     f"Left out where {fields['what']} shades the ground: "
                     + ", ".join(fields["left"]) + " (nothing that grows here "
                     "takes that much shade in its place).",
                     "shade_left", what=fields["what"], names=fields["left"])


def _part_rust_hosts(project, existing_features, pool, refuse=None) -> dict:
    """F169 (V3.79, the owner's rule): a plan never puts a juniper and a
    saskatoon or hawthorn in one design (:mod:`src.rust_hosts`). Runs after
    the shade, which may choose either. ``{}`` on any failure."""
    try:
        from src import rust_hosts
        return rust_hosts.part(project, existing_features,
                               pool() if callable(pool) else pool,
                               refuse=refuse)
    except Exception:  # noqa: BLE001 — the rule must never break a design
        return {}


def _note_rust(project, done: dict) -> None:
    """The notes for :func:`_part_rust_hosts`."""
    if not done:
        return
    from src.rust_hosts import RISK
    if done.get("swapped"):
        old, new = list(done["swapped"]), sorted(set(done["swapped"].values()))
        _add_warning(project, f"{RISK}: {', '.join(new)} planted instead of "
                     f"{', '.join(old)}.", "rust_swap", names=new, old=old)
    if done.get("dropped"):
        _add_warning(project, f"{RISK}: {', '.join(done['dropped'])} left "
                     "out (nothing of the same size took its place).",
                     "rust_left", names=done["dropped"])
    if done.get("kept"):
        _add_warning(project, f"{' and '.join(done['kept'])}, both yours, are "
                     f"in one yard. {RISK}.", "rust_kept",
                     names=done["kept"])


def _note_vines_without_support(project, existing_features=None) -> None:
    """The owner's option (c) for F181 (V2.90): a vine with nothing to climb is
    placed anyway and the design notes say so. Runs last, after every step that
    can add a plant, and asks the 3D scene rather than re-deriving the rule."""
    try:
        from src.vine_seating import climb_note, vines_with_nothing_to_climb
        names = vines_with_nothing_to_climb(project.as_dict(),
                                            existing_features or [])
    except Exception:  # noqa: BLE001 — a note must never break a design
        return
    if names:
        _add_warning(project, climb_note(names), "vine_alone", names=names)


def _note_hard_to_find(project) -> None:
    """Name the plants in the design that are rarely sold at all (V3.14). The
    generator ranks them last, but one can still arrive with a community the
    site matched, and a plan with a plant nobody sells should say so."""
    try:
        from src.db.plants import get_plant
        from src.sourcing import hard_to_find
        names = sorted({p.get("common_name") or "" for p in
                        project.placed_plants
                        if hard_to_find(get_plant(p.get("plant_id")) or {})})
    except Exception:  # noqa: BLE001 — a note must never break a design
        return
    if names:
        _add_warning(project, "Rarely sold, even by native nurseries: "
                     + ", ".join(names) + ". Ask a nursery before you count "
                     "on " + ("it." if len(names) == 1 else "them."),
                     "hard_to_find", names=names)


def _cell_dist_m(a: tuple, b: tuple) -> float:
    """Metres between two ``(lat, lng)`` points — local cos-lat model (matches
    the inline math in ``reserve_near`` / ``placement_score``)."""
    cos_lat = math.cos(a[0] * math.pi / 180) or 1e-9
    dx = (b[1] - a[1]) * 111320.0 * cos_lat
    dy = (b[0] - a[0]) * 111320.0
    return math.hypot(dx, dy)


class _Positioner:
    """Hands out placement positions, preferring a requested micro-zone.

    Built from either a zone→positions map (Tier-2 zoning available) or a flat
    in-boundary position list (Tier-1). ``take(zone)`` returns the next free
    position whose zone matches, else spills to NEUTRAL, else any remaining
    cell — so zoning *guides* placement without ever dropping a plant for lack
    of a perfect cell. ``remaining`` tracks capacity for trim-to-fit.

    Within a pool, ``take`` farthest-point-samples (V2.20): the first anchor
    is the most central free cell and each later anchor is the free cell
    farthest from everything already handed out — so groups distribute across
    the whole space. Before this, cells were consumed in the pool's row-major
    order and every design crammed along its north edge."""

    def __init__(self, zone_positions: Optional[dict], flat: list):
        self._by_zone: dict = {}
        if zone_positions:
            for z, pts in zone_positions.items():
                self._by_zone[z] = list(pts)
        # A flat fallback pool (used when no zoning, and as the final spill).
        self._flat = list(flat)
        self._used: set = set()
        # Farthest-point state: anchors handed out so far, each free cell's
        # distance to the nearest of them, and the pool centroid (the first
        # anchor grows the design from the middle of the space outward).
        self._taken_pts: list = []
        self._mindist: dict = {}
        pool = [p for pts in (self._pools()) for p in pts]
        if pool:
            self._centroid: Optional[tuple] = (
                sum(p[0] for p in pool) / len(pool),
                sum(p[1] for p in pool) / len(pool),
            )
        else:
            self._centroid = None

    def _pools(self) -> list:
        return list(self._by_zone.values()) if self._by_zone else [self._flat]

    @property
    def remaining(self) -> int:
        if self._by_zone:
            return sum(len(v) for v in self._by_zone.values())
        return len(self._flat)

    def _pop_unused(self, lst: list):
        while lst:
            p = lst.pop(0)
            if p not in self._used:
                self._used.add(p)
                return p
        return None

    def _pop_spread(self, lst: list, accept=None):
        """Remove and return the best free cell in ``lst``: the most central
        cell for the first anchor, then the cell farthest from every anchor
        handed out so far (farthest-point sampling). Returns ``None`` when the
        list holds no free cell. Ties break toward the pool's row-major order,
        keeping selection deterministic. ``accept(cell)`` (V3.80) passes over
        a cell without using it up."""
        lst[:] = [p for p in lst if p not in self._used]
        free = [p for p in lst if accept is None or accept(p)]
        if not free:
            return None
        if not self._taken_pts:
            c = self._centroid
            best = (min(free, key=lambda p: _cell_dist_m(p, c))
                    if c is not None else free[0])
        else:
            best = max(free, key=lambda p: self._mindist.get(p, float("inf")))
        lst.remove(best)
        self._used.add(best)
        self._note_taken(best)
        return best

    def _note_taken(self, pt: tuple) -> None:
        """Fold a newly handed-out anchor into every free cell's running
        min-distance (one incremental pass keeps ``_pop_spread`` O(cells))."""
        self._taken_pts.append(pt)
        for pool in self._pools():
            for cell in pool:
                if cell in self._used:
                    continue
                d = _cell_dist_m(cell, pt)
                prev = self._mindist.get(cell)
                if prev is None or d < prev:
                    self._mindist[cell] = d

    def reserve_near(self, positions, radius_m: float) -> None:
        """Mark every still-free cell within ``radius_m`` of any of
        ``positions`` as used, so the next group's anchor lands elsewhere —
        this is what makes groups spread across the boundary instead of
        clumping. Cheap O(cells·positions) scan over the remaining pools."""
        if not positions or radius_m <= 0:
            return
        import math as _m
        pools = list(self._by_zone.values()) if self._by_zone else [self._flat]
        for pool in pools:
            for cell in pool:
                if cell in self._used:
                    continue
                cl = _m.cos(cell[0] * _m.pi / 180) or 1e-9
                for (la, ln) in positions:
                    dx = (cell[1] - ln) * 111320.0 * cl
                    dy = (cell[0] - la) * 111320.0
                    if dx * dx + dy * dy < radius_m * radius_m:
                        self._used.add(cell)
                        break

    def take(self, zone: Optional[str] = None, accept=None):
        from src import zoning
        if self._by_zone:
            order = []
            if zone:
                order.append(zone)
            if zoning.NEUTRAL not in order:
                order.append(zoning.NEUTRAL)
            for z in (zone, zoning.NEUTRAL, zoning.WET, zoning.DRY,
                      zoning.SHADED):
                if z and z not in order:
                    order.append(z)
            for z in order:
                p = self._pop_spread(self._by_zone.get(z, []), accept)
                if p is not None:
                    return p
            return None
        return self._pop_spread(self._flat, accept)


#: How a composed plan scores a cell (V3.88, F301): ecology, depth in the
#: bed, arrangement beside the drifts laid (cohesion and rhythm), and room
#: for the whole drift there. Ecology still spans the most, so a plant never
#: goes where it would fail for the sake of its height; without site data
#: the depth leads.
_COMPOSED_WEIGHTS = (0.45, 0.30, 0.05, 0.20)
_COMPOSED_NO_SITE = (0.65, 0.10, 0.25)


class ScoredPositioner:
    """Placement cell pool that picks ecologically optimal positions (V1.51).

    Scores every available cell for the requesting plant using
    :func:`src.placement_score.score_cell_for_plant` and returns the
    highest-scoring unoccupied one.  Falls back transparently to
    ``_Positioner`` zone-routing when ``cell_env_map`` is absent — so
    offline / terrain-unavailable cases keep working exactly as before.

    ``_bonus_cells`` carries temporary drip-line bonuses for the cells
    adjacent to a newly placed canopy tree; cleared after each non-tree
    group so the bonus doesn't bleed across unrelated placements."""

    def __init__(self, cell_env_map: Optional[dict],
                 zone_positions: Optional[dict],
                 flat: list,
                 elev: Optional[dict] = None,
                 composer=None,
                 group_spacing_m: Optional[float] = None):
        self._env_map = cell_env_map  # {(lat,lng): CellEnv} or None
        self._fallback = _Positioner(zone_positions, flat)
        # V3.88 (F301): where each kind belongs in its bed
        # (src/bed_composition.py), and the plan's own group spacing for the
        # cohesion and rhythm terms.
        self._composer = composer
        self._group_m = group_spacing_m or _SPACING_M
        self._plant_mindist: dict = {}
        self._room_m = self._group_m
        # All available cells as a list so we can iterate and score.
        if zone_positions:
            all_pts: list = []
            for pts in zone_positions.values():
                all_pts.extend(pts)
            # Also include flat-only cells not in any zone bucket.
            zone_set = set(all_pts)
            for p in flat:
                if p not in zone_set:
                    all_pts.append(p)
            self._all = all_pts
        else:
            self._all = list(flat)
        self._used: set = set()
        self._bonus_cells: dict = {}   # {(lat,lng): float bonus addend}
        # Aesthetic context (V1.62): the pool's latitude span for the
        # tall-north/low-south gradient, and the groups anchored so far
        # for bed cohesion + repetition rhythm.
        if self._all:
            lats = [c[0] for c in self._all]
            self._lat_range: Optional[tuple] = (min(lats), max(lats))
        else:
            self._lat_range = None
        self._anchors: list = []   # [(lat, lng, plant_id, height_m), ...]
        # Spread state (V2.20): every cell handed out so far, each free
        # cell's distance to the nearest of them, and a saturation scale of
        # a quarter of the pool's diagonal. On a flat/uniform site the eco
        # scores tie and strict-> selection used to degenerate to "first
        # cell in row-major order" — every group along the north edge, with
        # bed cohesion then pulling the rest toward it. The spread term
        # breaks those ties toward unused ground so anchors distribute
        # across the whole space.
        self._spread_pts: list = []
        self._spread_mindist: dict = {}
        if self._all:
            lngs = [c[1] for c in self._all]
            diag = _cell_dist_m((min(lats), min(lngs)), (max(lats), max(lngs)))
            self._spread_scale_m = max(12.0, 0.25 * diag)
            self._pool_centroid: Optional[tuple] = (
                sum(lats) / len(lats), sum(lngs) / len(lngs))
        else:
            self._spread_scale_m = 12.0
            self._pool_centroid = None

    @property
    def remaining(self) -> int:
        return self._fallback.remaining

    def _pop_unused(self, lst: list):
        return self._fallback._pop_unused(lst)

    def note_anchor(self, cell: Optional[tuple], plant: dict) -> None:
        """Record an anchored group so later ``take_best`` calls can score
        bed cohesion and same-species rhythm against it."""
        if cell is None:
            return
        self._anchors.append((
            cell[0], cell[1], plant.get("id"),
            float(plant.get("mature_height_meters") or 0.0),
        ))

    def _spread_score(self, cell: tuple) -> float:
        """0–1 "uses new ground" term: the distance to the nearest
        already-taken cell, saturating at ``_spread_scale_m`` —
        farthest-point sampling expressed as a score term. Neutral (0.5)
        before anything is anchored: the FIRST anchor is decided by
        ecology + composition (e.g. the tall-north gradient sends a canopy
        tree to the north edge), with only an epsilon centrality tie-break
        in ``take_best`` so a flat, uniform site starts from the middle of
        the space instead of the pool's first row-major cell."""
        if not self._spread_pts:
            return 0.5
        d = self._spread_mindist.get(cell)
        if d is None:
            return 1.0
        return min(1.0, d / self._spread_scale_m)

    def _note_spread(self, cell: tuple) -> None:
        """Fold a newly taken cell into every free cell's running
        min-distance (one incremental pass keeps ``take_best`` O(cells))."""
        self._spread_pts.append(cell)
        for c in self._all:
            if c in self._used:
                continue
            d = _cell_dist_m(c, cell)
            prev = self._spread_mindist.get(c)
            if prev is None or d < prev:
                self._spread_mindist[c] = d

    def take_best(self, plant: dict,
                  zone: Optional[str] = None,
                  accept=None, room_m: Optional[float] = None
                  ) -> Optional[tuple]:
        """Return the highest-scoring available cell for this plant.

        If ``cell_env_map`` is None, delegates to ``_Positioner.take(zone)``
        (which farthest-point-samples its pool).  Otherwise iterates all
        available cells, scoring each 65% on ecological fit
        (:func:`score_cell_for_plant`), 15% on composition
        (:func:`aesthetic_score` — tall-north gradient, bed cohesion,
        repetition rhythm) and 20% on spread (:meth:`_spread_score` — prefer
        unused ground), and picks the best; still returns something (the best
        of what remains) rather than None when capacity exists, matching
        ``_Positioner``'s never-drop-a-plant guarantee. Ecological fit stays
        dominant: a wet-obligate still beats the spread pull to a dry corner,
        because eco spans the full 0–1 while spread contributes at most 0.2."""
        composed = bool(plant) and self._composer is not None and \
            self._composer.target(plant) is not None
        self._room_m = room_m or self._group_m
        if self._env_map is None and not composed:
            cell = self._fallback.take(zone, accept)
            if cell is not None and self._composer is not None:
                self._used.add(cell)
                self._note_spread(cell)
            return cell

        from src.placement_score import aesthetic_score, score_cell_for_plant
        best_cell: Optional[tuple] = None
        best_score = -1.0
        env_map = self._env_map or {}

        for cell in self._all:
            if cell in self._used or (accept is not None
                                      and not accept(cell)):
                continue
            env = env_map.get(cell)
            if env is None:
                # Cell not in env map (e.g. added from flat fallback);
                # give it a neutral score so it can still be selected.
                eco = 0.5
            else:
                eco = score_cell_for_plant(plant, env)
            if composed:
                score = self._composed_score(plant, cell, eco)
            else:
                beauty = aesthetic_score(plant, cell,
                                         lat_range=self._lat_range,
                                         anchors=self._anchors)
                score = (0.65 * eco + 0.15 * beauty
                         + 0.20 * self._spread_score(cell))
            score += self._bonus_cells.get(cell, 0.0)
            if not self._spread_pts and self._pool_centroid is not None:
                # Epsilon-weight centrality: breaks exact ties toward the
                # middle of the pool for the first anchor without ever
                # outvoting a real ecological or compositional signal.
                d0 = _cell_dist_m(cell, self._pool_centroid)
                score += 1e-6 * max(0.0, 1.0 - d0 / self._spread_scale_m)
            if score > best_score:
                best_score = score
                best_cell = cell

        if best_cell is not None:
            self._used.add(best_cell)
            # Keep fallback in sync so remaining count stays accurate.
            self._fallback._used.add(best_cell)
            self._note_spread(best_cell)
            # Why this cell, for the plant's page (F19, V3.05).
            from src.placement_score import explain_cell_for_plant
            env = env_map.get(best_cell)
            self.last_why = (explain_cell_for_plant(plant, env)
                             if env is not None and plant else [])
            if plant and self._bonus_cells.get(best_cell, 0.0) > 0:
                self.last_why.append("Under a tree's drip line, where "
                                     "understory does best")
            return best_cell
        return None

    def _composed_score(self, plant: dict, cell: tuple, eco: float) -> float:
        """A cell's score in a plan whose beds know where they are seen from
        (V3.88): its ecology, how near its depth is to the plant's
        (``bed_composition``), its place beside the drifts already laid
        (cohesion and rhythm at the plan's own spacing) and new ground."""
        from src.placement_score import aesthetic_score
        fit = self._composer.fit(plant, cell[0], cell[1])
        fit = 0.5 if fit is None else fit
        arrange = aesthetic_score(plant, cell, lat_range=None,
                                  anchors=self._anchors,
                                  spacing_m=self._group_m, gradient=False)
        spread = self._room_score(cell)
        if self._env_map is not None:
            w_eco, w_fit, w_arr, w_spr = _COMPOSED_WEIGHTS
            return w_eco * eco + w_fit * fit + w_arr * arrange + w_spr * spread
        w_fit, w_arr, w_spr = _COMPOSED_NO_SITE
        return w_fit * fit + w_arr * arrange + w_spr * spread

    def reserve_near(self, positions, radius_m: float) -> None:
        """Delegate to ``_Positioner.reserve_near``; also marks cells in our
        own ``_used`` set so ``take_best`` skips them, and, in a composed plan,
        how near each free cell now is to a plant."""
        self._fallback.reserve_near(positions, radius_m)
        self._used |= self._fallback._used
        if self._composer is None:
            return
        for c in self._all:
            if c in self._used:
                continue
            d = min((_cell_dist_m(c, p) for p in positions), default=None)
            if d is not None and d < self._plant_mindist.get(c, float("inf")):
                self._plant_mindist[c] = d

    def _room_score(self, cell: tuple) -> float:
        """0–1: room for the drift being anchored (``room_m`` across, set by
        :meth:`take_best`) between this cell and the nearest plant placed, in
        a composed plan (V3.88): new ground by the drift's own size, not the
        yard's, so a drift is anchored where it fits rather than over the
        drift before it."""
        d = self._plant_mindist.get(cell)
        if d is None:
            return 1.0
        return min(1.0, d / max(self._room_m, 0.5))

    def reopen(self, free, placed) -> int:
        """Hand back the cells held back for spread that ``free(cell)`` says
        are open ground after all, each with its room to ``placed`` (every
        plant's ``(lat, lng)``), and say how many (V3.88). Without site data
        every cell near a drift's plants is held back, and an open yard's
        back was taken before its tall drifts were anchored: they were left
        out, and the fill grew narrow kinds to the plant ceiling instead.
        A cell a drift was anchored on stays taken."""
        anchors = {(a[0], a[1]) for a in self._anchors}
        back = [c for c in self._used if c not in anchors and free(c)]
        for c in back:
            self._used.discard(c)
            self._fallback._used.discard(c)
            d = min((_cell_dist_m(c, p) for p in placed), default=None)
            if d is not None:
                self._plant_mindist[c] = d
        return len(back)

    def clear_bonus(self) -> None:
        """Clear temporary drip-line bonuses."""
        self._bonus_cells.clear()


# Why each plant is where it is, written onto it (F19, V3.05).
from src import why_here  # noqa: E402
from src.placement_score import NO_SITE_DATA_WHY  # noqa: E402


def _apply_dripline_bonus(positioner: ScoredPositioner,
                          positions: list,
                          canopy_radius_m: float,
                          spacing_m: float) -> None:
    """Mark cells in the 0.5×–1.5× canopy-radius ring around each placed
    tree position with a +0.2 score bonus.  Subsequent understory plants
    are attracted to the drip-line — ecologically the most productive zone
    under a canopy tree."""
    if not positions or canopy_radius_m <= 0:
        return
    import math as _m
    cos_lat = _m.cos(positions[0][0] * _m.pi / 180) or 1e-9
    inner = 0.5 * canopy_radius_m
    outer = 1.5 * canopy_radius_m
    for cell in positioner._all:
        if cell in positioner._used:
            continue
        for (la, ln) in positions:
            dx = (cell[1] - ln) * 111320.0 * cos_lat
            dy = (cell[0] - la) * 111320.0
            dist = _m.hypot(dx, dy)
            if inner <= dist <= outer:
                positioner._bonus_cells[cell] = (
                    positioner._bonus_cells.get(cell, 0.0) + 0.2)
                break


# Ecological layer order — canopy trees anchor first so later groups
# get to fill the spaces around them (understory, groundcover last).
_LAYER_ORDER: dict = {
    "tree": 0, "shrub": 1, "vine": 2,
    "grass": 3, "sedge": 3, "rush": 3, "herb": 4, "wildflower": 4,
    "root": 5, "groundcover": 6, "fern": 6,
}


# Density → fraction of the boundary's plantable capacity to fill (V1.50).
_DENSITY_FRACTION = {"sparse": 0.30, "balanced": 0.60, "full": 0.90}

# Absolute ceiling on auto-generated plants regardless of how large the boundary
# is — a generated starting design should be a workable seed the user refines,
# not thousands of markers that stall the map. (A 1 km² lot at balanced density
# would otherwise want ~thousands.)
_MAX_GENERATED_PLANTS = 300


def _boundary_area_m2(boundary) -> float:
    """Planar area of the boundary in square metres, ``0.0`` without one.
    Through ``src.projection`` (the one metric path), then the shoelace."""
    pts = [(float(p[0]), float(p[1])) for p in (boundary or [])
           if isinstance(p, (list, tuple)) and len(p) >= 2]
    if len(pts) < 3:
        return 0.0
    from src.projection import to_local_xy
    xy = to_local_xy(pts)
    twice = sum(xy[i][0] * xy[(i + 1) % len(xy)][1]
                - xy[(i + 1) % len(xy)][0] * xy[i][1] for i in range(len(xy)))
    return abs(twice) / 2.0


# ── Small lots (V2.85, F155) ─────────────────────────────────────────────────
#
# Placement anchors every group on a grid of `_SPACING_M` (6 m) cells, which
# suits acreage and starves a yard: a 12 x 18 m front yard is 216 m^2, six
# cells, and the density pass targeted 60% of *six*. Traced on an Edmonton
# yard with the pollinator goal: two plants placed before the critic topped it
# up to five. Below `_SMALL_LOT_ANCHORS` cells' worth of ground the anchor grid
# tightens (never below `_MIN_ANCHOR_SPACING_M`) so a yard gets as many anchors
# as a mid-size lot; a lot of ~1,300 m^2 or more keeps the 6 m grid unchanged.
_SMALL_LOT_ANCHORS = 36
_MIN_ANCHOR_SPACING_M = 2.5

#: Plants per square metre at "full" density, the unit the density fraction is
#: a fraction of (V2.85). Measured in anchor cells before, a unit that meant
#: one plant per 36 m^2; a naturalistic home planting runs about one plant per
#: square metre once its drifts fill in. Still capped at `_MAX_GENERATED_PLANTS`.
_PLANTS_PER_M2 = 1.0

#: A species whose mature footprint (its spacing, squared) takes more than
#: this share of the plantable area is too big for the site (V2.85): on the
#: same yard a single Bur Oak, spacing 10 m, reserved nearly every anchor and
#: left room for one more plant.
_MAX_FOOTPRINT_SHARE = 0.25

#: A plant taller at maturity than the side of a square of the site's area is
#: too big for it too (V2.86). The footprint rule reads the crown, and a narrow
#: crown let a 25 m Lodgepole Pine and a 20 m Tamarack into a 216 m^2 front
#: yard, where the tree would shade every neighbour and fall onto one. A
#: judgement, like the footprint share: at 216 m^2 the ceiling is ~14.7 m, at
#: 900 m^2 it is 30 m and nothing native here is excluded by it.
_MAX_HEIGHT_PER_SIDE = 1.0

#: Trees, shrubs and vines together may cover this share of the ground by
#: mature footprint when the density pass multiplies them (V2.85, F155).
_WOODY_TYPES = ("tree", "shrub", "vine")
_WOODY_SHARE = 0.35


def _density_ceiling(frac: float) -> int:
    """The most plants a generated design may hold at this density.

    `_MAX_GENERATED_PLANTS` at "full", scaled down with the fraction (V2.85).
    Counting in plants per m^2 put every lot over ~1,000 m^2 at the flat 300
    ceiling even at "sparse", so the setting stopped doing anything on a
    medium lot; scaling the ceiling keeps sparse < balanced < full at any size.
    """
    full = _DENSITY_FRACTION["full"]
    return int(_MAX_GENERATED_PLANTS * min(1.0, frac / full))


#: The finest anchor grid, used when a plan is steered into drawn beds
#: (V3.28, PY-2): on the 2.5 m yard grid a 15 x 6 m zone held about 14 anchors,
#: a tree and two shrubs reserved all of them, and the strawberries, violets
#: and a 31-plant mixed stand had nowhere to go.
_MIN_BED_ANCHOR_SPACING_M = 1.25


def _anchor_spacing_m(boundary, fill_regions=None) -> float:
    """Anchor-grid spacing for this boundary: `_SPACING_M` on anything the size
    of a large lot or bigger, tighter on a yard, and tighter again when the
    plan is steered into drawn beds, sized to the beds. See the block above."""
    area = _boundary_area_m2(boundary)
    if area <= 0:
        return _SPACING_M
    floor = _MIN_ANCHOR_SPACING_M
    if fill_regions:
        beds = sum(_boundary_area_m2([(p[1], p[0]) for p in r])
                   for r in fill_regions if r and len(r) >= 3)
        if 0 < beds < area:
            area, floor = beds, _MIN_BED_ANCHOR_SPACING_M
    return max(floor, min(_SPACING_M, math.sqrt(area / _SMALL_LOT_ANCHORS)))


def _too_big_for(plant: dict, area_m2: float) -> bool:
    """Would one of ``plant`` take more than its share of this site, across the
    ground or above it?"""
    if not area_m2 or area_m2 <= 0:
        return False
    # The same precedence as `_plant_spacing_m`, so "how big" means one thing.
    try:
        spacing = float(plant.get("mature_canopy_m")
                        or plant.get("spacing_meters")
                        or plant.get("spacing_m") or 0)
    except (TypeError, ValueError):
        spacing = 0.0
    try:
        height = float(plant.get("mature_height_meters")
                       or plant.get("mature_height_m") or 0)
    except (TypeError, ValueError):
        height = 0.0
    return (spacing * spacing > _MAX_FOOTPRINT_SHARE * area_m2
            or height > _MAX_HEIGHT_PER_SIDE * math.sqrt(area_m2))


def _beds_box(existing_features) -> Optional[list]:
    """``[[lat, lng], ...]``: the box around the drawn beds (and since V3.71 a
    placed raised bed or rock garden's footprint), or ``None``."""
    from src import yard_kinds
    pts = []
    for f in existing_features or []:
        props = f.get("properties") or {}
        if (props.get("element_type") in ("custom_shape", "structure")
                and yard_kinds.is_fill(f)):
            pts += yard_kinds.footprint_ring(f) or []
    if len(pts) < 3:
        return None
    lngs, lats = [p[0] for p in pts], [p[1] for p in pts]
    return [[min(lats), min(lngs)], [min(lats), max(lngs)],
            [max(lats), max(lngs)], [max(lats), min(lngs)]]


def _plantable_m2(boundary, existing_features=None) -> float:
    """The ground a plan may plant, in m^2: the drawn beds when there are any,
    else the outline less lawn, paths, patios, water and buildings, as the
    Overview measures it (V3.28, PY-2). Sizing a plant against the whole
    outline put a 4.5 m Pin Cherry in a 6 x 3 m bed. The outline's own area
    without shapely or a measurable area."""
    whole = _boundary_area_m2(boundary)
    if not existing_features or whole <= 0:
        return whole
    try:
        from src.yard_overview import bed_area_m2
        ring = [[float(p[1]), float(p[0])] for p in boundary]
        bound = {"type": "Feature",
                 "geometry": {"type": "Polygon", "coordinates": [ring]},
                 "properties": {"element_type": "property_boundary"}}
        area = bed_area_m2({"features": [bound] + list(existing_features)})
    except Exception:                                      # noqa: BLE001
        return whole
    return area if area > 0 else whole


def _fits_the_area(plants: list, area_m2: float) -> list:
    """``plants`` without the ones too big for the site, unless that would
    leave nothing, in which case the pool is returned whole."""
    kept = [p for p in plants if not _too_big_for(p, area_m2)]
    return kept or plants


def _boundary_capacity(boundary, keepout=None, fills=None) -> int:
    """How many placement anchors the boundary holds at its anchor spacing,
    minus cells blocked by keep-out, and only inside ``fills`` (the drawn
    beds) when given (V3.80). Used for anchor-scale decisions (how many
    community pockets fit); the fill target is `_planting_capacity`."""
    cells = grid_cells_in_boundary(boundary, _anchor_spacing_m(boundary, fills))
    if keepout:
        from src.exclusion import is_clear
        cells = [c for c in cells if is_clear(c[0], c[1], keepout)]
    if fills:
        from src.geometry import point_in_ring
        inside = [c for c in cells
                  if any(point_in_ring(c[0], c[1], r) for r in fills)]
        cells = inside or cells
    return len(cells)


def _planting_capacity(boundary, keepout=None) -> int:
    """How many plants the plantable ground holds at `_PLANTS_PER_M2`: the
    boundary's area, less the share of anchor cells keep-out blocks (V2.85)."""
    area = _boundary_area_m2(boundary)
    if area <= 0:
        return 0
    cells = grid_cells_in_boundary(boundary, _anchor_spacing_m(boundary))
    clear = _boundary_capacity(boundary, keepout)
    share = (clear / len(cells)) if cells else 1.0
    return int(area * share * _PLANTS_PER_M2)


def _community_size(community_id) -> int:
    """How many plants one pocket of a seeded community places."""
    try:
        from src.db.polycultures import get_polyculture_by_id
        return len((get_polyculture_by_id(int(community_id)) or {})
                   .get("members") or []) or 1
    except Exception:  # noqa: BLE001
        return 1


def _planned_elsewhere(plant_mixes, community_groups, community_mixes) -> int:
    """Plants a design has already committed outside its individual drifts --
    the meadow stand and the community pockets -- so the density pass can aim
    the whole design at the target instead of stacking on top of them."""
    n = sum(int(m.get("quantity") or 0) for m in plant_mixes or [])
    for g in community_groups or []:
        n += int(g.get("count") or 1) * _community_size(g.get("id"))
    for mix in community_mixes or []:
        members = mix.get("members") or []
        if members:
            avg = sum(_community_size(cid) for cid, _w in members) / len(members)
            n += int(round(int(mix.get("count") or 1) * avg))
    return n


def _communities_for_site(communities: list, site_filters: dict,
                          area_m2: float) -> list:
    """Seeded communities this site can take (V2.85, F154).

    A community is a bundle of plants, so it has to pass what a single plant
    passes: every member native to the yard's province, and a centre plant that
    fits the ground. Until V2.85 the offline generator's third pick for an
    Edmonton yard was the "Bur Oak Community" -- Saskatchewan's oak, arriving by
    community after the province filter had kept it out of the plant pool.
    With no province and no area this returns the list unchanged.

    "Edmonton natives only" (F220, ``native_near``) adds the same rule one
    scale down: every member on the local list. Unlike the province, an
    empty result stays empty, because the user asked for exactly this.
    """
    prov = (site_filters or {}).get("native_province")
    near = (site_filters or {}).get("native_near")
    if not prov and not area_m2 and not near:
        return communities
    from src.db.plants import get_plant
    from src.db.polycultures import get_polyculture_by_id
    from src.nativity import provinces as province_codes
    local = None
    if near:
        from src.native_here import native_names
        local = native_names(near)

    kept = []
    for c in communities or []:
        try:
            full = get_polyculture_by_id(int(c.get("id"))) or {}
        except Exception:  # noqa: BLE001
            kept.append(c)
            continue
        rows = [get_plant(m.get("plant_id")) or {}
                for m in full.get("members") or []]
        if prov and any(prov not in province_codes(r.get("native_provinces"))
                        for r in rows if r):
            continue
        if local is not None and any(
                (r.get("scientific_name") or "").strip() not in local
                for r in rows if r):
            continue
        centre = get_plant(full.get("center_plant_id")) or {}
        if centre and _too_big_for(centre, area_m2):
            continue
        kept.append(c)
    return kept if (kept or local is not None) else communities


def _soil_ph(site_config: Optional[dict]):
    """The site's soil pH, which ranks and never filters (F201, V3.79)."""
    ph = (site_config or {}).get("soil_ph")
    return float(ph) if isinstance(ph, (int, float)) else None


def _site_scoped_query(query_plants, site_filters: dict, area_m2: float = 0.0,
                       site=None, ph=None):
    """``query_plants`` as the design's follow-up steps should see it (V2.85).

    The critic's gap repairs and the goal and wildlife follow-ups search the
    catalogue with their own filters -- ``native_only=True`` among them -- and
    so added a Saskatchewan yard's April bloom from an Alberta-only phlox after
    the main selection had been made province-aware. This wraps the search so
    those steps get the same three rules the selection does: native to the
    yard's province, nothing too big for the ground, recorded-nearby first;
    and since V3.79 a plant that grows at the site's soil pH ``ph`` before
    one that may not (F201), which is never hidden.
    """
    prov = (site_filters or {}).get("native_province")
    near = (site_filters or {}).get("native_near")

    def scoped(**filters):
        if prov:
            filters = _without_superseded_native(
                {"native_province": prov, **filters})
        if near:        # F220: the user's own choice; nothing overrides it
            filters = {**filters, "native_near": near}
        rows = _fits_the_area(query_plants(**filters) or [], area_m2)
        # A plant rarely sold at all comes last (V3.14), then nearby first.
        from src.site_fit import locality_rank
        from src.sourcing import hard_to_find
        from src.site_fit import soil_first
        priority = _priority(site)
        return soil_first(sorted(rows, key=lambda r: (
            hard_to_find(r), priority(r)[0], -(
                locality_rank(r.get("scientific_name") or "", site[0], site[1])
                if site else 0)) + priority(r)[1:]), ph)
    return scoped


def _apply_density(plant_items, boundary, density: str, keepout=None,
                   already: int = 0, area_m2: Optional[float] = None,
                   aim: Optional[int] = None, grass_already: int = 0,
                   grass_share: Optional[float] = None,
                   tall_already: int = 0,
                   tall_share: Optional[float] = None):
    """Scale per-group quantities up so the design fills ``density`` × capacity,
    instead of placing one plant per group on a near-empty lot. Returns the
    (possibly expanded) plant_items. No-op without a boundary or for an unknown
    density. The extra is distributed round-robin **weighted by habit**
    (V2.20): herbaceous species expand 4× as fast as trees and 2× as fast as
    shrubs, so density fills the lot with the matrix/drift ground layer that
    carries a naturalistic design — equal expansion used to hand a 3,000 m²
    lot as many willows as wildflowers.

    ``already`` is the plants the design has committed elsewhere (a meadow
    mix, community pockets), subtracted so the whole design lands near the
    target rather than the individual drifts alone (V2.85).

    ``aim`` (V3.80) is the plants the whole plan aims at, worked out from the
    cover it is planned to (``plan_layers.plants_for_cover``); without it the
    lot's capacity, as before. With ``grass_share`` (a pollinator plan, where
    grasses were let in as a minority) grasses take at most that share of it,
    ``grass_already`` of them in the meadow; with ``tall_share`` (a composed
    plan, V3.88) the tall plants likewise, ``tall_already`` in the meadow."""
    frac = _DENSITY_FRACTION.get((density or "").lower())
    if not frac or not plant_items or not boundary:
        return plant_items
    if aim is not None:
        whole = min(int(aim), _density_ceiling(frac))
    else:
        whole = min(int(_planting_capacity(boundary, keepout) * frac),
                    _density_ceiling(frac))
    target = whole - max(0, already)
    target = max(len(plant_items), target)
    current = sum(it[1] for it in plant_items)
    if current >= target:
        return plant_items
    items = [list(it) if not isinstance(it, list) else it[:]
             for it in plant_items]
    # Normalise to 3 elements (plant_id, qty, layout).
    items = [[it[0], it[1], (it[2] if len(it) > 2 else "")] for it in items]
    weights, woody, grass, tall = [], [], [], []
    from src.bed_composition import is_tall
    from src.plan_layers import GRASS_TYPES
    for it in items:
        try:
            from src.db.plants import get_plant
            row = get_plant(it[0]) or {}
        except Exception:  # noqa: BLE001
            row = {}
        ptype = row.get("plant_type", "")
        weights.append(_habit_weight(ptype))
        woody.append(ptype in _WOODY_TYPES)
        grass.append(ptype in GRASS_TYPES)
        tall.append(tall_share is not None and is_tall(row))
    # Grasses a minority in a pollinator plan (V3.80): at most a fifth of the
    # plan, the meadow's included.
    grass_room = (grass_share * whole - grass_already
                  if grass_share is not None else float("inf"))
    # Tall plants a minority in a composed plan (V3.88), the meadow's included.
    tall_room = (tall_share * whole - tall_already
                 if tall_share is not None else float("inf"))
    if aim is not None:
        # Each kind starts at a drift (V3.80): three of a herbaceous kind, one
        # of a woody one, when the target holds them all; a grass only while
        # the grasses have room.
        # In the kinds' order while the target lasts: the trim
        # (`_fewer_kinds`) leaves room for all of them, and a plan short of
        # it gives its best kinds their drifts first.
        from src.plan_layers import MIN_DRIFT
        left, room = target - sum(it[1] for it in items), grass_room
        troom = tall_room
        for it, w, g, t in zip(items, woody, grass, tall):
            if w:
                continue
            f = MIN_DRIFT if not g else int(max(1, min(MIN_DRIFT, room)))
            f = f if not t else int(max(1, min(f, troom)))
            more = max(0, min(f - it[1], left))
            it[1] += more
            left -= more
            room -= it[1] if g else 0
            troom -= it[1] if t else 0
    grass_used = sum(it[1] for it, g in zip(items, grass) if g)
    tall_used = sum(it[1] for it, t in zip(items, tall) if t)
    # Woody plants share a footprint budget (V2.85, F155). Weighting alone let
    # the density pass hand a 216 m^2 yard ten chokecherries, eleven
    # saskatoons and seventeen honeysuckle vines once the meadow had taken the
    # wildflowers, and those drifts then claimed every anchor so the meadow and
    # all three communities were dropped. Each woody plant costs its mature
    # footprint (spacing squared); the herbaceous layer takes the rest.
    # Of the ground the plan may plant (V3.28, PY-2): measured against the
    # whole outline, a lawn kept over 60% of a yard gave its 40% four willows.
    area = area_m2 or _boundary_area_m2(boundary)
    budget = _WOODY_SHARE * area if area else None
    foot = [(_plant_spacing_m(it[0]) ** 2) if w else 0.0
            for it, w in zip(items, woody)]
    used = sum(f * it[1] for f, it in zip(foot, items))
    sequence = [i for i, w in enumerate(weights) for _ in range(w)]
    # And no one species becomes the design: a quarter of the fill at most,
    # once there are enough species to share it. A spec that names one plant
    # asked for one plant.
    share_cap = (max(_DRIFT_MAX_DEFAULT, int(0.25 * target))
                 if len(items) >= 4 else target)
    if aim is not None and len(items) >= 4:
        # Twice a kind's fair share at most (V3.80): with twenty kinds a
        # quarter of the plan was five times a fair share.
        share_cap = max(_DRIFT_MAX_DEFAULT,
                        int(math.ceil(2.0 * target / len(items))))
    full = set()
    if aim is not None:
        # The woody kinds come sized (V3.80, plan_layers.woody_counts).
        full = {k for k, w in enumerate(woody) if w}
    i = 0
    while sum(it[1] for it in items) < target:
        k = sequence[i % len(sequence)]
        i += 1
        if k in full:
            if len(full) == len(items):
                break
            continue
        if budget is not None and woody[k] and used + foot[k] > budget:
            full.add(k)
            continue
        if items[k][1] >= share_cap:
            full.add(k)
            continue
        if grass[k] and grass_used + 1 > grass_room:
            full.add(k)
            continue
        if tall[k] and tall_used + 1 > tall_room:
            full.add(k)
            continue
        items[k][1] += 1
        used += foot[k]
        grass_used += 1 if grass[k] else 0
        tall_used += 1 if tall[k] else 0
        if i > target * 4:   # safety valve
            break
    return [tuple(it) for it in items]


def _plant_spacing_m(plant_id: int, default: float = _SPACING_M) -> float:
    """Healthy centre-to-centre spacing for a species — its mature canopy (or
    spacing) from the catalogue, floored so groups never pack absurdly tight."""
    try:
        from src.db.plants import get_plant
        row = get_plant(plant_id) or {}
        s = (row.get("mature_canopy_m") or row.get("spacing_meters")
             or row.get("spacing_m"))
        if s:
            return max(0.5, float(s))
    except Exception:  # noqa: BLE001
        pass
    return default


# Ecological massing (V2.20): a species repeats as several modest drifts
# distributed through the design — the Rainer/West "masses repeated in
# rhythm" pattern (P2, grown-not-designed) — rather than pooling its whole
# quantity in one blob at a single anchor. Per-drift member caps by habit:
# trees read as individuals or small groves, shrubs as clumps, herbaceous
# plants as drifts.
_DRIFT_MAX: dict = {"tree": 3, "shrub": 6}
_DRIFT_MAX_DEFAULT = 9


def _split_into_drifts(plant_items, composed: bool = False) -> list:
    """Split each ``(plant_id, qty, layout?)`` item into repeated groups of at
    most the habit's per-drift cap, so a species distributes across the space
    (farthest-point anchoring then pushes the repeats apart, and the rhythm
    aesthetic term rewards the recurrence). Item order is preserved — the
    stable layer sort in ``_place_within_boundary`` runs after this.

    ``composed`` (V3.88): sized by what the plant does in a bed
    (``bed_composition.drift_sizes``: a tall plant in threes, a middle one in
    fives to sevens, a low one in bands of up to twelve), as even as they
    divide. A tree keeps its own cap."""
    from src.db.plants import get_plant
    from src import bed_composition
    out: list = []
    for item in plant_items:
        pid, qty = item[0], max(1, int(item[1] or 1))
        group_layout = item[2] if len(item) > 2 else ""
        try:
            row = get_plant(pid) or {}
        except Exception:  # noqa: BLE001
            row = {}
        ptype = row.get("plant_type", "")
        if composed and ptype != "tree":
            out += [(pid, n, group_layout)
                    for n in bed_composition.drift_sizes(qty, row)]
            continue
        cap = _DRIFT_MAX.get(ptype, _DRIFT_MAX_DEFAULT)
        while qty > 0:
            take = min(qty, cap)
            out.append((pid, take, group_layout))
            qty -= take
    return out


def _place_within_boundary(project, plant_items, community_groups,
                           structure_items, boundary,
                           center: tuple[float, float],
                           elev: Optional[dict] = None,
                           zones: Optional[dict] = None,
                           plant_zone_for=None,
                           structure_zone_for=None,
                           keepout=None,
                           cell_env_map: Optional[dict] = None,
                           fill_regions=None,
                           community_mixes: Optional[list] = None,
                           plant_mixes: Optional[list] = None,
                           variant: int = 0,
                           units_first: bool = False,
                           composer=None) -> None:
    """Place plants (in their requested LAYOUT pattern), communities and
    structures so everything lands inside the boundary, avoids keep-out zones
    (existing trees/buildings/water structures), and spreads to use the space.

    V1.51: Plants are placed in ecological layer order (trees first,
    groundcover last) using scored cell selection when terrain data is
    available — continuous shade, moisture, slope, and edge-preference scores
    replace the coarse four-bucket zone system for anchor selection.  A
    drip-line bonus attracts understory plants to the productive zone around
    newly placed canopy trees.  Companion proximity warnings are appended to
    ``generation_warnings`` after placement.  Falls back to the V1.50
    zone-routing positioner when terrain data is absent."""
    from src.db.polycultures import (
        get_polyculture_by_id, community_natural_radius,
    )
    from src import layout as _layout
    from src.exclusion import is_clear
    from src.db.plants import get_plant, get_plant_uses

    keepout = keepout or []

    # Build the anchor pool: zoned (clipped to boundary) or flat — and drop any
    # anchor that sits inside a keep-out circle so we never seed a group there.
    zpos = None
    if elev and zones:
        try:
            from src import zoning
            zpos = zoning.zone_positions(elev, zones, boundary)
        except Exception:  # noqa: BLE001
            zpos = None
    from src.plan_variant import grid_phase, seed_offset
    phase, seed0 = grid_phase(variant), seed_offset(variant)
    spacing = _anchor_spacing_m(boundary, fill_regions)
    if units_first:
        # As many anchors as the plan has groups to seat, twice over (V3.80):
        # a plan of twenty kinds is forty-odd drifts and pockets, and the 2.5 m
        # grid of an open 150 m² yard held 24, so most drifts were never
        # placed and the fill made up their cover with four kinds.
        groups = (len(_split_into_drifts(plant_items, composer is not None))
                  + sum(int(g.get("count") or 1) if isinstance(g, dict) else 1
                        for g in community_groups or [])
                  + sum(int(m.get("count") or 1)
                        for m in community_mixes or [])
                  + len(plant_mixes or []))
        area = _boundary_area_m2(boundary)
        if fill_regions:
            beds = sum(_boundary_area_m2([(p[1], p[0]) for p in r])
                       for r in fill_regions if r and len(r) >= 3)
            area = beds if 0 < beds < area else area
        if area > 0 and groups:
            spacing = max(_MIN_BED_ANCHOR_SPACING_M,
                          min(spacing, math.sqrt(area / (2.0 * groups))))
    grid = positions_in_boundary(boundary, 10_000, center, spacing, phase)
    flat = ([p for p in grid if is_clear(p[0], p[1], keepout)]
            if keepout else grid)
    # Keep-out over much of the yard (a patio, a lawn kept as lawn) left as
    # few anchors as a small bed, and the first shrubs reserved them all
    # (V3.28, PY-4): the grid is laid again, as fine as the ground left needs.
    if grid and len(flat) < 0.75 * len(grid) and not fill_regions:
        left = _boundary_area_m2(boundary) * len(flat) / len(grid)
        finer = max(_MIN_BED_ANCHOR_SPACING_M,
                    math.sqrt(max(left, 1.0) / _SMALL_LOT_ANCHORS))
        if finer < spacing:
            flat = [p for p in positions_in_boundary(boundary, 10_000,
                                                     center, finer, phase)
                    if is_clear(p[0], p[1], keepout)]
    if keepout:
        if zpos:
            zpos = {z: [p for p in pts if is_clear(p[0], p[1], keepout)]
                    for z, pts in zpos.items()}
    # Steer planting INTO drawn restoration / lawn-conversion zones when any are
    # present (F5): restrict the anchor pool to cells inside those rings. Guarded
    # so a tiny/empty zone set never starves placement — fall back to the whole
    # boundary if the restriction leaves nothing.
    inside_fill = None
    if fill_regions:
        from src.geometry import point_in_ring

        def _in_fill(la, ln):
            return any(point_in_ring(la, ln, r) for r in fill_regions)

        ff = [p for p in flat if _in_fill(p[0], p[1])]
        if ff:
            flat = ff
            # And every member, not only the anchor (V3.28, PY-2): a drift
            # around an anchor near the bed's edge spilled onto the lawn.
            inside_fill = _in_fill
            if zpos:
                zpos = {z: [p for p in pts if _in_fill(p[0], p[1])]
                        for z, pts in zpos.items()}

    # V3.88 (F301): with a composer every kind is scored by where it
    # belongs in its bed, at the plan's own group spacing.
    positioner = ScoredPositioner(cell_env_map, zpos, flat, elev=elev,
                                  composer=composer, group_spacing_m=spacing)

    def _clip_keepout(positions, half_canopy_m=0.0):
        """Keep only positions inside the boundary (and the drawn beds, when
        the plan is steered into them) AND clear of keep-out."""
        out = []
        for la, ln in positions:
            if boundary and not _inside_boundary(boundary, la, ln):
                continue
            if inside_fill is not None and not inside_fill(la, ln):
                continue
            if not is_clear(la, ln, keepout, half_canopy_m):
                continue
            out.append((la, ln))
        return out

    def _crowded(spacing):
        """``(lat, lng) -> bool``: a spot on top of a plant already placed, in
        a composed plan (V3.88): nearer than ``CROWD`` of the two plants'
        spacings. Drifts laid over each other were the plan's confetti, and
        a quarter more plants for the same cover."""
        from src.bed_composition import CROWD
        cell = 2.0
        buckets: dict = {}
        cos_a = math.cos(math.radians(center[0])) or 1e-9
        for p in project.placed_plants:
            x = p["lng"] * 111320.0 * cos_a
            y = p["lat"] * 111320.0
            buckets.setdefault((math.floor(x / cell), math.floor(y / cell)),
                               []).append((x, y, _plant_spacing_m(
                                   p.get("plant_id"))))

        def crowded(la, ln):
            x, y = ln * 111320.0 * cos_a, la * 111320.0
            bx, by = math.floor(x / cell), math.floor(y / cell)
            return any(math.hypot(px - x, py - y) < CROWD * (spacing + ps) / 2
                       for i in (-1, 0, 1) for j in (-1, 0, 1)
                       for px, py, ps in buckets.get((bx + i, by + j), ()))
        return crowded

    def _laid_out_clear(layout_name, anchor, qty, spacing, seed,
                        bearing=None, aspect=None, crowded=None):
        """The pattern's positions inside the boundary and clear of keep-out.

        A member keep-out would have taken (a drawn path, a patio, a building)
        moves to the same pattern's next free place beside it, nearest the
        anchor first, rather than being lost (V3.18, PY-3): a 1 m path through
        a drift had cost it a third of its plants. One the boundary cuts off
        is dropped as before, so a design with nothing drawn is unchanged.
        ``crowded`` (V3.88) leaves out a member on a plant already placed,
        so a drift is laid beside the drifts before it, not over them."""
        laid = _layout.positions_for_layout(
            layout_name, anchor[0], anchor[1], qty, spacing, seed=seed,
            bearing_deg=bearing, aspect=aspect)
        kept = _clip_keepout(laid, half_canopy_m=spacing / 2.0)
        if not keepout:
            return _uncrowded(kept, crowded, spacing, anchor)
        inside = [p for p in laid
                  if not boundary or _inside_boundary(boundary, p[0], p[1])]
        lost = len(inside) - len(kept)
        if lost <= 0:
            return _uncrowded(kept, crowded, spacing, anchor)
        cos_a = math.cos(math.radians(anchor[0])) or 1e-9

        def _m(p, q):
            return math.hypot((p[1] - q[1]) * 111320.0 * cos_a,
                              (p[0] - q[0]) * 111320.0)

        wider = _clip_keepout(_layout.positions_for_layout(
            layout_name, anchor[0], anchor[1], qty * 3 + lost, spacing,
            seed=seed, bearing_deg=bearing, aspect=aspect),
            half_canopy_m=spacing / 2.0)
        for p in sorted(wider, key=lambda q: _m(q, anchor)):
            if lost <= 0:
                break
            if all(_m(p, q) >= spacing * 0.5 for q in kept):
                kept.append(p)
                lost -= 1
        return _uncrowded(kept, crowded, spacing, anchor)

    def _uncrowded(kept, crowded, spacing, anchor):
        """``kept`` with each member on top of a plant already placed moved
        to its own drift's edge (V3.88): beside a member kept, where there is
        room (``_bud``). Moved to the pattern's next free place, members had
        landed across the yard and broken the drift in pieces; left out, they
        had left lone plants. One with no room beside its drift is left out,
        and the fill grows the drift later (``open_ground.grow_spot``)."""
        if crowded is None:
            return kept
        out = [p for p in kept if not crowded(*p)]
        short = len(kept) - len(out)
        if (short and not out and not crowded(*anchor)
                and _clip_keepout([anchor], half_canopy_m=spacing / 2.0)):
            out, short = [anchor], short - 1
        return out + _bud(out, short, spacing, crowded)

    def _bud(members, n, spacing, crowded):
        """Up to ``n`` spots a spacing out from ``members``, clear of every
        plant placed, of keep-out and of each other, nearest the drift's
        middle first, so the drift stays one patch."""
        if n <= 0 or not members:
            return []
        cos_a = math.cos(math.radians(members[0][0])) or 1e-9

        def _m(p, q):
            return math.hypot((p[1] - q[1]) * 111320.0 * cos_a,
                              (p[0] - q[0]) * 111320.0)

        mid = (sum(p[0] for p in members) / len(members),
               sum(p[1] for p in members) / len(members))
        cands = []
        for la, ln in members:
            for k in range(12):
                a = math.radians(30.0 * k)
                for r in (1.0, 1.25, 1.5):
                    cands.append((la + r * spacing * math.sin(a) / 111320.0,
                                  ln + r * spacing * math.cos(a)
                                  / (111320.0 * cos_a)))
        out, taken = [], list(members)
        for p in sorted(cands, key=lambda q: _m(q, mid)):
            if len(out) >= n:
                break
            if (crowded(*p) or any(_m(p, q) < 0.9 * spacing for q in taken)
                    or not _clip_keepout([p], half_canopy_m=spacing / 2.0)):
                continue
            out.append(p)
            taken.append(p)
        return out

    # V2.90 (F181): each tree and shrub placed below becomes a host, and each
    # vine is seated at the foot of one (src/vine_seating.py).
    from src.vine_habit import holds_vines
    from src.vine_seating import VineSeats, crown_m_of
    seats = VineSeats(lambda la, ln: bool(_clip_keepout([(la, ln)])))

    def _plant_groups() -> None:
        # ── Plant groups: layer-ordered, ecologically scored ───────────────────
        # Sort by ecological layer so canopy trees anchor first and subsequent
        # groups fill around them (stable sort preserves LLM order within layers).
        def _layer_rank(item):
            try:
                row = get_plant(item[0]) or {}
                return _LAYER_ORDER.get(row.get("plant_type", ""), 7)
            except Exception:  # noqa: BLE001
                return 7

        plant_items_sorted = sorted(
            _split_into_drifts(plant_items, composer is not None),
            key=_layer_rank)

        for group_i, item in enumerate(plant_items_sorted):
            plant_id, qty = item[0], item[1]
            group_layout = item[2] if len(item) > 2 else ""
            zone = None
            if plant_zone_for is not None:
                try:
                    zone = plant_zone_for(plant_id)
                except Exception:  # noqa: BLE001
                    zone = None

            # Fetch plant row once; embed use tags so scorer can read them without
            # an extra DB call per cell.
            plant_row = get_plant(plant_id) or {}
            try:
                plant_row["_uses"] = set(get_plant_uses(plant_id))
            except Exception:  # noqa: BLE001
                plant_row["_uses"] = set()
            plant_type = plant_row.get("plant_type", "")

            # A vine goes at the foot of a tree or shrub while one has room (the
            # owner's rule, V2.89). Whatever cannot be seated is placed as before,
            # and the design notes say it has nothing to climb (option c).
            if plant_type == "vine" and seats.hosts:
                placed = [(p["lat"], p["lng"]) for p in project.placed_plants]
                seated = []
                for _ in range(qty):
                    spot = seats.seat(placed + seated)
                    if spot is None:
                        break
                    seated.append(spot)
                for la, ln in seated:
                    project.place_plant(plant_id, la, ln, quantity=1)
                why_here.stamp(project, len(seated), [why_here.VINE_SEAT])
                qty -= len(seated)
                if qty <= 0:
                    continue

            # A composed drift is anchored where it has room (V3.88): the
            # radius of a disc as big as the drift, plus half a plant.
            room_m = (_plant_spacing_m(plant_id) * (math.sqrt(qty / math.pi)
                                                    * 1.12 + 0.5)
                      if composer is not None else None)
            # A composed drift is not anchored in front of its depth in the
            # bed (V3.88): in a small bed the back is soon taken, and tall
            # kinds landed at the front. Where nothing else is left a shrub
            # goes where it can (the woody plants are counted to the cover);
            # a flower or grass drift is left out, and the fill grows the
            # kinds that have room.
            accept = None
            if composer is not None and composer.target(plant_row) is not None:
                accept = (lambda c, r=plant_row:
                          not composer.forward(r, c[0], c[1]))
            anchor = positioner.take_best(plant_row, zone, accept=accept,
                                          room_m=room_m)
            # The cells held back near the drifts placed come back where
            # this drift's plants would not be on top of one (V3.88).
            if anchor is None and accept is not None:
                on = _crowded(_plant_spacing_m(plant_id))
                if positioner.reopen(lambda c, on=on: not on(c[0], c[1]),
                                     [(p["lat"], p["lng"])
                                      for p in project.placed_plants]):
                    anchor = positioner.take_best(plant_row, zone,
                                                  accept=accept,
                                                  room_m=room_m)
            if anchor is None and accept is not None:
                if plant_type != "shrub":
                    continue
                anchor = positioner.take_best(plant_row, zone, room_m=room_m)
            if anchor is None:
                break
            positioner.note_anchor(anchor, plant_row)
            if not group_layout:
                group_layout = _layout.default_layout_for(
                    plant_row.get("plant_type", ""))
            spacing = _plant_spacing_m(plant_id)
            # A composed drift runs along its bed, as a band, a drift or a
            # clump by what the plant does there (V3.88, F301).
            aspect = bearing = None
            if composer is not None:
                group_layout, aspect = composer.layout_for(plant_row,
                                                           group_layout)
                bearing = composer.drift_bearing(plant_row, anchor[0],
                                                 anchor[1],
                                                 seed=seed0 + group_i)
            # Per-group seed: repeated drifts of one species get different
            # jitter/bearings instead of identical stamps (still deterministic).
            # A composed drift is laid beside the drifts before it, never
            # over them (V3.88); a tree or a shrub is placed as before, and
            # what was planted first is the layer under it.
            # A member in front of its depth moves to the drift's edge too:
            # in a bed 3 m deep a drift anchored behind it reached its front.
            crowd = None
            if composer is not None and composer.target(plant_row) is not None:
                on_plant = (_crowded(spacing) if plant_type != "shrub"
                            else (lambda _la, _ln: False))
                crowd = (lambda la, ln, r=plant_row, on=on_plant:
                         on(la, ln) or composer.forward(r, la, ln))
            positions = _laid_out_clear(
                group_layout, anchor, qty, spacing, seed=seed0 + group_i,
                bearing=bearing, aspect=aspect, crowded=crowd)
            if not positions and crowd is not None and plant_type != "shrub":
                continue      # every spot on a plant placed (V3.88): no drift
            if not positions:
                # The pattern fell outside / onto keep-out — fall back to the anchor.
                positions = [anchor]
            for la, ln in positions:
                project.place_plant(plant_id, la, ln, quantity=1)
            why = (getattr(positioner, "last_why", None)
                   if getattr(positioner, "_env_map", None) is not None
                   else [NO_SITE_DATA_WHY])
            where = (composer.why(plant_row, anchor[0], anchor[1])
                     if composer is not None else None)
            why_here.stamp(project, len(positions),
                           [where] + list(why or []) if where else why)
            # Reserve the group's footprint so later groups don't reuse those cells.
            positioner.reserve_near(positions, spacing)
            if holds_vines(plant_row):             # a tree or shrub with a crown
                crown = crown_m_of(plant_row)
                for la, ln in positions:
                    seats.add_host(la, ln, plant_type, crown)

            # After placing a canopy tree, attract understory plants to the
            # drip-line ring; clear the bonus once a non-tree group has used it.
            height = plant_row.get("mature_height_meters") or 0
            is_canopy = plant_type == "tree" and (height or 0) >= 4.0
            if is_canopy:
                canopy_r = plant_row.get("mature_canopy_m") or spacing
                _apply_dripline_bonus(positioner, positions,
                                      float(canopy_r), spacing)
            elif positioner._bonus_cells:
                positioner.clear_bonus()

    def _footprint_clear(r: float, sight=None):
        """``cell -> bool``: a footprint of radius ``r`` there is inside the
        outline, clear of keep-out and, when the plan is steered into drawn
        beds, inside them (V3.80: placed first, a community spilled past a
        raised bed's edge); with ``sight``, a community seated there keeps
        the drawn paths' sight line (V3.89)."""
        def clear(cell):
            if not (community_fits(boundary, cell, r)
                    and is_clear(cell[0], cell[1], keepout, r)):
                return False
            if sight is not None and not sight(cell):
                return False
            if inside_fill is None:
                return True
            dlat = r / 111320.0
            dlng = r / (111320.0 * (math.cos(math.radians(cell[0])) or 1e-9))
            return all(inside_fill(cell[0] + dlat * math.sin(a),
                                   cell[1] + dlng * math.cos(a))
                       for a in [k * math.pi / 4 for k in range(8)])
        return clear

    def _plant_mixes() -> None:
        # ── Plant mixes: several species interleaved through ONE stand ─────────
        # The generator's equivalent of the panel's "Place Mix": one pattern of
        # positions, one species per position by weight ratio — the same
        # assign_species("even_split") the manual pattern handler uses, so the
        # generated stand rotates species exactly like a hand-placed one.
        from src.polyculture import assign_species, resolve_spacing
        for mix_i, mix in enumerate(plant_mixes or []):
            members = mix.get("members") or []
            if not members:
                continue
            species_items = [{
                "id": pid,
                "weight": w,
                "spacing_m": _plant_spacing_m(pid),
            } for pid, w in members]
            # "max" mirrors the manual mix default: centre-to-centre spacing wide
            # enough that no member's canopy overlaps its neighbour.
            spacing = resolve_spacing(species_items, "max")
            first_row = get_plant(members[0][0]) or {}
            if composer is not None:
                # A composed plan seats a stand where its tallest member
                # belongs (V3.88, F301): scored for its grass, a meadow of
                # 1.8 m asters through 30 cm grama stood at a bed's front.
                from src.bed_composition import height_of
                tall = max((get_plant(pid) or {} for pid, _ in members),
                           key=height_of)
                if composer.target(tall) is not None:
                    first_row = tall
            lead = first_row.get("id", members[0][0])
            zone = None
            if plant_zone_for is not None:
                try:
                    zone = plant_zone_for(lead)
                except Exception:  # noqa: BLE001
                    zone = None
            qty = int(mix.get("quantity") or 1)
            room = _footprint_clear(spacing * math.sqrt(qty / math.pi)) \
                if units_first else None
            # The stand's own footprint clear (V3.80), as a community's:
            # anchored by farthest-point sampling it sat at the yard's
            # edge, and the outline clipped 48 plants to 15.
            anchor = (positioner.take_best(first_row, zone, accept=room)
                      or (positioner.take_best(first_row, zone)
                          if room else None))
            if anchor is None:
                break
            positioner.note_anchor(anchor, first_row)
            layout_name = mix.get("layout") or _layout.DRIFT
            bearing = (composer.drift_bearing(first_row, anchor[0], anchor[1],
                                              seed=seed0 + 1000 + mix_i)
                       if composer is not None else None)
            positions = _laid_out_clear(layout_name, anchor, qty, spacing,
                                        seed=seed0 + 1000 + mix_i,
                                        bearing=bearing)
            if not positions:
                positions = [anchor]
            # The stand's ground was scored for its first member (F19): its own
            # reasons are about it, and the others say whose ground it is.
            reasons = ((getattr(positioner, "last_why", None) or [])
                       if getattr(positioner, "_env_map", None) is not None
                       else [NO_SITE_DATA_WHY])
            first = first_row.get("common_name") or "its first plant"
            whys = []
            picks = assign_species(positions, species_items, "even_split")
            if composer is not None:
                picks = _graded(positions, picks, seed0 + 1000 + mix_i)
                positions, picks = _seen_over(positions, picks)
            for (la, ln), pick in zip(positions, picks):
                project.place_plant(pick["id"], la, ln, quantity=1)
                own = pick["id"] == lead or reasons == [NO_SITE_DATA_WHY]
                whys.append([why_here.MIX] + reasons if own
                            else [why_here.MIX_OTHER.format(first=first)])
            why_here.stamp_each(project, whys)
            positioner.reserve_near(positions, spacing)

    def _graded(positions, picks, seed):
        """A composed plan grades a mixed stand too (V3.88): its lowest plants
        on the side it is seen from, its tallest behind, mingling where they
        meet (a stand's own depth, give or take ``MINGLE``)."""
        import random as _random
        from src.bed_composition import MINGLE, height_of
        rng = _random.Random(seed)

        def depth(i):
            d = composer.depth(*positions[i])
            return (0.5 if d is None else d) + rng.uniform(-MINGLE, MINGLE)
        order = sorted(range(len(positions)), key=depth)
        low_first = sorted(picks, key=lambda p: height_of(
            get_plant(p["id"]) or {}))
        out = list(picks)
        for i, pick in zip(order, low_first):
            out[i] = pick
        return out

    def _seen_over(positions, picks):
        """A mixed stand keeps the sight line from a drawn path, patio, deck
        or lawn (V3.89, F304): a member taller than the line where it stands
        trades places with one that fits there, else is left out, and the
        fill plants the gap low. Nothing changes with no viewpoint drawn."""
        if composer.views is None:
            return positions, picks
        rows = [get_plant(p["id"]) or {} for p in picks]
        at = list(range(len(positions)))

        def blocks(i, k):
            return composer.blocks_view(rows[k], *positions[i])
        for i in range(len(positions)):
            if not blocks(i, at[i]):
                continue
            for j in range(len(positions)):
                if j != i and not blocks(i, at[j]) and not blocks(j, at[i]):
                    at[i], at[j] = at[j], at[i]
                    break
        keep = [i for i in range(len(positions)) if not blocks(i, at[i])]
        return [positions[i] for i in keep], [picks[at[i]] for i in keep]

    def _communities() -> int:
        # ── Communities: only where the whole footprint fits + clears keep-out ──
        from src.polyculture import assign_species
        skipped = 0

        def _community_radius(cid: int) -> float:
            try:
                return community_natural_radius(get_polyculture_by_id(cid))
            except Exception:  # noqa: BLE001
                return 1.0

        def _place_community_at(cid: int, anchor, radius: float) -> bool:
            """One community instance at ``anchor`` if its footprint fits the
            boundary and clears keep-out; reserves the footprint on success."""
            sight = _community_sight(composer, cid)
            if (community_fits(boundary, anchor, radius)
                    and is_clear(anchor[0], anchor[1], keepout, radius)
                    and (sight is None or sight(anchor))):
                before = why_here.feature_count(project)
                project.place_polyculture(cid, anchor[0], anchor[1])
                name = (get_polyculture_by_id(cid) or {}).get("name") or "a"
                why_here.stamp(project, why_here.feature_count(project) - before,
                               [why_here.COMMUNITY.format(name=name)])
                positioner.note_anchor(anchor, {})
                # Its own ground and a margin when the communities go first
                # (V3.80): twice the radius took the drifts' anchors.
                positioner.reserve_near([anchor],
                                        radius * (1.25 if units_first else 2))
                return True
            return False

        def _community_anchors(count: int, layout_name: str, spacing: float,
                               seed: int, radius: float = 0.0,
                               cid: Optional[int] = None) -> list:
            """``count`` candidate anchors: a pattern around the best free cell
            when a layout was requested, else independently spread best cells.
            Always at least one take_best anchor; pattern positions that fall
            outside/onto keep-out are topped up with spread anchors."""
            # The best cell its whole footprint clears (V3.80), not only the
            # best cell: in a bed that was usually by a path, and the pocket
            # was skipped.
            clear = _footprint_clear(radius, _community_sight(composer, cid))
            first = positioner.take_best({}, None,
                                         accept=clear if radius else None)
            if first is None:
                return []
            anchors: list = []
            if layout_name and count > 1:
                candidates = _layout.positions_for_layout(
                    layout_name, first[0], first[1], count, spacing, seed=seed)
                anchors = _clip_keepout(candidates)[:count]
            if not anchors:
                anchors = [first]
            while len(anchors) < count:
                extra = positioner.take_best({}, None,
                                             accept=clear if radius else None)
                if extra is None:
                    break
                anchors.append(extra)
            return anchors

        for group_i, group in enumerate(community_groups or []):
            cid = group["id"] if isinstance(group, dict) else group
            count = int(group.get("count") or 1) if isinstance(group, dict) else 1
            layout_name = (group.get("layout") or "") if isinstance(group, dict) \
                else ""
            radius = _community_radius(cid)
            anchors = _community_anchors(count, layout_name,
                                         spacing=max(radius * 2.0, 4.0),
                                         seed=seed0 + 2000 + group_i,
                                         radius=radius if units_first else 0,
                                         cid=cid)
            if not anchors:
                break
            placed = sum(1 for a in anchors if _place_community_at(cid, a, radius))
            skipped += count - placed

        # ── Community mixes: N pockets, each one community picked by ratio ─────
        # Mirrors the Communities tab's "mix as pattern": the same
        # assign_species("even_split") the manual handler uses decides which
        # community each pocket becomes, so a 2:1 mix over six pockets is
        # exactly four of one and two of the other.
        for mix_i, mix in enumerate(community_mixes or []):
            members = mix.get("members") or []
            if not members:
                continue
            radii = {cid: _community_radius(cid) for cid, _ in members}
            spacing = max(max(radii.values()) * 2.0, 4.0)
            anchors = _community_anchors(int(mix.get("count") or len(members)),
                                         mix.get("layout") or "",
                                         spacing, seed=seed0 + 3000 + mix_i,
                                         radius=(max(radii.values())
                                                 if units_first else 0))
            if not anchors:
                break
            items = [{"id": cid, "weight": w} for cid, w in members]
            for anchor, pick in zip(anchors,
                                    assign_species(anchors, items, "even_split")):
                cid = int(pick["id"])
                if not _place_community_at(cid, anchor, radii[cid]):
                    skipped += 1

        return skipped

    # V3.80: the offline plan places its largest units first, the
    # communities and then the meadow, so a community finds a patch of
    # bed clear, and the drifts fill round them. Placed last, after the
    # drifts had the anchors, a community rarely fitted a bed.
    if units_first:
        skipped_comms = _communities()
        _plant_mixes()
        _plant_groups()
    else:
        _plant_groups()
        _plant_mixes()
        skipped_comms = _communities()

    # ── Structures: route to preferred zone (water → wet/low) ──────────────
    for struct_id in structure_items:
        zone = None
        if structure_zone_for is not None:
            try:
                zone = structure_zone_for(struct_id)
            except Exception:  # noqa: BLE001
                zone = None
        anchor = positioner.take_best({}, zone)
        if anchor is None:
            break
        project.place_structure(struct_id, anchor[0], anchor[1])

    if skipped_comms:
        _add_warning(project,
                     f"Skipped {skipped_comms} plant communit"
                     + ("ies" if skipped_comms != 1 else "y")
                     + " that did not fit inside the boundary or clear an "
                     "existing feature.", "communities_skipped")

    # ── Companion proximity check (post-placement warnings only) ───────────
    try:
        from src.placement_score import build_companion_graph, check_companion_spacing
        placed = project.placed_plants
        unique_ids = list({p.get("plant_id") for p in placed
                           if p.get("plant_id") is not None})
        if len(unique_ids) > 1:
            graph = build_companion_graph(unique_ids)
            for w in check_companion_spacing(placed, graph):
                _add_warning(project, w, "companion")
    except Exception:  # noqa: BLE001 — companion checking is best-effort
        pass


# ── Goal feedback + offline fallback ─────────────────────────────────────────

_OFFLINE_PLANT_CAP = 7  # how many individual plants the no-LLM path places

# Habit buckets for the offline pick, in round-robin priority order: the
# herbaceous matrix carries a naturalistic design, but one pass across all
# buckets first guarantees vertical layers (a habitat-score component and
# basic ecological structure) before forbs/grasses fill the remaining slots.
_OFFLINE_BUCKETS: tuple = (
    ("wildflower", "herb"),
    ("grass", "sedge", "rush"),
    ("shrub",),
    ("tree",),
    ("groundcover", "vine", "fern"),
)


def _priority(site=None):
    """``row -> (band, -Impact, -stock)``, smaller first: the plant list's
    Best picks first (``src.plant_priority``, PR-6, V3.26), with the pin's
    region's list leading when the pin is in one."""
    from src import plant_priority as pp, region
    r = region.at(*site[:2]) if site else None
    place = r.key if r else ""
    records = pp._shared_records()

    def key(row: dict) -> tuple:
        a = pp.assess(row, records, place=place)
        return (pp.BANDS.index(a.band) if place else 0, -a.impact, -a.tie)
    return key


def _rank_offline_plants(plants: list, site=None, variant: int = 0) -> list:
    """Order offline candidates by ecological value for a site whose moisture
    is unknown: keystone / larval-host / pollinator / bird-food species first,
    wetland and aquatic specialists last (P9 — with no site moisture data,
    don't gamble the design on a bog), then round-robin across habit buckets
    so the capped pick spans vertical layers instead of taking the first N
    alphabetical catalogue rows. Deterministic: ties keep catalogue order.

    With a ``site`` (``(lat, lng)``), plants recorded near it come first within
    each habit bucket, ahead of ecological value (V2.85, F154): a keystone
    species nobody has recorded within a hundred kilometres is a worse
    suggestion for this yard than a good one somebody has. A ranking, never a
    filter -- see `src.site_fit` for why an empty grid square is not an
    absence.

    Since V3.14 a plant rarely sold at all waits with the wetland specialists,
    and the easier to buy ranks higher among equals (``sourcing.ease``): the
    owner asked for "less focus on including all plants and more focus on
    getting the most useful and available plants into the designs".

    Since V3.26 (PR-6) the order inside each bucket is the plant list's own,
    ``src.plant_priority``: the pin's region's list first, then Impact, then
    a plant on a local seller's list. Moist and hard-to-find plants still wait
    for the second round."""
    from src.site_fit import locality_rank
    from src.sourcing import hard_to_find
    from src.plan_variant import rotate_runs
    priority = _priority(site)

    def near(p: dict) -> int:
        if not site:
            return 0
        return locality_rank(p.get("scientific_name") or "", site[0], site[1])
    def value(p: dict) -> int:
        uses = p.get("permaculture_uses") or ""
        v = 0
        if "keystone_species" in uses:
            v += 3
        if "host_plant" in uses:
            v += 2
        if "pollinator" in uses:
            v += 1
        if "bird_food" in uses:
            v += 1
        water = (p.get("water_needs") or "").lower()
        if (p.get("plant_type") or "").lower() == "aquatic" or "high" in water:
            v -= 6
        return v

    buckets: dict = {b: [] for b in _OFFLINE_BUCKETS}
    other: list = []   # aquatic / unknown habits — no guaranteed slot
    for p in plants:
        pt = (p.get("plant_type") or "").lower()
        for b in _OFFLINE_BUCKETS:
            if pt in b:
                buckets[b].append(p)
                break
        else:
            other.append(p)

    # Two tiers per bucket: sound generalist picks first, moisture-extreme
    # specialists (negative value) only after every bucket's good candidates —
    # so a bog plant reaches a generic design only when the pool is truly thin.
    good_pools: list = []
    bad_pools: list = []
    for b in _OFFLINE_BUCKETS:
        pool = sorted(buckets[b], key=lambda p: (
            priority(p)[0], -near(p)) + priority(p)[1:])     # stable sort
        # Try another (V3.29, PY-6): a variant takes the next plants of the
        # same band in this layer, never a worse band's.
        good_pools.append(rotate_runs(
            [p for p in pool if value(p) >= 0 and not hard_to_find(p)],
            lambda p: priority(p)[0], variant))
        bad_pools.append([p for p in pool
                          if value(p) < 0 or hard_to_find(p)])
    other.sort(key=lambda p: (priority(p)[0], -near(p)) + priority(p)[1:])

    ordered: list = []

    def _robin(pools: list) -> None:
        while True:
            took = False
            for pool in pools:
                if pool:
                    ordered.append(pool.pop(0))
                    took = True
            if not took:
                return

    _robin(good_pools)
    _robin(bad_pools)
    ordered.extend(other)
    return ordered


def _match_communities_by_name(communities: list[dict],
                               hints: list) -> list[int]:
    """Return ids of seeded communities whose name contains any of ``hints``
    (case-insensitive substring), preserving catalogue order."""
    lowered = [h.lower() for h in (hints or []) if h]
    out: list[int] = []
    for c in communities:
        name = (c.get("name") or "").lower()
        cid = c.get("id")
        if cid is None or not name:
            continue
        if any(h in name for h in lowered):
            out.append(cid)
    return out


def _ecoregion_words(key: str) -> list:
    """Words a seeded community's *name* might share with this region.

    Used to prefer "Aspen Parkland Edge" on a parkland site and "Riparian
    Willow Thicket" on a streamside one — a soft +3 on a name match, never a
    filter.

    V2.68: this was a hand-typed dict of the six regions that existed when it
    was written, so after the survey a site detected as, say, Mid-Boreal
    Uplands scored no community preference at all and fell back to catalogue
    order. Nothing raised; the offline design just got blander.

    The region's own name is now the first candidate, and the **ecozone above
    it** the second — which is what actually matches the seeded communities,
    since those are named for broad systems ("boreal", "prairie") rather than
    for ELC ecoregions nobody had heard of when they were written.
    """
    from src.ecoregion import ecoregion_display               # noqa: PLC0415
    from src.ecoregion_tree import ancestors_of               # noqa: PLC0415

    if not key:
        return []
    # `ancestors_of` covers the geographic tree; the moisture niches have no
    # lineage but do name communities ("Riparian Willow Thicket"), so the key
    # itself is always tried. Gating the whole function on `level_of` dropped
    # riparian and wet_meadow, which were in the table this replaced.
    out = []
    for candidate in [key] + sorted(ancestors_of(key)):
        name, _where = ecoregion_display(candidate)
        if not name or name == candidate:
            continue
        # A slash in a display name is an either/or, not a phrase: "Wet Meadow
        # / Marsh" must match a community called "Wet Meadow Mix", which the
        # whole string never would. These are substring tests, so each
        # alternative has to be offered separately.
        for part in name.split("/"):
            part = part.strip().lower()
            if part and part not in out:
                out.append(part)
    return out


def _select_offline_communities(communities: list[dict], goals, site_config,
                                budget, max_n: int = 3,
                                variant: int = 0) -> list[int]:
    """Pick up to ``max_n`` seeded communities that fit the goals + site for the
    no-LLM path, scored by goal-name match (+2 each) and ecoregion-name match
    (+3). This is the D2 upgrade: the offline design lays down a couple of
    grounded plant communities instead of a single default. Falls back to one
    sensible default when nothing scores and there's no budget pressure."""
    if not communities:
        return []
    from src.design_goals import community_name_hints
    hints = [h.lower() for h in (community_name_hints(goals, site_config) or []) if h]
    eco_words = _ecoregion_words((site_config or {}).get("ecoregion_key"))
    try:
        from src.db.polycultures import hard_to_find_share
        rarity = hard_to_find_share()
    except Exception:  # noqa: BLE001 — a ranking signal, never a failure
        rarity = {}

    def _score(c: dict) -> int:
        text = ((c.get("name") or "") + " " + (c.get("description") or "")).lower()
        s = sum(2 for h in hints if h in text)
        # The region itself scores once; the ecozone above it is a weaker but
        # real signal, so the whole lineage is worth at most one +3 rather
        # than one per level, which would let a deep key outvote the goals.
        if any(word in text for word in eco_words):
            s += 3
        # Among communities that fit, one people can buy whole wins, one with
        # a plant rarely sold loses a point, and one with more than a third of
        # them two (V3.14): a community is placed whole, so one rare member is
        # a plant the owner cannot buy. Only a fit is adjusted, so availability
        # alone never picks a community.
        share = rarity.get(c.get("id"), 0.0)
        if s > 0:
            s += 1 if share == 0 else (-2 if share > 1 / 3 else -1)
        return s

    scored = [(_score(c), c) for c in communities]
    # stable sort keeps catalogue order among equal scores
    scored.sort(key=lambda t: t[0], reverse=True)
    # Try another (V3.29): the next communities of the same score.
    from src.plan_variant import rotate_runs
    scored = rotate_runs(scored, lambda t: t[0], variant)
    picks = [c for sc, c in scored if sc > 0][:max_n]
    if not picks and not budget:
        picks = [communities[0]]
    return [c["id"] for c in picks if c.get("id") is not None]


_MEADOW_MATRIX_TYPES = ("grass", "sedge", "rush")
_MEADOW_FORB_TYPES = ("wildflower", "herb")


#: The share of a plan's plants its meadow stand takes (V2.85: "35% of the
#: fill target"), named in V3.80 when the kinds were sized around it.
_MEADOW_SHARE = 0.35


def _offline_plant_mix(ranked_pool: list, capacity: int,
                       frac: float, *, grass_parts: int = 3,
                       aim: Optional[int] = None,
                       reserve: tuple = ()) -> Optional[dict]:
    """The offline path's signature meadow gesture: ONE interleaved stand of
    matrix grass + flowering forbs (the Rainer/West ground layer), built
    deterministically from the ranked site/goal-fit pool. Returns a
    plant-mix dict (same shape the LLM spec resolves to) or None when the
    pool can't support one (no grass and fewer than three forbs).

    The stand is sized from the site's plantable capacity so a small yard
    gets a pocket meadow and an acreage gets a real sweep — clamped to
    [8, 48] plants (the mix supplements the individual drifts, it doesn't
    replace the whole design).

    Since V3.80 ``aim`` (the plants the whole plan aims at) sizes it in place
    of the capacity, and a pollinator plan, where grasses are a minority,
    passes ``grass_parts=1``: a flowering meadow, one part grass to one part
    each forb.

    Since V3.88 (F301) the meadow is low: its grass and its forbs are kinds
    under ``bed_composition.STRUCTURE_M`` when the pool has them, so the tall
    plants stand behind it in drifts and not through it. It is the matrix of
    Rainer & West's layers, laid where its grass belongs in the bed; a stand
    of 1.8 m asters through 30 cm grama had put the plan's tallest plants
    along a bed's front. ``reserve`` is the ranking past ``ranked_pool``,
    where it looks for low kinds when the top of the ranking has too few: in
    a pollinator plan the top forbs were all a metre or taller, and a meadow
    of them was a fifth of the plan in tall plants."""
    from src.bed_composition import STRUCTURE_M, height_of

    def low(types: tuple, need: int) -> list:
        rows = [p for p in ranked_pool if p.get("plant_type") in types]
        short = [p for p in list(rows) + list(reserve)
                 if p.get("plant_type") in types
                 and 0 < height_of(p) < STRUCTURE_M]
        return short if len(short) >= need else rows
    matrix = next(iter(low(_MEADOW_MATRIX_TYPES, 1)), None)
    forbs = [p for p in low(_MEADOW_FORB_TYPES, 3 if matrix is None else 2)
             if matrix is None or p["id"] != matrix["id"]][:3]
    if matrix is not None and forbs:
        # Matrix-dominant: 3 parts grass to 1 part each forb.
        members = ([(matrix["id"], max(1, int(grass_parts)))]
                   + [(f["id"], 1) for f in forbs[:2]])
    elif matrix is None and len(forbs) >= 3:
        members = [(f["id"], 1) for f in forbs]   # wildflower blend
    else:
        return None
    whole = aim if aim is not None else (capacity or 20) * (frac or 0.6)
    quantity = max(8, min(48, int(whole * _MEADOW_SHARE)))
    return {"members": members, "quantity": quantity, "layout": "drift"}


def _habit_weight(ptype: str) -> int:
    """How fast a habit's quantity grows in the density pass (V2.20): a tree
    one, a shrub or vine two, the herbaceous layers four."""
    return (1 if ptype == "tree" else 2 if ptype in ("shrub", "vine") else 4)


def _kinds_and_aim(plants: list, in_mix: list, in_comms: list,
                   area_m2: float, target: float, around: tuple = ()
                   ) -> tuple[list, Optional[int], dict]:
    """``(kinds, aim, woody)``: the main pass's drift kinds, by layer and bed
    size (:func:`src.plan_layers.pick`), the plants the whole plan aims at to
    cover ``target`` of ``area_m2`` once grown, and how many of each woody
    kind (V3.80).

    The trees and shrubs carry up to a third of the cover
    (:func:`src.plan_layers.woody_counts`), the herbaceous plants the rest
    (:func:`src.plan_layers.plants_for_cover`), the meadow's (``in_mix``) and
    the communities' (``in_comms``) among them. ``in_mix`` counts against the
    kinds; ``in_comms`` is kept out of the drifts and not counted, because a
    community is placed whole and its kinds are extra. The drift kinds are no
    more than the drifts' share of the aim makes drifts of. The aim is
    ``None`` with no area to measure, which leaves the density pass to the
    lot's capacity. ``around`` are the kinds already growing in the yard
    (``plan_layers.pick``)."""
    from src import plan_layers
    comm_ids = {r.get("id") for r in in_comms}
    pool = [p for p in plants if p.get("id") not in comm_ids]
    k = plan_layers.kinds_for(area_m2)
    chosen, aim, woody = [], None, {}
    drift_share = (1.0 - (_MEADOW_SHARE if in_mix else 0.0)
                   - (plan_layers.COMMUNITY_SHARE if in_comms else 0.0))
    tried: set = set()
    for _ in range(6):
        tried.add(k)
        chosen = plan_layers.pick(pool, k, already=in_mix,
                                  around=list(around) + list(in_comms))
        woody = plan_layers.woody_counts(area_m2, target, chosen)
        chosen = [r for r in chosen if woody.get(r.get("id"), 1)]
        left = max(0.0, target * area_m2
                   - plan_layers.woody_cover_m2(chosen, woody))
        herbs = [r for r in chosen + list(in_mix) + list(in_comms)
                 if plan_layers.layer_of(r) != "woody"]
        n = (plan_layers.plants_for_cover(area_m2, left / area_m2, herbs)
             if herbs and area_m2 > 0 and left > 0 else len(herbs))
        aim = n + sum(woody.values()) if area_m2 > 0 else 0
        drifts = int(aim * drift_share)
        settled = max(plan_layers.MIN_KINDS,
                      min(plan_layers.kinds_for(area_m2),
                          len(in_mix) + max(1, drifts // plan_layers.MIN_DRIFT)))
        if not aim or settled == k or settled in tried:
            break
        k = settled
    woody = {pid: n for pid, n in woody.items() if n}
    return chosen, (aim or None), woody


def _growing(existing_features) -> tuple:
    """The catalogue rows of the plants already in the yard, each kind once
    (V3.80): a plan made beside them spreads the months and genera across
    the whole yard (``plan_layers.pick``'s ``around``)."""
    from src.db.plants import get_plant
    seen, out = set(), []
    for f in existing_features or []:
        pid = (f.get("properties") or {}).get("plant_id")
        if pid is None or pid in seen:
            continue
        seen.add(pid)
        row = get_plant(pid)
        if row:
            out.append(row)
    return tuple(out)


def _community_rows(community_ids, exclude=()) -> list:
    """The catalogue rows of the members of ``community_ids``, each once and
    none in ``exclude``: kinds a plan holds through its communities, which
    ``plan_layers.pick`` counts against their layers (V3.80)."""
    from src.db.plants import get_plant
    from src.db.polycultures import get_polyculture_by_id
    seen = {r.get("id") for r in exclude}
    out = []
    for cid in community_ids or []:
        try:
            members = (get_polyculture_by_id(int(cid)) or {}).get("members")
        except Exception:  # noqa: BLE001
            members = []
        for m in members or []:
            pid = m.get("plant_id")
            if pid in seen:
                continue
            seen.add(pid)
            row = get_plant(pid)
            if row:
                out.append(row)
    return out


def _kept_communities(c_groups: list, c_mixes: list) -> list:
    """The ids of the communities a community plan places: every group's,
    and a mosaic's first ``count`` (its members are by weight, the top pick
    first)."""
    ids = [g.get("id") for g in c_groups or []]
    for mix in c_mixes or []:
        members = [cid for cid, _w in (mix.get("members") or [])]
        ids += members[:max(1, int(mix.get("count") or 1))]
    return [i for i in ids if i is not None]


def _with_room(c_groups: list, c_mixes: list, boundary, keepout,
               fills) -> tuple:
    """The community plan without the communities no cell of the ground has
    room for (V3.80): the placement asks the same (the whole footprint inside
    the outline and clear of keep-out), and a community counted as the plan's
    kinds that then never fitted left a back bed two kinds."""
    from src.db.polycultures import (community_natural_radius,
                                     get_polyculture_by_id)
    from src.exclusion import is_clear
    from src.geometry import point_in_ring
    if not boundary:
        return c_groups, c_mixes           # a pin alone: nothing to measure
    cells = grid_cells_in_boundary(boundary, _anchor_spacing_m(boundary, fills))
    if fills:
        cells = [c for c in cells
                 if any(point_in_ring(c[0], c[1], r) for r in fills)] or cells
    if not cells:
        return c_groups, c_mixes
    seen: dict = {}

    def room(cid) -> bool:
        if cid not in seen:
            try:
                r = community_natural_radius(get_polyculture_by_id(int(cid)))
            except Exception:  # noqa: BLE001
                r = 1.0
            seen[cid] = any(community_fits(boundary, c, r)
                            and is_clear(c[0], c[1], keepout or [], r)
                            and in_beds(c, r) for c in cells)
        return seen[cid]

    def in_beds(cell, r) -> bool:
        if not fills:
            return True
        dlat = r / 111320.0
        dlng = r / (111320.0 * (math.cos(math.radians(cell[0])) or 1e-9))
        return all(any(point_in_ring(cell[0] + dlat * math.sin(a),
                                     cell[1] + dlng * math.cos(a), ring)
                       for ring in fills)
                   for a in [k * math.pi / 4 for k in range(8)])
    groups = [g for g in c_groups or [] if room(g.get("id"))]
    mixes = []
    for mix in c_mixes or []:
        members = [(cid, w) for cid, w in mix.get("members") or []
                   if room(cid)]
        if members:
            mixes.append(dict(mix, members=members))
    return groups, mixes


def _pocket_plants(group: dict) -> int:
    return int(group.get("count") or 1) * _community_size(group.get("id"))


def _within_share(c_groups: list, c_mixes: list, aim: int) -> tuple:
    """The community plan cut to its share of the aim (V3.80,
    ``plan_layers.COMMUNITY_SHARE``): pockets come off while the communities
    hold more, and a community one pocket of which would be more than
    ``COMMUNITY_MAX_SHARE`` of the plan is not placed (a 21-plant community
    in a bed planned for 20 would be the whole plan)."""
    from src.plan_layers import COMMUNITY_MAX_SHARE, COMMUNITY_SHARE
    groups = [dict(g) for g in c_groups or []
              if _community_size(g.get("id")) <= COMMUNITY_MAX_SHARE * aim]
    mixes = [dict(m) for m in c_mixes or []]
    while (_planned_elsewhere([], groups, mixes) > COMMUNITY_SHARE * aim):
        big = [g for g in groups if int(g.get("count") or 1) > 1]
        many = [m for m in mixes if int(m.get("count") or 1) > 1]
        if big:
            max(big, key=_pocket_plants)["count"] -= 1
        elif many:
            many[0]["count"] -= 1
        else:
            break
    return groups, mixes


def _fewer_kinds(chosen: list, room: int, woody: Optional[dict] = None
                 ) -> list:
    """``chosen`` cut from the end until each kind has a drift's worth of the
    ``room`` the meadow and communities leave (``plan_layers.MIN_DRIFT`` a
    herbaceous kind, a woody one as many as ``woody`` sized it), keeping at
    least four."""
    from src.plan_layers import MIN_DRIFT
    kept = list(chosen)
    woody = woody or {}

    def need(rows):
        return sum(woody.get(r.get("id"), 1)
                   if (r.get("plant_type") or "") in _WOODY_TYPES
                   else MIN_DRIFT for r in rows)
    while len(kept) > 4 and need(kept) > max(0, room):
        kept.pop()
    return kept


def _meadow_grass(meadow: dict, by_id: dict, counts=None) -> int:
    """About how many of ``meadow``'s plants are grasses, by its weights (or
    are what ``counts`` says, V3.88)."""
    from src.plan_layers import is_grass
    counts = counts or is_grass
    members = meadow.get("members") or []
    total = sum(w for _pid, w in members) or 1
    grass = sum(w for pid, w in members if counts(by_id.get(pid) or {}))
    return int(round(int(meadow.get("quantity") or 0) * grass / total))


def _with_grasses(plants: list, query_plants, filters: dict) -> list:
    """``plants`` and the grasses, sedges and rushes that pass every filter
    but pollinator food (V3.80): a pollinator plan holds a few, for structure,
    winter cover and nest material. The ranking puts the wet ones last."""
    from src.plan_layers import GRASS_TYPES
    rest = {k: v for k, v in filters.items() if k != "pollinator_only"}
    try:
        rows = query_plants(plant_type=sorted(GRASS_TYPES), **rest)
    except Exception:  # noqa: BLE001
        rows = []
    seen = {p["id"] for p in plants}
    return list(plants) + [r for r in rows if r["id"] not in seen]


def _offline_community_plan(community_ids: list[int],
                            capacity: int) -> tuple[list, list]:
    """Turn the ranked offline community picks into placement structures:
    one pick → a repeated group (two pockets when the site has room),
    several picks → a weighted mosaic (top pick dominant 2:1), pockets
    scaled by plantable capacity. Returns ``(community_groups,
    community_mixes)`` — the same shapes the LLM spec resolves to."""
    ids = [cid for cid in (community_ids or []) if cid is not None]
    if not ids:
        return [], []
    roomy = (capacity or 0) >= 24     # ~4+ of the 6 m anchor cells per pocket
    if len(ids) == 1:
        return [{"id": ids[0], "count": 2 if roomy else 1,
                 "layout": ""}], []
    pockets = min(_MAX_MIX_POCKETS,
                  len(ids) + (2 if (capacity or 0) >= 48 else 1 if roomy
                              else 0))
    members = [(ids[0], 2)] + [(cid, 1) for cid in ids[1:]]
    return [], [{"members": members, "count": pockets, "layout": ""}]


def _fauna_names(fauna_ids) -> list:
    """Resolve fauna ids to common names (for prompt hints / warnings). Skips
    unknown ids; returns [] on any error."""
    out: list = []
    try:
        from src.db.fauna import get_fauna
    except Exception:  # noqa: BLE001
        return out
    for fid in fauna_ids or []:
        try:
            rec = get_fauna(int(fid))
        except Exception:  # noqa: BLE001
            rec = None
        if rec and rec.get("common_name"):
            out.append(rec["common_name"])
    return out


def _fill_to_cover(project, existing_features, ground, pool, density, cover,
                   budget, refuse=None, grass_share=None,
                   tall_share=None) -> None:
    """PY-4 (V3.28): plants until the planted area's mature cover reaches the
    target (:mod:`src.plan_cover`). Not with a budget, which the trim has
    already spent; not without shapely, which the overview needs too."""
    if budget:
        return
    try:
        from src import plan_cover
    except ImportError:
        return
    target = plan_cover.target_for(density, cover)
    try:
        done = plan_cover.fill_to_cover(
            project, existing_features, ground, pool, target,
            limit=_MAX_GENERATED_PLANTS, refuse=refuse,
            grass_share=grass_share, tall_share=tall_share)
    except ImportError:
        return
    if done["added"]:
        from src import why_here
        why_here.stamp(project, done["added"], [why_here.FILL])
    # A whole point short: never "about 70% cover, short of 70%".
    if (done["stopped"] != plan_cover.STOP_TARGET
            and round(done["cover"] * 100) < round(target * 100)):
        reason = ("the most plants a plan holds"
                  if done["stopped"] == plan_cover.STOP_LIMIT
                  else "no open ground left for the plants it uses")
        _add_warning(project, f"The plan stops at about "
                              f"{round(done['cover'] * 100)}% cover, short of "
                              f"{round(target * 100)}%: {reason}.",
                     "cover_short", cover=round(done["cover"] * 100),
                     target=round(target * 100), reason=reason)


def _open_ground(project, boundary, center: tuple[float, float],
                 keepout=None, fills=None, cell_env_map=None, composer=None):
    """Where the follow-up steps plant what they add (F183, V2.91): open
    ground, read from the plants actually placed, by the main pass's rules
    (:mod:`src.open_ground`). Until V2.91 every addition went on the
    boundary's first 6 m grid cell, so the critic's three repairs and the
    top-ups stood on one point. With a ``composer`` (V3.88) each leans
    toward its depth in its bed and its own kind."""
    from src.open_ground import OpenGround
    return OpenGround(project, boundary, center, keepout=keepout,
                      fills=fills, cell_env_map=cell_env_map,
                      spacing_of=_plant_spacing_m, composer=composer)


def _composer_for(boundary, fills, existing_features, setting: str,
                  street_side: str, site_config, project, rows: list):
    """The plan's :class:`~src.bed_composition.Composer` (V3.88, F301): where
    each kind belongs in its bed, by the side the bed is seen from. ``None``
    when it cannot be worked out, and the plan is laid out as before."""
    try:
        from src import bed_composition
        whole = {"features": list(project.as_dict().get("features") or [])
                 + list(existing_features or [])}
        bearing = bed_composition.street_bearing_for(setting, street_side,
                                                     site_config, whole)
        return bed_composition.Composer.for_plan(
            boundary=boundary, fills=fills, features=whole["features"],
            setting=setting, street_bearing=bearing, rows=rows)
    except Exception:  # noqa: BLE001 — composing must never break a plan
        return None


def _community_sight(composer, cid) -> Optional[Callable]:
    """``(lat, lng) -> bool`` for a seat of community ``cid``: whether every
    member, at its own offset, keeps the sight line of the drawn paths, patios,
    decks and lawns (V3.89, F304; ``sight_lines``). ``None`` when there is
    nothing to keep. A community keeps its layout (F302 is open): only its
    seat is chosen."""
    if composer is None or composer.views is None or cid is None:
        return None
    from src.db.plants import get_plant
    from src.db.polycultures import get_polyculture_by_id
    from src.projection import metres_per_deg
    try:
        members = [((get_plant(m.get("plant_id")) or {}),
                    float(m.get("offset_x") or 0.0),
                    float(m.get("offset_y") or 0.0))
                   for m in (get_polyculture_by_id(cid) or {})
                   .get("members") or []]
    except Exception:  # noqa: BLE001 — a seat is never refused on an error
        return None

    def keeps(cell) -> bool:
        m_lat, m_lng = metres_per_deg(cell[0])
        return not any(composer.blocks_view(row, cell[0] + dy / m_lat,
                                            cell[1] + dx / m_lng)
                       for row, dx, dy in members)
    return keeps


def _pond_seats(project, existing_features=None):
    """The ponds a water plant can go in (F185, V2.95): the design's own, then
    any the user already drew, asked one plant at a time."""
    from src.pond_planting import PondSeats, ponds_in
    return PondSeats(project, ponds_in(project.as_dict().get("features"))
                     + ponds_in(existing_features or []))


def _plant_the_ponds(project, existing_features, scoped, center):
    """Plant a pond the design placed and left bare, before the repairs look at
    the design; returns the seats the top-ups share. A pond the user drew is
    theirs to plant, so only the design's own are planted here."""
    from src.pond_planting import plant_bare_ponds, ponds_in
    own = ponds_in(project.as_dict().get("features"))
    if own:
        try:
            pool = scoped()
        except Exception:  # noqa: BLE001
            pool = []
        for msg in plant_bare_ponds(project, own, pool, site=center):
            _add_warning(project, msg, "pond_planted")
    return _pond_seats(project, existing_features)


def _plant_rain_gardens(project, existing_features, pool, wider, target,
                        variant: int = 0) -> None:
    """F281 (V3.83): plant every rain garden, drawn or placed, with what takes
    a soaking and dry weeks (:mod:`src.rain_garden_planting`), from ``pool``
    (the plan's own ranked list) and then ``wider()`` (the site's natives,
    when a goal's filter left too few wet-ground plants). The main pass keeps
    out of a rain garden, so this is the only step that plants one."""
    from src import rain_garden_planting
    if not rain_garden_planting.gardens(
            list(project.as_dict().get("features") or [])
            + list(existing_features or [])):
        return
    rows = list(pool or [])
    try:
        seen = {r.get("id") for r in rows}
        rows += [r for r in (wider() or []) if r.get("id") not in seen]
    except Exception:  # noqa: BLE001 — the plan's own pool is enough
        pass
    try:
        notes = rain_garden_planting.plant(project, existing_features, rows,
                                           target, variant=variant)
    except Exception:  # noqa: BLE001 — never let it break a design
        return
    for code, fields in notes:
        _add_warning(project, rain_garden_planting.words(code, fields), code,
                     **fields)


def _with_rain_gardens(existing_features, refuse=None):
    """``refuse`` that also keeps a dry-ground plant out of a rain garden, for
    the steps that trade plants where they stand (V3.83)."""
    from src import rain_garden_planting
    return rain_garden_planting.refuser(existing_features, refuse)


def _water_only_note(animal: str, supporters: list) -> str:
    """The design note for a chosen animal whose every recorded plant grows in
    standing water, which the follow-up steps never add (F183, V2.91)."""
    names = [p.get("common_name") for p in supporters if p.get("common_name")]
    if not names:
        return (f"No plant was added for {animal}: every plant recorded "
                f"supporting it grows in standing water.")
    if len(names) == 1:
        return (f"No plant was added for {animal}: the only plant recorded "
                f"supporting it, {names[0]}, grows in standing water. Where "
                f"you have a pond or wet ground, plant it there by hand.")
    listed = ", ".join(names[:-1]) + " and " + names[-1]
    return (f"No plant was added for {animal}: the plants recorded supporting "
            f"it ({listed}) all grow in standing water. Where you have a pond "
            f"or wet ground, plant one there by hand.")


def _seat_in_pond(project, pond, rows, placed_ids: set):
    """Seat the first of ``rows`` that fits in the design's pond (F185): the
    top-ups' answer when every plant that would do grows in water. Returns the
    row seated, or None."""
    if not pond:
        return None
    from src.pond_planting import NOT_CHOSEN_AUTOMATICALLY
    for row in rows:
        if (row.get("scientific_name") or "") in NOT_CHOSEN_AUTOMATICALLY:
            continue
        s = pond.seat(row)
        if s is not None:
            project.place_plant(row["id"], s[0], s[1], quantity=1)
            why_here.stamp(project, 1, [why_here.POND])
            placed_ids.add(row["id"])
            return row
    return None


def _apply_fauna_feedback(project, fauna_ids, query_plants,
                          center: tuple[float, float], boundary=None, *,
                          spot=None, pond=None) -> None:
    """Ensure the design actually serves each chosen wildlife species: for any
    selected fauna with no supporting plant among those placed, drop in one
    plant that supports it, at ``spot(row)`` (open ground by default). Mirrors
    :func:`_apply_goal_feedback`; warnings live under
    ``properties.generation_warnings``.

    Never a plant that needs standing water on open ground (F183): measured in
    V2.91, 39 of the 1,116 animals with a recorded plant for an Edmonton yard
    led with one. For an animal whose every plant does (five then), one goes
    in the design's pond when ``pond`` (:class:`src.pond_planting.PondSeats`)
    has room (F185, V2.95); otherwise the notes say so and name the plants."""
    if not fauna_ids:
        return
    from src.zoning import needs_standing_water
    if spot is None:
        spot = _open_ground(project, boundary, center).spot_for
    placed_ids = {p.get("plant_id") for p in project.placed_plants}
    served: list = []
    water_only: list = []
    for fid in fauna_ids:
        try:
            supporters = query_plants(supports_fauna_id=int(fid))
        except Exception:  # noqa: BLE001
            supporters = []
        if not supporters:
            continue
        if not placed_ids.isdisjoint({p["id"] for p in supporters}):
            continue
        dry = [p for p in supporters if not needs_standing_water(p)]
        if not dry:
            if _seat_in_pond(project, pond, supporters, placed_ids):
                served.append(fid)
            else:
                water_only.append((fid, supporters))
            continue
        lat, lng = spot(dry[0])
        project.place_plant(dry[0]["id"], lat, lng, quantity=1)
        animal = _fauna_names([fid])
        why_here.stamp(project, 1, [why_here.FOR_ANIMAL.format(name=animal[0])]
                       if animal else [why_here.FOR_GOAL])
        placed_ids.add(dry[0]["id"])
        served.append(fid)
    if served:
        names = _fauna_names(served)
        _add_warning(project,
                     "Added plants so the design supports your chosen wildlife"
                     + (f" ({', '.join(names)})." if names else "."),
                     "for_animal")
    for fid, supporters in water_only:
        names = _fauna_names([fid])
        _add_warning(project, _water_only_note(
            names[0] if names else "one of your chosen animals", supporters),
            "water_only")


def _apply_goal_feedback(project, goals, query_plants,
                         center: tuple[float, float], boundary=None, *,
                         spot=None, pond=None, site_config=None) -> None:
    """Record goal-related warnings on the project and, if a *backed* goal ends
    up with no representation among the placed plants, drop in one satisfying
    plant (at ``spot(row)``, open ground by default, and never one that needs
    standing water there) so the result never silently violates a hard goal.
    When only water plants meet the goals, one goes in the design's pond if
    ``pond`` has room (F185, V2.95).

    Warnings live under ``properties.generation_warnings`` (a plain list on the
    project dict — no schema concept) for the GUI/CLI to surface. The key is
    only written when there is something to say. Deeper repair (e.g. filling
    bloom gaps) waits on the data described in ``docs/DATA_GAPS.md``."""
    from src.design_goals import (
        filters_for_goals, unbacked_goals, get_goal, caveats_for_goals,
    )
    from src.zoning import needs_standing_water

    warnings: list = []
    unbacked = unbacked_goals(goals, site_config)
    if unbacked:
        labels = [g.label for g in (get_goal(k, site_config) for k in unbacked)
                  if g]
        warnings.append((
            "Applied as guidance to the AI only (no plant data backs these "
            "yet, so they can't be guaranteed): " + ", ".join(labels) + ".",
            "unbacked"))
    # Advisories for goals honoured by a denylist (e.g. the safety goals).
    warnings.extend((c, "caveat")
                    for c in caveats_for_goals(goals, site_config))

    goal_filters = filters_for_goals(goals, site_config)
    if goal_filters:
        try:
            satisfying = query_plants(**goal_filters)
        except Exception:  # noqa: BLE001
            satisfying = []
        if not satisfying:
            warnings.append((
                "No catalogue plant satisfies all selected goals at once — the "
                "design may not meet every goal.", "no_goal_plant"))
        else:
            sat_ids = {p["id"] for p in satisfying}
            placed_ids = {p.get("plant_id") for p in project.placed_plants}
            dry = [p for p in satisfying if not needs_standing_water(p)]
            if placed_ids.isdisjoint(sat_ids) and not dry:
                row = _seat_in_pond(project, pond, satisfying, placed_ids)
                warnings.append((
                    "Added one plant to honour the selected goals, in the "
                    f"pond ({row.get('common_name', 'plant')})." if row else
                    "No plant was added to honour the selected goals: every "
                    "plant that meets them grows in standing water.",
                    "goal_pond" if row else "goal_water_only"))
            elif placed_ids.isdisjoint(sat_ids):
                if spot is None:
                    spot = _open_ground(project, boundary, center).spot_for
                lat, lng = spot(dry[0])
                project.place_plant(dry[0]["id"], lat, lng, quantity=1)
                why_here.stamp(project, 1, [why_here.FOR_GOAL])
                warnings.append((
                    "Added one plant to honour the selected goals "
                    f"({dry[0].get('common_name', 'plant')}).", "goal_added"))

    for msg, code in warnings:
        _add_warning(project, msg, code)


def _record_budget_note(project, placed, budget,
                        dropped: int = 0) -> None:
    """Append an estimated-cost note (and any budget-trim message) to the
    project's ``generation_warnings``. ``placed`` is the project's placed-plant
    list, so the estimate covers the whole design (individual plants plus any
    community-expanded ones). No-op unless a budget was given."""
    if not budget or budget <= 0:
        return
    from src.sourcing import estimate_cost, format_cost
    low, high = estimate_cost(placed)
    mid = (low + high) / 2.0
    status = (f"within your ${budget:.0f} budget" if mid <= budget
              else f"above your ${budget:.0f} budget")
    msg = (f"Estimated plant cost {format_cost(low, high)} CAD "
           f"(Alberta retail estimate) — {status}")
    if dropped:
        msg += (f"; trimmed {dropped} plant" + ("s" if dropped != 1 else "")
                + " to reduce cost")
    if mid > budget:
        _add_warning(project, msg, "over_budget",
                     cost=format_cost(low, high))
    else:
        _add_warning(project, msg, "budget")


def generate_design_offline(*, site_config: Optional[dict] = None,
                            boundary: Optional[list] = None,
                            name: str = "Generated Design",
                            goals: Optional[list] = None,
                            budget: Optional[float] = None,
                            fauna_ids: Optional[list] = None,
                            match_site: bool = True,
                            density: str = "balanced",
                            existing_features: Optional[list] = None,
                            cover: Optional[float] = None,
                            variant: int = 0,
                            setting: str = "",
                            street_side: str = "",
                            own_only: bool = False):
    """Generate a :class:`~src.permadesign_api.Project` WITHOUT an LLM.

    ``own_only`` (V3.83): the person asked for the beds and every bed is one
    planted by a rule of its own (a rain garden), so only those are planted.

    ``variant`` is *Try another* (V3.29, PY-6, :mod:`src.plan_variant`): 0 is
    the plan this always made; another number is a different plan of the same
    quality, the same every time it is asked for. ``setting`` is "front" or
    "back" (PY-7): a front yard keeps a 1 m band along ``street_side`` (else
    the measured or assumed side) for short plants that stay put
    (:mod:`src.street_band`) and has no meadow; a back yard may add a brush
    pile and a bee hotel.

    ``cover`` is the share of the planting area the plants should cover once
    grown (Plan My Yard's *How full*, V3.28); without it the density's
    (:data:`src.plan_cover.COVER_TARGETS`).

    Selects plants by the hard filters for ``goals`` (defaulting to Alberta
    natives) and pulls in seeded plant communities whose names match the goals,
    then lays everything out exactly like :func:`generate_design`. This is the
    fallback the GUI/CLI use when no local model is reachable, so the one-click
    button always produces a usable starting design.

    Raises:
        LLMError: if no site location (``boundary`` or ``site_config`` lat/lng)
            is supplied — placed geometry needs an anchor.
    """
    from src.permadesign_api import Project, query_plants, list_polycultures
    from src.design_goals import filters_for_goals, community_name_hints

    # Beds and no outline (V3.28, PY-10): the beds' box is the outline, so a
    # bed alone is enough to plan; around the pin the plan had placed 4.
    boundary = boundary or _beds_box(existing_features)
    center = _design_center(boundary, site_config)
    if center is None:
        raise LLMError(
            "no site location: pass a boundary or site_config with "
            "'latitude' and 'longitude'"
        )

    # Bind selection to the measured site (zone/ecoregion/soil pH) on top of the
    # goal filters so the offline design is site-appropriate too (V1.48).
    site_filters = _with_local(_site_filters(site_config), goals, site_config)
    # The native requirement no longer depends on whether a goal was ticked
    # (V2.85, F154): `filters_for_goals(goals) or {"native_only": True}` meant
    # any goal with a filter of its own -- pollinators, pet-safe -- dropped it.
    # It is the yard's province now, or the Alberta flag with no province.
    goal_filters = _without_superseded_native(
        {**_native_default(site_filters), **site_filters,
         **(filters_for_goals(goals, site_config) or {})})
    try:
        plants = query_plants(**goal_filters)
    except Exception:  # noqa: BLE001
        plants = []
    if not plants:  # site+goals too restrictive — widen so we still produce one
        try:
            plants = query_plants(**_native_default(site_filters),
                                  **site_filters)
        except Exception:  # noqa: BLE001
            plants = []
    if not plants:
        try:
            plants = query_plants(native_only=True,
                                  **_local_only(site_filters))
        except Exception:  # noqa: BLE001
            plants = []
    # Grasses, a minority, in a pollinator plan (V3.80, the owner): the goal's
    # filter is "recorded as pollinator food", which no grass is, so no plan
    # the simple app made held one.
    if goal_filters.get("pollinator_only"):
        plants = _with_grasses(plants, query_plants, goal_filters)

    # Rank the pool ecologically before capping — pre-V2.20 the cap took the
    # first N rows in catalogue (alphabetical) order, which led generic yards
    # with "B..." wetland specialists (Bog Cranberry, Buckbean, ...).
    # Too big for the site, then nearest-recorded first (V2.85).
    area_m2 = _plantable_m2(boundary, existing_features)
    plants = _rank_offline_plants(_fits_the_area(plants, area_m2), site=center,
                                  variant=variant)
    # The soil pH ranks, never filters (F201, V3.79): a plant that may not grow
    # at it waits behind every one that does.
    from src.site_fit import soil_first
    plants = soil_first(plants, _soil_ph(site_config))

    # If the user picked target wildlife, lead with plants that support it
    # (intersected with the goals where possible), then fill with the rest so
    # the capped selection still serves the chosen species.
    if fauna_ids:
        chosen: list = []
        seen: set = set()
        for fid in fauna_ids:
            try:
                hits = (query_plants(supports_fauna_id=int(fid), **goal_filters)
                        or query_plants(supports_fauna_id=int(fid),
                                        **_local_only(site_filters)))
            except Exception:  # noqa: BLE001
                hits = []
            for pl in _rank_offline_plants(_fits_the_area(hits, area_m2),
                                           site=center):
                if pl["id"] not in seen:
                    seen.add(pl["id"]); chosen.append(pl)
        for pl in plants:
            if pl["id"] not in seen:
                seen.add(pl["id"]); chosen.append(pl)
        plants = chosen

    if own_only:
        return _plan_rain_gardens_only(name, site_config, boundary,
                                       existing_features, plants, site_filters,
                                       area_m2, center, density, cover,
                                       variant)

    # (plant_id, qty, layout) with a habit-based default layout; the offline
    # path has no LLM to choose a pattern. Which kinds is decided below, by
    # layer (V3.80); quantities by the density pass.
    from src.layout import default_layout_for
    from src import plan_cover

    communities = _communities_for_site(list_polycultures(), site_filters,
                                        area_m2)
    # D2: place a couple of site/goal-fit communities as grouped units, not a
    # single default — scored by goal + ecoregion name match.
    community_ids = _select_offline_communities(
        communities, goals, site_config, budget, variant=variant)

    project = Project.create(name, site_config=site_config, boundary=boundary)
    elev, zones, pzone, szone, cell_env_map = _zone_context(
        boundary, site_config, project.as_dict() if match_site else None,
        existing_features)
    _note_heights(project, elev, zones, boundary)
    # F5: the user's existing drawn layer steers placement — keep out of
    # existing-remnant zones / hardscape / existing trees & buildings, and fill
    # into drawn restoration / lawn-conversion zones.
    from src.exclusion import keepout_areas, fill_regions
    _ctx = {"features": existing_features or []}
    keepout = keepout_areas(project.as_dict()) + keepout_areas(_ctx)
    fills = fill_regions(_ctx)

    # V2.23: the offline path speaks the full placement vocabulary too.
    # A matrix-grass + forbs meadow mix replaces those species' stand-alone
    # drifts (sized by the site's plantable capacity), and the selected
    # communities become repeated pockets / a weighted mosaic instead of
    # one instance each — the same structures the LLM spec produces, placed
    # by the same engine.
    capacity = _boundary_capacity(boundary, keepout)
    frac = _DENSITY_FRACTION.get((density or "balanced").lower()) or 0.6
    p_mixes: list[dict] = []
    # The meadow's members, then the kinds by layer and bed size around them
    # (V3.80, src/plan_layers.py), then the plants the whole plan aims at:
    # enough to cover the target share of the ground it plants. Until V3.80
    # the aim was the lot's capacity, so a plan in beds filled every anchor
    # before the cover was asked (half covered at "40%").
    grassy = 1 if goal_filters.get("pollinator_only") else 3
    from src.plan_layers import GRASS_SHARE
    grass_share = GRASS_SHARE if goal_filters.get("pollinator_only") else None
    reserve = tuple(plants[_OFFLINE_PLANT_CAP * 2:_OFFLINE_PLANT_CAP * 6])
    meadow = (_offline_plant_mix(plants[:_OFFLINE_PLANT_CAP * 2], capacity,
                                 frac, grass_parts=grassy, reserve=reserve)
              if setting != "front" else None)    # a front yard has no meadow
    by_id = {p["id"]: p for p in plants}
    in_mix = [by_id[pid] for pid, _ in (meadow or {}).get("members", [])
              if pid in by_id]
    target_cover = plan_cover.target_for(density, cover)
    # The communities are sized on the ground the plan plants (the beds, when
    # there are any), kept only where one has room, and take at most their
    # share of the aim (V3.80): on the whole lot's anchors three pockets were
    # planned in one front bed, and placed last none fitted. Their kinds are
    # extra variety: kept out of the drifts, not counted against them.
    c_groups, c_mixes = _with_room(*_offline_community_plan(
        community_ids, _boundary_capacity(boundary, keepout, fills)),
        boundary, keepout, fills)
    in_comms = _community_rows(_kept_communities(c_groups, c_mixes), in_mix)
    chosen, aim, woody = _kinds_and_aim(plants, in_mix, in_comms, area_m2,
                                        target_cover,
                                        _growing(existing_features))
    if aim:
        c_groups, c_mixes = _within_share(c_groups, c_mixes, aim)
    grass_in_mix = tall_in_mix = 0
    if meadow:
        meadow = _offline_plant_mix(plants[:_OFFLINE_PLANT_CAP * 2], capacity,
                                    frac, grass_parts=grassy, aim=aim,
                                    reserve=reserve)
        p_mixes.append(meadow)
        grass_in_mix = _meadow_grass(meadow, by_id)
        from src.bed_composition import is_tall
        tall_in_mix = _meadow_grass(meadow, by_id, is_tall)
    if aim:
        chosen = _fewer_kinds(
            chosen, aim - _planned_elsewhere(p_mixes, c_groups, c_mixes),
            woody)
    plant_items = [(p["id"], woody.get(p["id"], 1) if aim else 1,
                    default_layout_for(p.get("plant_type", "")))
                   for p in chosen]
    composer = _composer_for(boundary, fills, existing_features, setting,
                             street_side, site_config, project,
                             list(chosen) + list(in_mix) + list(in_comms))
    # A composed plan keeps its tall plants a minority (V3.88, F301).
    from src.plan_layers import TALL_SHARE
    tall_share = TALL_SHARE if composer is not None else None

    plant_items, p_mixes, c_groups, c_mixes, budget_dropped = \
        _trim_spec_to_budget(plant_items, p_mixes, c_groups, c_mixes, budget)

    if not plant_items and not c_groups and not p_mixes and not c_mixes:
        raise LLMError(
            "offline generation found no plants or communities to place"
        )

    # F185: a water plant goes in a pond the user drew, or is left out.
    plant_items, p_mixes, c_groups, c_mixes, water, pond_comms = split_water(
        plant_items, p_mixes, c_groups, c_mixes)
    plant_items = _apply_density(
        plant_items, boundary, density, keepout,
        already=_planned_elsewhere(p_mixes, c_groups, c_mixes),
        area_m2=area_m2, aim=aim, grass_already=grass_in_mix,
        grass_share=grass_share, tall_already=tall_in_mix,
        tall_share=tall_share)
    _place_within_boundary(project, plant_items, c_groups, [],
                           boundary, center, elev=elev, zones=zones,
                           plant_zone_for=pzone, structure_zone_for=szone,
                           keepout=keepout,
                           cell_env_map=cell_env_map, fill_regions=fills,
                           community_mixes=c_mixes, plant_mixes=p_mixes,
                           variant=variant, units_first=True,
                           composer=composer)
    if composer is not None:
        _add_warning(project, "Each bed was graded from the side it is seen "
                     "from: low plants along its front, taller ones behind "
                     "them or in its middle, each kind in drifts sized by its "
                     "height and run along the bed.", "graded")
    for msg in seat_water(project, water, pond_comms,
                          _pond_seats(project, existing_features)):
        _add_warning(project, msg, _water_code(msg))
    scoped = _site_scoped_query(query_plants, site_filters, area_m2, center,
                                _soil_ph(site_config))
    _plant_rain_gardens(project, existing_features, plants,
                        lambda: scoped(**_native_default(site_filters)),
                        target_cover, variant)

    if setting == "back":
        _seat_structures(project, BACK_YARD_STRUCTURES, boundary, keepout,
                         fills, existing_features)
        keepout = keepout + keepout_areas(project.as_dict())

    # The deterministic critic runs offline too (V1.62): score the placed
    # design and mend the most impactful gaps straight from the catalogue.
    from src.design_critic import apply_repairs
    ponds = _plant_the_ponds(project, existing_features, scoped, center)
    ground = _open_ground(project, boundary, center, keepout, fills,
                          cell_env_map, composer)
    for msg in apply_repairs(project, scoped, ground.spot_for):
        _add_warning(project, msg, "repair")

    _apply_goal_feedback(project, goals, scoped, center, boundary,
                         site_config=site_config,
                         spot=ground.spot_for, pond=ponds)
    _apply_fauna_feedback(project, fauna_ids, scoped, center, boundary,
                          spot=ground.spot_for, pond=ponds)
    refuse = None
    if setting == "front":
        refuse = _street_band(project, boundary, site_config, street_side,
                              plants, keepout, fills, composer)
    refuse = _with_rain_gardens(existing_features, refuse)
    _fill_to_cover(project, existing_features, ground, plants, density, cover,
                   budget, refuse, grass_share=grass_share,
                   tall_share=tall_share)
    refuse = _with_depths(refuse, composer)
    _note_shade(project, _fit_to_shade(project, existing_features, plants,
                                       refuse))
    _note_rust(project, _part_rust_hosts(project, existing_features, plants,
                                         refuse))
    _record_budget_note(project, project.placed_plants, budget, budget_dropped)
    _note_vines_without_support(project, existing_features)
    _note_hard_to_find(project)
    return project


def _with_depths(refuse, composer):
    """``refuse`` and, in a composed plan, a spot a kind would stand in front
    of its depth at or be hidden at (V3.88): what the shade and the rust trade
    in where a plant stands. The shade's trade had put a 90 cm grass along a
    front yard's street edge where the house shades it."""
    if composer is None:
        return refuse

    def either(lat, lng, row):
        return (bool(refuse and refuse(lat, lng, row))
                or composer.misplaced(row, lat, lng))
    return either


def _plan_rain_gardens_only(name, site_config, boundary, existing_features,
                            plants, site_filters, area_m2, center, density,
                            cover, variant):
    """The plan when the only beds asked for are rain gardens (V3.83): each
    planted by its own rule, fitted to the shade, nothing else added."""
    from src.permadesign_api import Project, query_plants
    from src import plan_cover
    project = Project.create(name, site_config=site_config, boundary=boundary)
    scoped = _site_scoped_query(query_plants, site_filters, area_m2, center,
                                _soil_ph(site_config))
    _plant_rain_gardens(project, existing_features, plants,
                        lambda: scoped(**_native_default(site_filters)),
                        plan_cover.target_for(density, cover), variant)
    if not project.placed_plants:
        raise LLMError("nothing that grows here suits the rain garden")
    _note_shade(project, _fit_to_shade(
        project, existing_features, plants,
        _with_rain_gardens(existing_features)))
    _note_hard_to_find(project)
    return project


#: What a back-yard plan may add (Y5: at most two).
BACK_YARD_STRUCTURES = ("brush_pile", "bee_hotel")


def _seat_structures(project, ids, boundary, keepout, fills,
                     existing_features=None) -> int:
    """Seat a back yard's structures (PY-7) where the plan is most open: the
    1 m cell farthest from any plant or structure, inside the planting ground
    and clear of keep-out. The main pass's anchors are spent by then, which is
    why the structure loop there placed nothing. Returns how many.

    The plants already in the design count as taken too (V3.81): a bee hotel
    had been seated 0.35 m from a plant an earlier plan put there, which it
    shades once objects cast (F293)."""
    from src.exclusion import is_clear
    from src.geometry import point_in_ring
    cells = [c for c in positions_in_boundary(boundary, 10_000, None, 1.0)
             if is_clear(c[0], c[1], keepout, 1.0)
             and (not fills or any(point_in_ring(c[0], c[1], r)
                                   for r in fills))]
    taken = [(p["lat"], p["lng"]) for p in project.placed_plants]
    for f in existing_features or ():
        if (f.get("properties") or {}).get("element_type") == "plant":
            lng, lat = ((f.get("geometry") or {}).get("coordinates")
                        or (None, None))[:2]
            if lat is not None:
                taken.append((lat, lng))
    n = 0
    for sid in ids:
        fit = _seat_cells(cells, sid, boundary, keepout)
        if not fit:
            continue                      # a smaller one may still fit
        best = max(fit, key=lambda c: min(
            (_cell_dist_m(c, t) for t in taken), default=0.0))
        if taken and min(_cell_dist_m(best, t) for t in taken) < 1.0:
            break                         # no open ground worth a structure
        project.place_structure(sid, best[0], best[1])
        taken.append(best)
        n += 1
    return n


def _seat_cells(cells, sid, boundary, keepout) -> list:
    """The cells where structure ``sid`` stands whole: its footprint inside
    the outline and clear of keep-out, not its centre alone. A brush pile
    2.5 m across had hung a quarter to nearly half over the lot line in 7 of
    10 back-yard plans (V3.89). Without shapely, the centre alone."""
    from src.db.structures import get_structure
    from src.exclusion import is_clear
    s = get_structure(sid) or {}
    size = float(s.get("size_m") or 1.0)
    reach = (size / 2.0 if s.get("shape") in ("circle", "ellipse")
             else math.hypot(size, float(s.get("width_m") or size)) / 2.0)
    try:
        from shapely.geometry import Point, Polygon
        from src.projection import Projector
        proj = Projector(sum(p[0] for p in boundary) / len(boundary),
                         sum(p[1] for p in boundary) / len(boundary))
        inner = Polygon([proj.to_xy(p[0], p[1]) for p in boundary]
                        ).buffer(0).buffer(-reach)
    except Exception:                                      # noqa: BLE001
        inner = None
    return [c for c in cells
            if (inner is None or inner.covers(Point(*proj.to_xy(*c[:2]))))
            and is_clear(c[0], c[1], keepout, max(1.0, reach))]


def _street_band(project, boundary, site_config, street_side, pool, keepout,
                 fills, composer=None):
    """A front yard's street edge (PY-7): clear the band of anything tall or
    spreading and plant it with repeated short plants. Returns the fill's
    ``refuse``, which keeps the band short. ``None`` without shapely. In a
    composed plan a tall plant steps back only to a spot not in front of its
    depth in its bed (V3.88)."""
    try:
        from src import street_band
        from src.db.plants import get_plant
        from src.exclusion import is_clear
        from src.geometry import point_in_ring
        side = street_side or street_band.side_for(site_config,
                                                   project.as_dict())
        band = street_band.Band(boundary, side)
    except ImportError:
        return None

    def keep(la, ln):
        return (is_clear(la, ln, keepout)
                and (not fills or any(point_in_ring(la, ln, r)
                                      for r in fills)))

    street_band.grade(project, band, get_plant, fits=(
        None if composer is None
        else lambda row, la, ln: not composer.forward(row, la, ln)))
    done = street_band.plant_band(project, band, pool, get_plant=get_plant,
                                  keep=keep)
    if done["added"]:
        from src import why_here
        why_here.stamp(project, done["added"], [why_here.STREET])
    return lambda la, ln, row: (band.contains(la, ln)
                                and not street_band.fits(row))
