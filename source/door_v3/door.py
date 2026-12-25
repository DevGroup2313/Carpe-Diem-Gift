"""The introduction doors of Carpe Diem, the Forge and Inkwell (door_v3, approved by the owner on 25 December 2026: "I really like
the new previews for all the apps' introduction door. Please build them into Carpe Diem, the Forge and Inkwell").

Each door fills the screen and carries one rendered still life as its emblem, on a faint engraved plate, with the app's name
beneath it like a cabinet's label: Carpe Diem's brass hourglass on two navy books (press it and it turns over), the Forge's anvil
with its glowing bar and hammer (press it and sparks fly), Inkwell's brass and navy inkwell with its quill and a sealed letter
(press it and a flourish of ink is written beneath it). Each has its own Day look and its own Night look (its pictures too, lit
by a window by Day and by a lamp or a candle by Night), and follows the theme at once. Nothing moves at rest; Minimal motion
stills everything.

The parts, all in this folder:
  door_base.css, cd_look.css, forge_look.css, door_full.js   the door of Carpe Diem and the Forge (one page code, two looks)
  door_fit.py                                                the door of Carpe Diem and the Forge grows with the screen
  ink_look.css, ink_full.js                                  Inkwell's door
  plates.json (mk_plates.py)                                 the three engraved plates, drawn in SVG
  pack.json (blend/pack.py)                                  the pictures, rendered in Blender (blend/*_scene.py), as WebP
  fonts/                                                     Cinzel and Cormorant Garamond (SIL Open Font Licence 1.1)

Used by the passes that build the doors in (Carpe Diem 1114, the Forge 668, Inkwell 7.55):
  cd_blocks(app, page_text) -> (page_text with the door's edits, the blocks to put before </body>)     app: 'cd' or 'forge'
  ink_blocks() -> the blocks to put before Inkwell's </body>"""
import base64, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MARK = 'id="cd-door-full-css"'
INK_MARK = 'id="ink-door-full-css"'


def _read(name):
    return open(os.path.join(HERE, name), encoding='utf-8').read()


def _fonts():
    v = {}
    for f in ('cinzel-600', 'cormorant-500', 'cormorant-500i', 'cormorant-600', 'cormorant-700'):
        v['font_' + f.replace('-', '')] = base64.b64encode(open(os.path.join(HERE, 'fonts', f + '.woff2'), 'rb').read()).decode('ascii')
    return v


def _fill(css, values):
    # the selector words are put in first, then the pictures and fonts (their base64 could hold the letters DOOR or NIGHT by chance)
    for k, v in values.items():
        css = css.replace('{{' + k + '}}', v)
    if '{{' in css:
        raise SystemExit('door: a placeholder is left: ' + css[css.index('{{'):css.index('{{') + 40])
    return css


def _safe(*texts):
    for t in texts:
        for bad in ('</style', '</script', '<!--'):
            if bad in t:
                raise SystemExit('door: %r inside a block' % bad)


# the door stays where it is and the size it is while it fills the screen (the door of 1048 could be moved and sized by hand)
_FULL = "(d && !d.classList.contains('cdx-full'))"
_EDITS = [
    ("function modal() { var d = host(); return d ? d.querySelector('.modal') : null; }",
     "function modal() { var d = host(); return " + _FULL + " ? d.querySelector('.modal') : null; }", 1, 'cd-door-move-1048'),
    ("  function modal() {\n    var d = document.getElementById('cd-door') || document.getElementById('demo-entry');\n"
     "    return d ? d.querySelector('.modal') : null;\n  }",
     "  function modal() {\n    var d = document.getElementById('cd-door') || document.getElementById('demo-entry');\n"
     "    return " + _FULL + " ? d.querySelector('.modal') : null;\n  }", 2, None),
    ("  function save(w, h) {\n    try {\n      if (w < MINW",
     "  function save(w, h) {\n    try {\n      var fd = document.getElementById('cd-door'); if (fd && fd.classList.contains('cdx-full')) return;\n"
     "      if (w < MINW", 2, None),
]


