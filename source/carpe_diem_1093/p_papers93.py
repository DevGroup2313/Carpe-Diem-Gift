"""1093 · the four wisteria papers, and Primrose's night in champagne taupe.

The owner's words (28 November 2026), of Clavis's sticky notes: "I really like the colour swatches of the sticky notes, please
make it the standard colour palette and please push it everywhere also to all of my apps, just replace the mustard yellow night
mode look for Clavis' night mode dressing and just add the new wisteria shades without changing the other apps established
sticky notes colours." Asked whether that meant keeping each app's own papers, adding the four new shades and giving the mustard
night paper Clavis's champagne taupe, her answer: "Yes please continue working on my requests."

So Carpe Diem keeps its six papers (Foolscap, Primrose, Inkwell, Claret, Laurel, Vespers) exactly as they are by day, and:
- four papers join them, Clavis's wisteria shades with Clavis's own names and nights: Hydrangea (periwinkle; by night a deep
  periwinkle), Orchid (orchid pink; dark orchid), Lilac grey (lilac grey; slate lilac) and Wisteria (wisteria; deep wisteria).
  By day each has Carpe Diem's own way with a paper, a light top deepening a little towards its foot; its top is Clavis's shade;
- Primrose, the one mustard paper by night (an olive bronze, #3a3a1e), turns Clavis's champagne taupe (#423833, edge #24201d);
- the swatches stand in two rows: the six papers she knows, then the four new ones;
- the paper's name over a swatch, its day and night words (English and French), the guide's tip that names the papers and the
  tour's card on the night papers say so.
Everywhere the papers are kept: the main page's list, the floating windows' notes (cd-mod-sticky), and both night maps (the
page's and the floating windows', cd-mod-notedress). In the owner's edition and the public sample, whose script is made compact,
so each edit is found by a pattern that reads both."""
import re

# id, name, day top (Clavis's shade), day foot, night paper, night edge, day words (en, fr), night words (en, fr)
NEW = [
    ("hydrangea", "Hydrangea", "#dfe0f6", "#c9ccf0", "#24263f", "#151622", ("periwinkle", "pervenche"), ("deep periwinkle", "pervenche profonde")),
    ("orchid", "Orchid", "#f1dcef", "#e5c2e1", "#38213a", "#1f1420", ("orchid pink", "rose orchidée"), ("dark orchid", "orchidée sombre")),
    ("lilac", "Lilac grey", "#e8e3ee", "#d6cee0", "#2c2833", "#19171c", ("lilac grey", "gris lilas"), ("slate lilac", "lilas ardoise")),
    ("wisteria", "Wisteria", "#e4d6f3", "#cfbbec", "#31234a", "#1c1528", ("wisteria", "glycine"), ("deep wisteria", "glycine profonde")),
]
OLD_NIGHT, NEW_NIGHT = ("#3a3a1e", "#232312"), ("#423833", "#24201d")


def rgb(h):
    return ",".join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))


def grad(top, foot):
    return "linear-gradient(180deg, %s, %s)" % (top, foot)


def sub1(p, pattern, fn, count=1):
    """pattern found exactly count times in the page; each match replaced by fn(match)."""
    ms = list(re.finditer(pattern, p.s))
    if len(ms) != count:
        raise SystemExit("%s: expected %d, found %d: %r" % (p.label, count, len(ms), pattern[:120]))
    p.s = re.sub(pattern, fn, p.s)


def esc(t):
    """The owner's edition writes its French with \\u escapes; the compact copy with the letters themselves."""
    return "".join(c if ord(c) < 128 else "\\u%04x" % ord(c) for c in t)


def either(p, old, new):
    """Replace whichever form of old is in the page (its letters, or its escapes), once, by new in the same form."""
    a, b = p.s.count(old), p.s.count(esc(old))
    if old == esc(old):
        b = 0
    if a + b != 1:
        raise SystemExit("%s: %r found %d + %d times, once expected" % (p.label, old[:80], a, b))
    if a:
        p.s = p.s.replace(old, new)
    else:
        p.s = p.s.replace(esc(old), esc(new))


