# The engraved plates behind each door's still life, drawn in currentColor (the stylesheet colours them, by Day and by
# Night). Carpe Diem: a dial with its hours and Horace's line (Odes 1.11, the source of "carpe diem"). The Forge: a cog
# ring, rivets and a sunburst, with the old saying "faber est suae quisque fortunae". Inkwell: an engraved rosette and
# "verba volant, scripta manent".
# usage: python3 -I mk_plates.py OUT.json
import sys, math, json

C = 500.0


def circ(r, w, op=1.0, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    return '<circle cx="500" cy="500" r="%.1f" fill="none" stroke="currentColor" stroke-width="%.2f" opacity="%.2f"%s/>' % (r, w, op, d)


def ring_text(pid, r, text, size, op=1.0, start=-90.0):
    a0 = math.radians(start)
    x0, y0 = C + r * math.cos(a0), C + r * math.sin(a0)
    x1, y1 = C + r * math.cos(a0 + math.pi), C + r * math.sin(a0 + math.pi)
    path = '<path id="%s" d="M%.1f %.1f A%.1f %.1f 0 1 1 %.1f %.1f A%.1f %.1f 0 1 1 %.1f %.1f" fill="none"/>' % (
        pid, x0, y0, r, r, x1, y1, r, r, x0, y0)
    L = 2 * math.pi * r * 0.985
    t = ('<text font-family="\'CDX Cinzel\',\'Cinzel\',\'Trajan Pro\',Georgia,serif" font-size="%.1f" fill="currentColor" opacity="%.2f">'
         '<textPath href="#%s" textLength="%.0f" lengthAdjust="spacing">%s</textPath></text>') % (size, op, pid, L, text)
    return path + t


def svg(inner, cls):
    return '<svg class="%s" viewBox="0 0 1000 1000" width="100%%" height="100%%" aria-hidden="true" focusable="false">%s</svg>' % (cls, inner)


def roman(n):
    return ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII'][n - 1]


def cd():
    p = [circ(492, 1.6, .9), circ(484, .8, .8)]
    p.append(ring_text('cdxH', 462, 'DVM LOQVIMVR FVGERIT INVIDA AETAS \u00b7 CARPE DIEM QVAM MINIMVM CREDVLA POSTERO \u00b7', 21, .9))
    p += [circ(440, 1.1, .85), circ(433, .6, .7)]
    ticks = []
    for i in range(60):
        a = math.radians(i * 6 - 90)
        r0, r1 = (433, 408) if i % 5 == 0 else (433, 421)
        ticks.append('M%.1f %.1fL%.1f %.1f' % (C + r0 * math.cos(a), C + r0 * math.sin(a), C + r1 * math.cos(a), C + r1 * math.sin(a)))
    p.append('<path d="%s" stroke="currentColor" stroke-width=".9" opacity=".75" fill="none"/>' % ' '.join(ticks))
    nums = []
    for h in range(1, 13):
        ang = h * 30
        a = math.radians(ang - 90)
        x, y = C + 372 * math.cos(a), C + 372 * math.sin(a)
        nums.append('<text x="%.1f" y="%.1f" transform="rotate(%d %.1f %.1f)" text-anchor="middle" dominant-baseline="central" '
                    'font-family="\'CDX Cinzel\',\'Cinzel\',\'Trajan Pro\',Georgia,serif" font-size="34" fill="currentColor">%s</text>' % (x, y, ang, x, y, roman(h)))
    p.append('<g opacity=".85">%s</g>' % ''.join(nums))
    p += [circ(338, .9, .8), circ(118, .9, .7), circ(108, .5, .6)]
    lines = []
    for i in range(24):
        a = math.radians(i * 15 - 90)
        r0, r1 = (118, 338) if i % 2 == 0 else (200, 338)
        lines.append('M%.1f %.1fL%.1f %.1f' % (C + r0 * math.cos(a), C + r0 * math.sin(a), C + r1 * math.cos(a), C + r1 * math.sin(a)))
    p.append('<path d="%s" stroke="currentColor" stroke-width=".6" opacity=".6" fill="none"/>' % ' '.join(lines))
    # four small fleurons on the cross, between the rings
    for k in range(4):
        a = math.radians(k * 90 - 90)
        x, y = C + 475 * math.cos(a), C + 475 * math.sin(a)
        p.append('<path d="M%.1f %.1fl7 7-7 7-7-7z" fill="currentColor" opacity=".9"/>' % (x, y - 7))
    return svg(''.join(p), 'cdx-plate-svg')


def forge():
    p = []
    teeth, r_out, r_in = 56, 494, 476
    d = []
    for i in range(teeth):
        a0 = 2 * math.pi * i / teeth
        da = 2 * math.pi / teeth
        pts = [(r_in, a0), (r_out, a0 + da * .18), (r_out, a0 + da * .52), (r_in, a0 + da * .7)]
        for j, (r, a) in enumerate(pts):
            x, y = C + r * math.cos(a), C + r * math.sin(a)
            d.append(('M' if (i == 0 and j == 0) else 'L') + '%.1f %.1f' % (x, y))
    d.append('Z')
    p.append('<path d="%s" fill="none" stroke="currentColor" stroke-width="1.2" opacity=".85"/>' % ''.join(d))
    p += [circ(462, .8, .8), circ(454, .5, .6)]
    p.append(ring_text('cdxF', 431, 'FABER EST SVAE QVISQVE FORTVNAE \u00b7 FABER EST SVAE QVISQVE FORTVNAE \u00b7', 22, .9))
    p += [circ(408, 1.0, .85), circ(400, .5, .6)]
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        p.append('<circle cx="%.1f" cy="%.1f" r="6" fill="none" stroke="currentColor" stroke-width="1.4" opacity=".9"/>' % (C + 458 * math.cos(a), C + 458 * math.sin(a)))
    rays = []
    for i in range(48):
        a = math.radians(i * 7.5 - 90)
        r0, r1 = (150, 392) if i % 2 == 0 else (190, 330)
        rays.append('M%.1f %.1fL%.1f %.1f' % (C + r0 * math.cos(a), C + r0 * math.sin(a), C + r1 * math.cos(a), C + r1 * math.sin(a)))
    p.append('<path d="%s" stroke="currentColor" stroke-width=".7" opacity=".6" fill="none"/>' % ' '.join(rays))
    p += [circ(150, 1.0, .8), circ(138, .5, .6), circ(300, .5, .45, '2 7')]
    return svg(''.join(p), 'cdx-plate-svg')


def ink():
    p = [circ(492, 1.5, .9), circ(485, .7, .8)]
    p.append(ring_text('ikxV', 462, 'VERBA VOLANT \u00b7 SCRIPTA MANENT \u00b7 VERBA VOLANT \u00b7 SCRIPTA MANENT \u00b7', 22, .9))
    p += [circ(440, 1.0, .85), circ(433, .5, .7)]
    ros = []
    for i in range(36):
        a = math.radians(i * 10)
        ros.append('<circle cx="%.1f" cy="%.1f" r="196" fill="none"/>' % (C + 214 * math.cos(a), C + 214 * math.sin(a)))
    p.append('<g stroke="currentColor" stroke-width=".55" opacity=".5">%s</g>' % ''.join(ros))
    p += [circ(116, .9, .75), circ(106, .5, .6)]
    for k in range(4):
        a = math.radians(k * 90 - 90)
        x, y = C + 474 * math.cos(a), C + 474 * math.sin(a)
        p.append('<path d="M%.1f %.1fl7 7-7 7-7-7z" fill="currentColor" opacity=".9"/>' % (x, y - 7))
    return svg(''.join(p), 'ikx-plate-svg')


json.dump({'cd': cd(), 'forge': forge(), 'ink': ink()}, open(sys.argv[1], 'w'))
print('plates written')
