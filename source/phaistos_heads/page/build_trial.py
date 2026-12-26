"""build_trial.py PAGE_DIR OUT_DIR POOL_NEW.js KIND=PLANES_DIR:WORDS.json ... : a released Phaistos (3.85) with the new heads, for pictures and tests only.
PAGE_DIR holds phaistos.html and the files it travels with; POOL_NEW.js is made by pool_cities.py from the released pool.js."""
import base64, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import captions
HERE = os.path.dirname(os.path.abspath(__file__))


def apply(s, new, city_args, log=print):
    """the heads put into a finished Phaistos page s: new is the pool's script made by pool_cities.py, city_args the cities (KIND=PLANES:WORDS)"""
    i = s.find('W.PhxPool = {')
    j = s.find('>', s.rfind('<script', 0, i)) + 1
    k = s.find('</script>', i)
    b0 = s.find('(function (W) {', s.rfind('window.PHX_HEIGHTS=', j, i))       # after the three pictures' lines: the heads' own code
    assert j < b0 < i < k
    cities = {}
    for a in city_args:
        kind, rest = a.split('=')
        d, w = rest.split(':')
        m = json.load(open(d + '/city.json'))
        words = json.load(open(w))
        said, name, part = captions.words(words)
        m['places'] = [dict(id=p[0], az=round((p[1] + p[2]) / 2, 2), w=round((p[2] - p[1]) / 2, 2), el=round((p[3] + p[4]) / 2, 2), h=round((p[4] - p[3]) / 2, 2), n=said[p[0]]['n'], l=said[p[0]]['l']) for p in words['places']]
        planes = {k: 'data:image/webp;base64,' + base64.b64encode(open(d + '/city_%s.webp' % k, 'rb').read()).decode() for k in ('Y_day', 'C_day', 'Y_night', 'C_night', 'A', 'D')}
        cities[kind] = dict(id=words['id'], name=name, part=part, walk=words.get('walk', 0), meta=m, planes=planes)
    ui = open(os.path.join(HERE, 'city_ui.js'), encoding='utf8').read().replace('</script', '<\\/script')
    css = open(os.path.join(HERE, 'cities.css'), encoding='utf8').read()
    s = s[:b0] + 'window.PHX_CITIES=' + json.dumps(cities, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/') + ';\n' + new + '\n' + ui + '\n' + s[k:]
    # Walk in Babylon opened from a page's head: over the whole screen, without the Quiet Screen under it, and back to the page
    q = 'var root=$("ingQuiet");if(!root)return;opener=from||null;'
    if s.count(q) == 1:
        s = s.replace(q, 'var root=alone?D.body:$("ingQuiet");if(!root)return;opener=from||null;')
        q2 = 'W.IngWalk={open:function(){open(null);}'
        assert s.count(q2) == 1, s.count(q2)
        s = s.replace(q2, 'W.IngWalk={open:function(from,where){alone=where||null;open(from||null);}')
        q3 = 'back:t("back")'
        assert s.count(q3) == 1, s.count(q3)
        s = s.replace(q3, 'back:alone&&alone.back||t("back")')
        q4 = 'back.textContent=t("back");'
        assert s.count(q4) == 1, s.count(q4)
        s = s.replace(q4, 'back.textContent=alone&&alone.back||t("back");')
        q5 = 'var layer=null,frame=null,opener=null,watch=null;'
        assert s.count(q5) == 1, s.count(q5)
        s = s.replace(q5, 'var layer=null,frame=null,opener=null,watch=null,alone=null;')
        log('Walk in Babylon can be opened from a head')
    else:
        raise SystemExit('build_trial: the walk\'s open() not found once: %d' % s.count(q))
    i = s.rindex('</body>')
    s = s[:i] + '<style id="phx-cities-css">' + css + '</style>' + s[i:]
    # the heads' instruments (v2): Vocatio's compass for the Guide (made by make_compass.py from Ingenium's modules/r290.js), the regulator
    # for Settings, and what seats them where the medallions stood
    INST = os.path.join(HERE, '..', 'instruments')
    # 3.87: the twelve instruments of Phaistos's own, live (phx_inst3d.js); the copies of Ingenium's (the compass, the regulator in its case,
    # the turret and the movement) are no longer shown
    icss = open(os.path.join(INST, 'phx_inst3d.css'), encoding='utf8').read()
    ijs = open(os.path.join(INST, 'phx_inst3d.js'), encoding='utf8').read()
    i = s.rindex('</body>')
    s = s[:i] + '<style id="phx-inst-css">' + icss + '</style><script>' + ijs.replace('</script', '<\\/script') + '</script>' + s[i:]
    return s, cities


if __name__ == '__main__':
    page, out, pool = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    s = open(os.path.join(page, 'phaistos.html'), encoding='utf8', errors='surrogateescape').read()
    s, cities = apply(s, open(pool, encoding='utf8').read().strip(), sys.argv[4:])
    open(out + '/phaistos.html', 'w', encoding='utf8', errors='surrogateescape').write(s)
    for f in os.listdir(page):
        if f != 'phaistos.html' and not os.path.exists(out + '/' + f):
            os.symlink(os.path.abspath(os.path.join(page, f)), out + '/' + f)
    print('page', os.path.getsize(out + '/phaistos.html'), {k: sum(len(v) for v in c['planes'].values()) for k, c in cities.items()})
