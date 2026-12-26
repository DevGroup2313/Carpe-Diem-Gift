"""captions.py : the cities' names and lines in the eight languages. words(city) gives {place: {'n': {lang: name}, 'l': {lang: line}}} and the
city's own name and part; it stops when a language misses a place, names one that is not there, or leaves a line empty."""
import importlib.util, json, os, re
P = os.path.dirname(os.path.abspath(__file__)) + '/'
LANGS = ('fr', 'ht', 'es', 'pt', 'it', 'nl', 'de')
def _load(f):
    s = importlib.util.spec_from_file_location(f, P + f + '.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.W
def _all():
    W = {}
    for f in ('words_a', 'words_b'):
        for lang, text in _load(f).items():
            city = None
            for row in text.strip().split('\n'):
                a = [x.strip() for x in row.split('|')]
                assert len(a) == 3 and all(a), (lang, row)
                if lang == 'fr': a = [re.sub(r' ([;:!?»])', '\u00a0\\1', x) for x in a]
                assert "'" not in row, (lang, 'a straight apostrophe', row)
                if a[0][0] == '@': city = a[0][1:]; W.setdefault(city, {})[lang] = {'': (a[1], a[2])}
                else:
                    assert a[0] not in W[city][lang], (lang, city, a[0], 'twice'); W[city][lang][a[0]] = (a[1], a[2])
    return W
_W = _all()
def words(d):
    """d: the city's English file"""
    ids = [p[0] for p in d['places']]; w = _W[d['id']]; assert set(w) == set(LANGS), (d['id'], set(LANGS) - set(w))
    for l in LANGS:
        have = [k for k in w[l] if k]; assert sorted(have) == sorted(ids), (d['id'], l, set(ids) ^ set(have))
    out = {p[0]: {'n': dict([('en', p[5])] + [(l, w[l][p[0]][0]) for l in LANGS]), 'l': dict([('en', p[6])] + [(l, w[l][p[0]][1]) for l in LANGS])} for p in d['places']}
    return out, dict(d['name'], **{l: w[l][''][0] for l in LANGS}), dict(d['part'], **{l: w[l][''][1] for l in LANGS})
if __name__ == '__main__':
    n = 0; long = []
    for c in ('babylon', 'rome', 'pharos', 'athens'):
        d = json.load(open(P + c + '.json')); o, name, part = words(d); n += len(o)
        for k, v in o.items():
            en = len(v['l']['en'])
            for l in LANGS:
                if len(v['l'][l]) > max(1.62 * en, en + 45): long.append((c, k, l, en, len(v['l'][l])))
        print(c, len(o), 'places;', ' / '.join(name.values()), ';', ' / '.join(part.values()))
    print(n, 'places in', 1 + len(LANGS), 'languages; much longer than the English:', long)
