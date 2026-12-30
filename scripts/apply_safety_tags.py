#!/usr/bin/env python3
"""
scripts/apply_safety_tags.py — one-time, idempotent curation of the safety +
spread fields added in schema v18 (V1.44 chunk 2).

WHY A SCRIPT: the toxicity classification is safety-critical and must be
auditable. Rather than hand-edit hundreds of JSON records, the curated denylist
lives here with its reasoning, and the script stamps it onto the seed JSON. It
is idempotent — re-running reproduces the same result — and only writes the
safety keys onto records it actually classifies, so the diff stays small and
unassessed plants keep their existing shape.

CLASSIFICATION POLICY (matches the user-chosen "denylist" model):
  * We tag only plants we are confident are toxic / thorny / aggressive.
  * Everything else is left UNASSESSED (key absent ⇒ '' at seed time). The
    pet/kid-safe filters exclude only the *known*-toxic, so unassessed plants
    still appear — surfaced with a "no known toxicity, not a guarantee" caveat.
  * Severity: 'high' = serious / potentially fatal; 'low' = mild (GI upset,
    irritation). Both are excluded by the safety filters; the split is for
    future UI nuance.
  * Sources: ASPCA toxic-plant database (pets) + standard human poison-control
    references (e.g. Canadian Biodiversity / provincial poison info). Noted per
    record in `safety_source`.
  * V5.24 (F541): a rating added since names who says so and where. One was
    added only where somebody who answers for poisonings (a poison centre, the
    ASPCA, the Pet Poison Helpline, the Merck Veterinary Manual, a government
    agency, a university's extension) names the plant, or its whole genus, as
    harmful to eat. They were read through a search engine, the pages
    themselves not opened, on 30 December 2026. A plant that only grazing
    livestock are known to be poisoned by stays unassessed, and so does one
    whose relatives alone are written about
    (docs/plans/V5.24/poison-and-thorns.md has every plant looked up).

FOOD vs SAFETY OVERLAP is intentional and preserved: e.g. the Prunus cherries
(chokecherry, pin cherry, Nanking, Evans) keep their edible fruit (food
producing) but are flagged toxic to pets — their foliage/twigs/pits are
cyanogenic. Such a plant is correctly *excluded* from pet/kid-friendly while
remaining in the food list.

Run from the project root:  python scripts/apply_safety_tags.py
"""

from __future__ import annotations

import json
import os

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FILES = [
    os.path.join(_ROOT, "data", "plants_master.json"),
    os.path.join(_ROOT, "data", "garden_plants.json"),
]

