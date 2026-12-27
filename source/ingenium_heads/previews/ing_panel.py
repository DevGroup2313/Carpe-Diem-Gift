"""ing_panel.py : Settings's control panel: a turned pearl plate (deep violet by Night) in a silver frame with a rope edge, a great
knurled selector whose lamps are Settings's eight rooms, two small knurled knobs, three toggles and a needle meter, all engraved."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
C = I.C
NAMES = ["EVERYDAY", "CALM", "MODELS", "DATA", "SECURITY", "OWNERSHIP", "AUTHOR", "MORE"]
def build(s, look):
    C.box("plate", (2.6, 1.7, 0.1), I.face(look), loc=(0, 0, 0), bevel=0.02)
    frame = I.steel(look) if I.V2 else I.body(look)
    for x, y, w, h in ((0, 0.88, 2.72, 0.07), (0, -0.88, 2.72, 0.07), (1.33, 0, 0.07, 1.83), (-1.33, 0, 0.07, 1.83)): C.box("fr%g%g" % (x, y), (w, h, 0.14), frame, loc=(x, y, 0.02), bevel=0.015)
    if I.V2:
        # (v2, at the owner's word on colour contrast and definition) the selector's lamps on a field of violet enamel ringed in silver, the
        # frame and the toggles' feet in dark steel: the bright silver now stands out from what lies under it
        C.cyl("field", 0.63, 0.012, I.enamel(look), loc=(-0.6, -0.05, 0.056), verts=128); C.torus("frim", 0.63, 0.014, I.silver(look, True), loc=(-0.6, -0.05, 0.062), major=128, minor=10)
    pts = [(-1.36, -0.91, 0.1), (1.36, -0.91, 0.1), (1.36, 0.91, 0.1), (-1.36, 0.91, 0.1), (-1.36, -0.91, 0.1)]
    C.lathe("sel", [(0, 0.05), (0.36, 0.05), (0.38, 0.1), (0.38, 0.24), (0.33, 0.3), (0, 0.31)], 96, I.silver(look, True)).location = (-0.6, -0.05, 0)
    for k in range(70): a = k * 2 * math.pi / 70; C.box("sk%d" % k, (0.02, 0.03, 0.17), I.silver(look, True), loc=(-0.6 + 0.385 * math.cos(a), -0.05 + 0.385 * math.sin(a), 0.16), rot=(0, 0, a))
    C.box("pointer", (0.04, 0.26, 0.02), I.enamel(look), loc=(-0.6, 0.07, 0.32))
    for i, n in enumerate(NAMES):
        a = math.radians(200 - i * (220 / 7)); x, y = -0.6 + 0.55 * math.cos(a), -0.05 + 0.55 * math.sin(a)
        C.cyl("lc%d" % i, 0.045, 0.03, I.silver(look, True), loc=(x, y, 0.06), verts=24); C.sphere("lamp%d" % i, 0.03, I.glow(look, 1.6) if i == 0 else I.jewel(look), loc=(x, y, 0.085), segs=8)
        I.text_flat("ln%d" % i, n, (-0.6 + 0.72 * math.cos(a), -0.05 + 0.72 * math.sin(a), 0.056), 0.045, I.ink(look), "caps", rot=a - math.pi / 2)
    for k, x in enumerate((0.5, 0.98)):
        C.lathe("kb%d" % k, [(0, 0.05), (0.15, 0.05), (0.16, 0.08), (0.15, 0.16), (0, 0.17)], 64, I.silver(look, True)).location = (x, 0.48, 0)
        C.box("kd%d" % k, (0.02, 0.11, 0.01), I.enamel(look), loc=(x, 0.53, 0.175))
    for k, x in enumerate((0.38, 0.74, 1.1)):
        C.cyl("tb%d" % k, 0.07, 0.04, I.steel(look) if I.V2 else I.silver(look, True), loc=(x, -0.45, 0.07), verts=32)
        C.tube("tg%d" % k, [(x, -0.45, 0.08), (x, -0.32 if k != 1 else -0.58, 0.3)], 0.022, I.silver(look, True)); C.sphere("tt%d" % k, 0.035, I.enamel(look), loc=(x, -0.32 if k != 1 else -0.58, 0.3), segs=16)
    C.cyl("meter", 0.3, 0.02, I.enamel(look) if look == "night" else I.face(look), loc=(0.74, 0.05, 0.06), verts=96)
    C.torus("mrim", 0.3, 0.02, I.silver(look, True), loc=(0.74, 0.05, 0.075), major=96, minor=10)
    for k in range(11): a = math.radians(150 - k * 12); C.box("mt%d" % k, (0.05, 0.006, 0.004), I.ink(look), loc=(0.74 + 0.24 * math.cos(a), -0.05 + 0.24 * math.sin(a), 0.075), rot=(0, 0, a))
    C.box("needle", (0.008, 0.3, 0.006), I.violet_metal(look), loc=(0.80, 0.06, 0.08), rot=(0, 0, -0.5))
    I.text_flat("title", "SETTINGS", (0, 0.74, 0.055), 0.08, I.ink(look), "caps")
if __name__ == "__main__":
    I.main(build, "panel", dict(el=16.0, az=-12.0), face=True)
