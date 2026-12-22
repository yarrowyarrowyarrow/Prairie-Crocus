"""Scenes for measuring the woody bodies: the 44 plants of the brief, each
once, at its grown size, with the `drawn` block build_scene's own habit
functions write. Writes scene_grown.json and scene_young.json beside this
file. Reads the repository; writes nothing in it (run with python3 -B)."""
import json
import os
import sys

REPO = "/home/user/Prairie-Crocus"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO)

from src.shrub_habit import apply_shrub_habits      # noqa: E402
from src.tree_habit import apply_tree_habits        # noqa: E402
from src.vine_habit import apply_vine_habits        # noqa: E402

brief = json.load(open(os.path.join(HERE, "..", "brief.json")))["woody_plants_on_the_list"]
rows = {r.get("scientific_name"): r for r in json.load(open(os.path.join(REPO, "data", "plants_master.json")))}


def plant(i, b, x, y, f=1.0, tag=""):
    r = rows[b["scientific_name"]]
    parts = b["scientific_name"].replace("'", " ").split()
    H, W = float(b["grown_height_m"]), float(b["grown_width_m"])
    return {
        "plant_id": i, "common_name": b["common_name"] + tag, "x": x, "y": y,
        "height_m": round(H * f, 3), "canopy_m": round(W * f, 3),
        "plant_type": r["plant_type"], "genus": parts[0].lower(),
        "species": " ".join(parts[:2]).lower(),
        "foliage_type": (r.get("deciduous_evergreen") or "deciduous").lower(),
        "scale_factor": f, "spread_factor": 1.0, "spread_rate": 0.0,
        "growth_curve": r.get("growth_curve") or "steady",
        "color": r.get("leaf_color") or "#4f7a3a",
        "flower_color": "", "flower_form": "none", "bloom_start": 0, "bloom_end": 0,
        "fruit_color": "", "fruit_form": "", "fruit_start": 0, "fruit_end": 0,
        "bark_color": r.get("bark_color") or "", "fall_color": r.get("fall_color") or "",
        "bark_texture": r.get("bark_texture") or "", "leaf_surface": r.get("leaf_surface") or "",
        "leaf_size_cm": r.get("leaf_size_cm"), "mature_height_m": H, "mature_canopy_m": W,
        "leaf_shape": r.get("leaf_shape") or "", "leaf_arrangement": r.get("leaf_arrangement") or "",
        "branching": r.get("branching") or "", "growth_form": r.get("growth_form") or "",
        "woody_stems": r.get("woody_stems"), "crown_shape": r.get("crown_shape") or "",
        "crown_clear": r.get("crown_clear"), "limb_habit": r.get("limb_habit") or "",
        "leaf_data_source": r.get("leaf_data_source") or "",
        "opacity": 1.0, "health": 1.0, "health_state": "healthy",
    }


def scene(plants):
    apply_vine_habits(plants)
    apply_shrub_habits(plants)
    apply_tree_habits(plants)
    xs = [p["x"] for p in plants] + [0]
    ys = [p["y"] for p in plants] + [0]
    return {
        "version": 1, "year": 0, "month": 7, "origin": {"lat": 53.5232, "lng": -113.5263},
        "bounds": {"min_x": min(xs) - 15, "min_y": min(ys) - 15, "max_x": max(xs) + 15, "max_y": max(ys) + 15},
        "focus": None, "views": {}, "boundary": None, "plants": plants, "buildings": [],
        "structures": [], "ground": "meadow", "surfaces": [], "lines": [], "season": None,
        "timeline_notes": None, "stage": None, "street": None, "terrain": None,
        "sun": {"azimuth_deg": 180.0, "altitude_deg": 55.0}, "is_night": False, "wind": None,
    }


# Every plant once, grown, on a grid; each vine beside a shrub it can climb.
grown, at = [], {}
woody = [b for b in brief if rows[b["scientific_name"]]["plant_type"] != "vine"]
vines = [b for b in brief if rows[b["scientific_name"]]["plant_type"] == "vine"]
for k, b in enumerate(woody):
    x, y = (k % 7) * 16.0 - 48.0, (k // 7) * 16.0 - 48.0
    grown.append(plant(len(grown) + 1, b, x, y))
    at[b["common_name"]] = grown[-1]
hosts = ["Red Osier Dogwood", "Saskatoon Berry"]
for b, h in zip(vines, hosts):
    host = at[h]
    grown.append(plant(len(grown) + 1, b, host["x"] + host["canopy_m"] / 2 + 0.1, host["y"]))
json.dump(scene(grown), open(os.path.join(HERE, "scene_grown.json"), "w"))

# The same species part grown: at a quarter and at 55% of its grown size
# (the 0.4 and the 0.7 tier), a few of them.
young, n = [], 0
pick = ["Paper Birch", "Trembling Aspen", "White Spruce", "Jack Pine", "Balsam Poplar", "Pin Cherry",
        "Pussy Willow", "Saskatoon Berry", "Chokecherry", "Red Osier Dogwood", "Common Juniper"]
ids = {p["common_name"]: p["plant_id"] for p in grown}
for name in pick:
    b = next(q for q in brief if q["common_name"] == name)
    for f in (0.25, 0.55):
        young.append(plant(ids[name], b, (n % 6) * 14.0 - 35.0, (n // 6) * 14.0 - 21.0, f, " @%.2f" % f))
        n += 1
json.dump(scene(young), open(os.path.join(HERE, "scene_young.json"), "w"))
print("grown", len(grown), "young", len(young))
print("bodies:", sorted({(p.get("drawn") or {}).get("body") or (p.get("drawn") or {}).get("habit") or "none" for p in grown}))
for p in grown:
    d = p.get("drawn") or {}
    print("%-40s %-11s %-6s %-9s %s" % (p["common_name"], p["plant_type"], d.get("body") or d.get("habit"),
                                        d.get("form") or "", {k: d[k] for k in ("stems", "trunks", "crown", "clear", "limbs", "spray", "ground", "catkins_hang") if k in d}))
