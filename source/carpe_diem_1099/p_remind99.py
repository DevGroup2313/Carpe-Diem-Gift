"""1099 · the keys on Carpe Diem's own reminder card stand up from it, by Day and by Night.

The owner's words (17 December 2026): "The "Open the inbox" button from the Thoughts popup panel is way too flat on all of my
apps (Ingenium, Carpe Diem, and so forth). I want you to fix that".

Carpe Diem dresses the thoughts reminder as its own card (pass 1060, <style id="cd-1060-reminder-card">: the light blue card,
#eaf3f9 by Day and #d9e8f1 by Night), and its rules for the card's keys win over the shared panel's (!important): Open the Inbox
was a flat #1B6B93 block with a 2 px edge, and Not now a white chip with a hairline. The card stays as it is; its keys are now
raised as the family's raised keys are: a light top edge, a darker edge of their own beneath, a soft shadow, a rise under the
pointer and a press when pressed. By Night the card is darker and the shadows are black, so each key has its own Night edges.
Still motion (the panel's data-tc-still, or the system's reduced motion) keeps them from moving."""

OLD = (
    '.tc-nudge.tc-el[data-tc-app="cd"] .tc-key{color:#1B6B93 !important;background:#fff !important;box-shadow:inset 0 0 0 1px rgba(27,107,147,.32),0 1px 0 rgba(27,107,147,.18) !important}\n'
    '.tc-nudge.tc-el[data-tc-app="cd"] .tc-key:hover{background:#f5f9fc !important}\n'
    '.tc-nudge.tc-el[data-tc-app="cd"] .tc-key.tc-keep{color:#fff !important;background:#1B6B93 !important;box-shadow:0 2px 0 #124c69 !important}\n')

K = '.tc-nudge.tc-el[data-tc-app="cd"] .tc-key'
N = '.tc-nudge.tc-el[data-tc-app="cd"][data-tc-night="1"] .tc-key'
NEW = (
    '/* 1099: the card\'s keys raised, by Day and by Night (p_remind99) */\n'
    + K + '{color:#1B6B93 !important;background:linear-gradient(180deg,#ffffff,#f2f7fb) !important;transition:transform .15s ease,box-shadow .15s ease !important;\n'
    '  box-shadow:inset 0 1px 0 #ffffff,inset 0 0 0 1px rgba(27,107,147,.30),0 2px 0 #b9d5e6,0 4px 8px rgba(16,42,58,.14) !important}\n'
    + K + ':hover{background:linear-gradient(180deg,#ffffff,#eef5fa) !important;transform:translateY(-1px);\n'
    '  box-shadow:inset 0 1px 0 #ffffff,inset 0 0 0 1px rgba(27,107,147,.38),0 3px 0 #b9d5e6,0 8px 14px rgba(16,42,58,.18) !important}\n'
    + K + ':active{transform:translateY(1px);box-shadow:inset 0 1px 3px rgba(16,42,58,.18),inset 0 0 0 1px rgba(27,107,147,.34),0 1px 0 #b9d5e6 !important}\n'
    + K + '.tc-keep{color:#fff !important;background:linear-gradient(180deg,#2a80ab,#1B6B93 55%,#175f83) !important;\n'
    '  box-shadow:inset 0 1px 0 rgba(255,255,255,.28),inset 0 -2px 0 rgba(0,0,0,.18),0 0 0 1px #155a7c,0 3px 0 #0f4560,0 6px 10px rgba(16,42,58,.26),0 12px 20px rgba(16,42,58,.16) !important}\n'
    + K + '.tc-keep:hover{background:linear-gradient(180deg,#2f88b4,#1f74a0 55%,#19648a) !important;transform:translateY(-2px);\n'
    '  box-shadow:inset 0 1px 0 rgba(255,255,255,.30),inset 0 -2px 0 rgba(0,0,0,.18),0 0 0 1px #155a7c,0 5px 0 #0f4560,0 10px 14px rgba(16,42,58,.28),0 18px 28px rgba(16,42,58,.18) !important}\n'
    + K + '.tc-keep:active{transform:translateY(2px);box-shadow:inset 0 2px 5px rgba(0,0,0,.30),0 0 0 1px #155a7c,0 1px 0 #0f4560 !important}\n'
    + N + '{background:linear-gradient(180deg,#ffffff,#eaf2f7) !important;\n'
    '  box-shadow:inset 0 1px 0 #ffffff,inset 0 0 0 1px rgba(20,55,76,.34),0 2px 0 #9fbfd3,0 4px 8px rgba(0,0,0,.26) !important}\n'
    + N + ':hover{box-shadow:inset 0 1px 0 #ffffff,inset 0 0 0 1px rgba(20,55,76,.40),0 3px 0 #9fbfd3,0 8px 14px rgba(0,0,0,.30) !important}\n'
    + N + '.tc-keep{background:linear-gradient(180deg,#2a80ab,#1B6B93 55%,#175f83) !important;\n'
    '  box-shadow:inset 0 1px 0 rgba(255,255,255,.26),inset 0 -2px 0 rgba(0,0,0,.30),0 0 0 1px #0d3f58,0 3px 0 #082c3e,0 6px 8px rgba(0,0,0,.40),0 12px 20px rgba(0,0,0,.28) !important}\n'
    + N + '.tc-keep:hover{background:linear-gradient(180deg,#2f88b4,#1f74a0 55%,#19648a) !important;\n'
    '  box-shadow:inset 0 1px 0 rgba(255,255,255,.28),inset 0 -2px 0 rgba(0,0,0,.30),0 0 0 1px #0d3f58,0 5px 0 #082c3e,0 10px 12px rgba(0,0,0,.44),0 18px 28px rgba(0,0,0,.30) !important}\n'
    + N + '.tc-keep:active{box-shadow:inset 0 2px 5px rgba(0,0,0,.36),0 0 0 1px #0d3f58,0 1px 0 #082c3e !important}\n'
    '.tc-nudge.tc-el[data-tc-app="cd"][data-tc-still="1"] .tc-key{transform:none !important;transition:none !important}\n'
    '@media (prefers-reduced-motion:reduce){' + K + '{transform:none !important;transition:none !important}}\n')


def apply(p, full):
    if not full:
        raise SystemExit("p_remind99: made on the owner's edition only")
    i = p.s.find('<style id="cd-1060-reminder-card">')
    if i < 0 or p.s.count('<style id="cd-1060-reminder-card">') != 1:
        raise SystemExit("p_remind99: the reminder card's style not found once")
    e = p.s.find("</style>", i)
    blk = p.s[i:e]
    if blk.count(OLD) != 1:
        raise SystemExit("p_remind99: the card's three key rules are not 1098's")
    p.s = p.s[:i] + blk.replace(OLD, NEW) + p.s[e:]
