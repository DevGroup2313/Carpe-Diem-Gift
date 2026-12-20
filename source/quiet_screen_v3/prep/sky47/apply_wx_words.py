"""Quiet Screen 4.7: the Weather choice's words in places.py (every app's words in English, French and Haitian Creole).

python3 -I apply_wx_words.py IN_places.py OUT_places.py

The Kreyol words are to be checked with her: "Tan" (the weather), "Bel tan" (fair weather), "Ti lapli" (a little rain, for
the passing showers), "Lapli" (rain)."""
import sys

src, dst = sys.argv[1:3]
s = open(src, encoding="utf-8").read()


def rep(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit("apply_wx_words: %d of: %s" % (s.count(old), old[:80]))
    s = s.replace(old, new)


rep('def words(app):', '''# 4.7: the weather (the panel's Sky part): fair, passing showers, or rain whose strength changes by itself
_WX = dict(
    en=dict(weatherL="Weather", fair="Fair", showers="Showers", rain="Rain"),
    fr=dict(weatherL="Temps", fair="Beau temps", showers="Averses", rain="Pluie"),
    ht=dict(weatherL="Tan", fair="B\u00e8l tan", showers="Ti lapli", rain="Lapli"))


def words(app):''')
rep('        out[lang].update(_MID[lang])\n', '        out[lang].update(_MID[lang])\n        out[lang].update(_WX[lang])\n        out[lang].update(_OBW[lang])\n')
# 4.7: each place's own thing on the water: the panel's first choice, and the hint while such a thing floats there
rep('def words(app):', '''_OBW = dict(
    en=dict(placeOwn="The place's own",
            hintThing="Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or what floats on it."),
    fr=dict(placeOwn="Celui du lieu",
            hintThing="Faites glisser pour regarder autour. Faites d\u00e9filer ou pincez pour vous approcher. "
                      "Touchez la terre, l\u2019eau, le ciel ou ce qui flotte."),
    ht=dict(placeOwn="Pa kote a",
            hintThing="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze t\u00e8 a, dlo a, sy\u00e8l la oswa sa k ap flote a."))


def words(app):''')
open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst)
