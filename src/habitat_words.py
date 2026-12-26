"""
habitat_words.py — what Design › Habitat says: the score's parts as rows, the
records near the yard as shares, the plants and animals to show, and the whole
of it as a table (F408, V5.03; docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P6 — see docs/DESIGN_PHILOSOPHY.md.

Nothing is worked out here: ``habitat_score``, ``establishment``,
``reference_fidelity`` and ``what_it_feeds`` own the figures, and this puts
them in the words and the order a page draws them. Two rules it keeps:

* **A part is drawn by its points and said by its count.** *Months in flower:
  5 of 7* means something to a person where *14.3 of 20* does not; the bar
  beside it is the 14.3.
* **The records are shares, not one band.** The page had shown the band of the
  thinnest-recorded plant for the whole design, so a design whose 106 kinds
  are all recorded here read *Barely recorded here*, in red. The counts behind
  that band are drawn instead, each under ``confidence``'s own word for it.

Qt-free.
"""

from __future__ import annotations

from typing import Iterable, NamedTuple, Optional

from src.habitat_score import STRUCTURE_POINTS

#: The page with nothing placed.
EMPTY = "Place plants to see how much habitat they make."
ABOUT = ("How much habitat the design provides, out of 100: seven parts, each "
         "a bar as long as it can count for. Conventional turf supports "
         "almost none of the specialist insects, and the birds that feed on "
         "them, that native plants do.")
KEYSTONE = ("Keystone plants: about 14% of native plant genera host about 90% "
            "of caterpillar species (Narango, Tallamy & Shropshire 2020).")

#: The bands of ``confidence.establishment_band``, best first, as the key
#: beside their shares says them.
RECORDS = (("high", "well recorded"), ("medium", "recorded"),
           ("low", "barely recorded"), ("unknown", "no record yet"))


class Part(NamedTuple):
    """One of the score's seven: its points, the most it can have, and the
    count a person reads."""
    key: str
    name: str
    score: float
    most: float
    count: str

    @property
    def words(self) -> str:
        return (f"{self.name}: {self.count}, {self.score:g} of "
                f"{self.most:g} points")


def _kinds(n: int) -> str:
    return f"{n} kind{'s' if n != 1 else ''}"


def parts(result) -> list:
    """The seven :class:`Part` of a ``HabitatScore``, the heaviest first."""
    c = result.as_dict()["components"]
    if result.layer_basis and result.layer_detail:
        here = [d for d in result.layer_detail.values() if d.get("present")]
        thin = [d for d in result.layer_detail.values()
                if d.get("have") and not d.get("present")]
        # A layer begun has half its points: said, or its bar has no reason.
        layers = (f"{len(here)} of {len(result.layer_detail)}"
                  + (f", {len(thin)} thin" if thin else ""))
    else:
        layers = f"{len(result.layers_present)} of 5"
    said = {
        "native": ("Native plants",
                   f"{result.native_species} of {result.n_species}"),
        "bloom": ("Months in flower", f"{len(result.bloom_months)} of 7"),
        "layers": ("Layers, ground to trees", layers),
        "keystone": ("Keystone plants", _kinds(len(result.keystone_species))),
        "host": ("Caterpillar food plants", _kinds(len(result.host_species))),
        "bird_food": ("Food for birds", _kinds(len(result.bird_species))),
        "structures": ("Habitat features",
                       _kinds(len(result.habitat_struct_types))),
    }
    return [Part(key, name, c[key]["score"], c[key]["max"], count)
            for key, (name, count) in said.items()]


def lawn_line(summary: Optional[dict]) -> str:
    """The design against a lawn on the same ground (F10): 'As lawn, this
    ground would score about 0.', with what it takes back from lawn."""
    from src.lawn_zones import LAWN_HABITAT_SCORE, _area_str, lawn_counterfactual
    area = lawn_counterfactual(None, summary)["area_m2"]
    line = f"As lawn, this ground would score about {LAWN_HABITAT_SCORE}."
    return line + (f" You're taking back about {_area_str(area)}."
                   if area > 0 else "")


