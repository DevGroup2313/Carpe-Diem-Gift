"""1122 · the five rooms brought up to standard (her request of 30 December 2026). Each room's own page is carried in the app's
main script as base64 (var TABULA_SRC = "..."); patch_room hands rooms_std the room's page and puts back what it returns.
Tabula: the page's height held at once (no pale band at the foot while typing), a Night status bar, a readable prompt, a room in its
own window keeps Night, and the sheets follow a change of theme at once. Abacus: formula examples, sheet tab and Fold rows key
readable by Night and by Day. Imago (SLIDES_SRC): ribbon, tabs, boxes, dividers and hint line by Night; labels readable by Day.
Scriba and Fontes passed every check and are not changed."""
import base64, re
import rooms_std

ROOMS = (("TABULA_SRC", "tabula", 4), ("ABACUS_SRC", "abacus", 2), ("SLIDES_SRC", "imago", 2))


def patch_room(p, var, fn):
    ms = list(re.finditer(r'var %s = "([A-Za-z0-9+/=]+)"' % var, p.s))
    if len(ms) != 1:
        raise SystemExit("%s: %s found %d times" % (p.label, var, len(ms)))
    m = ms[0]
    room = base64.b64decode(m.group(1)).decode("utf-8")
    new, notes = fn(room)
    p.s = p.s[:m.start(1)] + base64.b64encode(new.encode("utf-8")).decode("ascii") + p.s[m.end(1):]
    return notes


def apply(p, verbose=False):
    for var, name, want in ROOMS:
        notes = patch_room(p, var, rooms_std.PATCH[name])
        if verbose:
            print("    %s: %s" % (name, "; ".join(notes) or "already done"))
        if notes and len(notes) != want:
            raise SystemExit("%s: %d of %d parts applied (%s)" % (name, len(notes), want, "; ".join(notes)))
