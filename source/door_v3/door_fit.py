"""The door grows with the screen (25 December 2026; the owner's words: "also adjust the display to better fit my 16 inch screen and
larger mac mini curved screen display"). door_base.css sets the wide door in pixels for a screen of about 1440 by 900; on a larger one
it stood small in the middle (1,220 of 3,440 pixels). fit_css() writes the same rules again for wide screens with every length of two
pixels or more counted in --u, a pixel that grows with the window: the smaller of its width over 1440 and its height over 900, never
less than 1px and never more than 2.2px. Hairlines, shadows and the frame's rules keep their own size. Nothing here is written by hand
but the last block, for very wide screens: the emblem larger and the two sides further apart."""
import re

SKIP = ('border', 'outline', 'box-shadow', 'text-shadow', 'filter', 'background', '--cdx-corner', 'letter-spacing')
MEDIA = '@media (min-width: 1441px) and (min-height: 881px) and (orientation: landscape)'   # up to 1440 by 880 the door keeps its own sizes, and the closer ones of a short window
WIDE = '@media (min-width: 1500px) and (min-height: 840px) and (min-aspect-ratio: 19/10)'
PX = re.compile(r'(?<![\w.#-])(-?\d+(?:\.\d+)?)px')


def _rules(css):
    """the rules outside any @media, as (selector, declarations)"""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find('{', i)
        if j < 0:
            break
        sel = css[i:j].strip()
        depth, k = 1, j + 1
        while depth and k < n:
            depth += {'{': 1, '}': -1}.get(css[k], 0)
            k += 1
        if not sel.startswith('@'):
            out.append((sel, css[j + 1:k - 1]))
        i = k
    return out


def _decls(body):
    parts, cur, depth = [], '', 0
    for ch in body:
        depth += {'(': 1, ')': -1}.get(ch, 0)
        if ch == ';' and not depth:
            parts.append(cur)
            cur = ''
        else:
            cur += ch
    parts.append(cur)
    return [tuple(x.strip() for x in p.split(':', 1)) for p in parts if ':' in p]


def _scale(v):
    def one(m):
        x = float(m.group(1))
        return m.group(0) if abs(x) < 2 else 'calc(%g * var(--u))' % x
    return PX.sub(one, v)


def fit_css(base):
    out = []
    for sel, body in _rules(base):
        if 'DOOR' not in sel:
            continue
        # .cdx-cap (now a spoken label only) and the parts that are never drawn keep their size
        if '.cdx-cap' in sel or '.cd-rsz' in sel or 'scrollbar' in sel:
            continue
        ds = []
        for k, v in _decls(body):
            if k.startswith(SKIP) or 'px' not in v:
                continue
            s = _scale(v)
            if s != v:
                ds.append('%s:%s' % (k, s))
        if ds:
            out.append('  %s{ %s; }' % (sel, '; '.join(ds)))
    if len(out) < 40:
        raise SystemExit('door_fit: only %d rules found, the base has changed' % len(out))
    u = '--u:max(1px, min(100vw / 1440, 100vh / 900, 2.2px))'
    head = ('  DOOR{ --cdx-stage-w:calc(var(--cdx-stage-n, 400) * var(--u)) !important; }\n'
            + '  DOOR .cdx-top .cd-door-cluster .cl-icon, DOOR .cdx-top .cd-door-cluster .cdx-lock{ height:calc(21 * var(--u)) !important; '
              'font-size:calc(11 * var(--u)) !important; padding:0 calc(7 * var(--u)) !important; }   /* the keys\' own size in the app, 21, 11 and 7 */')
    wide = '''  DOOR{ --cdx-stage-w:calc(var(--cdx-stage-n, 400) * 1.24 * var(--u)) !important; }
  DOOR > .modal{ column-gap:calc(120 * var(--u)) !important; padding-left:max(5vw, calc((100% - 1540 * var(--u)) / 2)) !important;
    padding-right:max(5vw, calc((100% - 1540 * var(--u)) / 2)) !important; }
  DOOR .cdx-right{ max-width:calc(670 * var(--u)); }
  DOOR .cdx-intro{ max-width:calc(610 * var(--u)); }'''
    return ('/* the door grows with the screen: written by door_fit.py from the rules above (25 December 2026) */\n'
            + 'DOOR{ %s; }\n' % u + MEDIA + '{\n' + head + '\n' + '\n'.join(out) + '\n}\n' + WIDE + '{\n' + wide + '\n}\n')
