"""1106 · the term seminar's module slides in French.

The seminar room's opening lecture for a term (buildTermSeminar) gives one slide to each module, with the book's theme, what
it is about, and why it is read, taken from the module's reading entry (BOOK_META, filled out from BOOK_META_MORE when the
page starts). Each entry carries those words in French too (its fr part, which the Library's book card already uses), but
the slides took only the English, so a French reader met English slides in the middle of a French lecture: for every module
of every term, and now for Les Misérables. The slides now take the French words when the app is in French, as the book card
does, and the English otherwise, or where an entry has no French. Nothing else in the slides changes."""

OLD = ('  term.modules.forEach((mod, i) => {\n'
       '    const meta = (typeof BOOK_META !== "undefined") ? BOOK_META[mod.id] : null;\n')
NEW = ('  term.modules.forEach((mod, i) => {\n'
       '    const _meta0 = (typeof BOOK_META !== "undefined") ? BOOK_META[mod.id] : null;\n'
       '    const meta = (_meta0 && state.lang === "fr" && _meta0.fr) ? Object.assign({}, _meta0, _meta0.fr) : _meta0;\n')


def apply(p, full):
    a = p.s.find("function buildTermSeminar(termId) {")
    if a < 0 or p.s.count("function buildTermSeminar(termId) {") != 1:
        raise SystemExit("seminar: buildTermSeminar not found once")
    b = p.s.index("\n}\n", a)
    part = p.s[a:b]
    if part.count(OLD) != 1:
        raise SystemExit("seminar: the module slides' reading entry not found once")
    p.s = p.s[:a] + part.replace(OLD, NEW) + p.s[b:]
    print("    seminar: the module slides read their reading entry in French when the app is in French")
