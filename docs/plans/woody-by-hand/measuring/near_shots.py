#!/usr/bin/env python3
"""Close pictures of the woody plants as the general layers draw them now: at the
crown's surface (where the flowers and fruit are carried), at the stems' foot and
at a trunk, which tools/hand_models/shoot.py's three cameras do not reach on a
plant several metres across. Writes only under the folder given. Read-only on
the repository: it imports shoot.py, model_references.py and render_yard.py.

    python3 near_shots.py OUT [names...]
"""
import json, math, os, subprocess, sys
from pathlib import Path

ROOT = Path('/home/user/Prairie-Crocus')
HERE = ROOT / 'tools' / 'hand_models'
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(HERE))
os.chdir(ROOT)

TH = math.radians(50)            # the bearing the camera stands on: east of south, the lit side
CS, SN = math.cos(TH), math.sin(TH)


def surf(c, h, u, env, dist, lift=0.25):
    """A camera `dist` outside the crown's surface at `u` of the height."""
    r = 0.47 * c * env
    T = [r * CS, u * h, r * SN]
    C = [(r + dist) * CS, u * h + lift * dist, (r + dist) * SN]
    return C, T


# plant -> [(month, name, at, looks_at, fov)]
def plan(sci, h, c):
    P = []
    def add(month, name, at, to, fov=None):
        P.append((month, name, at, to, fov))
    def two(month, tag, u, env):
        a, t = surf(c, h, u, env, 0.7); add(month, tag + '_surf', a, t)
        a, t = surf(c, h, u, env, 0.28, 0.15); add(month, tag + '_macro', a, t)
    foot = ([0.55 * max(1.0, c * 0.35), 0.55, 0.75 * max(1.0, c * 0.35)], [0, 0.35, 0])
    if sci == 'Salix discolor':
        two(3, 'bud', 0.7, 0.85); two(4, 'catkin', 0.7, 0.85); two(7, 'leaf', 0.6, 0.9)
        add(1, 'foot', *foot)
    elif sci == 'Rubus idaeus':
        two(7, 'flower', 0.65, 0.95); two(8, 'fruit', 0.65, 0.95); add(1, 'foot', [0.5, 0.5, 0.7], [0, 0.4, 0])
    elif sci == 'Amelanchier alnifolia':
        two(5, 'flower', 0.6, 0.9); two(7, 'fruit', 0.6, 0.9); add(1, 'foot', *foot)
    elif sci == 'Prunus virginiana':
        two(5, 'flower', 0.6, 0.98); two(8, 'fruit', 0.6, 0.98); two(7, 'green', 0.6, 0.98); add(1, 'foot', *foot)
    elif sci == 'Rosa woodsii':
        two(7, 'flower', 0.7, 0.9); two(9, 'fruit', 0.7, 0.9); add(1, 'foot', [0.9, 0.6, 1.1], [0.4, 0.5, 0.4])
    elif sci == 'Dasiphora fruticosa':
        two(7, 'flower', 0.45, 0.85); two(10, 'seed', 0.45, 0.85)
    elif sci == 'Viburnum opulus':
        two(5, 'flower', 0.6, 0.98); two(9, 'fruit', 0.6, 0.98); add(1, 'foot', *foot)
    elif sci == 'Cornus sericea':
        two(7, 'flower', 0.6, 0.98); two(8, 'fruit', 0.6, 0.98); add(1, 'foot', *foot)
    elif sci == 'Elaeagnus commutata':
        two(6, 'flower', 0.6, 0.9); two(8, 'fruit', 0.6, 0.9); add(1, 'foot', *foot)
    elif sci == 'Symphoricarpos albus':
        two(7, 'flower', 0.6, 0.95); two(9, 'fruit', 0.6, 0.95); add(1, 'foot', [0.6, 0.5, 0.8], [0, 0.4, 0])
    elif sci == 'Juniperus communis':
        two(9, 'fruit', 0.4, 0.85); add(5, 'above', [0.3, 2.6, 1.6], [0, 0.4, 0])
    elif sci == 'Lonicera involucrata':
        two(7, 'flower', 0.6, 0.95); two(8, 'fruit', 0.6, 0.95)
    elif sci == 'Betula papyrifera':
        add(7, 'trunk', [1.3, 1.5, 1.5], [0, 1.4, 0]); add(7, 'trunk_near', [0.45, 1.5, 0.55], [0, 1.45, 0])
        add(1, 'trunk_winter', [1.3, 1.5, 1.5], [0, 1.4, 0])
        a, t = surf(c, h, 0.45, 0.8, 0.8); add(7, 'leaf_surf', a, t)
        a, t = surf(c, h, 0.45, 0.8, 0.3, 0.15); add(7, 'leaf_macro', a, t)
        a, t = surf(c, h, 0.45, 0.8, 0.8); add(5, 'catkin_surf', a, t)
        add(7, 'under', [2.5, 1.6, 6.0], [0, 9.0, 0])
    elif sci == 'Pinus banksiana':
        add(5, 'trunk', [1.3, 1.5, 1.5], [0, 1.4, 0]); add(5, 'trunk_near', [0.5, 1.5, 0.6], [0, 1.45, 0])
        a, t = surf(c, h, 0.6, 0.95, 0.9); add(8, 'needle_surf', a, t)
        a, t = surf(c, h, 0.6, 0.95, 0.3, 0.15); add(8, 'needle_macro', a, t)
        add(8, 'under', [2.0, 1.6, 5.0], [0, 8.0, 0])
    elif sci == 'Populus balsamifera':
        add(7, 'trunk', [1.6, 1.5, 1.9], [0, 1.4, 0]); add(7, 'trunk_near', [0.6, 1.5, 0.75], [0, 1.45, 0])
        a, t = surf(c, h, 0.6, 0.9, 0.9); add(4, 'catkin_surf', a, t)
        a, t = surf(c, h, 0.6, 0.9, 0.3, 0.15); add(4, 'catkin_macro', a, t)
        a, t = surf(c, h, 0.6, 0.9, 0.9); add(7, 'leaf_surf', a, t)
        add(7, 'under', [4.0, 1.6, 9.0], [0, 12.0, 0])
    elif sci == 'Salix bebbiana':
        add(4, 'trunk', [1.1, 1.2, 1.3], [0, 1.0, 0])
        a, t = surf(c, h, 0.6, 0.9, 0.8); add(4, 'catkin_surf', a, t)
        a, t = surf(c, h, 0.6, 0.9, 0.28, 0.15); add(4, 'catkin_macro', a, t)
        a, t = surf(c, h, 0.6, 0.9, 0.8); add(7, 'leaf_surf', a, t)
    elif sci in ('Lonicera dioica', 'Clematis occidentalis'):
        # On the host's south-east side (sprite_gallery._VINE_SIDE 0.8, -0.6: viewer x 0.8, z 0.6).
        for month, tag in ((7 if sci.startswith('Lonicera') else 5, 'flower'), (8, 'fruit')):
            add(month, tag + '_surf', [1.75, 1.9, 1.3], [1.15, 1.6, 0.86])
            add(month, tag + '_macro', [1.42, 1.72, 1.06], [1.15, 1.6, 0.86])
            add(month, tag + '_side', [2.6, 1.6, 2.6], [0.9, 1.3, 0.67])
            add(month, tag + '_ground', [-3.0, 0.55, 0.75], [-3.45, 0.12, 0.0])
            add(month, tag + '_ground_macro', [-3.3, 0.3, 0.3], [-3.45, 0.12, 0.0])
    return P


