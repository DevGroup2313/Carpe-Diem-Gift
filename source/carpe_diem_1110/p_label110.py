"""1110 · the Library's shelf label by Day, at the owner's word (24 December 2026): asked whether the label that names a
book when the pointer rests on it on the shelf should have a Day look of its own, the owner answered "Give it a Day look".

Until now the label (#lib-preview) was dark leather and gold in both looks. By Day it is now the book cards' cream page,
drawn from the colours the cards already use by Day: the page's gradient (#f6efdf to #efe6d0) with its faint inner shade, a
fine sepia edge, the title in the cards' deep ink (#2a2018), the author in their sepia (#5a4222), the note under it in the
brown of their Studied alongside line (#7a5a2f), the ornament in their gold (#9a7a2c), with no glow, and the little arrow in
the page's colour. Each word reads at 4.5 to 1 or more on both ends of the gradient. By Night the label keeps the dark
leather, the gilt edge and the gold it had, value for value. The look follows the theme at once (the colours are given by
the theme's rule, not written when the label is made), by hand, by Auto, or at rest.

The edit is made at one exact place, found once, or the pass stops."""

OLD = (
    '#lib-preview { position: fixed; z-index: 120; display: none; pointer-events: none; width: max-content; max-width: 240px; '
    'padding: 12px 16px 13px; border-radius: 9px; background: linear-gradient(180deg,#241813,#180f08); border: 1px solid '
    'rgba(232,201,106,0.55); box-shadow: 0 0 0 1px rgba(0,0,0,0.45), 0 18px 44px rgba(0,0,0,0.62); text-align: center; opacity: '
    '0; transition: opacity 0.12s ease; }\n'
    '#lib-preview.show { opacity: 1; }\n'
    '#lib-preview .libp-motif { color: #e3c074; font-size: 14px; line-height: 1; margin-bottom: 5px; text-shadow: 0 0 6px '
    'rgba(227,192,116,0.5); }\n'
    '#lib-preview .libp-title { font-family: var(--cd-serif); font-size: 15px; font-weight: 700; color: #f3e2a8; line-height: '
    '1.25; }\n'
    '#lib-preview .libp-author { font-family: var(--cd-serif); font-style: italic; font-size: 12px; color: #cbb274; margin-top: '
    '4px; }\n'
    '#lib-preview .libp-note { font-size: 11px; letter-spacing: 0.04em; color: #9a854f; margin-top: 7px; text-transform: '
    'uppercase; }\n'
    '#lib-preview::after { content: ""; position: absolute; left: 50%; bottom: -6px; transform: translateX(-50%) rotate(45deg); '
    'width: 11px; height: 11px; background: #180f08; border-right: 1px solid rgba(232,201,106,0.55); border-bottom: 1px solid '
    'rgba(232,201,106,0.55); }\n'
    '#lib-preview.below::after { bottom: auto; top: -6px; background: #241813; border: none; border-left: 1px solid '
    'rgba(232,201,106,0.55); border-top: 1px solid rgba(232,201,106,0.55); }\n')

NEW = (
    '/* 1110: the shelf label by Day is the book cards\' cream page; by Night it keeps its dark leather (the rules below) */\n'
    '#lib-preview { position: fixed; z-index: 120; display: none; pointer-events: none; width: max-content; max-width: 240px; '
    'padding: 12px 16px 13px; border-radius: 9px; background: linear-gradient(180deg,#f6efdf,#efe6d0); border: 1px solid '
    'rgba(120,90,40,0.45); box-shadow: inset 0 0 16px rgba(120,90,40,0.10), 0 0 0 1px rgba(42,32,24,0.22), 0 14px 34px '
    'rgba(20,12,4,0.5); text-align: center; opacity: 0; transition: opacity 0.12s ease; }\n'
    '#lib-preview.show { opacity: 1; }\n'
    '#lib-preview .libp-motif { color: #9a7a2c; font-size: 14px; line-height: 1; margin-bottom: 5px; text-shadow: none; }\n'
    '#lib-preview .libp-title { font-family: var(--cd-serif); font-size: 15px; font-weight: 700; color: #2a2018; line-height: '
    '1.25; }\n'
    '#lib-preview .libp-author { font-family: var(--cd-serif); font-style: italic; font-size: 12px; color: #5a4222; margin-top: '
    '4px; }\n'
    '#lib-preview .libp-note { font-size: 11px; letter-spacing: 0.04em; color: #7a5a2f; margin-top: 7px; text-transform: '
    'uppercase; }\n'
    '#lib-preview::after { content: ""; position: absolute; left: 50%; bottom: -6px; transform: translateX(-50%) rotate(45deg); '
    'width: 11px; height: 11px; background: #efe6d0; border-right: 1px solid rgba(120,90,40,0.45); border-bottom: 1px solid '
    'rgba(120,90,40,0.45); }\n'
    '#lib-preview.below::after { bottom: auto; top: -6px; background: #f6efdf; border: none; border-left: 1px solid '
    'rgba(120,90,40,0.45); border-top: 1px solid rgba(120,90,40,0.45); }\n'
    'body[data-theme="night"] #lib-preview { background: linear-gradient(180deg,#241813,#180f08); border-color: '
    'rgba(232,201,106,0.55); box-shadow: 0 0 0 1px rgba(0,0,0,0.45), 0 18px 44px rgba(0,0,0,0.62); }\n'
    'body[data-theme="night"] #lib-preview .libp-motif { color: #e3c074; text-shadow: 0 0 6px rgba(227,192,116,0.5); }\n'
    'body[data-theme="night"] #lib-preview .libp-title { color: #f3e2a8; }\n'
    'body[data-theme="night"] #lib-preview .libp-author { color: #cbb274; }\n'
    'body[data-theme="night"] #lib-preview .libp-note { color: #9a854f; }\n'
    'body[data-theme="night"] #lib-preview:not(.below)::after { background: #180f08; border-right-color: rgba(232,201,106,0.55); '
    'border-bottom-color: rgba(232,201,106,0.55); }\n'
    'body[data-theme="night"] #lib-preview.below::after { background: #241813; border-left-color: rgba(232,201,106,0.55); '
    'border-top-color: rgba(232,201,106,0.55); }\n')


def apply(p, full):
    if 'body[data-theme="night"] #lib-preview' in p.s:
        raise SystemExit("label 1110: the label's Night rules are in the page already")
    if p.s.count(OLD) != 1:
        raise SystemExit("label 1110: the shelf label's rules not found once (%d)" % p.s.count(OLD))
    p.s = p.s.replace(OLD, NEW)
    if (p.s.count(NEW) != 1 or OLD in p.s or p.s.count('\n#lib-preview {') != 1
            or p.s.count('body[data-theme="night"] #lib-preview {') != 1
            or p.s.count('body[data-theme="night"] #lib-preview') != 7):
        raise SystemExit("label 1110: the label's rules are not as written")
    print("    label: the shelf label has a Day look of its own (the cards' cream page); by Night its leather, as it was")
