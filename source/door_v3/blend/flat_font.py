"""Cinzel with each letter's overlapping parts joined, for the title on Carpe Diem's book (cd_scene.py). Cinzel's letters are drawn in
parts that overlap; Blender fills a letter by odd and even crossings, so the overlaps came out as holes and the title read half gold,
half dark (seen in 1114). Used for rendering only; the font itself is not carried anywhere (SIL Open Font Licence 1.1).
usage: python3 flat_font.py Cinzel-600.ttf Cinzel-600-flat.ttf    (needs fonttools and skia-pathops)"""
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps

f = TTFont(sys.argv[1])
for t in ("gvar", "fvar", "avar", "HVAR", "MVAR", "STAT", "cvar", "VVAR"):
    if t in f:
        del f[t]
cm = f.getBestCmap()
removeOverlaps(f, [cm[ord(c)] for c in "CARPEDIM"])
f.save(sys.argv[2])
