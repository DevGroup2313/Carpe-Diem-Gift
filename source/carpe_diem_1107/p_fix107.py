"""1107 · the French edition of Les Misérables named apart, and the French week tabs spaced.

1. Les Misérables (module t4m9 since build 1106) is read in English with the French edition beside it. Build 1106 wrote the
   edition "Les Misérables (Victor Hugo, French edition)", so its title alone was "Les Misérables", the novel's own, and the
   module's two book keys (in its row of the Curriculum, in its Lesson room and in each week) both read "Open Les Misérables
   book card" ("Ouvrir la fiche : Les Misérables" in French); only the card each opened told them apart. The edition is now
   written as Flaubert's is, "Les Misérables, French edition", with Victor Hugo as its author, so its key reads "Open Les
   Misérables, French edition book card"; in French the two books read "Les Misérables (édition anglaise)" and "Les
   Misérables (édition française)", as Madame Bovary's two editions do (and Le Rouge et le Noir's). The edition's entry on the
   French shelf (COMPANION_META) takes the new name; its words do not change, and its place on the shelf keeps its id
   (t4m9-c0), so nothing kept against it moves.

2. In French the week tabs of every module read "Semaine1", "Semaine2". The French words give "cur.week" twice: "Semaine "
   for the week labels and, later in the same table, "Semaine" for the Today and Week switch of the Curriculum's agenda; the
   later one wins, so every week label lost its space (the Lesson room's tabs, its week headings, the week fields of the
   module's notes and the seminar slides). The switch now has a word of its own ("cur.weekView"), and the labels read
   "Semaine 1". English is unchanged: it reads the words written beside each call. In the Lesson room's list of the four
   weeks the label sat in a box 46 pixels wide, where "Semaine 1" would break onto two lines: the box now grows with its
   word and keeps it on one line (in English it stays 46 pixels wide, as before).

Every edit is made in the page's main script, at one exact place found exactly once, or the pass stops. (A second copy of the
French words sits inside the CSS of the pop-out note windows, where it has no effect; it is left as it is.)"""

EDITS = [
    ("the module's French edition",
     'companions: ["Les Misérables (Victor Hugo, French edition)"],',
     'companions: ["Les Misérables, French edition (Victor Hugo)"],'),
    ("the edition's entry on the French shelf",
     ', "Les Misérables": {"author": "Victor Hugo", "theme": ',
     ', "Les Misérables, French edition": {"author": "Victor Hugo", "theme": '),
    ("the two editions' French titles, after Madame Bovary's",
     'FR_BOOK_TITLES["Madame Bovary, French edition"] = "Madame Bovary (édition française)";\n',
     'FR_BOOK_TITLES["Madame Bovary, French edition"] = "Madame Bovary (édition française)";\n'
     'FR_BOOK_TITLES["Les Misérables"] = "Les Misérables (édition anglaise)";\n'
     'FR_BOOK_TITLES["Les Misérables, French edition"] = "Les Misérables (édition française)";\n'),
    ("the agenda's Today and Week switch",
     '["week", tr("cur.week", "Week")]',
     '["week", tr("cur.weekView", "Week")]'),
    ("the switch's French word",
     '"cur.todayis": "Aujourd\'hui",\n  "cur.week": "Semaine",\n  "cur.thisweek"',
     '"cur.todayis": "Aujourd\'hui",\n  "cur.weekView": "Semaine",\n  "cur.thisweek"'),
    ("the week label of the Lesson room's four weeks, kept on one line",
     'flexShrink: "0", width: "46px" }, text: tr("cur.week", "Week ") + (w + 1) }));',
     'flexShrink: "0", minWidth: "46px", whiteSpace: "nowrap" }, text: tr("cur.week", "Week ") + (w + 1) }));'),
]


def apply(p, full):
    a = p.s.index('<script>\n"use strict";')
    b = p.s.index("</script>", a)
    m = p.s[a:b]
    if "cur.weekView" in p.s:
        raise SystemExit("fix 1107: cur.weekView is in the page already")
    for what, old, new in EDITS:
        if m.count(old) != 1:
            raise SystemExit("fix 1107: %s not found once in the main script (%d)" % (what, m.count(old)))
        m = m.replace(old, new)
    # what must hold afterwards: one week word for the labels, with its space, and the edition's old name gone
    if m.count('"cur.week": "Semaine ",') != 1 or m.count('"cur.week":') != 1:
        raise SystemExit("fix 1107: the week labels' French word is not alone")
    if '"Les Misérables (Victor Hugo, French edition)"' in m or '"Les Misérables": {"author": "Victor Hugo"' in m:
        raise SystemExit("fix 1107: the edition's old name is left")
    p.s = p.s[:a] + m + p.s[b:]
    print("    fix: the French edition of Les Misérables named apart (Les Misérables, French edition; in French the two "
          "editions anglaise and française); the French week labels read Semaine 1")
