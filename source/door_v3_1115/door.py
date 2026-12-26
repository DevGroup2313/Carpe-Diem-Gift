"""The introduction doors of Carpe Diem, the Forge and Inkwell (door_v3, approved by the owner on 25 December 2026: "I really like
the new previews for all the apps' introduction door. Please build them into Carpe Diem, the Forge and Inkwell").

Each door fills the screen and carries one rendered still life as its emblem, on a faint engraved plate, with the app's name
beneath it like a cabinet's label: Carpe Diem's brass hourglass on two navy books (press it and it turns over), the Forge's anvil
with its glowing bar and hammer (press it and sparks fly), Inkwell's brass and navy inkwell with its quill and a sealed letter
(press it and a flourish of ink is written beneath it). Each has its own Day look and its own Night look (its pictures too, lit
by a window by Day and by a lamp or a candle by Night), and follows the theme at once. Nothing moves at rest; Minimal motion
stills everything.

1115 and 670 (26 December 2026, the owner's words: "redesign the top bars on the introduction doors of Carpe Diem and the Forge ...
give the introduction door of both apps the animated popped out 3D raised look upon hover ... make sure that the introduction doors
for both apps fit with the colour palettes of both Day/Night and Classic/Folio looks"): the keys at the top have a form of their own in
each app, everything that can be pressed has the signature lift, and each door has four looks instead of two.

The parts, all in this folder:
  door_base.css, door_full.js                                the door of Carpe Diem and the Forge: its shape, its lift, its script
  cd_look.css, forge_look.css                                each app's colours and pictures: Classic Day, Folio Day, Classic Night, Folio Night
  bars/base.css, bars/<app>_<form>.css, bars/<app>_vars.css  the keys at the top: what is shared, each form, its colours and pictures
  objects.json (blend/objects.py, blend/pack_obj.py)         the small rendered objects, by Day and by Night, as WebP
  door_fit.py                                                the door of Carpe Diem and the Forge grows with the screen
  ink_look.css, ink_full.js                                  Inkwell's door
  plates.json (mk_plates.py)                                 the three engraved plates, drawn in SVG
  pack.json (blend/pack.py)                                  the pictures, rendered in Blender (blend/*_scene.py), as WebP
  fonts/                                                     Cinzel and Cormorant Garamond (SIL Open Font Licence 1.1)

Used by the passes that build the doors in (Carpe Diem 1114 and 1115, the Forge 668 and 670, Inkwell 7.55):
  cd_blocks(app, page_text) -> (page_text with the door's edits, the blocks to put before </body>)     app: 'cd' or 'forge'
  renew(app, page_text) -> the page_text of 1114, 668 or later with its three blocks taken out and today's put in their place
  ink_blocks() -> the blocks to put before Inkwell's </body>"""
import base64, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MARK = 'id="cd-door-full-css"'
INK_MARK = 'id="ink-door-full-css"'


def _read(name):
    return open(os.path.join(HERE, name), encoding='utf-8').read()


def _fonts():
    v = {}
    for f in ('cinzel-600', 'cinzel-600-full', 'cormorant-500', 'cormorant-500i', 'cormorant-600', 'cormorant-700'):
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
    return s, blocks_only(app)


# the four looks. Folio is body.mode-folio in both apps, Night is body[data-theme="night"]; the door follows both at once
_STRONG = '.cdx-full.cdx-full:not(#cdx-a):not(#cdx-b):not(#cdx-c)'
_WORDS = [   # the longer words first: CDAY, FNIGHT and the rest hold the shorter ones
    ('SYSCALM', 'html body:not([data-fg-motion]):not([data-motion="full"]) #cd-door'),
    ('CALM', 'html body:is([data-motion="minimal"],[data-fg-motion="reduced"]) #cd-door'),
    ('FLAT', 'html body[data-cd-lift-off] #cd-door'),
    ('CNIGHT', 'html body[data-theme="night"]:not(.mode-folio) #cd-door'),
    ('FNIGHT', 'html body.mode-folio[data-theme="night"] #cd-door'),
    ('CDAY', 'html body:not([data-theme="night"]):not(.mode-folio) #cd-door'),
    ('FDAY', 'html body.mode-folio:not([data-theme="night"]) #cd-door'),
    ('NIGHT', 'html body[data-theme="night"] #cd-door'),
    ('DOOR', 'html body #cd-door'),
]
# the forms the keys at the top can take, for the owner to choose from; an app carries only its own (BAR). Each has its rules in
# bars/<app>_<name>.css, over bars/base.css, and its colours and pictures in bars/<app>_vars.css
def _ray(a, r0, r1, w):
    import math
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    p = lambda r, k: '%.2f,%.2f' % (r * c - k * s, -(r * s + k * c))
    return 'M%s L%s L%sZ' % (p(r0, w), p(r1, 0), p(r0, -w))


