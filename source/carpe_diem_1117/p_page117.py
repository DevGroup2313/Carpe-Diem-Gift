"""Pass 1117 · The page: Carpe Diem's own copy of the Author Studio's room for the page itself (page_cd.js, page_cd.css), joined
into the Studio (script cd-author-studio), with its words in the Studio's French (cd-studio-fr-1052).

Her words (27 December 2026): "I want to be able to edit and update all of my apps in the same way as its done on the Offline
Project's Author Studio", and "I want each app to have their own independant Author Studio that just works and behaves in the same
manner". Shown first as pictures by Day and by Night; built on her word: "Build all three".

What is joined, each found exactly once (lib.Page.rep stops otherwise):
- the room, in Start here after The Editor;
- page: [] in the Studio's store (blank()), so its log, its Undo and its saved versions hold the page's changes with the rest;
- pgxLay() in applyAll(), so an Undo, a saved version brought back or an import lays the page again as the store holds it;
- P.page, the room's painter; goRoom and cdAuthor.close end the room's work; the screen (a copy of the page) is not shown in this
  room, nor its row, since the page itself is in view;
- the room's code before window.cdAuthor, inside the Studio, and its look before the Studio's script;
- its words in the Studio's French table (only those the table does not hold already), written as the table writes French."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

FR = {
    "The page": "La page",
    "Point at any part of Carpe Diem, press it, and change it where it stands: rewrite, copy, cut, paste, delete, move, add after it or change its look.":
        "Pointez n’importe quelle partie de Carpe Diem, appuyez dessus et changez-la là où elle se trouve : réécrire, copier, couper, coller, supprimer, déplacer, ajouter après elle ou changer son apparence.",
    "The Studio steps aside to the right while you work, so the page stays in view. Every change is kept, written in the log with its Undo, and held in your saved versions.":
        "Le Studio se range à droite pendant que vous travaillez, et la page reste en vue. Chaque changement est gardé, inscrit au journal avec son Annuler, et conservé dans vos versions enregistrées.",
    "This copy is for review: the changes made on its pages are shown here, and none can be made.":
        "Cette copie est faite pour la relecture : les changements faits sur ses pages sont montrés ici, et aucun ne peut être fait.",
    "You are working on the page": "Vous travaillez sur la page",
    "Work on the page itself": "Travailler sur la page elle-même",
    "Point at a part, press it, and use the bar beside it. Escape or Done when you have finished.":
        "Pointez une partie, appuyez dessus et servez-vous de la barre à côté. Échap ou Terminé quand vous avez fini.",
    "Choose parts of the page in view and change them where they stand.": "Choisissez des parties de la page en vue et changez-les là où elles se trouvent.",
    "Stop working on the page": "Arrêter de travailler sur la page",
    "Choose parts on the page": "Choisir des parties sur la page",
    "The parts of this page": "Les parties de cette page",
    "Open a page of Carpe Diem to see its parts here.": "Ouvrez une page de Carpe Diem pour voir ses parties ici.",
    "Move up": "Monter",
    "Move down": "Descendre",
    "Set aside": "Mettre de côté",
    "Hidden": "Masqué",
    "Changes on this page": "Changements sur cette page",
    "Newest first. Take one back, and the page is laid again without it. The log keeps every change, with its Undo.":
        "Les plus récents d’abord. Reprenez-en un, et la page est reposée sans lui. Le journal garde chaque changement, avec son Annuler.",
    "Changed": "Changé",
    "waiting for its part": "en attente de sa partie",
    "Take back": "Reprendre",
    "Versions": "Versions",
    "Keep everything the Studio holds under a name, and come back to it whenever you like. The same versions are in Keeping it safe.":
        "Gardez tout ce que le Studio contient sous un nom, et revenez-y quand vous voulez. Les mêmes versions sont dans La mise à l’abri.",
    "A name for this version": "Un nom pour cette version",
    "Keep this version": "Garder cette version",
    "Come back to it": "Y revenir",
    "A version": "Une version",
    "Change this part": "Changer cette partie",
    "Around it": "Autour",
    "Choose the part around this one": "Choisir la partie qui entoure celle-ci",
    "Rewrite": "Réécrire",
    "Copy": "Copier",
    "Cut": "Couper",
    "Paste": "Coller",
    "Delete": "Supprimer",
    "Add after": "Ajouter après",
    "Look": "Apparence",
    "Done": "Terminé",
    "The look of this part": "L’apparence de cette partie",
    "Size": "Taille",
    "Weight": "Graisse",
    "Align": "Alignement",
    "Colour": "Couleur",
    "As built": "D’origine",
    "Smaller": "Plus petit",
    "Larger": "Plus grand",
    "Largest": "Le plus grand",
    "Regular": "Normal",
    "Bold": "Gras",
    "Left": "Gauche",
    "Centre": "Centre",
    "Gold": "Or",
    "Slate": "Ardoise",
    "Soft ink": "Encre douce",
    "Heading": "Titre",
    "Paragraph": "Paragraphe",
    "Line": "Ligne",
    "A key": "Une touche",
    "Addition": "Ajout",
    "Card": "Carte",
    "Tile": "Tuile",
    "Picture": "Image",
    "Part": "Partie",
    "Cut out": "Coupé",
    "Pasted after": "Collé après",
    "Deleted": "Supprimé",
    "Moved up": "Monté",
    "Moved down": "Descendu",
    "Added after": "Ajouté après",
    "New look": "Nouvelle apparence",
    "Rewrote": "Réécrit",
    "Point at any part of the page, then press it to change it.": "Pointez n’importe quelle partie de la page, puis appuyez dessus pour la changer.",
    "Choose a part first.": "Choisissez d’abord une partie.",
    "This is the largest part here.": "C’est la plus grande partie ici.",
    "Copied.": "Copié.",
    "Cut.": "Coupé.",
    "Copy or cut a part first.": "Copiez ou coupez d’abord une partie.",
    "Pasted.": "Collé.",
    "Deleted.": "Supprimé.",
    "It is already at the end.": "Elle est déjà au bout.",
    "Moved up.": "Monté.",
    "Moved down.": "Descendu.",
    "Added.": "Ajouté.",
    "Look changed.": "Apparence changée.",
    "Rewritten.": "Réécrit.",
    "Choose the words themselves to rewrite them.": "Choisissez les mots eux-mêmes pour les réécrire.",
    "Kept: the addition\u2019s own words.": "Gardé : les mots propres à l’ajout.",
    "Kept as a version.": "Gardé comme version.",
    "Back to the version you kept.": "Retour à la version gardée.",
    "Took back.": "Repris.",
    "Set aside.": "Mis de côté.",
}

EDITOR = r"""      ['editor', '\ud83e\uddf0', 'The Editor', 'Where to begin: choose what you are changing, and this hands you the room that changes it, with the page open beside you.'],"""
ROOM = r"""      ['page', '\ud83d\udcc4', 'The page', 'Point at any part of Carpe Diem, press it, and change it where it stands: rewrite, copy, cut, paste, delete, move, add after it or change its look.'],"""
TABLE = '  var D = {"\u2692\ufe0f Author Studio":"\u2692\ufe0f Studio d\u2019auteur",'


def apply(p, full=True):
    js = open(os.path.join(HERE, "page_cd.js"), encoding="utf-8").read()
    css = open(os.path.join(HERE, "page_cd.css"), encoding="utf-8").read()
    if "pgxLay" in p.s or 'id="cd-page-css"' in p.s:
        raise SystemExit("%s: The page is already in this page" % p.label)
    p.rep(EDITOR, EDITOR + "\n" + ROOM)
    p.rep("      layout: { order: {}, pos: {}, size: {} },", "      layout: { order: {}, pos: {}, size: {} },\n      page: [],")
    p.rep("    try { applyLicence(); } catch (e) {}", "    try { applyLicence(); } catch (e) {}\n    try { pgxLay(); } catch (e) {}")
    p.rep("var P = {\n    editor: function () {", "var P = {\n    page: function () { pgxPaint(); },\n    editor: function () {")
    p.rep("  function goRoom(id) {\n    cur = id;", "  function goRoom(id) {\n    if (id !== 'page') { try { pgxOff(); } catch (e) {} }\n    cur = id;")
    p.rep("close: function () { try { root.classList.remove('open');", "close: function () { try { pgxOff(); } catch (e) {} try { root.classList.remove('open');")
    p.rep("var open = root && root.classList.contains('open') && screenOn();", "var open = root && root.classList.contains('open') && screenOn() && cur !== 'page';")
    p.rep("if (!body || document.getElementById('cd-au-screen-btn')) return;", "if (!body || cur === 'page' || document.getElementById('cd-au-screen-btn')) return;")
    p.rep("  window.cdAuthor = { open: function () {", js + "\n  window.cdAuthor = { open: function () {")
    p.rep('<script id="cd-author-studio">', '<style id="cd-page-css">\n' + css + '</style>\n<script id="cd-author-studio">')
    # the Studio's French: the words its table does not hold already, at the head of the table
    i = p.s.find(TABLE)
    if i < 0 or p.s.count(TABLE) != 1:
        raise SystemExit("%s: the Studio's French table was not found once" % p.label)
    j = i + len("  var D = ")
    k = p.s.index("};", j)
    have = json.loads(p.s[j:k + 1])
    new = [(a, b) for a, b in FR.items() if a not in have]
    head = "".join("%s:%s," % (json.dumps(a, ensure_ascii=False), json.dumps(b, ensure_ascii=False)) for a, b in new)
    p.s = p.s[:j + 1] + head + p.s[j + 1:]
    print("    The page joined; %d words added to the Studio's French (%d it held already)" % (len(new), len(FR) - len(new)))
