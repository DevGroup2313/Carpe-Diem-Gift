"""ing_dial.py : Settings's combination dial: a safe's dial in silver with a rope edge, its face engraved with a hundred marks, its enamel
band naming Settings's eight rooms, a knurled knob crowned by Ingenium's star, an index above and a lever beside it."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
C = I.C
ROOMS = ["EVERYDAY", "CALM", "MODELS AND AI", "YOUR DATA", "SECURITY", "OWNERSHIP", "AUTHOR STUDIO", "MORE"]
def build(s, look):
    R0 = 1.3
    C.lathe("bezel", [(0, -0.2), (R0 - 0.05, -0.2), (R0, -0.12), (R0 + 0.02, 0.0), (R0, 0.08), (R0 - 0.1, 0.12), (0, 0.12)], 180, I.body(look))
    I.rope("rope", R0 + 0.035, 0.05, I.silver(look, True))
    C.lathe("band", [(1.0, 0.12), (1.22, 0.12), (1.24, 0.14), (1.22, 0.16), (1.0, 0.16), (0.98, 0.14)], 180, I.enamel(look))
    for i, r in enumerate(ROOMS): I.letters("r%d" % i, r, 1.11, 0.163, 0.045, I.silver(look, True), "caps", start=90 - i * 45, inward=i in (3, 4, 5))
    C.lathe("face", [(0, 0.12), (0.97, 0.12), (0.98, 0.14), (0.97, 0.16), (0, 0.16)], 160, I.face(look))
    for k in range(100):
        a = math.radians(90 - k * 3.6); big = k % 10 == 0; L = 0.11 if big else (0.07 if k % 5 == 0 else 0.045)
        C.box("t%d" % k, (L, 0.008 if big else 0.005, 0.005), I.ink(look), loc=((0.94 - L / 2) * math.cos(a), (0.94 - L / 2) * math.sin(a), 0.163), rot=(0, 0, a))
        if big: I.text_flat("n%d" % k, str(k), (0.74 * math.cos(a), 0.74 * math.sin(a), 0.162), 0.075, I.ink(look), "caps", rot=a - math.pi / 2)
    I.engine_rings("eng", 0.42, 0.6, 3, 0.162, look)
    C.lathe("knob", [(0, 0.16), (0.36, 0.16), (0.38, 0.2), (0.38, 0.32), (0.34, 0.37), (0, 0.39)], 96, I.silver(look, True))
    for k in range(80): a = k * 2 * math.pi / 80; C.box("kn%d" % k, (0.02, 0.03, 0.15), I.silver(look, True), loc=(0.385 * math.cos(a), 0.385 * math.sin(a), 0.265), rot=(0, 0, a))
    cap = C.lathe("cap", [(0, 0.39), (0.25, 0.39), (0.262, 0.4), (0.255, 0.41), (0, 0.41)], 96, I.silver(look, True))
    I.engraved_star("rose", 0.19, look, loc=(0, 0, 0.41), plate_r=0.235, into=[cap])   # her star engraved flush in the knob's cap (27 December 2026)
    I.point("idx", 0.14, 0.06, 0.03, [I.silver(look, True), I.glow(look)], rot=-math.pi / 2, loc=(0, 1.32, 0.14))
    C.box("lever", (0.09, 0.55, 0.08), I.silver(look, True), loc=(1.48, -0.5, 0.0), bevel=0.02); C.sphere("lb", 0.09, I.enamel(look), loc=(1.48, -0.82, 0.0), segs=24)
if __name__ == "__main__":
    I.main(build, "dial", dict(el=14.0, az=-14.0), face=True)