# ── Toxicity by genus: genus → (toxicity_pets, toxicity_humans, source) ───────
# Genus-level is the safe default for these (the toxin is shared across the
# genus); species overrides below refine where needed.
_TOXIC_BY_GENUS = {
    # ── Serious / potentially fatal (humans + pets) ──
    "Actaea":      ("high", "high", "Baneberry: cardiogenic glycosides + protoanemonin (ASPCA; poison-control)"),
    "Aconitum":    ("high", "high", "Monkshood: aconitine, highly toxic (ASPCA; poison-control)"),
    "Delphinium":  ("high", "high", "Larkspur: diterpenoid alkaloids (ASPCA; poison-control)"),
    "Lupinus":     ("high", "high", "Lupine: quinolizidine alkaloids, esp. seeds (ASPCA)"),
    "Thermopsis":  ("high", "high", "Golden bean: quinolizidine alkaloids; pea-like pods attract children (poison-control)"),
    "Asclepias":   ("high", "high", "Milkweed: cardenolides (ASPCA toxic to dogs/cats/horses)"),
    "Apocynum":    ("high", "high", "Dogbane: cardiac glycosides (poison-control)"),
    "Solanum":     ("high", "high", "Nightshade: solanine in foliage/unripe fruit (ASPCA)"),
    "Anticlea":    ("high", "high", "Death camas (Anticlea, formerly Zigadenus): zygacine alkaloids, often fatal (poison-control)"),
    "Zigadenus":   ("high", "high", "Death camas: zygacine alkaloids, often fatal (poison-control)"),
    "Toxicoscordion": ("high", "high", "Death camas: zygacine alkaloids, often fatal (poison-control)"),
    "Veratrum":    ("high", "high", "False hellebore: steroidal alkaloids, severe (poison-control)"),
    "Convallaria": ("high", "high", "Lily-of-the-valley: cardiac glycosides (ASPCA)"),
    "Cicuta":      ("high", "high", "Water hemlock: cicutoxin, often fatal (poison-control)"),
    "Conium":      ("high", "high", "Poison hemlock: coniine, often fatal (poison-control)"),
    "Taxus":       ("high", "high", "Yew: taxine alkaloids, often fatal (ASPCA)"),
    "Digitalis":   ("high", "high", "Foxglove: cardiac glycosides (ASPCA)"),
    # ── Mild / irritant (humans + pets) ──
    "Aquilegia":   ("low",  "low",  "Columbine: mild cardiogenic toxins in seeds/roots"),
    "Iris":        ("low",  "low",  "Iris: irritant resins in rhizomes (ASPCA, GI upset)"),
    "Maianthemum": ("low",  "low",  "Wild lily-of-the-valley (NOT Convallaria): berries mildly toxic in quantity"),
    "Symphoricarpos": ("low", "low", "Snowberry: saponins in berries, mildly toxic"),
    "Ranunculus":  ("low",  "low",  "Buttercup: protoanemonin, irritant (poison-control)"),
    "Anemone":     ("low",  "low",  "Anemone: protoanemonin, irritant to skin/GI (poison-control)"),
    "Anemonastrum": ("low", "low",  "Canada anemone (Anemonastrum, formerly Anemone): protoanemonin, irritant to skin/GI (poison-control)"),
    "Pulsatilla":  ("low",  "low",  "Prairie crocus: protoanemonin, irritant (poison-control)"),
    "Caltha":      ("low",  "low",  "Marsh marigold: protoanemonin, toxic raw (poison-control)"),
    "Lathyrus":    ("low",  "low",  "Peavine: lathyrogens in seeds, toxic in quantity (poison-control)"),
    "Vicia":       ("low",  "low",  "Vetch: toxins in seeds (poison-control)"),
    # ── Toxic to pets/livestock, but fine / edible for people (humans left unset) ──
    "Achillea":    ("low",  "",     "Yarrow: ASPCA toxic to dogs/cats/horses (mild GI); culinary/medicinal for people"),
    # High since V5.24 (F541): it destroys red blood cells, which is not mild.
    "Allium":      ("high", "",     "Wild onion/chives: destroys red blood cells in cats and dogs, can be fatal in quantity (Merck Veterinary Manual, Allium spp.: https://www.merckvetmanual.com/toxicology/food-hazards/garlic-and-onion-allium-spp-toxicosis-in-animals; ASPCA, chives); edible for people"),
    "Oxytropis":   ("low",  "",     "Locoweed: swainsonine, toxic to livestock/pets"),
    "Astragalus":  ("low",  "",     "Milkvetch/locoweed: many species toxic to livestock/pets"),
    "Prunus":      ("high", "low",  "Cherry/chokecherry: cyanogenic foliage/twigs/pits (toxic to pets/livestock); fruit flesh edible, pits hazardous"),
    "Sambucus":    ("low",  "low",  "Elderberry: raw berries/stems/leaves cyanogenic; cooked fruit edible"),
    # ── Whole genera an authority rates as one (V5.24, F541) ──
    "Clematis":    ("low",  "low",  "Clematis: protoanemonin, burns the mouth, vomiting (ASPCA, Clematis spp.: https://www.aspca.org/pet-care/aspca-poison-control/toxic-and-non-toxic-plants/clematis; Ontario Poison Centre)"),
    "Juniperus":   ("low",  "low",  "Juniper: the berries upset the stomach, large amounts the kidneys (University of California Agriculture and Natural Resources, Juniperus spp.: https://ucanr.edu/site/plant-safely-drought-tolerant-landscapes/juniperus-spp; Children's Hospital of Philadelphia poison centre)"),
    "Mentha":      ("low",  "",     "Mint: essential oils, vomiting and diarrhea after a large meal of it (ASPCA, Mentha sp.: https://www.aspca.org/pet-care/aspca-poison-control/toxic-and-non-toxic-plants/mint)"),
    "Arnica":      ("low",  "low",  "Arnica: Alberta's and British Columbia's health pages call arnica poisonous to swallow, and mean the European one, which can be fatal (https://www.healthlinkbc.ca/healthwise/arnica); the US Forest Service says Arnica cordifolia can be toxic. How strong the native ones are has not been shown"),
}

