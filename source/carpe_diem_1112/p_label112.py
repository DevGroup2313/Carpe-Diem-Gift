"""1112 · the Library's shelf label by Night in deep navy, at the owner's word (24 December 2026). Asked to see "the
pointers in navy blue instead of brown for Night mode", the owner was shown the label by Night in its brown leather and in
two navies over the real shelf, and chose the first: "For the labels, I choose deep navy, please build it into the app and
push it everywhere."

By Night the label (#lib-preview) is now a deep navy, #1e2d4e at its head to #131e37 at its foot, in place of the brown
leather (#241813 to #180f08); its little arrow takes the navy's colour at the end it stands on (#131e37 below the label,
#1e2d4e above it). Its gilt edge and its shadow, the gold ornament with its glow, the title (#f3e2a8) and the author
(#cbb274) are as they were; the short note under the author is a lighter gold (#b39d64, was #9a854f), so that it reads at
4.5 to 1 or more on the navy (5.14 on the paler end; the title 10.55, the author 6.59, the ornament 7.83). By Day the label
is the cards' cream page of 1110, unchanged. The colours are given by the theme's rule, so the label follows the look at
once, by hand, by Auto, or at rest.

Each edit is made at one exact place, found once, or the pass stops."""

MARK = "/* 1112: the shelf label by Night in deep navy, at the owner's word */"
EDITS = [
    ('body[data-theme="night"] #lib-preview { background: linear-gradient(180deg,#241813,#180f08); border-color: ',
     MARK + '\nbody[data-theme="night"] #lib-preview { background: linear-gradient(180deg,#1e2d4e,#131e37); border-color: '),
    ('body[data-theme="night"] #lib-preview .libp-note { color: #9a854f; }',
     'body[data-theme="night"] #lib-preview .libp-note { color: #b39d64; }'),
    ('body[data-theme="night"] #lib-preview:not(.below)::after { background: #180f08; ',
     'body[data-theme="night"] #lib-preview:not(.below)::after { background: #131e37; '),
    ('body[data-theme="night"] #lib-preview.below::after { background: #241813; ',
     'body[data-theme="night"] #lib-preview.below::after { background: #1e2d4e; '),
]
KEPT = ['body[data-theme="night"] #lib-preview .libp-motif { color: #e3c074; text-shadow: 0 0 6px rgba(227,192,116,0.5); }',
        'body[data-theme="night"] #lib-preview .libp-title { color: #f3e2a8; }',
        'body[data-theme="night"] #lib-preview .libp-author { color: #cbb274; }',
        '#lib-preview { position: fixed; z-index: 120; display: none; pointer-events: none; width: max-content; max-width: 240px; '
        'padding: 12px 16px 13px; border-radius: 9px; background: linear-gradient(180deg,#f6efdf,#efe6d0); ']


def apply(p, full):
    if MARK in p.s:
        raise SystemExit("label 1112: the navy is in the page already")
    for old, new in EDITS:
        if p.s.count(old) != 1:
            raise SystemExit("label 1112: not found once (%d): %s" % (p.s.count(old), old[:80]))
    for k in KEPT:
        if p.s.count(k) != 1:
            raise SystemExit("label 1112: a rule kept as it was is not there once: " + k[:80])
    for old, new in EDITS:
        p.s = p.s.replace(old, new)
    for old, new in EDITS:
        if p.s.count(new) != 1 or old in p.s:
            raise SystemExit("label 1112: the edit is not as written: " + new[:80])
    if p.s.count(MARK) != 1 or p.s.count('body[data-theme="night"] #lib-preview') != 7 or any(p.s.count(k) != 1 for k in KEPT):
        raise SystemExit("label 1112: the label's rules are not as written")
    print("    label: the shelf label by Night is deep navy (#1e2d4e to #131e37), its note a lighter gold; by Day as it was")