def _sun():
    long, short, hatch = '', '', ''
    for i in range(24):
        long += _ray(i * 15, 25.5, 46, 1.9) if i % 2 == 0 else ''
        short += _ray(i * 15, 25.5, 36, 1.35) if i % 2 else ''
    for k in range(1, 9):   # the disc's engraving: fine level lines, closer towards the horizon
        y = -(k * k * 0.31)
        x = max(0.0, 19 * 19 - y * y) ** .5
        hatch += 'M%.2f,%.2f H%.2f' % (-x, y - .6, x)
    return ('<span><svg viewBox="-46 -46 92 92" aria-hidden="true" focusable="false"><path d="%s" fill="currentColor"/><path d="%s" fill="currentColor" fill-opacity=".62"/>'
            '<circle r="22.5" fill="none" stroke="currentColor" stroke-width="1.3"/><circle r="19.6" fill="none" stroke="currentColor" stroke-width=".6"/><path d="%s" stroke="currentColor" stroke-width=".6" fill="none"/></svg></span>' % (long, short, hatch))


_I = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">%s</svg>'
_TOOLS = {   # small copper drawings that do their work when their key is pointed at
    'display': _I % '<path d="M2.6 6h18.8M2.6 12h18.8M2.6 18h18.8"/><circle class="k1" cx="7.4" cy="6" r="2.5" fill="var(--raised-fill)"/><circle class="k2" cx="16.4" cy="12" r="2.5" fill="var(--raised-fill)"/><circle class="k3" cx="9.4" cy="18" r="2.5" fill="var(--raised-fill)"/>',
    'guide': _I % '<path class="pl" d="M12 6.6C9.9 5 6.6 4.5 2.8 4.9v13.6c3.8-.4 7.1.1 9.2 1.7z"/><path class="pr" d="M12 6.6c2.1-1.6 5.4-2.1 9.2-1.7v13.6c-3.8-.4-7.1.1-9.2 1.7z"/>',
    'about': _I % '<path d="M2.4 13.4h5.4v-1.6h13.8c-1.2 2.5-3.4 3.9-6.4 4v1.5l2.3 3H7.7l2.3-3v-1.5c-3.9-.1-6.6-.9-7.6-2.4z"/><g class="hm"><path d="M4.6 8.4 11.6 6"/><path d="M11 3.4l3.1 5.2 2.6-1.5-3.1-5.2z" fill="var(--raised-fill)"/></g>',
}
_SMALL = ['fr', 'uk', 'open', 'shut']   # the keys whose face is a picture in every form: the flag and the padlock
BARS = {
    'cd': {'objects': {'pics': True}, 'line': {'pics': _SMALL, 'draw': {'mark': 'cdx-mark'}}, 'crown': {'pics': _SMALL, 'draw': {'middle': 'cdx-orn'}}, 'tray': {'pics': _SMALL, 'draw': {'between': 'cdx-sep'}}},
    'forge': {'shelf': {'pics': True}, 'scale': {'pics': _SMALL, 'draw': {'mark': 'cdx-mark'}}, 'sunrise': {'pics': _SMALL, 'draw': {'behind': 'cdx-sun', 'behindHtml': _sun()}}, 'raised': {'pics': _SMALL, 'draw': {'key': _TOOLS}}},
}
BAR = {'cd': 'objects', 'forge': 'shelf'}   # the one each app carries: the owner's choice


