"""ing_holders.py NAME OUT [day|night|both] [SIZE] : three new holders for the Adamas diamond (new options, 27 December 2026).

The owner's words (27 December 2026): "please provide me with different design options for the diamond holder from the Adamas page."
Each in Adamas's own theme, fine jewellery, in the finish she chose (metal and crystal); the holder she has stays one of the choices.
  crown   a solitaire's crown: eight tall claws rising from a coronet of arches, the diamond held at its girdle, on a turned stem and foot
          with a violet enamel band engraved ADAMAS and a rope edge
  cradle  an armillary cradle: two silver arcs crossed beneath the diamond, their tips gripping its girdle at four points so that it seems
          to float, over a round base with her star engraved flush at its heart, ringed in violet enamel
  halo    a halo pedestal: the diamond seated in a polished collar ringed by a halo of small violet stones, on a stepped plinth cut in eight
          facets as a stone is, with a violet enamel band and silver pearls"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import ing_common as I
C = I.C
def diamond_mat(look):
    m, nt, b = C._bsdf("diamond_" + look)
    C._set(b, "Base Color", ((0.6, 0.44, 1.0, 1) if look == "day" else (0.46, 0.3, 0.95, 1))); C._set(b, "Transmission Weight", 1.0); C._set(b, "Roughness", 0.0)
    C._set(b, "IOR", 2.42); C._set(b, "Dispersion", 0.044); return m
def diamond(name, R, look, z):
    """a round brilliant: table, crown, girdle and pavilion to a point (I.gem's cut, larger and in the Adamas stone)"""
    g = I.gem(name, R, diamond_mat(look), loc=(0, 0, z), n=16); return g
def build_crown(s, look):
    Zg = 1.32; R = 0.62
    C.lathe("foot", [(0, 0), (0.6, 0), (0.64, 0.04), (0.6, 0.1), (0.3, 0.14), (0.16, 0.2), (0, 0.2)], 128, I.body(look)); I.rope("rope", 0.62, 0.032, I.silver(look, True), z=0.05)
    C.lathe("band", [(0.4, 0.12), (0.585, 0.1), (0.59, 0.12), (0.41, 0.145)], 128, I.enamel(look)); I.letters("word", "ADAMAS", 0.5, 0.142, 0.05, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.35)
    C.lathe("stem", [(0, 0.2), (0.1, 0.2), (0.07, 0.3), (0.055, 0.62), (0.08, 0.68), (0.06, 0.72), (0, 0.72)], 96, I.silver(look, True))
    C.torus("knop", 0.085, 0.022, I.enamel(look), loc=(0, 0, 0.46), major=64, minor=12)
    # the coronet: an open basket, a ring at the stem and a gallery at the girdle joined by eight arches, the stone's point seen through them
    C.lathe("seat", [(0, 0.7), (0.1, 0.7), (0.12, 0.74), (0.08, 0.78), (0, 0.78)], 64, I.silver(look, True))
    C.torus("ring0", 0.13, 0.022, I.silver(look, True), loc=(0, 0, 0.76), major=64, minor=12)
    C.torus("gallery", R * 0.82, 0.022, I.silver(look, True), loc=(0, 0, Zg - 0.16), major=128, minor=12)
    C.torus("gallery2", R * 0.62, 0.016, I.violet_metal(look), loc=(0, 0, Zg - 0.36), major=96, minor=10)
    for k in range(8):
        a = k * math.pi / 4; ca, sa = math.cos(a), math.sin(a); b = a + math.pi / 8; cb, sb = math.cos(b), math.sin(b)
        C.tube("arch%d" % k, [(0.13 * ca, 0.13 * sa, 0.76), (R * 0.62 * cb, R * 0.62 * sb, Zg - 0.36), (R * 0.82 * ca, R * 0.82 * sa, Zg - 0.16)], 0.014, I.silver(look, True))
        C.tube("arch%db" % k, [(0.13 * ca, 0.13 * sa, 0.76), (R * 0.62 * math.cos(a - math.pi / 8), R * 0.62 * math.sin(a - math.pi / 8), Zg - 0.36), (R * 0.82 * ca, R * 0.82 * sa, Zg - 0.16)], 0.014, I.silver(look, True))
        C.tube("claw%d" % k, [(R * 0.82 * ca, R * 0.82 * sa, Zg - 0.16), (R * 1.02 * ca, R * 1.02 * sa, Zg - 0.02), (R * 0.95 * ca, R * 0.95 * sa, Zg + 0.12)], 0.024, I.silver(look, True))
        C.sphere("tip%d" % k, 0.028, I.silver(look, True), loc=(R * 0.95 * ca, R * 0.95 * sa, Zg + 0.12), segs=16)
        I.stone("cst%d" % k, 0.026, look, (R * 0.62 * cb, R * 0.62 * sb, Zg - 0.33))
    diamond("stone", R, look, Zg)
def build_cradle(s, look):
    Zg = 1.18; R = 0.62
    base = C.lathe("base", [(0, 0), (1.0, 0), (1.04, 0.04), (1.02, 0.12), (0.94, 0.16), (0, 0.16)], 160, I.body(look)); I.rope("rope", 1.02, 0.036, I.silver(look, True), z=0.08)
    C.lathe("band", [(0.66, 0.161), (0.9, 0.161), (0.9, 0.168), (0.66, 0.168)], 160, I.enamel(look))
    I.letters("word", "ADAMAS", 0.78, 0.169, 0.06, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.4)
    I.engraved_star("star", 0.36, look, loc=(0, 0, 0.16), plate_r=0.48, into=[base])
    # two arcs crossed beneath the stone, rising from the base's rim to grip its girdle
    for k in range(2):
        a = k * math.pi / 2; ca, sa = math.cos(a), math.sin(a)
        # an arc in its own plane: from the girdle on one side, down beneath the stone's point and up to the girdle on the other
        pts = [((R * 1.03) * math.sin(t) * ca, (R * 1.03) * math.sin(t) * sa, Zg - 0.86 * math.cos(t)) for t in [math.radians(-90 + 180 * j / 40) for j in range(41)]]
        C.tube("arc%d" % k, pts, 0.03, I.silver(look, True), res=6)
        for sgn in (-1, 1):
            C.sphere("grip%d%d" % (k, sgn > 0), 0.045, I.silver(look, True), loc=(sgn * R * 1.03 * ca, sgn * R * 1.03 * sa, Zg), segs=24)
    C.cyl("post", 0.035, Zg - 0.86 - 0.16, I.silver(look, True), loc=(0, 0, 0.16 + (Zg - 0.86 - 0.16) / 2), verts=24)
    C.sphere("cross", 0.05, I.violet_metal(look), loc=(0, 0, Zg - 0.86), segs=24)
    diamond("stone", R, look, Zg)
def build_halo(s, look):
    Zg = 0.9; R = 0.7
    # a plinth in eight facets, stepped as a cut stone is
    prof = [(0, 0), (0.95, 0), (0.99, 0.05), (0.9, 0.13), (0.72, 0.2), (0.6, 0.36), (0.68, 0.41), (0.66, 0.46), (0, 0.46)]
    pl = C.lathe("plinth", prof, 8, I.body(look)); pl.rotation_euler = (0, 0, math.pi / 8)
    for p in pl.data.polygons: p.use_smooth = False
    C.lathe("band", [(0.86, 0.135), (0.905, 0.135), (0.905, 0.17), (0.86, 0.17)], 8, I.enamel(look)).rotation_euler = (0, 0, math.pi / 8)
    for k in range(16): a = k * math.pi / 8 + math.pi / 16; C.sphere("pearl%d" % k, 0.022, I.silver(look, True), loc=(0.81 * math.cos(a), 0.81 * math.sin(a), 0.19), segs=16)
    # the collar and its halo of violet stones
    C.lathe("collar", [(0, 0.46), (0.42, 0.46), (0.56, 0.52), (0.6, 0.58), (0.56, 0.62), (0.42, 0.58), (0, 0.58)], 128, I.silver(look, True))
    C.torus("lip", 0.6, 0.022, I.silver(look, True), loc=(0, 0, 0.6), major=128, minor=12)
    for k in range(24):
        a = k * 2 * math.pi / 24; I.stone("halo%d" % k, 0.04, look, (0.66 * math.cos(a), 0.66 * math.sin(a), 0.6))
    for k in range(6): a = k * math.pi / 3; C.tube("prong%d" % k, [(0.42 * math.cos(a), 0.42 * math.sin(a), 0.58), (R * 1.01 * math.cos(a), R * 1.01 * math.sin(a), Zg - 0.02), (R * 0.93 * math.cos(a), R * 0.93 * math.sin(a), Zg + 0.1)], 0.022, I.silver(look, True))
    diamond("stone", R, look, Zg)
B = {"crown": build_crown, "cradle": build_cradle, "halo": build_halo}
if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]; sys.argv.pop(sys.argv.index("--") + 1)
    I.main(B[name], "holder_" + name, dict(el=12.0, az=-14.0))
