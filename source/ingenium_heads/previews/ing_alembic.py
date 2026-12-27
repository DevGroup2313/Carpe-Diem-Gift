"""ing_alembic.py : Concordia's alembic (a new option, 27 December 2026): two round flasks of crystal, one for each model joined, each holding
its own violet on a silver ring stand, their necks curving up into a silver still with a violet enamel band engraved CONCORDIA and a cut
stone at its heart, and from the still a slender spout down into one flask before them where the two are one.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
from ing_valves import stand_up
C = I.C
def glass(look):
    m = C.glass(rgb=(0.97, 0.96, 1.0) if look == "day" else (0.9, 0.88, 1.0), rough=0.012, ior=1.47); m.name = "flaskglass_" + look; return m
def liquor(look, tint):
    m, nt, b = C._bsdf("liquor_%s_%d" % (look, tint)); col = [(0.42, 0.22, 0.92), (0.66, 0.5, 1.0), (0.52, 0.34, 0.96)][tint]
    C._set(b, "Base Color", (*col, 1)); C._set(b, "Transmission Weight", 1.0); C._set(b, "Roughness", 0.02); C._set(b, "IOR", 1.36)
    if look == "night": C._set(b, "Emission Color", (*col, 1)); C._set(b, "Emission Strength", 0.35)
    return m
def flask(name, look, x, y, z, r, tint, neck=0.06):
    """a round flask: its glass, the liquor in it, a silver collar at its neck"""
    sph = [(r * math.sin(a), z + r - r * math.cos(a)) for a in [math.pi - k * math.pi / 24 for k in range(1, 24)]]
    sph = [p for p, a in zip(sph, [math.pi - k * math.pi / 24 for k in range(1, 24)]) if a <= math.pi / 2 or p[0] >= neck]
    prof = [(neck, z + 2 * r + 0.18), (neck, sph[0][1] + 0.01)] + sph + [(0.001, z)]
    g = C.lathe(name, list(reversed(prof)), 96, glass(look)); g.location = (x, y, 0); so = g.modifiers.new("wall", "SOLIDIFY"); so.thickness = 0.008; so.offset = -1
    lv = z + r * 1.05; lp = [(0, z + 0.01)] + [(rr, zz) for rr, zz in [((r - 0.012) * math.sin(a), z + r - (r - 0.012) * math.cos(a)) for a in [k * math.pi / 24 for k in range(1, 24)]] if zz <= lv] + [(0, lv)]
    C.lathe(name + "q", lp, 96, liquor(look, tint)).location = (x, y, 0)
    C.torus(name + "c", neck + 0.012, 0.014, I.silver(look, True), loc=(x, y, z + 2 * r + 0.16), major=48, minor=8)
def build(s, look):
    # the base: a long turned plinth in silver, a rope round its top, three stands
    C.box("base", (2.5, 0.92, 0.12), I.body(look), loc=(0, -0.06, 0.06), bevel=0.025)
    for sx, r, tint in ((-1, 0.33, 0), (1, 0.33, 1)):
        x = sx * 0.88
        C.torus("ring%d" % (sx > 0), 0.25, 0.022, I.silver(look, True), loc=(x, 0.1, 0.42), major=96, minor=12)
        for k in range(3): a = k * 2 * math.pi / 3 + 0.5; C.tube("tl%d%d" % (sx > 0, k), [(x + 0.25 * math.cos(a), 0.1 + 0.25 * math.sin(a), 0.42), (x + 0.33 * math.cos(a), 0.1 + 0.33 * math.sin(a), 0.12)], 0.014, I.silver(look))
        flask("fl%d" % (sx > 0), look, x, 0.1, 0.27, r, tint)
        top = 0.27 + 2 * r + 0.18
        C.tube("neck%d" % (sx > 0), [(x, 0.1, top - 0.02), (x, 0.1, top + 0.1), (x * 0.7, 0.1, top + 0.22), (x * 0.4, 0.1, top + 0.18), (sx * 0.28, 0.1, 1.05), (sx * 0.22, 0.1, 0.98)], 0.024, glass(look), res=6)
    # the still: a column and a dome, its band and heart
    C.lathe("still", [(0, 0.12), (0.18, 0.12), (0.2, 0.16), (0.12, 0.3), (0.1, 0.62), (0.22, 0.7), (0.26, 0.86), (0.24, 1.0), (0.18, 1.1), (0.1, 1.16), (0.06, 1.24), (0, 1.25)], 128, I.silver(look, True)).location = (0, 0.1, 0)
    C.lathe("sband", [(0.262, 0.8), (0.268, 0.84), (0.268, 0.92), (0.256, 0.96)], 128, I.enamel(look)).location = (0, 0.1, 0)
    I.letters("word", "CONCORDIA", 0.27, 0.0, 0.05, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.15)
    for o in [ob for ob in s.objects if ob.name.startswith("word")]:
        p = o.location.copy(); a = math.atan2(p.y, p.x); o.location = (0.272 * math.cos(a), 0.1 + 0.272 * math.sin(a), 0.88); o.rotation_euler = (math.radians(90), 0, a + math.pi / 2)
    I.heart("sh", 0.06, look, (0, 0, 0)); stand_up([o for o in s.objects if o.name.startswith("sh")], (0, 0.1 - 0.255, 0.72))
    C.sphere("finial", 0.045, I.silver(look, True), loc=(0, 0.1, 1.28), segs=24); I.stone("fgem", 0.026, look, (0, 0.1, 1.34))
    # the spout and the flask of the blend, before the still
    C.tube("spout", [(0.0, -0.08, 0.98), (0.0, -0.3, 0.92), (0.0, -0.42, 0.82), (0.0, -0.42, 0.76)], 0.018, glass(look), res=6)
    flask("blend", look, 0.0, -0.42, 0.12, 0.2, 2, neck=0.05)
    C.sphere("drop", 0.016, liquor(look, 2), loc=(0.0, -0.42, 0.725), segs=16)
if __name__ == "__main__":
    I.main(build, "alembic", dict(el=14.0, az=-14.0))