# Exact scientific-name overrides win over the genus rule: a species that bucks
# its genus, or one an authority names on its own (V5.24, F541).
_TOXIC_BY_SPECIES: dict[str, tuple[str, str, str]] = {
    "Lilium philadelphicum": ("high", "", "Wood lily: kidney failure in cats, often fatal; dogs are not known to be harmed (US FDA; Pet Poison Helpline; ASPCA: https://www.aspca.org/pet-care/animal-poison-control/toxic-and-non-toxic-plants/wood-lily)"),
    "Calla palustris": ("low", "low", "Water arum: calcium oxalate crystals, burning mouth (NC State Extension: https://plants.ces.ncsu.edu/plants/calla-palustris/; Alberta Agriculture, Poisonous Outdoor Plants)"),
    "Helenium autumnale": ("low", "low", "Sneezeweed: sesquiterpene lactones, harmful in quantity; poisonous to dogs (US Forest Service: https://www.fs.usda.gov/wildflowers/plant-of-the-week/helenium_autumnale_autumnale.shtml; NC State Extension)"),
    "Endotropis alnifolia": ("", "low", "Alder-leaved buckthorn: the berries cause vomiting and diarrhea (Lady Bird Johnson Wildflower Center: https://www.wildflower.org/plants/result.php?id_plant=rhal; Illinois Natural History Survey)"),
    "Quercus macrocarpa": ("low", "low", "Bur oak: tannins in acorns and young leaves (NC State Extension: https://plants.ces.ncsu.edu/plants/quercus-macrocarpa/; ASPCA, acorns)"),
    "Urtica gracilis": ("low", "low", "Stinging nettle: the stinging hairs, in the mouth and on the skin (Pet Poison Helpline: https://www.petpoisonhelpline.com/poison/stinging-nettle/; NC State Extension)"),
    "Yucca glauca": ("low", "", "Soapweed yucca: saponins, vomiting in dogs and cats (NC State Extension: https://plants.ces.ncsu.edu/plants/yucca-glauca/; ASPCA, Yucca spp.). Alberta Health lists yucca as not poisonous to people"),
    "Matteuccia struthiopteris": ("", "low", "Ostrich fern: raw or undercooked fiddleheads have made people ill (Health Canada: https://www.canada.ca/en/health-canada/services/food-safety-fruits-vegetables/fiddlehead-safety-tips.html; US CDC)"),
    "Packera cana": ("", "low", "Woolly groundsel: pyrrolizidine alkaloids, which harm the liver in quantity (USDA NRCS plant guide: https://plants.sc.egov.usda.gov/DocumentLibrary/plantguide/pdf/pg_paca15.pdf)"),
    "Petasites frigidus": ("", "low", "Coltsfoot: pyrrolizidine alkaloids in every part, and the harm to the liver adds up (US Forest Service, Petasites: https://www.fs.usda.gov/wildflowers/plant-of-the-week/petasites_sagittatus.shtml)"),
    "Linum lewisii": ("", "low", "Wild blue flax: cyanide in the raw seeds, gone when they are cooked (NC State Extension: https://plants.ces.ncsu.edu/plants/linum-lewisii/)"),
    "Lonicera involucrata": ("", "low", "Bracted honeysuckle: the berries may be mildly poisonous (USDA NRCS: https://plants.usda.gov/DocumentLibrary/factsheet/pdf/fs_loin5.pdf; Washington State University)"),
    "Astragalus canadensis": ("low", "low", "Canada milk vetch: nitrotoxins; livestock are poisoned by many milkvetches, and it is rated low for people (NC State Extension: https://plants.ces.ncsu.edu/plants/astragalus-canadensis/)"),
    # Rated as every cherry; a row each since V5.25 (F553), for whose word it is.
    "Prunus virginiana": ("high", "low", "Chokecherry: cyanide from the leaves, stems and stones, of which children and livestock have died (USDA NRCS fact sheet: https://plants.sc.egov.usda.gov/DocumentLibrary/factsheet/pdf/fs_prvim.pdf; ASPCA: https://www.aspca.org/pet-care/aspca-poison-control/toxic-and-non-toxic-plants/choke-cherry); the fruit is eaten once the stones are out (Government of Alberta: https://www1.agric.gov.ab.ca/$department/deptdocs.nsf/all/agdex13352)"),
    "Prunus pensylvanica": ("high", "low", "Pin cherry: as in every cherry, cyanide from the leaves, twigs and stones (Merck Veterinary Manual, Prunus spp.: https://www.merckvetmanual.com/toxicology/poisonous-plants/houseplants-and-ornamentals-toxic-to-animals; Pet Poison Helpline, cherry: https://www.petpoisonhelpline.com/poison/cherry/); the fruit is eaten without the stones"),
    "Astragalus crassicarpus": ("low", "low", "Ground plum: the pods are eaten, the rest is poisonous, and so are the pods in quantity (Missouri Department of Conservation: https://mdc.mo.gov/discover-nature/field-guide/ground-plum-milk-vetch; Missouri Botanical Garden)"),
}