def records(est: dict) -> list:
    """``[(band key, words, how many kinds)]`` from
    ``establishment_for_design``, best recorded first; ``[]`` when it has no
    answer (no pin)."""
    if not (est or {}).get("known"):
        return []
    counts = est.get("counts") or {}
    return [(key, words, counts[key]) for key, words in RECORDS
            if counts.get(key)]


def workers(result, rows: dict, food: dict) -> list:
    """The design's plants as ``[(row, kinds fed, note)]``, the most kinds of
    animal recorded eating it first: ``rows`` and ``food`` are the plants'
    catalogue rows and ``what_it_feeds.plant_food``'s answer."""
    keystone = set(result.keystone_species)
    hosts = set(result.host_species)
    out = []
    for pid, row in rows.items():
        fed = sum(((food.get(pid) or {}).get("animals") or {}).values())
        name = row.get("common_name") or ""
        note = ("keystone" if name in keystone else
                "caterpillar food" if name in hosts else "")
        if fed:
            out.append((row, fed, note))
    out.sort(key=lambda w: (-w[1], w[0].get("common_name") or ""))
    return out


def best_fed(animals: Iterable[dict], per_group: int = 6) -> list:
    """Animals recorded eating the most of the design's plants, a group at a
    time so that a bird and a butterfly come before the fourth bee:
    ``animals`` is ``what_it_feeds.animals_fed``'s list, already most plants
    first, less those not counted near the yard. Of two eating as many, the
    one with an English name comes first."""
    from src.yard_overview_items import english_name
    groups: dict = {}
    for a in sorted(animals, key=lambda a: (-len(a["plants"]),
                                            not english_name(a))):
        if a.get("food"):
            groups.setdefault(a["taxon"], []).append(a)
    order = [t for t in ("lepidoptera", "bird", "bee", "mammal",
                         "other_insect") if t in groups]
    order += [t for t in groups if t not in order]
    return [groups[t][i] for i in range(per_group) for t in order
            if i < len(groups[t])]


# ── The whole of it, in words ───────────────────────────────────────────────

_FOOD_WEB = {
    "complete": "It supports caterpillars and the birds that eat them.",
    # V2.58: this state used to be reported as "complete". Both links come
    # from use TAGS with no wildlife record behind either, and saying
    # "supports the birds that eat them" about a design we hold no bird
    # records for is a claim the data cannot carry.
    "unverified": "The plant tags suggest hosts and bird food, but no "
                  "wildlife records back it yet.",
    "no_birds": "Caterpillars, but no bird support yet: add berry or seed "
                "plants.",
    "no_hosts": "Birds, but no host plants yet: add caterpillar hosts.",
    "empty": "No host plants or bird support yet.",
}
_LAYERS = {"canopy": "trees", "overstory": "trees", "shrub": "shrubs",
           "forb": "wildflowers", "herbaceous": "wildflowers and grasses",
           "grass": "grasses", "groundcover": "groundcovers", "vine": "vines"}


def layer_words(keys: Iterable[str]) -> str:
    return ", ".join(_LAYERS.get(k, k.replace("_", " ")) for k in keys)


def _layers_line(result) -> str:
    """What the layers were scored against. F129 (V2.65) re-bases the part
    onto the reference community's own layers where one is known, so the most
    is no longer a fixed five, and a person who reads *3 of 3* needs to know
    it was three their grassland has."""
    detail = result.layer_detail
    if not (result.layer_basis and detail):
        return (f"Layers here: {layer_words(result.layers_present)}."
                if result.layers_present else "")
    line = f"Layers are counted against {result.layer_basis}."
    for word, has in (("Thin", True), ("Absent", False)):
        gone = sorted(k for k, d in detail.items() if not d.get("present")
                      and bool(d.get("have")) == has)
        if gone:
            line += f" {word}: {layer_words(gone)}."
    return line