def main():
    import render_yard as ry
    import model_references as mr
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    names = sys.argv[2:]
    rows = {r['scientific_name']: r for r in json.loads((ROOT / 'data' / 'plants_master.json').read_text(encoding='utf-8'))}
    ry.use_throwaway_database()
    routes, shots = {}, []
    for i, sci in enumerate(names):
        row = rows[sci]; slug = mr.slug(sci)
        scenes = {}
        first = mr.scene_for(row, i, 7, by_rule=True)
        subject = mr._subject(first, row)
        h, c = float(subject.get('height_m') or 0.3), float(subject.get('canopy_m') or 0.3)
        for month, name, at, to, fov in plan(sci, h, c):
            if month not in scenes:
                scenes[month] = mr.scene_for(row, i, month, by_rule=True)
                routes[f'/__yard/{slug}_{month}.json'] = scenes[month]
            nm = f'{slug}_m{month}_{name}'
            shots.append({'name': nm, 'scene': f'/__yard/{slug}_{month}.json', 'at': at, 'looks_at': to,
                          'fov': fov, 'out': str(out / f'{nm}.jpg')})
    shots.sort(key=lambda s: s['scene'])
    job = out / 'job.json'
    job.write_text(json.dumps({'px': 800, 'shots': shots, 'draw': ''}), encoding='utf-8')
    server = ry.Server(routes)
    try:
        base = server.url('/x').rsplit('/x', 1)[0]
        run = subprocess.run(['node', str(HERE / 'shot.cjs'), base, str(job)], capture_output=True, text=True,
                             encoding='utf-8', timeout=3000)
    finally:
        server.stop()
    counts = {}
    for line in run.stdout.splitlines():
        if line.startswith('{'):
            got = json.loads(line); counts[got['name']] = got['triangles']
        else:
            print(line)
    (out / 'counts.json').write_text(json.dumps(counts, indent=1), encoding='utf-8')
    print(len(counts), 'of', len(shots), 'pictures in', out)
    if run.returncode:
        print(run.stderr[-2000:])


if __name__ == '__main__':
    main()
