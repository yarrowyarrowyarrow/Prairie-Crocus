"""
larval_hosts.py: whether a plant can be an animal's larval host at all
(F544, V5.24).

GloBI's ``hostOf`` is the plant a specimen was taken on. A gall midge's is its
host. A bee's is a flower it visited, a wasp's is a flower it hunted over, and
a dung fly's is where it sat. Read alike, the website said "Lays eggs on it" of
a bumble bee and a goldenrod. So the claim is asked of the animal as well as of
the record: ``scripts/ingest_fauna_edges.py`` files such a record as a visit,
and ``data_quality.validate_plant_fauna`` refuses one that calls it a host.

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md

Qt-free.
"""

#: Animals whose young eat no plant, by genus, each with what they do eat. The
#: bees are known by their group (pollen, in a nest); these are the others the
#: catalogue met.
YOUNG_NOT_ON_PLANTS: dict = {
    "Polistes": "a paper wasp feeds its young insects",
    "Bembix": "a sand wasp feeds its young flies",
    "Aphilanthops": "an ant-hunting wasp feeds its young ants",
    "Euodynerus": "a potter wasp feeds its young caterpillars",
    "Trichodes": "its young live in the nests of bees",
    "Zonitis": "its young live in the nests of bees",
    "Lispe": "its young hunt in wet mud",
    "Helina": "its young live in litter and soil",
    "Scathophaga": "a dung fly's young live in dung",
}


def young_eat_plants(animal: str, taxon: str) -> bool:
    """Whether a plant can be this animal's larval host."""
    return (taxon != "bee"
            and (animal or "").split(" ")[0] not in YOUNG_NOT_ON_PLANTS)
