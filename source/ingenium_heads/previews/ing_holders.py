"""ing_holders.py NAME OUT [day|night|both] [SIZE] : three new holders for the Adamas diamond (new options, 27 December 2026).

The owner's words (27 December 2026): "please provide me with different design options for the diamond holder from the Adamas page."
Each in Adamas's own theme, fine jewellery, in the finish she chose (metal and crystal); the holder she has stays one of the choices.
  The diamond floats above each, in full view: nothing of a holder rises round it or before it (her words, below).
  crown   a low coronet beneath the floating stone: a band with eight faceted points and cut stones, her star engraved in its floor, on a
          turned stem and a foot with a violet enamel band engraved ADAMAS and a rope edge
  cradle  an armillary bowl beneath the floating stone: a horizon ring in silver and violet enamel, four half meridians and a tropic, over a
          round base with her star engraved flush at its heart
  halo    a halo pedestal: a stepped plinth cut in eight facets as a stone is, its flat top a halo of small violet stones round her star,
          engraved flush, the stone floating above"""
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
GAP = 0.15   # (the owner's words, 27 December 2026: "I don't want the diamond to be osbtructed, I want it in full view and with all of its
             #  clickability and animation preserved": every part of a holder lies below the stone's point, the stone floating above it)
def float_at(top, R):
    """the height of the stone's girdle so that its point floats GAP above the holder's highest part"""
    return top + GAP + R * 0.95
def build_crown(s, look):
    R = 0.62; top = 0.74; Zg = float_at(top, R)
    C.lathe("foot", [(0, 0), (0.6, 0), (0.64, 0.04), (0.6, 0.1), (0.3, 0.14), (0.16, 0.2), (0, 0.2)], 128, I.body(look)); I.rope("rope", 0.62, 0.032, I.silver(look, True), z=0.05)
    C.lathe("band", [(0.4, 0.12), (0.585, 0.1), (0.59, 0.12), (0.41, 0.145)], 128, I.enamel(look)); I.letters("word", "ADAMAS", 0.5, 0.142, 0.05, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.35)
    C.lathe("stem", [(0, 0.2), (0.1, 0.2), (0.07, 0.28), (0.055, 0.42), (0.09, 0.46), (0.07, 0.5), (0, 0.5)], 96, I.silver(look, True))
    C.torus("knop", 0.072, 0.02, I.enamel(look), loc=(0, 0, 0.36), major=64, minor=12)
    # the coronet, low beneath the stone: a band with eight points, each a faceted two-tone point; her star engraved in its floor
    cor = C.lathe("coronet", [(0, 0.5), (0.3, 0.5), (0.44, 0.56), (0.46, 0.6), (0.44, 0.62), (0.4, 0.6), (0.3, 0.57), (0, 0.57)], 128, I.silver(look, True))
    C.torus("corrim", 0.45, 0.02, I.silver(look, True), loc=(0, 0, 0.61), major=128, minor=12)
    C.torus("corband", 0.44, 0.016, I.enamel(look), loc=(0, 0, 0.575), major=128, minor=10)
    for k in range(8):
        a = k * math.pi / 4; ca, sa = math.cos(a), math.sin(a)
        pt = I.point("fl%d" % k, 0.14, 0.05, 0.04, [I.violet_metal(look), I.silver(look, True)], rot=0.0, loc=(0, 0, 0))
        from mathutils import Matrix
        M = Matrix.Translation((0.45 * ca, 0.45 * sa, 0.6)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(-70), 4, "Y")
        bpy.context.view_layer.update(); pt.matrix_world = M @ pt.matrix_world
        b = a + math.pi / 8; I.stone("cs%d" % k, 0.024, look, (0.45 * math.cos(b), 0.45 * math.sin(b), 0.635))
    I.engraved_star("star", 0.22, look, loc=(0, 0, 0.57), plate_r=0.28, into=[cor])
    diamond("stone", R, look, Zg)