def apply(p, full):
    # the main list of papers (STICKY_COLORS): the four after Vespers
    def colours(m):
        spaced = " id: " in m.group(1)
        add = "".join(("\n  { id: %-12s bg: \"%s\" }," % ('"%s",' % c[0], grad(c[2], c[3]))) if spaced else
                      (',{id:"%s",bg:"%s"}' % (c[0], grad(c[2], c[3]))) for c in NEW)
        if spaced:   # the list ends "},\n];": the four after the comma, each line ending in its own comma
            return m.group(1) + m.group(2).rstrip("]").rstrip() + add + "\n]"
        return m.group(1) + add + m.group(2)
    sub1(p, r'(\{\s*id:\s*"violet",\s*bg:\s*"linear-gradient\(180deg, #ece2fb, #d5c4f4\)"\s*\})(,?\s*\])', colours)
    # their names
    def names(m):
        spaced = ": " in m.group(1)
        sep = ", " if spaced else ","
        q = ": " if spaced else ":"
        return m.group(1) + "".join('%s%s%s"%s"' % (sep, c[0], q, c[1]) for c in NEW) + m.group(2)
    sub1(p, r'(violet:\s*"Vespers")(\s*\})', names)
    # the swatches in two rows: the six she knows, then the four new ones (six swatches of 20 px, 22 with their ring and 24 for the
    # chosen one, with 7 px between, fit in 180 px; a seventh does not)
    def rows(m):
        spaced = ", gap" in m.group(1)
        return m.group(1) + (', flexWrap: "wrap", maxWidth: "180px"' if spaced else ',flexWrap:"wrap",maxWidth:"180px"') + m.group(2)
    sub1(p, r'(display:\s*"flex",\s*gap:\s*"7px",\s*padding:\s*"2px 4px 8px")(\s*\}\s*\}\);\s*STICKY_COLORS\.forEach)', rows)
    # the floating windows' notes keep the same papers and rows
    def pal(m):
        return m.group(1) + "".join(",{id:'%s',bg:'%s'}" % (c[0], grad(c[2], c[3])) for c in NEW) + "]"
    sub1(p, r"(\{id:'violet',bg:'linear-gradient\(180deg, #ece2fb, #d5c4f4\)'\})\]", pal)
    sub1(p, r"\.cd-stk-menu \.sw\{display:flex;gap:7px;padding:2px 4px 8px;\}",
         lambda m: ".cd-stk-menu .sw{display:flex;flex-wrap:wrap;max-width:180px;gap:7px;padding:2px 4px 8px;}")
    # the night papers: Primrose's champagne taupe, in both maps (the page's and the floating windows')
    for old, new in zip(OLD_NIGHT, NEW_NIGHT):
        sub1(p, re.escape(old), lambda m, new=new: new, count=2)

    def nights(m):
        spaced = " p:" in m.group(0)
        q = m.group(3)
        if spaced:
            return m.group(0) + "".join(",\n\n    %s%s%s: { p:%s%s%s, e:%s%s%s, n:%s%s%s }" % (q, rgb(c[2]), q, q, c[4], q, q, c[5], q, q, c[1], q) for c in NEW)
        return m.group(0) + "".join(",%s%s%s:{p:%s%s%s,e:%s%s%s,n:%s%s%s}" % (q, rgb(c[2]), q, q, c[4], q, q, c[5], q, q, c[1], q) for c in NEW)
    sub1(p, r"""(["'])253,250,240\1:\s*\{\s*p:\s*(["'])#33363a\2,\s*e:\s*\2#1f2124\2,\s*n:\s*(["'])Foolscap\3\s*\}""", nights, count=2)
    # the name over a swatch: Primrose's night words, and the four new papers' day and night words
    sub1(p, r"""\[(["'])olive bronze\1,\s*\1bronze olive\1\]""",
         lambda m: "[%schampagne taupe%s,%s%schampagne taupe%s]" % (m.group(1), m.group(1), " " if m.group(0)[15:16] == " " or ", " in m.group(0) else "", m.group(1), m.group(1)))

    def words(m):
        q = m.group(2)
        spaced = ", " in m.group(1)
        sp = " " if spaced else ""
        out = ""
        for c in NEW:
            key = c[1] if re.match(r"^[A-Za-z]+$", c[1]) else q + c[1] + q
            out += ",%s%s:%s[[%s%s%s,%s%s%s%s],%s[%s%s%s,%s%s%s%s]]" % (
                sp, key, sp, q, c[6][0], q, sp, q, c[6][1], q, sp, q, c[7][0], q, sp, q, c[7][1], q)
        return m.group(1) + out
    sub1(p, r"""(Vespers:\s*\[\[(["'])lavender\2,\s*\2lavande\2\],\s*\[\2plum\2,\s*\2prune\2\]\])""", words)
    # the guide's tip that names the papers, and the tour's card on the night papers, in English and French
    for old, new in (
            ("Laurel and Vespers. Choosing one chooses a single paper",
             "Laurel and Vespers, and the four wisteria papers, Hydrangea, Orchid, Lilac grey and Wisteria. Choosing one chooses a single paper"),
            ("Laurel et Vespers. La note retrouve",
             "Laurel et Vespers, et les quatre papiers glycine, Hydrangea, Orchid, Lilac grey et Wisteria. La note retrouve"),
            ("The six night papers are drawn from the covers of the books on your own shelves, so a note and a book on the same desk are the same colour.",
             "Five of the night papers are drawn from the covers of the books on your own shelves, so a note and a book on the same desk are the same "
             "colour; Primrose turns a champagne taupe, and the four wisteria papers have deep nights of their own."),
            ("Les six teintes de nuit sont tirées des couvertures des livres de vos rayons.",
             "Cinq teintes de nuit sont tirées des couvertures des livres de vos rayons ; Primrose prend un champagne taupe, et les quatre "
             "papiers glycine ont leurs propres nuits profondes.")):
        either(p, old, new)
    # nothing of the olive bronze is left, and each new paper is in every place
    for gone in OLD_NIGHT + ("olive bronze",):
        if gone in p.s:
            raise SystemExit("%s: %s is still in the page" % (p.label, gone))
    for c in NEW:
        for want, n in ((c[2], 2), (rgb(c[2]), 2), (c[4], 2)):  # the two lists of papers; the two night maps
            k = p.s.count(want)
            if k != n:
                raise SystemExit("%s: %s found %d times, %d expected" % (p.label, want, k, n))