# ── Thorns (kid-proximity hazard) ─────────────────────────────────────────────
_THORNY_GENERA = {
    "Rosa", "Crataegus", "Berberis", "Rubus", "Shepherdia",
    "Elaeagnus", "Hippophae", "Oplopanax", "Cirsium", "Carduus",
}
# Ribes is mixed: gooseberries are spiny, currants are not — tag by species.
_THORNY_SPECIES = {
    "Ribes oxyacanthoides", "Ribes lacustre", "Ribes hirtellum",
    # V5.24 (F540): the three cacti's spines (Flora of North America), the
    # yucca's needle-tipped leaves (Montana Field Guide), and the spines along
    # an Oregon grape's leaflets (Flora of North America; Montana Field Guide).
    "Opuntia fragilis", "Opuntia polyacantha", "Escobaria vivipara",
    "Yucca glauca", "Mahonia repens",
}
# Smooth species of a genus that is armed (V5.24, F540): the genus rule had
# marked all six since V1.44. Flora of North America calls each of the four
# Rubus and Elaeagnus commutata unarmed but R. arcticus, for which it is
# Minnesota Wildflowers; Shepherdia canadensis is the Montana Field Guide.
_UNARMED_SPECIES = {
    "Rubus pubescens", "Rubus parviflorus", "Rubus pedatus", "Rubus arcticus",
    "Elaeagnus commutata", "Shepherdia canadensis",
}

