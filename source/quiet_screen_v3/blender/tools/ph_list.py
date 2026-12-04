"""ph_list.py META_DIR KIND ID... : print 'url<TAB>relative path<TAB>md5' for each file to fetch.
KIND tex: the 1k jpg maps (diffuse, roughness, displacement, GL normal) of each texture;
KIND model: the 1k .blend of each model and the textures it includes."""
import json, os, sys
meta_dir, kind, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
for i in ids:
    d = json.load(open(os.path.join(meta_dir, i + '.json')))
    if kind == 'tex':
        for key, tag in (('Diffuse', 'diff'), ('Rough', 'rough'), ('Displacement', 'disp'), ('nor_gl', 'nor_gl')):
            f = d[key]['1k']['jpg']
            print('%s\t%s/%s_%s_1k.jpg\t%s' % (f['url'], i, i, tag, f.get('md5', '')))
    else:
        b = d['blend']['1k']['blend']
        print('%s\t%s/%s\t%s' % (b['url'], i, os.path.basename(b['url']), b.get('md5', '')))
        for rel, f in b.get('include', {}).items():
            rel = os.path.normpath(rel)
            if rel.startswith('..') or os.path.isabs(rel):
                continue
            print('%s\t%s/%s\t%s' % (f['url'], i, rel, f.get('md5', '')))
