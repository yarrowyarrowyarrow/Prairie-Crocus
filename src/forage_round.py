"""A creature's round in the 3D preview (V4.10, F323).

Design principle P3 (relationships matter more than components) — see
docs/DESIGN_PHILOSOPHY.md.

The owner, of the 3D view: *"The bugs fly around from plant to plant but it is
seemingly arbitrary, so the lines going from plant to bug are not the most
useful."* They were: each creature's route was its anchor, up to three plants
of its best-ranked relationship, and then the home-range patrol of V2.24, two
plants chosen by a seed stride from every plant in the design, there to stop
creatures clumping in one bed. In the worked example two of every three legs
went to a plant the animal has no record with.

A round is instead the plantings that feed it now (``scene_wildlife`` passes
the plant ids that pass the one rule, ``what_it_feeds.out_in``), flower head to
flower head. The anchors, which the least-loaded rule in ``scene_wildlife``
spreads across the plants a species uses, keep the animals apart; a walker or
a crawler keeps to its patch. ``docs/plans/V4.10-creatures-with-somewhere-to-go.md``.
"""

ROUND_STOPS = 5          # the most stops on a round, its anchor included
PATCH_M = 4.0            # how far from its anchor a walker or crawler goes


def foraging_round(anchor: dict, plants: list, tie: dict, ranging: bool,
                   limit: int = ROUND_STOPS) -> list:
    """The plantings a creature visits, in order, its ``anchor`` first.

    ``plants`` is every planting as drawn, ``tie`` the plant ids that feed it
    now (``{plant_id: relationship}``). The nearest planting of each kind it
    uses comes first, so a generalist shows its range rather than five of one
    kind; nearer plantings fill the rest; then the lot is ordered
    nearest-neighbour from the anchor, flower head to flower head. Without
    ``ranging`` (a walker, a crawler) only plantings within ``PATCH_M``."""
    def d2(a, b):
        return (a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2
    near = sorted((q for q in plants
                   if q is not anchor and q.get("plant_id") in tie
                   and (ranging or d2(q, anchor) <= PATCH_M ** 2)),
                  key=lambda q: (d2(q, anchor), str(q.get("plant_id"))))
    picked, kinds = [], {anchor.get("plant_id")}
    for q in near:                      # the nearest of each other kind
        if len(picked) >= limit - 1:
            break
        if q.get("plant_id") not in kinds:
            kinds.add(q.get("plant_id"))
            picked.append(q)
    for q in near:                      # then nearer plantings to fill
        if len(picked) >= limit - 1:
            break
        if all(q is not k for k in picked):
            picked.append(q)
    order, at = [anchor], anchor
    while picked:
        nxt = min(picked, key=lambda q: d2(q, at))
        picked.remove(nxt)
        order.append(nxt)
        at = nxt
    return order


def stop(pl: dict, tie: dict) -> dict:
    """A route point's plant: its id, its name and what the animal does there."""
    pid = pl.get("plant_id")
    return {"id": pid, "name": pl.get("common_name", ""),
            "rel": tie.get(pid, "")}
