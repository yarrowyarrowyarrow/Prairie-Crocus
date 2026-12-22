"""How many leaves cover a crown's shell once, at life size, and what they cost with the hand kit's leaf.
The shell and the cover are the woody layers' own (03d-woody.js:389 and WOODY_COVER 0.75; 03e-crowns.js:191-196)."""
import json, math
RATIO = {"needle": 0.03, "awl": 0.05, "scale": 0.25, "linear": 0.06, "lanceolate": 0.22, "elliptic": 0.45, "ovate": 0.62,
         "obovate": 0.55, "orbicular": 0.95, "trifoliate": 0.85, "compound_pinnate": 0.45, "palmately_lobed": 1.0}
def env(shape, t, base):
    if t < base * 0.98: return 0
    u = min(1, max(0, (t - base) / max(0.05, 1 - base)))
    if shape == 'conical': return min(1, (1 - u) * 1.06)
    if shape == 'spire': return min(1, (1 - u) ** 1.25 * 0.9 + 0.22 * math.exp(-((u - 0.86) / 0.07) ** 2))
    if shape == 'rounded': return 0.72 + 0.28 * (u / 0.42) if u < 0.42 else math.sqrt(max(0, 1 - ((u - 0.42) / 0.58) ** 2))
    if shape == 'irregular': return math.sin(math.pi * min(1, u * 0.86 + 0.07)) ** 0.45
    return math.sin(math.pi * min(1, u * 0.92 + 0.05)) ** 0.62
rows = {r['scientific_name']: r for r in json.load(open('/home/user/Prairie-Crocus/data/plants_master.json'))}
brief = json.load(open('/tmp/claude-0/s/546886672340/scratchpad/wfw/brief.json'))['woody_plants_on_the_list']
want = ['Salix discolor', 'Amelanchier alnifolia', 'Prunus virginiana', 'Rosa woodsii', 'Cornus sericea', 'Symphoricarpos albus', 'Betula papyrifera', 'Populus balsamifera', 'Populus tremuloides', 'Picea glauca', 'Pinus banksiana']
print('%-24s %5s %5s %7s %9s %9s %10s %10s %9s %s' % ('plant', 'H m', 'W m', 'leaf cm', 'shell m2', 'leaves', 'x18 tris', 'x4 tris', 'x2 tris', 'general layer at Lifelike'))
for w in brief:
    sci = w['scientific_name']
    if sci not in want: continue
    r = rows[sci]; H = w['grown_height_m']; R = w['grown_width_m'] / 2; L = float(r['leaf_size_cm']) / 100
    shape = r['leaf_shape']; wid = L * RATIO.get(shape, 0.4)
    if r['plant_type'] == 'tree':
        area = sum(2 * math.pi * R * env(r.get('crown_shape'), (i + 0.5) / 24, float(r.get('crown_clear') or 0)) * H / 24 for i in range(24)) * 0.8 + math.pi * R * R * 0.4
        b = (10000 + (24000 - 10000) * max(0, min(1, (H - 5) / 15)))
    else:
        area = math.pi * R * (R + 2 * H) * 0.7
        b = (5000 + (10000 - 5000) * max(0, min(1, (H - 1) / 3)))
    leaf_area = math.pi / 4 * L * wid
    n = 0.75 * area / leaf_area
    print('%-24s %5.1f %5.2f %7.1f %9.1f %9s %10s %10s %9s %s' % (sci, H, 2 * R, L * 100, area, f'{n:,.0f}', f'{n*18:,.0f}', f'{n*4:,.0f}', f'{n*2:,.0f}', f'{b:,.0f} tris'))
