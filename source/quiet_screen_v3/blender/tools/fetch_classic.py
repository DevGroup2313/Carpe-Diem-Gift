"""fetch_classic.py [DEST] : the further photo scans that the classical cities use (land_rome.py, land_athens.py, land_pharos.py), into DEST (default:
../assets beside this folder), after fetch_assets.sh and fetch_hidden.py have brought the ones they share with the other landscapes. All are CC0 (public domain), from Poly Haven
(polyhaven.com). Run it with python3 -I; each file's MD5 is checked against Poly Haven's list. The downloads are data: they are kept apart
from the scripts."""
import hashlib
import json
import os
import sys
import time
import urllib.request

here = os.path.dirname(os.path.abspath(__file__))
dest = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'assets'))
TEXTURES = ('medieval_red_brick', 'stone_pavers')
MODELS = dict(horse_statue_01='1k', marble_bust_01='1k', tree_small_02='1k', searsia_burchellii='1k', pine_tree_01='1k')
MAPS = {'Diffuse': 'diff', 'Rough': 'rough', 'Displacement': 'disp', 'nor_gl': 'nor_gl'}


def get(url, out, md5=None, tries=4):
    if os.path.exists(out) and (md5 is None or hashlib.md5(open(out, 'rb').read()).hexdigest() == md5):
        return True
    os.makedirs(os.path.dirname(out), exist_ok=True)
    why = None
    for k in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=300).read()
            if md5 and hashlib.md5(b).hexdigest() != md5:
                raise ValueError('the MD5 does not agree')
            with open(out, 'wb') as f:
                f.write(b)
            return True
        except Exception as e:
            why = e
            time.sleep(3 * (k + 1))
    print('FAILED', url, why, flush=True)
    return False


def listing(i):
    m = os.path.join(dest, 'meta', i + '.json')
    if not get('https://api.polyhaven.com/files/' + i, m):
        sys.exit(1)
    return json.load(open(m))


good = True
for i in TEXTURES:
    d = listing(i)
    for k, short in MAPS.items():
        f = d.get(k, {}).get('1k', {}).get('jpg')
        if f:
            good &= get(f['url'], os.path.join(dest, 'tex', i, '%s_%s_1k.jpg' % (i, short)), f['md5'])
    print(i, flush=True)
for i, res in MODELS.items():
    f = listing(i)['blend'][res]['blend']
    good &= get(f['url'], os.path.join(dest, 'models', i, os.path.basename(f['url'])), f['md5'])
    for rel, x in (f.get('include') or {}).items():
        rel = os.path.normpath(rel)
        if rel.startswith('..') or os.path.isabs(rel):          # (never outside the asset's own folder)
            continue
        good &= get(x['url'], os.path.join(dest, 'models', i, rel), x['md5'])
    print(i, res, flush=True)
print('assets in', dest if good else dest + ', but some files failed (run it again)')
sys.exit(0 if good else 1)
