"""Pictures of bark as the general layers draw it now (nothing in the repository is changed).

    python bark_shots.py OUT

A tree at the scene's origin (as on the reference page and in the hand-model
tools' specimen scenes) and the same tree moved, because 01b-surface.js adds a
per-instance offset to the bark lookup. Uses tools/hand_models/shot.cjs."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path('/home/user/Prairie-Crocus')
for p in (ROOT, ROOT / 'scripts', ROOT / 'tools' / 'hand_models'):
    sys.path.insert(0, str(p))

import model_references as mr  # noqa: E402
import render_yard as ry  # noqa: E402

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
ry.use_throwaway_database()
rows = {r['scientific_name']: r for r in json.loads((ROOT / 'data' / 'plants_master.json').read_text(encoding='utf-8'))}
routes, shots = {}, []


def add(sci, month, tag, move, cams):
    row = rows[sci]
    scene = mr.scene_for(row, len(routes), month, by_rule=True)
    dx, dy = move
    for q in scene['plants']:
        q['x'] = round(q['x'] + dx, 2)
        q['y'] = round(q['y'] + dy, 2)
        d = q.get('drawn') or {}
        if d.get('x') is not None:
            d['x'] = round(d['x'] + dx, 2)
            d['y'] = round(d['y'] + dy, 2)
    p = mr._subject(scene, row)
    url = f'/__yard/{mr.slug(sci)}_{tag}.json'
    routes[url] = scene
    print(sci, tag, 'at', p['x'], p['y'], 'h', p['height_m'], 'c', p['canopy_m'], 'bark', p.get('bark_texture'), p.get('bark_color'),
          'drawn', (p.get('drawn') or {}).get('body'))
    for name, at, look, fov in cams(float(p['height_m']), float(p['canopy_m'])):
        full = f'{mr.slug(sci)}_{tag}_{name}'
        shots.append({'name': full, 'scene': url, 'at': [at[0] + dx, at[1], at[2] - dy],
                      'looks_at': [look[0] + dx, look[1], look[2] - dy], 'fov': fov, 'out': str(out / f'{full}.jpg')})


def trunk(h, c):
    return [('trunk2m', [1.2, 1.5, 1.6], [0, 1.3, 0], None),
            ('trunkclose', [0.42, 1.45, 0.55], [0, 1.4, 0], None)]


def trunk_and_whole(h, c):
    s = max(h, c)
    return trunk(h, c) + [('whole', [0.13 * (s * 1.7), 0.45 * h + 0.33 * (s * 1.7), s * 1.7], [0, 0.5 * h, 0], None),
                          ('under', [0.9, 1.6, 1.2], [0, 0.55 * h, 0], None)]


def stems(h, c):
    return [('stems', [0.5, 0.7, 0.7], [0, 0.45, 0], None)]


add('Betula papyrifera', 7, 'origin', (0, 0), trunk_and_whole)
add('Betula papyrifera', 7, 'moved', (5.0, 7.0), trunk)
add('Populus balsamifera', 7, 'origin', (0, 0), trunk)
add('Populus balsamifera', 7, 'moved', (-3.4, -9.2), trunk)
add('Pinus banksiana', 7, 'moved', (5.0, 7.0), trunk)
add('Cornus sericea', 1, 'origin', (0, 0), stems)
add('Cornus sericea', 1, 'moved', (5.0, 7.0), stems)

job = out / 'job.json'
job.write_text(json.dumps({'px': 640, 'shots': shots, 'draw': ''}), encoding='utf-8')
server = ry.Server(routes)
try:
    base = server.url('/x').rsplit('/x', 1)[0]
    run = subprocess.run(['node', str(ROOT / 'tools' / 'hand_models' / 'shot.cjs'), base, str(job)],
                         capture_output=True, text=True, encoding='utf-8', timeout=900)
finally:
    server.stop()
print(run.stdout[-4000:])
print(run.stderr[-2000:])
