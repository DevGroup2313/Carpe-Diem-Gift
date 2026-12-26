"""Carpe Diem's side bar folds away, as the Forge's does: fold.css and fold.js (the key beside the bar's head, the page in the bar's place, the
choice kept on the device), and one sentence on it, in English and in French, in the three places that describe the side bar: Display's
Navigation, the guided tour's step The Quiet Index, and a line of its own in the Guide's card The top bar."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EN = " A small arrow key beside it folds the side bar away, so that the page has the whole window, and brings it back."
FR = " Une petite touche fl\u00e9ch\u00e9e, \u00e0 c\u00f4t\u00e9, replie la barre lat\u00e9rale, pour que la page ait toute la fen\u00eatre, puis la rouvre."

GUIDE = ("The side bar, folded away", "A small arrow key beside the side bar folds it away, so that the page has the whole window; the same key brings it back. The choice is kept on that device.",
         "La barre lat\u00e9rale, repli\u00e9e", "Une petite touche fl\u00e9ch\u00e9e, \u00e0 c\u00f4t\u00e9 de la barre lat\u00e9rale, la replie pour que la page ait toute la fen\u00eatre ; la m\u00eame touche la rouvre. Le choix est gard\u00e9 sur cet appareil.")


def _read(name):
    return open(os.path.join(HERE, name), encoding="utf-8").read()


def _u(text):
    """as the page's own French is written in that script: the letters outside ASCII as \\u escapes"""
    return "".join(c if ord(c) < 128 else "\\u%04x" % ord(c) for c in text)


def apply(p, full):
    if "cd-navfold" in p.s:
        raise SystemExit("fold: already there")
    css, js = _read("fold.css"), _read("fold.js")
    for t in (css, js):
        for bad in ("</style", "</script", "<!--"):
            if bad in t:
                raise SystemExit("fold: %r inside a block" % bad)
    # Display, Navigation: the line under the choice
    p.rep("and a small tick beside the open page.',", "and a small tick beside the open page." + EN + "',")
    p.rep("et une petite marque pr\\u00e8s de la page ouverte.');", "et une petite marque pr\\u00e8s de la page ouverte." + _u(FR) + "');")
    # the guided tour
    p.rep("on a narrow screen the side index folds gently into a row.", "on a narrow screen the side index folds gently into a row." + EN)
    p.rep("sur un \u00e9cran \u00e9troit, l\u2019index lat\u00e9ral se replie doucement en une rang\u00e9e.", "sur un \u00e9cran \u00e9troit, l\u2019index lat\u00e9ral se replie doucement en une rang\u00e9e." + FR)
    # the Guide: a line after Size on this screen, and its French, kept under the English words
    p.rep('{ label: "Guide and About"', '{ label: "%s", body: "%s" }, { label: "Guide and About"' % GUIDE[:2])
    key = '  "The Quiet Index": "L\u2019index tranquille",\n'
    p.rep(key, key + '  "%s": "%s",\n  "%s": "%s",\n' % (GUIDE[0], GUIDE[2], GUIDE[1], GUIDE[3]))
    p.before_body_end('<style id="cd-navfold-css">\n' + css + '</style>\n<script id="cd-navfold-js">\n' + js + '</script>')