def build_cradle(s, look):
    R = 0.62; top = 0.64; Zg = float_at(top, R)
    base = C.lathe("base", [(0, 0), (1.0, 0), (1.04, 0.04), (1.02, 0.12), (0.94, 0.16), (0, 0.16)], 160, I.body(look)); I.rope("rope", 1.02, 0.036, I.silver(look, True), z=0.08)
    C.lathe("band", [(0.66, 0.161), (0.9, 0.161), (0.9, 0.168), (0.66, 0.168)], 160, I.enamel(look))
    I.letters("word", "ADAMAS", 0.78, 0.169, 0.06, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.4)
    I.engraved_star("star", 0.3, look, loc=(0, 0, 0.16), plate_r=0.4, into=[base])
    # an armillary bowl, all of it beneath the stone: its horizon ring on top, four half meridians and a tropic beneath, to the base
    Rh = 0.58
    C.torus("horizon", Rh, 0.026, I.silver(look, True), loc=(0, 0, top), major=160, minor=14)
    C.torus("horizone", Rh, 0.018, I.enamel(look), loc=(0, 0, top + 0.02), major=160, minor=10)
    C.torus("tropic", Rh * 0.72, 0.016, I.violet_metal(look), loc=(0, 0, top - 0.2), major=128, minor=10)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4; ca, sa = math.cos(a), math.sin(a)
        pts = [(Rh * math.cos(t) * ca, Rh * math.cos(t) * sa, top - (top - 0.2) * math.sin(t)) for t in [math.radians(90 * j / 24) for j in range(25)]]
        C.tube("mer%d" % k, pts, 0.02, I.silver(look, True), res=6)
        I.stone("hs%d" % k, 0.03, look, (Rh * ca, Rh * sa, top + 0.04))
    C.cyl("post", 0.05, 0.06, I.silver(look, True), loc=(0, 0, 0.19), verts=32)
    diamond("stone", R, look, Zg)
def build_halo(s, look):
    R = 0.66; top = 0.5; Zg = float_at(top, R)
    prof = [(0, 0), (0.95, 0), (0.99, 0.05), (0.9, 0.13), (0.72, 0.2), (0.6, 0.36), (0.68, 0.41), (0.66, 0.46), (0, 0.46)]
    pl = C.lathe("plinth", prof, 8, I.body(look)); pl.rotation_euler = (0, 0, math.pi / 8)
    for p in pl.data.polygons: p.use_smooth = False
    C.lathe("band", [(0.86, 0.135), (0.905, 0.135), (0.905, 0.17), (0.86, 0.17)], 8, I.enamel(look)).rotation_euler = (0, 0, math.pi / 8)
    for k in range(16): a = k * math.pi / 8 + math.pi / 16; C.sphere("pearl%d" % k, 0.022, I.silver(look, True), loc=(0.81 * math.cos(a), 0.81 * math.sin(a), 0.19), segs=16)
    # its top: a flat halo of violet stones round her star, engraved flush; nothing rises toward the stone
    C.lathe("seat", [(0, 0.46), (0.6, 0.46), (0.62, 0.48), (0.6, 0.5), (0, 0.5)], 128, I.silver(look, True))
    for k in range(24):
        a = k * 2 * math.pi / 24; I.stone("halo%d" % k, 0.036, look, (0.5 * math.cos(a), 0.5 * math.sin(a), 0.505))
    C.torus("hring", 0.5, 0.012, I.silver(look, True), loc=(0, 0, 0.5), major=128, minor=8)
    seat = s.objects["seat"]; I.engraved_star("star", 0.3, look, loc=(0, 0, 0.5), plate_r=0.38, into=[seat])
    diamond("stone", R, look, Zg)
B = {"crown": build_crown, "cradle": build_cradle, "halo": build_halo}
if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]; sys.argv.pop(sys.argv.index("--") + 1)
    I.main(B[name], "holder_" + name, dict(el=12.0, az=-14.0))
