#!/usr/bin/env python3
"""
picks_from_model_review.py — the 3D model references as each native's
photographs (V3.55; docs/plans/V3.55-the-photographs-arrive.md).

    python scripts/picks_from_model_review.py picks.json
    python scripts/fold_photo_picks.py picks.json --write

V3.48 read every candidate photograph of the region's reviewed natives
(``data/fetched/photo_candidates.json``) and kept the good ones as references
for the 3D models, by what each shows (``data/fetched/model_review.json``,
``refs``). The V3.35 picking page's file never reached a session, so the owner
chose those references as the photographs the app and the website show.

This writes them in the picking page's format, for ``fold_photo_picks.py`` to
check and fold: at most six a plant, one of each kind in turn (flower, whole
plant, fruit, winter, leaves, bark) in the order the review kept them, so the
flower leads (V3.35's D2). A tree, shrub or vine the colour review found has no
showy flower leads with the whole plant instead of a catkin. Where the owner has
said which photograph stands for a plant, it leads and the rest follow in that
order (``LEADS``). A CC0 photograph's
credit, "no rights reserved", gets the uploader's iNaturalist login, as the
older single photographs had. No network; nothing is written but ``picks.json``.

Two tables came with V5.24 (F545). ``READ``: the 51 plants off the region's
list that had no photograph, every candidate of theirs looked at and up to six
kept, in that same order. ``GONE``: photographs taken down since they were
fetched (``scripts/photos_still_up.py`` finds them); the plant's next one takes
the place.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import native_here, photo_picks  # noqa: E402

FETCHED = ROOT / "data" / "fetched"
#: The review's kinds, in turn, and the slot each is filed under.
KINDS = (("flower", "flower"), ("habit", "habit"), ("fruit", "fruit"),
         ("winter", "winter"), ("leaf", "leaf"), ("bark", "bark_stem"))
WOODY = ("tree", "shrub", "vine")
#: The photograph the owner chose to stand for a plant, whatever it shows.
#: The aspen's catkins, dark on a blue sky, read as a spider in the lists of
#: V5.10; its round leaves read as a tree's at a glance (F427, V5.11).
LEADS = {"Populus tremuloides": 678951973}
#: Photographs whose owners have taken them down: their addresses answered 404
#: on 30 December 2026 (the Cut-leaved Anemone's second, the Paper Birch's and
#: the Arum-leaved Arrowhead's third).
GONE = frozenset({396772600, 419527233, 713636848})
#: The plants the review never read, being off the region's list, that had no
#: photograph: ``photograph:slot``, the lead first (V5.24, F545).
READ = {
    "Acer negundo": (
        "281704202:fruit 726652406:habit 375486663:flower 486113480:leaf 602401119:winter"),
    "Andropogon gerardi": (
        "402830172:flower 21863355:habit 4377833:flower 44745225:flower 606946197:winter"),
    "Angelica dawsonii": "112436487:flower 518564796:habit 526605078:flower 22870062:fruit",
    "Arnica cordifolia": "206714854:flower 106668014:habit 112614913:leaf",
    "Arnica lonchophylla": "606351700:flower",
    "Avenula hookeri": "307804134:flower 519300091:habit 518252563:flower",
    "Calamagrostis purpurascens": (
        "742632750:flower 396492719:habit 548621811:flower 540559172:flower"),
    "Calamovilfa longifolia": "154463587:habit 415202558:flower 11789353:habit",
    "Capnoides sempervirens": "683857748:flower 467402539:flower 413955007:leaf 331794125:fruit",
    "Carex raymondii": "23703763:fruit 740203303:flower 400834412:habit",
    "Castilleja lutescens": "137050990:flower 541780259:flower",
    "Crataegus douglasii": (
        "382618488:flower 276419218:habit 151641387:fruit 341376737:bark_stem 589189218:leaf"),
    "Deschampsia cespitosa": "555191146:habit 298842865:flower 156515221:habit 427207555:leaf",
    "Draba incerta": "132742291:flower 2036816:flower",
    "Echinacea angustifolia": "287768467:flower 276725512:habit 700416712:flower 553478519:fruit",
    "Endotropis alnifolia": "8377177:leaf 501021036:leaf 4219248:fruit 587488881:winter",
    "Erigeron caespitosus": "548730162:flower 548732777:habit 417498259:habit",
    "Eriocoma richardsonii": "432175370:habit 471110577:fruit 742573116:habit 662482045:fruit",
    "Eriogonum umbellatum": "222101751:flower 143933437:habit 160915457:fruit 354128253:winter",
    "Erythronium grandiflorum": "110286775:flower 669951850:flower 424473608:fruit",
    "Hedysarum mackenziei": "42106999:flower 6758898:flower 542608047:habit",
    "Helianthus maximiliani": (
        "21877547:flower 438526985:habit 553019502:leaf 170965098:fruit 98056374:flower"),
    "Heuchera cylindrica": "79984752:flower 102916056:habit 425551745:leaf 554831527:fruit",
    "Iliamna rivularis": (
        "106771330:flower 176337967:leaf 411222329:flower 354840770:fruit 541305525:flower"),
    "Juniperus scopulorum": "171263625:fruit 630238520:habit 559055635:leaf 359531306:winter",
    "Mahonia repens": (
        "141256123:flower 295465757:habit 349762019:fruit 615945808:winter 22787:flower"),
    "Oenothera cespitosa": "93495:flower 200494325:flower 279563386:leaf 249053998:flower",
    "Oenothera nuttallii": "411262165:flower 174423424:flower 712917285:habit",
    "Oxytropis monticola": "88284687:flower 78054130:flower 4217803:habit 314670810:leaf",
    "Oxytropis sericea": "338931338:flower 280634902:flower 340106397:habit 46562245:fruit",
    "Oxytropis splendens": "182137257:flower 212411659:habit 276536187:leaf 254971688:flower",
    "Packera cana": "717743:flower 518838370:flower 301887520:leaf 209186940:fruit",
    "Pediomelum esculentum": "172171417:flower 8678925:habit 526394737:leaf 416811703:fruit",
    "Penstemon eriantherus": "661813123:flower 615155493:habit 661808545:flower 388419349:leaf",
    "Penstemon lyallii": "28368432:flower 528724088:flower 528313133:habit 354935102:flower",
    "Peritoma serrulata": (
        "206644253:flower 220070131:habit 335260498:fruit 529086868:leaf 197404913:flower"),
    "Phacelia sericea": (
        "261660005:flower 301724282:habit 233475167:leaf 429554153:fruit 29783384:flower"),
    "Phlox hoodii": "108824312:flower 494581308:habit 272786294:leaf",
    "Physostegia parviflora": "304635890:flower 4608212:habit 231961392:flower",
    "Piptatherum canadense": "738076610:fruit 707046022:habit 274907832:habit",
    "Populus angustifolia": "588919431:habit 381922879:leaf 398627915:fruit 177246:bark_stem",
    "Populus deltoides": (
        "296800435:habit 281695816:leaf 490868061:flower 39325100:fruit 241935992:bark_stem "
        "351564397:winter"),
    "Rubus pedatus": "705057257:flower 660462395:leaf 252017502:fruit 47523873:habit",
    "Salix amygdaloides": "30609383:leaf 637615164:flower 518940393:leaf",
    "Salix brachycarpa": "301972367:flower 538637816:habit 426627197:fruit 320710816:leaf",
    "Spartina gracilis": "213667342:flower 329884398:habit 329884294:flower 329242000:flower",
    "Spartina pectinata": "23577945:flower 22265965:habit 4419519:flower 28445815:winter",
    "Sphaeralcea coccinea": "398505409:flower 59087747:habit 279375847:leaf 398515129:flower",
    "Townsendia parryi": "207771120:flower 8230301:habit 528254759:flower",
    "Ulmus americana": (
        "262470616:habit 12192109:leaf 258924442:fruit 260412410:flower 429534737:leaf"),
    "Viola orbiculata": "399264528:flower 46448021:leaf 218683458:flower",
}


def _order(row: dict, check: dict) -> tuple:
    if (row.get("plant_type") in WOODY
            and check.get("verdict") == "no_showy_flower"):
        return (KINDS[1], KINDS[0]) + KINDS[2:]
    return KINDS


def _credit(cand: dict) -> str:
    credit = " ".join((cand.get("attribution") or "").split())
    if credit.lower() == "no rights reserved" and cand.get("user"):
        credit += f", uploaded by {cand['user']}"
    return credit


def _by_id(candidates: dict) -> dict:
    return {str(c["photo"]): c for group in candidates.values()
            for c in group}


def _pick(cand: dict, slot: str) -> dict:
    return {"photo": cand["photo"], "url": cand["url"], "slot": slot,
            "attribution": _credit(cand), "license": cand["license"],
            "taken_on": cand.get("taken_on") or ""}


def picks_for(refs: dict, candidates: dict, order: tuple) -> list:
    by_id = _by_id(candidates)
    queues = {kind: [str(p) for p in refs.get(kind) or []
                     if int(p) not in GONE]
              for kind, _slot in order}
    picked, seen = [], set()
    while len(picked) < photo_picks.MAX_PICKS and any(queues.values()):
        for kind, slot in order:
            queue = queues[kind]
            while queue and queue[0] in seen:
                queue.pop(0)
            if not queue or len(picked) == photo_picks.MAX_PICKS:
                continue
            pid = queue.pop(0)
            seen.add(pid)
            picked.append(_pick(by_id[pid], slot))
    return picked


def build() -> dict:
    candidates = json.loads((FETCHED / "photo_candidates.json")
                            .read_text(encoding="utf-8"))
    review = json.loads((FETCHED / "model_review.json")
                        .read_text(encoding="utf-8"))
    master = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    checks = json.loads((ROOT / "data" / "flower_colour_checks.json")
                        .read_text(encoding="utf-8"))["checks"]
    answers = {}
    for sci in sorted(native_here.native_names()):
        if sci not in review or sci not in candidates:
            continue
        picks = picks_for(review[sci]["refs"], candidates[sci]["groups"],
                          _order(master[sci], checks.get(sci, {})))
        if picks:
            lead = LEADS.get(sci)
            picks.sort(key=lambda p: p["photo"] != lead)     # keeps the rest
            answers[sci] = {"picks": picks}
    for sci, words in READ.items():
        by_id = _by_id(candidates[sci]["groups"])
        answers[sci] = {"picks": [_pick(by_id[pid], slot) for pid, slot in
                                  (word.split(":") for word in words.split())]}
    return {"about": "V3.48's model references as display photographs "
                     "(V3.55, the owner's choice), and the 51 plants off "
                     "the region's list that had none (V5.24)",
            "answers": answers}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out", type=Path, help="where to write the picks file")
    args = ap.parse_args(argv)
    payload = build()
    args.out.write_text(json.dumps(payload, indent=1, ensure_ascii=False)
                        + "\n", encoding="utf-8")
    leads = collections.Counter(a["picks"][0]["slot"]
                                for a in payload["answers"].values())
    total = sum(len(a["picks"]) for a in payload["answers"].values())
    print(f"{len(payload['answers'])} plants, {total} photographs; "
          f"leading with {dict(leads)}. Wrote {args.out}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
