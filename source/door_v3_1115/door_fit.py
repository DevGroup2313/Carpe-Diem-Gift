"""The door grows with the screen (25 December 2026; the owner's words: "also adjust the display to better fit my 16 inch screen and
larger mac mini curved screen display"). door_base.css sets the wide door in pixels for a screen of about 1440 by 900; on a larger one
it stood small in the middle (1,220 of 3,440 pixels). fit_css() writes the same rules again for wide screens with every length of two
pixels or more counted in --u, a pixel that grows with the window: the smaller of its width over 1440 and its height over the height the
door needs, never less than 1px and never more than 2.2px. Hairlines, shadows and the frame's rules keep their own size. Nothing here is written by hand
but the last block, for very wide screens: the emblem larger and the two sides further apart."""
import os
import re

SKIP = ('border', 'outline', 'box-shadow', 'text-shadow', 'filter', 'background', '--cdx-corner', 'letter-spacing')
# The door has four settings: its own, closer, closer still, and the lowest. Each needs a certain height, and each begins where the
# roomier one stops fitting. NEED holds those heights for the first three (own, closer, closer still), one for each band of window widths
# (narrower windows wrap their words into more lines), the most that English, French and any form of the bar take: measured in a browser
# by tests/natural.js, at one pixel to the unit. Change a size on the door, measure again.
BANDS = ((761, 999), (1000, 1099), (1100, 1179), (1180, 1279), (1280, 1365), (1366, None))
NEED = {'cd': ((1268, 1027, 934, 934, 904, 884), (1089, 828, 790, 764, 744, 744), (1003, 755, 708, 708, 688, 688)),
        'forge': ((1336, 1087, 1075, 1021, 997, 970), (1150, 952, 940, 879, 841, 841), (1084, 880, 880, 819, 783, 783))}


def when(app, k):
    """the condition of the closer settings (1 closer, 2 closer still, 3 the lowest): the window is lower than the setting before it needs"""
    force = os.environ.get('DOOR_FORCE')
    if force:   # tests/natural.js measures each setting by itself
        return '(min-width: 761px) and (orientation: landscape)' if k <= int(force) else 'not all'
    out = []
    for (lo, hi), need in zip(BANDS, NEED[app][k - 1]):
        if out and out[-1][2] == need:
            out[-1][1] = hi
        else:
            out.append([lo, hi, need])
    return ', '.join('(min-width: %dpx)%s and (max-height: %dpx) and (orientation: landscape)' % (lo, ' and (max-width: %dpx)' % hi if hi else '', need + 3) for lo, hi, need in out)


def settings(css, app):
    for k, word in enumerate(('{{closer}}', '{{closer still}}', '{{lowest}}'), 1):
        css = css.replace(word, when(app, k))
    return css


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


def _grown(rules):
    out = []
    for sel, body in rules:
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
    return out


def fit_css(base, app='cd'):
    """on a wide window every length grows with it: the door's own setting from the height it needs, the closer one below that"""
    if os.environ.get('DOOR_FORCE'):
        return 'DOOR{ --u:1px; }\n'
    own, closer = NEED[app][0][-1], NEED[app][1][-1]
    out = _grown(_rules(base))
    m = re.search(r'@media \{\{closer\}\}\{\n(.*?)\n\}\n', base, flags=re.S)
    near = _grown(_rules(m.group(1))) if m else []
    if len(out) < 40 or len(near) < 10:
        raise SystemExit('door_fit: only %d and %d rules found, the base has changed' % (len(out), len(near)))
    wide_from = '@media (min-width: 1441px) and (orientation: landscape)'
    head = '  DOOR{ --cdx-stage-w:calc(var(--cdx-stage-n, 400) * var(--u)) !important; }'   # the bar at the top counts its own sizes in --u (bars/)
    wide = '''  DOOR{ --cdx-stage-w:calc(var(--cdx-stage-n, 400) * 1.24 * var(--u)) !important; }
  DOOR > .modal{ column-gap:calc(120 * var(--u)) !important; padding-left:max(5vw, calc((100% - 1540 * var(--u)) / 2)) !important;
    padding-right:max(5vw, calc((100% - 1540 * var(--u)) / 2)) !important; }
  DOOR .cdx-right, DOOR .cdx-top{ max-width:calc(670 * var(--u)) !important; }
  DOOR .cdx-intro{ max-width:calc(610 * var(--u)); }'''
    return ('/* the door grows with the screen: written by door_fit.py from the rules above (25 December 2026) */\n'
            + 'DOOR{ --u:max(1px, min(100vw / 1440, 100vh / %d, 2.2px)); }\n' % (own + 16)
            + '@media (min-width: 1441px) and (min-height: %dpx) and (max-height: %dpx) and (orientation: landscape){ DOOR{ --u:max(1px, min(100vw / 1440, 100vh / %d, 2.2px)); --cdx-stage-w-short:calc(var(--cdx-stage-short-n, 340) * var(--u)) !important; } }\n' % (closer + 4, own + 3, closer + 26)
            + '%s and (min-height: %dpx){\n' % (wide_from, closer + 4) + head + '\n' + '\n'.join(out) + '\n}\n'
            + '%s and (min-height: %dpx) and (max-height: %dpx){\n' % (wide_from, closer + 4, own + 3) + '\n'.join(near) + '\n}\n'
            + WIDE + '{\n' + wide + '\n}\n')
