"""1106 · Les Misérables joins the curriculum, as module nine of Term Four, between Zola and Dickens.

The owner (24 December 2026): "I also want the curriculum of Carpe Diem to be adjusted to include "Les Miserables" by
Victor Hugo. Please make sure that the terms are properly adjusted, and that it properly added everywhere inside of the app".

Where it goes. Term Four, The Novel of Society, after Zola's Germinal and before Dickens's A Tale of Two Cities. The
curriculum orders its books by argument, not by date: Germinal shows a system crushing a whole class, and Les Misérables
answers it with one conscience set against the law; Hugo's barricade of 1832 then leads into Dickens's revolution, and his
convict who gives himself up for an innocent man leads into Sydney Carton. The novel came out in 1862, twenty-three years
before Germinal, and the lecture says so and says why it is read after. The module's id is t4m9 (a new id, so that no one's
saved work on Dickens, Thackeray or Hawthorne moves); the curriculum shows modules in the order of its list, and every part
of the app numbers them by that order, so Term Four now reads Stendhal, Balzac, Flaubert, Maupassant, Zola, Hugo, Dickens,
Thackeray, the American Counterpoint. Term Three's Hugo (Notre-Dame de Paris, books 1 and 2) keeps its place and its title.

What the module is. "Hugo: Les Misérables", read whole in English with the French edition beside it for set passages (as
Stendhal and Flaubert are read this term), a French module with its own French lesson. Everything a Term Four French module
has, it has, in English and in French: the curriculum entry and its note, the epigraph, the full four-week lecture (why,
the social reading, the philosophical reading, the key term, what to watch, the question, and each week's plan and lecture),
the Library's reading entry (theme, context, about, the author, the period, the plot, why, the link to the thesis, the note
focus, the thread, three terms, three questions), the guiding questions for each week, the deep questions in French, a quiz
of three (two on the book and a writing check), the French lesson (focus, eight words, style, a writing task), the French
edition's entry on the Library's French shelf, and the people of the novel known to the tutor by name.

What else changes so that the terms read true:
  * Zola's thread now leads to Hugo, and Hugo's to Dickens (the Library's reading entry, in both languages, and the entry
    kept beside it);
  * Term Four's lecture arc, in English and in French, and the term's seminar deck in the Author Studio, name Hugo;
  * the Hawthorne lecture's review of the whole term, in English and in French, names Hugo's convict between Zola and Dickens;
  * every count of the curriculum says forty-one modules (quarante et un in French): the Curriculum's heading, the Guide,
    the gradebook's note, the tour, and their French.
The owner's Hidden Architecture essay is not touched: it is the owner's own writing, and it names only some of the books.

Every edit is made at one exact place, found exactly once, and the pass stops if any is not; the new words are in lm106.py."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lm106 as W

ID = "t4m9"


def js(v):
    """A JavaScript string literal (JSON's, which JavaScript reads the same), keeping accents as they are."""
    return json.dumps(v, ensure_ascii=False)


def once(s, old, where):
    n = s.count(old)
    if n != 1:
        raise SystemExit("curriculum 1106: %s found %d times, not once" % (where, n))
    return s.index(old)


def region(s, decl):
    """The text of one top-level declaration, from its first line to the next line that starts a new statement."""
    a = once(s, decl, decl)
    b = a + len(decl)
    while True:
        b = s.index("\n", b) + 1
        if s[b:b + 1].isalpha() or s[b:b + 1] in "$_":
            return a, b


def balanced(s, i):
    """The end (exclusive) of the object or array literal that opens at s[i], strings in double quotes skipped."""
    depth, j, inq, esc = 0, i, False, False
    while True:
        c = s[j]
        if inq:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                inq = False
        elif c == '"':
            inq = True
        elif c in "{[":
            depth += 1
        elif c in "}]":
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1


def after_entry(s, decl, head, text):
    """Insert text just after the entry that starts with head (e.g. '\\n  t4m5: {') inside the declaration decl."""
    a, b = region(s, decl)
    part = s[a:b]
    k = once(part, head, decl + " / " + head.strip())
    o = k + len(head) - 1
    if part[o] not in "{[":
        raise SystemExit("curriculum 1106: %s does not open an entry" % head.strip())
    e = balanced(part, o)
    if part[e] != ",":
        raise SystemExit("curriculum 1106: the entry %s in %s is not followed by a comma" % (head.strip(), decl))
    return s[:a + e + 1] + text + s[a + e + 1:]


def replace_in(s, decl, old, new):
    a, b = region(s, decl) if decl else (0, len(s))
    part = s[a:b]
    once(part, old, (decl or "page") + " / " + old[:50])
    return s[:a] + part.replace(old, new) + s[b:]


def replace_n(s, old, new, n):
    got = s.count(old)
    if got != n:
        raise SystemExit("curriculum 1106: %r found %d times, not %d" % (old[:50], got, n))
    return s.replace(old, new)


# ------------------------------------------------------------------------------------------------ the new entries
def curriculum_entry():
    m = W.MODULE
    return ('\n        {\n          id: "%s", title: %s,\n          texts: [%s],\n          companions: [%s],\n'
            '          french: true, legacyBookId: null,\n          note: %s,\n        },'
            % (ID, js(m["title"]), js(m["text"]), js(m["companion"]), js(m["note"])))


def lecture_entry():
    L = W.LECTURE
    weeks = ",\n".join('      { plan: %s,\n        lecture: %s }' % (js(w["plan"]), js(w["lecture"])) for w in L["weeks"])
    return ('\n  %s: {\n    why: %s,\n    socio: %s,\n    philo: %s,\n    keyTerm: { term: %s, plain: %s },\n'
            '    watch: %s,\n    question: %s,\n    weeks: [\n%s,\n    ],\n  },'
            % (ID, js(L["why"]), js(L["socio"]), js(L["philo"]), js(L["keyTerm"]["term"]), js(L["keyTerm"]["plain"]),
               js(L["watch"]), js(L["question"]), weeks))


def french_block():
    return ('\nMODULE_LECTURES_FR["%s"] = %s;\nMODULE_TITLES_FR["%s"] = %s;\nMODULE_NOTES_FR["%s"] = %s;\n'
            'EPIGRAPHS_FR["%s"] = { q: %s, c: %s };\n'
            % (ID, json.dumps(W.LECTURE_FR, ensure_ascii=False, indent=2), ID, js(W.TITLE_FR), ID, js(W.NOTE_FR),
               ID, js(W.EPIGRAPH_FR["q"]), js(W.EPIGRAPH_FR["c"])))


def terms_js(terms):
    return "[" + ", ".join("{t:%s,d:%s}" % (js(t["t"]), js(t["d"])) for t in terms) + "]"


def meta_entry():
    M, F = W.META, W.META["fr"]
    fr = ",".join("%s:%s" % (k, js(F[k])) for k in
                  ["theme", "context", "about", "authorNote", "period", "plot", "why", "thesisLink", "noteFocus", "thread"])
    return ('\n  %s: {\n    questions: [%s], fr:{%s,terms:%s}, terms:%s, book:%s, author:%s,\n    theme:%s,\n    context:%s,\n'
            '    about:%s, authorNote:%s, period:%s, plot:%s, thesisLink:%s,\n    why:%s,\n    noteFocus:%s,\n    thread:%s },'
            % (ID, ", ".join(js(q) for q in M["questions"]), fr, terms_js(F["terms"]), terms_js(M["terms"]),
               js("Les Misérables"), js("Victor Hugo"), js(M["theme"]), js(M["context"]), js(M["about"]),
               js(M["authorNote"]), js(M["period"]), js(M["plot"]), js(M["thesisLink"]), js(M["why"]),
               js(M["noteFocus"]), js(M["thread"])))


def meta_more_entry():
    M = W.META_MORE
    return ('\n  %s: {\n    book: %s, author: %s,\n    theme: %s,\n    context: %s,\n    about: %s,\n    why: %s,\n'
            '    noteFocus: %s,\n    thread: %s,\n  },'
            % (ID, js(M["book"]), js(M["author"]), js(M["theme"]), js(M["context"]), js(M["about"]), js(M["why"]),
               js(M["noteFocus"]), js(M["thread"])))


def quiz_entry():
    rows = []
    for x in W.QUIZ:
        f = x["fr"]
        fr = "{ q: %s, opts: [%s], %swhy: %s }" % (js(f["q"]), ", ".join(js(o) for o in f["opts"]),
                                                   ("a: %d, " % f["a"]) if "a" in f else "", js(f["why"]))
        rows.append("    { q: %s, opts: [%s], a: %d, why: %s, fr: %s }," %
                    (js(x["q"]), ", ".join(js(o) for o in x["opts"]), x["a"], js(x["why"]), fr))
    return "\n  %s: [\n%s\n  ]," % (ID, "\n".join(rows))


def french_lesson_entry():
    L = W.FRENCH_LESSON
    lex = ",".join("{fr:%s,en:%s}" % (js(w["fr"]), js(w["en"])) for w in L["lexique"])
    return ('\n  "%s": {label:%s,focus:{fr:%s,en:%s},lexique:[%s],style:%s,ecrire:%s},'
            % (ID, js(L["label"]), js(L["focus"]["fr"]), js(L["focus"]["en"]), lex, js(L["style"]), js(L["ecrire"])))


def guiding_entry():
    weeks = ",\n".join("    [" + ", ".join(js(q) for q in wk) + "]" for wk in W.GUIDING)
    return "\n\n  %s: [\n%s,\n  ]," % (ID, weeks)


def guiding_fr_entry():
    return "\n  %s: [%s]," % (ID, ", ".join("[" + ", ".join(js(q) for q in wk) + "]" for wk in W.GUIDING_FR))


def deep_q_entry():
    return '\n  "%s-b0": [%s],' % (ID, ", ".join(js(q) for q in W.DEEP_Q_FR))


def characters():
    return "".join('"%s":{t:%s,d:%s},' % (k, js("Les Misérables"), js(d)) for k, d in W.CHARACTERS)


# ------------------------------------------------------------------------------------------------ the changed words
ZOLA_THREAD = [
    ("const BOOK_META = {",
     'thread:"Zola anatomises class as a machine in France; Dickens, next, crosses to England and to revolution, where the '
     'same forces erupt into history." }',
     'thread:"Zola anatomises class as a machine; Hugo, next, sets against that machine a single conscience, and asks what '
     'mercy can do where the system cannot." }'),
    ("const BOOK_META = {",
     'thread:"Zola dissèque la classe comme une machine en France ; Dickens, ensuite, passe en Angleterre et à la révolution, '
     'où les mêmes forces font irruption dans l’histoire."',
     'thread:"Zola dissèque la classe comme une machine ; Hugo, ensuite, oppose à cette machine une seule conscience, et '
     'demande ce que peut la miséricorde là où le système ne peut rien."'),
    ("const BOOK_META_MORE = {",
     'thread: "Zola gives you the French crowd in revolt. Dickens, next, sets the same revolutionary energy against the '
     'English temperament, and weighs sacrifice against vengeance.",',
     'thread: "Zola gives you the French crowd in revolt. Hugo, next, follows one convict through the same society, from '
     'the galleys to the barricade, and weighs mercy against the law.",'),
]

TERM = [
    ("const TERM_LECTURES = {",
     "the unit of analysis widens to Zola's crowd, then to Dickens and Thackeray, and finally to Hawthorne's community as "
     "judge.",
     "the unit of analysis widens to Zola's crowd, narrows again to the one conscience Hugo sets against the law, passes to "
     "Dickens and Thackeray, and ends with Hawthorne's community as judge."),
    ("const TERM_LECTURES_FR = {",
     "l’unité d’analyse s’élargit à la foule de Zola, puis à Dickens et à Thackeray, et enfin à la communauté qui juge, chez "
     "Hawthorne.",
     "l’unité d’analyse s’élargit à la foule de Zola, se resserre sur la seule conscience que Hugo dresse contre la loi, "
     "passe à Dickens et à Thackeray, et s’achève sur la communauté qui juge, chez Hawthorne."),
    ("const TERM_SEMINAR_DECKS = {",
     '"Zola: the unit of analysis shifts from person to crowd.", "Dickens and Thackeray',
     '"Zola: the unit of analysis shifts from person to crowd.", "Hugo: one conscience against the law, and mercy against '
     'social damnation.", "Dickens and Thackeray'),
    ("const MODULE_LECTURES = {",
     "Zola's material foreclosure and germinal hope, Dickens's cycle of oppression and the question of sentiment,",
     "Zola's material foreclosure and germinal hope, Hugo's convict bought back by mercy and hunted by the law, Dickens's "
     "cycle of oppression and the question of sentiment,"),
    ('MODULE_LECTURES_FR["t4m8"] = {',
     "la forclusion matérielle de Zola et l’espoir germinal, le cycle de l’oppression de Dickens et la question du sentiment,",
     "la forclusion matérielle de Zola et l’espoir germinal, le forçat de Hugo, racheté par la miséricorde et traqué par la "
     "loi, le cycle de l’oppression de Dickens et la question du sentiment,"),
]

# (old, new, how many times on the page). The French ones include the two copies inside the pop-out window's style
# text (cd-mod-css), which no one reads; they change too, so that no count of forty is left anywhere.
COUNTS = [
    ("Six terms and forty modules", "Six terms and forty-one modules", 4),
    ("six terms and forty modules", "six terms and forty-one modules", 1),
    ("Six terms, forty modules,", "Six terms, forty-one modules,", 1),
    ("across all forty modules.", "across all forty-one modules.", 1),
    ("Six trimestres et quarante modules", "Six trimestres et quarante et un modules", 3),
    ("six trimestres et quarante modules", "six trimestres et quarante et un modules", 1),
    ("Six trimestres, quarante modules,", "Six trimestres, quarante et un modules,", 1),
    ("aux quarante modules.", "aux quarante et un modules.", 2),
]


def apply(p, full):
    s = p.s
    if '"%s"' % ID in s or "%s: {" % ID in s:
        raise SystemExit("curriculum 1106: the page already has a module %s" % ID)
    # the curriculum itself
    s = replace_in(s, "const CURRICULUM = {",
                   'note: "Naturalism: the system-level novel. From one climber to a whole class.",\n        },',
                   'note: "Naturalism: the system-level novel. From one climber to a whole class.",\n        },'
                   + curriculum_entry())
    # the epigraph
    zola_epi = '\n  t4m5: {q:"Beneath the comfortable world, the mine, and the men it consumes.",c:"Zola\'s descent into labour."},'
    s = replace_in(s, "const EPIGRAPHS = {", zola_epi,
                   zola_epi + "\n  %s: {q:%s,c:%s}," % (ID, js(W.EPIGRAPH["q"]), js(W.EPIGRAPH["c"])))
    # the lecture, English; then the French lecture, title, note and epigraph after Zola's
    s = after_entry(s, "const MODULE_LECTURES = {", "\n  t4m5: {", lecture_entry())
    zola_fr = ('EPIGRAPHS_FR["t4m5"] = { q: "Sous le monde confortable, la mine, et les hommes qu’elle dévore.", c: "La '
               'descente de Zola dans le travail ouvrier." };\n')
    i = once(s, zola_fr, "Zola's French epigraph") + len(zola_fr)
    s = s[:i] + french_block() + s[i:]
    # the quiz, the reading entry, the entry kept beside it, the French lesson, the guiding and deep questions
    s = after_entry(s, "const LATER_QUIZZES = {", "\n  t4m5: [", quiz_entry())
    s = after_entry(s, "const BOOK_META = {", "\n  t4m5: {", meta_entry())
    s = after_entry(s, "const BOOK_META_MORE = {", "\n  t4m5: {", meta_more_entry())
    s = after_entry(s, "const FRENCH_MODULE_LESSONS = {", '\n  "t4m5": {', french_lesson_entry())
    s = after_entry(s, "const MODULE_GUIDING = {", "\n  t4m5: [", guiding_entry())
    s = after_entry(s, "const MODULE_GUIDING_FR = {", "\n  t4m5: [", guiding_fr_entry())
    s = after_entry(s, "const BOOK_DEEP_Q_FR = {", '\n  "t4m5-b0": [', deep_q_entry())
    # the French edition on the Library's French shelf, and the people of the novel for the tutor
    anchor = ', "Une Vie": {"author": "Maupassant"'
    once(s, anchor, "the companion entry for Une Vie")
    s = s.replace(anchor, ", " + js("Les Misérables") + ": " + json.dumps(W.COMPANION, ensure_ascii=False) + anchor)
    anchor = "var MAGISTER_CHARACTERS = {"
    once(s, anchor, "the tutor's characters")
    s = s.replace(anchor, anchor + characters())
    # the words that change elsewhere
    for decl, old, new in ZOLA_THREAD + TERM:
        s = replace_in(s, decl, old, new)
    for old, new, n in COUNTS:
        s = replace_n(s, old, new, n)
    for old in ["forty modules", "quarante modules"]:
        if old in s:
            raise SystemExit("curriculum 1106: a count %r is left" % old)
    p.s = s
    print("    curriculum: Les Misérables is module %s of Term Four, after Zola, in English and in French; counts now "
          "forty-one" % ID)
