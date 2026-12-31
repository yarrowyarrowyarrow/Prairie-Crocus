"""One specimen scene a plant and month, as the picture tools build it
(scripts/model_references.scene_for). Writes beside this file only."""
import json, os, sys, tempfile
REPO = "/home/user/Prairie-Crocus"
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = HERE
tempfile.tempdir = HERE
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "scripts"))
os.chdir(REPO)
import model_references as mr
import render_yard as ry
ry.use_throwaway_database()
rows = {r["scientific_name"]: r for r in json.load(open(os.path.join(REPO, "data", "plants_master.json"), encoding="utf-8"))}
for sci, month in (("Prunus virginiana", 5), ("Prunus virginiana", 8), ("Salix discolor", 3)):
    sc = mr.scene_for(rows[sci], 0, month, by_rule=True)
    name = "%s_m%d.json" % (mr.slug(sci), month)
    json.dump(sc, open(os.path.join(HERE, name), "w"))
    p = mr._subject(sc, rows[sci])
    print(name, p["height_m"], p["canopy_m"], (p.get("season") or {}).get("look"), p.get("x"), p.get("y"))