def renew(app, s):
    """A page that has the door already: its three blocks out (each found once), today's in the same place. The edits of _EDITS stay."""
    if MARK not in s:
        raise SystemExit('door: the page has no door to renew')
    at = None
    for tag, name in (('style', 'cd-door-full-css'), ('script', 'cd-door-stage'), ('script', 'cd-door-full')):
        m = re.findall(r'<%s id="%s">.*?</%s>\n?' % (tag, name, tag), s, flags=re.S)
        if len(m) != 1:
            raise SystemExit('door: block %s found %d times' % (name, len(m)))
        if at is None:
            at = s.index(m[0])
        s = s.replace(m[0], '')
    return s[:at] + blocks_only(app) + s[at:]


def blocks_only(app, all_bars=False):
    pack = json.load(open(os.path.join(HERE, 'pack.json')))
    plates = json.load(open(os.path.join(HERE, 'plates.json')))
    v = _fonts()
    v.update(json.load(open(os.path.join(HERE, 'objects.json'))))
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
    base = _read('door_base.css')
    if app == 'forge':
        old = "DOOR .cdx-intro{ font-family:var(--cdx-text-font) !important; font-weight:500 !important; font-size:20px !important;"
        if base.count(old) != 1:
            raise SystemExit('door: the welcome\'s rule found %d times' % base.count(old))
        base = base.replace(old, old.replace('20px', '19px'))   # its longest sentence keeps to one line, no word left alone beneath it
    names = list(BARS[app]) if all_bars else [BAR[app]]
    bars = _read('bars/base.css') + '\n' + '\n'.join(_read('bars/%s_%s.css' % (app, n)) for n in names)
    seen = set(re.findall(r'var\((--[\w-]+)', bars))
    bars += re.sub(r'(--(?:pic|shelf|scale|sun|raised|crown)[\w-]*):[^;]*(?:;base64,[^;]*)?;', lambda m: m.group(0) if m.group(1) in seen else '', _read('bars/%s_vars.css' % app))   # only the pictures and colours this form uses
    css = door_fit.settings(base + '\n' + _read(app + '_look.css') + '\n' + bars, app) + '\n' + door_fit.fit_css(base, app)   # settings: from which height each closer setting serves
    for word, sel in _WORDS:
        css = re.sub(r'(?<![\w-])%s(?![\w-])' % word, lambda m: sel + _STRONG, css)
    css = _fill(css, v)
    if app == 'cd':
        cfg = {'kind': 'turn', 'plate': plates['cd'],
               'label': {'en': 'Carpe Diem\u2019s hourglass. Press to turn it over.', 'fr': 'Le sablier de Carpe Diem. Appuyez pour le retourner.'},
               'cap': {'en': 'Carpe Diem\u2019s hourglass: press to turn it', 'fr': 'Le sablier de Carpe Diem\u00a0: appuyez pour le retourner'}}
    else:
        cfg = {'kind': 'sparks', 'plate': plates['forge'], 'origin': pack['forge']['spark'],
               'label': {'en': 'The Forge\u2019s anvil. Press to strike sparks.', 'fr': 'L\u2019enclume de la Forge. Appuyez pour faire jaillir des \u00e9tincelles.'},
               'cap': {'en': 'The Forge\u2019s anvil: press to strike sparks', 'fr': 'L\u2019enclume de la Forge\u00a0: appuyez pour faire jaillir des \u00e9tincelles'}}
    cfg.update({'bar': BAR[app]}, **BARS[app][BAR[app]])
    if all_bars:
        cfg['bars'] = BARS[app]
    stage = 'window.__cdxStage = ' + json.dumps(cfg, ensure_ascii=True) + ';\n'
    js = _read('door_full.js')
    _safe(css, stage, js)
    blocks = ('<style id="cd-door-full-css">\n' + css + '</style>\n<script id="cd-door-stage">\n' + stage + '</script>\n'
              '<script id="cd-door-full">\n' + js + '</script>\n')
    return blocks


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