# ── Spread habit ──────────────────────────────────────────────────────────────
# Only the well-documented aggressive spreaders are flagged; the "well-behaved"
# filter excludes aggressive_rhizomatous + self_seeding.
_SPREAD_BY_GENUS = {
    "Equisetum": "aggressive_rhizomatous",
    "Mentha":    "aggressive_rhizomatous",
    "Petasites": "aggressive_rhizomatous",
    "Urtica":    "aggressive_rhizomatous",
    "Fragaria":  "slow_spreader",
}
_SPREAD_BY_SPECIES = {
    "Solidago canadensis":   "aggressive_rhizomatous",
    "Glycyrrhiza lepidota":  "aggressive_rhizomatous",
    "Maianthemum canadense": "aggressive_rhizomatous",
    "Tanacetum vulgare":     "aggressive_rhizomatous",
    "Gaillardia aristata":   "self_seeding",
    "Cornus sericea":        "slow_spreader",
    "Monarda fistulosa":     "slow_spreader",
}
# What named sources say of how 77 plants spread, looked up in V5.24 (F542) and
# recorded in V5.25 on the owner's word (F246, docs/feedback/
# 2026-12-30-yes-to-the-five-changes.txt). Each plant's sources are in
# docs/plans/V5.24/spread.md. One rule for the first group: a source that speaks
# of gardens says the plant takes over, is too much for a small garden, or has
# to be contained. *Leave out plants known to spread* is ticked from the start,
# and leaves out the first two groups. The Canada Anemone and the Boreal Yarrow
# were on this list since V1.44, and lost their mark when they were filed under
# newer names (F450).
_SPREAD_BY_SPECIES.update({
    # By roots or runners: takes over a bed, or has to be contained.
    **dict.fromkeys((
        "Populus balsamifera", "Calamagrostis canadensis", "Achillea borealis",
        "Anemonastrum canadense", "Typha latifolia", "Solidago lepida",
        "Chamaenerion angustifolium", "Euthamia graminifolia",
        "Lysimachia ciliata", "Thermopsis rhombifolia", "Helianthus tuberosus",
        "Solidago gigantea", "Stachys pilosa", "Helianthus maximiliani",
        "Salix exigua", "Galium boreale", "Helianthus nuttallii",
        "Matteuccia struthiopteris", "Anaphalis margaritacea",
        "Spartina pectinata", "Solidago missouriensis", "Rosa arkansana",
        "Artemisia ludoviciana", "Rosa acicularis", "Salix interior",
        "Shepherdia argentea", "Elaeagnus commutata",
        "Apocynum androsaemifolium", "Helianthus pauciflorus",
        "Solidago altissima", "Populus tremuloides", "Pascopyrum smithii",
        "Rubus idaeus", "Vicia americana", "Symphyotrichum lanceolatum",
        "Rosa woodsii",
    ), "aggressive_rhizomatous"),
    # By seed, heavily.
    **dict.fromkeys((
        "Elymus canadensis", "Oenothera biennis", "Cerastium arvense",
        "Coreopsis tinctoria", "Grindelia squarrosa", "Heterotheca villosa",
        "Peritoma serrulata", "Blitum capitatum", "Linum lewisii",
    ), "self_seeding"),
    # Slowly, or as a thicket whose suckers are pulled: kept, with more room.
    **dict.fromkeys((
        "Eurybia sibirica", "Corylus cornuta", "Arctostaphylos uva-ursi",
        "Astragalus canadensis", "Prunus virginiana", "Symphoricarpos albus",
        "Viola adunca", "Physostegia parviflora", "Maianthemum amplexicaule",
        "Agastache foeniculum", "Eutrochium maculatum",
        "Symphyotrichum ciliolatum", "Symphyotrichum ericoides",
        "Spiraea alba", "Asclepias ovalifolia", "Prunus pensylvanica",
        "Ratibida columnifera", "Artemisia frigida", "Symphyotrichum puniceum",
        "Salix discolor", "Amelanchier alnifolia", "Asclepias speciosa",
        "Potentilla anserina", "Symphyotrichum laeve", "Carex sprengelii",
        "Solidago rigida", "Geum triflorum", "Symphoricarpos occidentalis",
        "Aralia nudicaulis",
    ), "slow_spreader"),
    # Stays where it is put.
    **dict.fromkeys((
        "Shepherdia canadensis", "Pulsatilla nuttalliana",
        "Dasiphora fruticosa",
    ), "clumping"),
})


def _genus(sci: str) -> str:
    return (sci or "").strip().split(" ")[0]


def _species_key(sci: str) -> str:
    # First two tokens, dropping cultivar quotes — "Prunus cerasus 'Evans'" → "Prunus cerasus".
    parts = (sci or "").strip().split(" ")
    return " ".join(parts[:2])


def _classify(record: dict) -> dict:
    """Return the safety/spread fields to set on this record (may be empty)."""
    sci = record.get("scientific_name", "")
    genus = _genus(sci)
    species = _species_key(sci)
    out: dict = {}

    tox = _TOXIC_BY_SPECIES.get(species) or _TOXIC_BY_GENUS.get(genus)
    if tox:
        pets, humans, source = tox
        out["toxicity_pets"] = pets
        out["toxicity_humans"] = humans
        out["safety_source"] = source

    if species not in _UNARMED_SPECIES and (
            genus in _THORNY_GENERA or species in _THORNY_SPECIES):
        out["has_thorns"] = 1

    spread = _SPREAD_BY_SPECIES.get(species) or _SPREAD_BY_GENUS.get(genus)
    if spread:
        out["spread_habit"] = spread

    return out


def apply_to_file(path: str) -> tuple[int, int]:
    with open(path, "r", encoding="utf-8") as f:
        records = json.load(f)
    classified = 0
    for r in records:
        fields = _classify(r)
        if fields:
            classified += 1
            r.update(fields)
        if _species_key(r.get("scientific_name", "")) in _UNARMED_SPECIES:
            r.pop("has_thorns", None)       # a mark is taken off, not left
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return classified, len(records)


def main() -> int:
    grand = 0
    for path in _FILES:
        if not os.path.exists(path):
            print(f"  (skipped, not found: {path})")
            continue
        n, total = apply_to_file(path)
        grand += n
        print(f"  {os.path.basename(path)}: tagged {n}/{total} records")
    print(f"Done — {grand} records classified for safety/spread.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