def notes(result, placed: list, fed: dict, *, lat=None, lng=None) -> list:
    """The sentences under the seven parts: ``fed`` is
    ``what_it_feeds.food_counts``' answer, the number Through the year and the
    Overview say (V3.20, OV-5)."""
    from src import yard_kinds
    out = []
    if result.native_basis:
        out.append(f"{result.native_species} of {_kinds(result.n_species)} "
                   f"are {result.native_basis}.")
    if result.habitat_struct_types:
        # Each kind by what it does (F256, V3.79): its points beside it.
        named = [f"{yard_kinds.feature_words(t) or t.replace('_', ' ')} "
                 f"{STRUCTURE_POINTS.get(t, 0)}"
                 for t in result.habitat_struct_types]
        out.append("Habitat features, by their points: "
                   + ", ".join(named) + ".")
    out.append(_layers_line(result))
    if result.n_lepidoptera_supported:
        n = result.n_lepidoptera_supported
        out.append(f"{n} kind{'s' if n != 1 else ''} of butterfly and moth "
                   f"{'have' if n != 1 else 'has'} a caterpillar food plant "
                   "here.")
    if fed:
        from src.what_it_feeds import group_words
        out.append(f"Recorded as food for {sum(fed.values())} kinds: "
                   + ", ".join(group_words(t, n) for t, n in fed.items())
                   + ".")
    out += _food_web(getattr(result, "food_web", None) or {})
    said = f"{result.n_total_plants:,} plants, {_kinds(result.n_species)}"
    try:
        from src.planting_plan import price_words
        from src.sourcing import estimate_cost, format_cost
        low, high = estimate_cost(placed)
        if high > 0:
            said += (f": {format_cost(low, high)} "
                     f"({price_words({'latitude': lat, 'longitude': lng})})")
    except Exception:                                      # noqa: BLE001
        pass                          # a nicety: never break the score
    return [line for line in out if line] + [said + "."]


def _food_web(web: dict) -> list:
    """Food-web completeness (F3), and how much of the design the records
    cover (V2.58): no record must never read as no relationship."""
    out = []
    line = _FOOD_WEB.get(web.get("status"))
    if line:
        out.append(line)
    scored = int(web.get("species_scored") or 0)
    known = int(web.get("species_with_records") or 0)
    if scored and known < scored:
        rest = scored - known
        one = rest == 1
        out.append(
            f"Wildlife records exist for {known} of your {_kinds(scored)}. "
            f"Nothing is recorded yet for the other {rest}"
            f"{'' if one else ' together'}: a gap in the records, not a sign "
            f"{'it feeds' if one else 'they feed'} nothing.")
    return out


#: Animals named for a group a pulled plant leaves with nothing.
NAMED = 5


def _nothing_lost(r: dict) -> str:
    """Why no animal is left without: another of the same plant stands here,
    or another kind feeds what it feeds."""
    left, fed = r["remaining_copies"], r["species_supported"]
    if left:
        return (f"Nothing is lost: {left:,} more {r['common_name']} "
                f"{'feed' if left != 1 else 'feeds'} the same animals.")
    if fed:
        return ("Nothing is lost: "
                + (f"each of the {_kinds(fed)} recorded on it has"
                   if fed != 1 else "the one kind recorded on it has")
                + " another plant here.")
    return "No animal is recorded on it, so none is lost."


def pulled(r: dict) -> tuple:
    """``(what it costs, the score's line, [(taxon, words)])`` for
    ``plant_impact.pull_plant_impact``'s result: the groups of animals it
    leaves with nothing here, each counted, its English names after it."""
    from src.what_it_feeds import group_words
    before, after = r["score_before"], r["score_after"]
    score = (f"The score stays {before}." if before == after
             else f"The score goes from {before} to {after}.")
    if not r["species_lost"]:
        return _nothing_lost(r), score, []
    n = r["species_lost"]
    lead = (f"Without it, {_kinds(n)} of wildlife {'have' if n != 1 else 'has'}"
            " no plant here.")
    if r["chain_snaps"]:
        lead += " The chain from caterpillars to birds breaks."
    rows = []
    for taxon, names in r["species_lost_by_taxon"].items():
        said = r["lost_in_english"].get(taxon) or []
        words = group_words(taxon, len(names))
        if said:
            words += ": " + ", ".join(said[:NAMED])
            if len(said) > NAMED or len(said) < len(names):
                words += " and others"
        rows.append((taxon, words))
    return lead, score, rows
