"""ing_cloches.py : Mentes's cabinet of crystal minds (a new option, 27 December 2026): five cut violet stones, one for each model kept, each
in a silver collet on a turned plinth under its own glass bell, the five standing in a ring round a silver column with its own stone, on a round silver tray with a rope edge,
MENTES engraved on its violet enamel band, a numeral on each plinth.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
C = I.C
NUM = ["I", "II", "III", "IV", "V"]
def glass(look):
    m = C.glass(rgb=(0.97, 0.96, 1.0) if look == "day" else (0.9, 0.88, 1.0), rough=0.015, ior=1.47); m.name = "bellglass_" + look; return m
def mind(look):
    """a mind: a cut stone in Ingenium's deep violet (the cups' stones by Night), so that it reads violet through its glass"""
    m, nt, b = C._bsdf("mind_" + look); C._set(b, "Base Color", ((0.42, 0.22, 0.95, 1) if look == "day" else (0.5, 0.3, 1.0, 1))); C._set(b, "Transmission Weight", 1.0)
    C._set(b, "Roughness", 0.0); C._set(b, "IOR", 2.0); C._set(b, "Dispersion", 0.03)
    if look == "night": C._set(b, "Emission Color", (0.55, 0.38, 1.0, 1)); C._set(b, "Emission Strength", 0.4)
    return m
def stand_up(obs, at, ang=90):
    from mathutils import Matrix
    M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(ang), 4, "X"); bpy.context.view_layer.update()
    for o in obs: o.matrix_world = M @ o.matrix_world
def build(s, look):
    C.lathe("tray", [(0, 0), (0.92, 0), (0.96, 0.03), (0.96, 0.09), (0.92, 0.11), (0.88, 0.08), (0, 0.08)], 160, I.body(look))
    I.rope("rope", 0.965, 0.034, I.silver(look, True), z=0.07)
    C.lathe("inlay", [(0.7, 0.081), (0.86, 0.081), (0.86, 0.087), (0.7, 0.087)], 160, I.enamel(look))
    I.letters("word", "MENTES", 0.78, 0.088, 0.06, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.4)
    I.engine_rings("eng", 0.12, 0.62, 6, 0.083, look)
    # the central column, its stone
    col = C.lathe("col", [(0, 0.08), (0.14, 0.08), (0.15, 0.11), (0.06, 0.18), (0.045, 0.56), (0.1, 0.6), (0.15, 0.64), (0.16, 0.67), (0.15, 0.7), (0, 0.7)], 96, I.silver(look, True))
    C.torus("colr", 0.05, 0.012, I.enamel(look), loc=(0, 0, 0.4), major=48, minor=8)
    I.engraved_star("cstar", 0.11, look, loc=(0, 0, 0.7), plate_r=0.135, into=[col])   # her star engraved flush on the column's flat top
    for i in range(5):
        a = math.radians(270 + i * 72); x, y = 0.56 * math.cos(a), 0.56 * math.sin(a); h = 0.16
        C.lathe("plinth%d" % i, [(0, 0.08), (0.18, 0.08), (0.19, 0.1), (0.14, 0.13), (0.12, h), (0.16, h + 0.02), (0.16, h + 0.05), (0, h + 0.05)], 96, I.silver(look, True)).location = (x, y, 0)
        C.torus("pring%d" % i, 0.125, 0.011, I.enamel(look), loc=(x, y, h - 0.03), major=96, minor=10)
        C.lathe("coll%d" % i, [(0.07, h + 0.03), (0.105, h + 0.03), (0.11, h + 0.07), (0.098, h + 0.1), (0.085, h + 0.1)], 72, I.silver(look, True)).location = (x, y, 0)
        I.gem("mind%d" % i, 0.095, mind(look), loc=(x, y, h + 0.12), n=16)
        st = I.stud("stud%d" % i, (0, 0, 0), 0.03, look, None); nm = I.text_flat("num%d" % i, NUM[i], (0, 0, 0.025), 0.024, I.ink(look), "caps")
        from mathutils import Matrix
        M = Matrix.Translation((x + 0.165 * math.cos(a), y + 0.165 * math.sin(a), 0.12)) @ Matrix.Rotation(a - math.pi / 2, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        bpy.context.view_layer.update()
        for o in (st, nm): o.matrix_world = M @ o.matrix_world
        top = h + 0.05; hb = 0.4; rb = 0.2
        bell = C.lathe("bell%d" % i, [(rb, top), (rb + 0.008, top + 0.02), (rb, top + hb * 0.55), (rb * 0.84, top + hb * 0.82), (rb * 0.5, top + hb * 0.97), (0, top + hb)], 96, glass(look)); bell.location = (x, y, 0)
        so = bell.modifiers.new("wall", "SOLIDIFY"); so.thickness = 0.008; so.offset = -1
        C.torus("bellr%d" % i, rb + 0.004, 0.01, I.silver(look, True), loc=(x, y, top + 0.012), major=96, minor=8)
        C.sphere("knob%d" % i, 0.032, I.silver(look, True), loc=(x, y, top + hb + 0.022), segs=24); I.stone("kgem%d" % i, 0.02, look, (x, y, top + hb + 0.06))
if __name__ == "__main__":
    I.main(build, "cloches", dict(el=14.0, az=-14.0))