def cd_blocks(app, s):
    """Carpe Diem's or the Forge's door: the page's edits made (each found as often as written, or it stops), and the blocks."""
    if app not in ('cd', 'forge'):
        raise SystemExit('door: no such app ' + app)
    if MARK in s:
        raise SystemExit('door: the page has the door already')
    for old, new, times, needs in _EDITS:
        if needs and ('id="%s"' % needs) not in s:
            continue
        n = s.count(old)
        if n != times:
            raise SystemExit('door: %r found %d times, not %d' % (old[:50], n, times))
        s = s.replace(old, new)
    pack = json.load(open(os.path.join(HERE, 'pack.json')))
    plates = json.load(open(os.path.join(HERE, 'plates.json')))
    v = _fonts()
    for a in ('cd', 'forge'):
        v.update(pack[a]['img'])
    v['cd_ar'] = str(pack['cd']['ar'])
    v['cd_pivot'] = '%.2f%% %.2f%%' % (pack['cd']['pivot'][0] * 100, pack['cd']['pivot'][1] * 100)
    v['cd_px'] = '%.2f%%' % (pack['cd']['pivot'][0] * 100)
    v['cd_py'] = '%.2f%%' % (pack['cd']['pivot'][1] * 100)
    v['forge_ar'] = str(pack['forge']['ar'])
    v['forge_sx'] = '%.2f%%' % (pack['forge']['spark'][0] * 100)
    v['forge_sy'] = '%.2f%%' % (pack['forge']['spark'][1] * 100)
    import door_fit
    css = _read('door_base.css') + '\n' + _read(app + '_look.css') + '\n' + door_fit.fit_css(_read('door_base.css'))
    strong = '.cdx-full.cdx-full:not(#cdx-a):not(#cdx-b):not(#cdx-c)'
    css = css.replace('NIGHT', 'html body[data-theme="night"] #cd-door' + strong).replace('DOOR', 'html body #cd-door' + strong)
    css = _fill(css, v)
    if app == 'cd':
        cfg = {'kind': 'turn', 'plate': plates['cd'],
               'label': {'en': 'Carpe Diem\u2019s hourglass. Press to turn it over.', 'fr': 'Le sablier de Carpe Diem. Appuyez pour le retourner.'},
               'cap': {'en': 'Carpe Diem\u2019s hourglass: press to turn it', 'fr': 'Le sablier de Carpe Diem\u00a0: appuyez pour le retourner'}}
    else:
        cfg = {'kind': 'sparks', 'plate': plates['forge'], 'origin': pack['forge']['spark'],
               'label': {'en': 'The Forge\u2019s anvil. Press to strike sparks.', 'fr': 'L\u2019enclume de la Forge. Appuyez pour faire jaillir des \u00e9tincelles.'},
               'cap': {'en': 'The Forge\u2019s anvil: press to strike sparks', 'fr': 'L\u2019enclume de la Forge\u00a0: appuyez pour faire jaillir des \u00e9tincelles'}}
    stage = 'window.__cdxStage = ' + json.dumps(cfg, ensure_ascii=True) + ';\n'
    js = _read('door_full.js')
    _safe(css, stage, js)
    blocks = ('<style id="cd-door-full-css">\n' + css + '</style>\n<script id="cd-door-stage">\n' + stage + '</script>\n'
              '<script id="cd-door-full">\n' + js + '</script>\n')
    return s, blocks


def ink_blocks():
    """Inkwell's door: the blocks to put before its </body> (its door's own parts are moved by the script, never copied)."""
    pack = json.load(open(os.path.join(HERE, 'pack.json')))
    plates = json.load(open(os.path.join(HERE, 'plates.json')))
    v = {'font_cinzel600': _fonts()['font_cinzel600'], 'ink_ar': str(pack['ink']['ar']),
         'ink_day': pack['ink']['img']['ink_day'], 'ink_night': pack['ink']['img']['ink_night']}
    css = _read('ink_look.css')
    strong = ':not(#inkx-a):not(#inkx-b)'
    css = (css.replace('KBDDOOR', 'html body.kbd #door' + strong).replace('MINDOOR', 'html body[data-motion=minimal] #door' + strong)
              .replace('NIGHT', 'html[data-theme=dark] body #door' + strong).replace('DOOR', 'html body #door' + strong))
    css = _fill(css, v)
    cfg = {'plate': plates['ink'], 'label': 'Inkwell\u2019s inkwell. Press it to write a flourish.', 'cap': 'Inkwell\u2019s inkwell: press it to write'}
    js = 'window.__ikxStage = ' + json.dumps(cfg, ensure_ascii=True) + ';\n' + _read('ink_full.js')
    _safe(css, js)
    return '<style id="ink-door-full-css">\n' + css + '</style>\n<script id="ink-door-full-js">\n' + js + '</script>\n'
