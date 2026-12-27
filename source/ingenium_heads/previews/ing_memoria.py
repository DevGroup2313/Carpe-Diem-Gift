"""ing_memoria.py NAME OUT [day|night|both] [SIZE] : three new options for Memoria's head (27 December 2026), its constellation of your
apps kept as a choice.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal).
Memoria keeps what is remembered: her apps, as stars in a mind. So:
  wheel      a memory wheel, as the old arts of memory drew them: three rings turning within one another, your apps' names engraved round
             the outer, Roman numerals on the violet enamel of the middle, her star engraved at its heart, on a turned stand
  palace     a memory palace: a round temple in silver, eight columns on three steps, a dome banded in violet; in it a light for each
             app on its plinth, round a mind of violet crystal
  reliquary  a reliquary of stars: a crystal sphere on a silver stem and foot, your apps inside as small lights joined in a figure,
             a crown with her star above it"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
from ing_valves import stand_up
C = I.C
APPS = ["CARPE DIEM", "LAKAY", "PHAISTOS", "INKWELL", "INGENIUM", "THE FORGE", "CLAVIS", "LARES"]
def glass(look):
    m = C.glass(rgb=(0.97, 0.96, 1.0) if look == "day" else (0.9, 0.88, 1.0), rough=0.01, ior=1.47); m.name = "mglass_" + look; return m
def foot(look, word, R=0.6, z0=0.0):
    C.lathe("foot", [(0, z0), (R, z0), (R + 0.04, z0 + 0.04), (R - 0.05, z0 + 0.1), (0.16, z0 + 0.15), (0.1, z0 + 0.2), (0, z0 + 0.2)], 128, I.body(look))
    I.rope("rope", R + 0.01, 0.032, I.silver(look, True), z=z0 + 0.05)
    C.lathe("band", [(R * 0.62, z0 + 0.12), (R * 0.93, z0 + 0.1), (R * 0.94, z0 + 0.12), (R * 0.63, z0 + 0.145)], 128, I.enamel(look))
    I.letters("word", word, R * 0.78, z0 + 0.142, 0.05, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.35)
def build_wheel(s, look):
    obs = []; R = 1.0
    obs.append(C.lathe("rimo", [(R - 0.26, 0), (R + 0.02, 0), (R + 0.045, 0.035), (R + 0.02, 0.07), (R - 0.26, 0.07)], 160, I.silver(look, True)))
    for k, n in enumerate(APPS):
        a = 90 - 45 * k; low = math.sin(math.radians(a)) < -0.2
        obs += I.letters("nm%d" % k, n, R - 0.13, 0.072, 0.052, I.enamel(look), "caps", start=a, inward=low, spacing=1.12, depth=0.004)
        obs.append(I.stone("st%d" % k, 0.022, look, ((R - 0.03) * math.cos(math.radians(a + 22.5)), (R - 0.03) * math.sin(math.radians(a + 22.5)), 0.075)))
    obs.append(C.lathe("ringm", [(R - 0.5, 0.0), (R - 0.27, 0.0), (R - 0.27, 0.09), (R - 0.5, 0.09)], 160, I.enamel(look)))
    obs.append(C.torus("ringme", R - 0.27, 0.012, I.silver(look, True), loc=(0, 0, 0.09), major=160, minor=8)); obs.append(C.torus("ringmi", R - 0.5, 0.012, I.silver(look, True), loc=(0, 0, 0.09), major=160, minor=8))
    for k, n in enumerate(["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]):
        a = 90 - 45 * k + 22.5; obs += I.letters("rn%d" % k, n, R - 0.385, 0.094, 0.06, I.silver(look, True), "caps", start=a, inward=math.sin(math.radians(a)) < -0.2, spacing=1.0, depth=0.004)
    disc = C.lathe("disc", [(0, 0), (R - 0.52, 0), (R - 0.52, 0.11), (0, 0.11)], 160, I.silver(look)); obs.append(disc)
    obs += I.engraved_star("star", 0.28, look, loc=(0, 0, 0.11), plate_r=0.34, into=[disc])
    obs.append(C.box("ptr", (0.03, 0.2, 0.02), I.violet_metal(look), loc=(0, R + 0.06, 0.06), bevel=0.006)); obs.append(I.gem("pgem", 0.035, I.crystal(look), loc=(0, R + 0.16, 0.06)))
    stand_up(obs + [o for o in s.objects if o.name.startswith("star")], (0, 0, 1.3))
    foot(look, "MEMORIA")
    C.cyl("post", 0.045, 0.26, I.silver(look, True), loc=(0, 0, 0.32), verts=32)
    C.lathe("fork", [(0, 0.44), (0.12, 0.44), (0.14, 0.47), (0.1, 0.5), (0, 0.5)], 64, I.silver(look, True))
def build_palace(s, look):
    for k, (r, z) in enumerate(((1.05, 0.0), (0.95, 0.08), (0.85, 0.16))):
        C.lathe("step%d" % k, [(0, z), (r, z), (r + 0.01, z + 0.04), (r, z + 0.08), (0, z + 0.08)], 128, I.body(look))
    I.rope("rope", 1.06, 0.03, I.silver(look, True), z=0.05)
    C.lathe("band", [(0.86, 0.17), (0.88, 0.17), (0.88, 0.23), (0.86, 0.23)], 128, I.enamel(look))
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8; x, y = 0.72 * math.cos(a), 0.72 * math.sin(a)
        c = C.lathe("col%d" % k, [(0, 0.24), (0.075, 0.24), (0.07, 0.28), (0.05, 0.3), (0.045, 1.0), (0.06, 1.03), (0.08, 1.06), (0, 1.06)], 32, I.silver(look, True)); c.location = (x, y, 0)
        b = k * math.pi / 4; px, py = 0.5 * math.cos(b), 0.5 * math.sin(b)
        C.cyl("pl%d" % k, 0.05, 0.12, I.silver(look), loc=(px, py, 0.30), verts=24); I.gem("lamp%d" % k, 0.045, I.glow(look, 1.4), loc=(px, py, 0.41))
    C.lathe("plinth", [(0, 0.24), (0.2, 0.24), (0.16, 0.3), (0.12, 0.5), (0.18, 0.54), (0, 0.54)], 64, I.silver(look, True))
    I.gem("mind", 0.14, I.crystal(look, dark=True), loc=(0, 0, 0.66))
    C.lathe("entab", [(0.66, 1.06), (0.86, 1.06), (0.88, 1.1), (0.86, 1.18), (0.66, 1.18)], 128, I.silver(look, True))
    I.letters("word", "MEMORIA", 0.87, 0.0, 0.07, I.ink(look), "caps", start=270.0, inward=True, spacing=1.3)
    for o in [ob for ob in s.objects if ob.name.startswith("word")]:
        p = o.location.copy(); a = math.atan2(p.y, p.x); o.location = (0.875 * math.cos(a), 0.875 * math.sin(a), 1.12); o.rotation_euler = (math.radians(90), 0, a + math.pi / 2)
    dome = C.lathe("dome", [(0, 1.18), (0.84, 1.18), (0.8, 1.3), (0.68, 1.46), (0.46, 1.58), (0.2, 1.64), (0, 1.65)], 128, I.silver(look, True))
    C.torus("domeb", 0.76, 0.022, I.enamel(look), loc=(0, 0, 1.36), major=128, minor=10)
    I.engraved_star("star", 0.17, look, loc=(0, 0, 1.645), plate_r=0.2, into=[dome])
def build_reliquary(s, look):
    foot(look, "MEMORIA")
    C.lathe("stem", [(0, 0.2), (0.1, 0.2), (0.06, 0.32), (0.05, 0.46), (0.1, 0.5), (0.08, 0.56), (0, 0.56)], 64, I.silver(look, True))
    C.torus("knop", 0.075, 0.022, I.enamel(look), loc=(0, 0, 0.4), major=64, minor=12)
    C.lathe("cup", [(0, 0.56), (0.24, 0.6), (0.34, 0.68), (0.36, 0.72), (0.3, 0.72), (0, 0.66)], 96, I.silver(look, True))
    R = 0.52; zc = 0.72 + R * 0.9
    g = C.sphere("orb", R, glass(look), loc=(0, 0, zc), segs=64)
    pts = [(-0.22, 0.05, 0.18), (0.0, -0.1, 0.28), (0.2, 0.0, 0.12), (0.28, 0.08, -0.12), (0.06, -0.05, -0.22), (-0.2, 0.1, -0.16), (-0.3, -0.02, 0.0), (0.12, 0.12, -0.02)]
    for k, p in enumerate(pts): C.sphere("lt%d" % k, 0.03 if k != 4 else 0.04, I.glow(look, 3.0), loc=(p[0], p[1], zc + p[2]), segs=16)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 0), (1, 7), (7, 3)):
        pa, pb = pts[a], pts[b]; C.tube("ln%d%d" % (a, b), [(pa[0], pa[1], zc + pa[2]), (pb[0], pb[1], zc + pb[2])], 0.004, I.glow(look, 1.2), res=4)
    C.torus("collar", R * 0.66, 0.02, I.silver(look, True), loc=(0, 0, zc - R * 0.76), major=96, minor=10)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        C.tube("claw%d" % k, [(0.36 * math.cos(a), 0.36 * math.sin(a), 0.72), (R * 1.02 * math.cos(a), R * 1.02 * math.sin(a), zc - 0.1), (R * 0.75 * math.cos(a), R * 0.75 * math.sin(a), zc + R * 0.66)], 0.016, I.silver(look, True), res=6)
    cap = C.lathe("cap", [(0, zc + R * 0.86), (0.26, zc + R * 0.86), (0.28, zc + R * 0.9), (0.18, zc + R + 0.06), (0, zc + R + 0.08)], 96, I.silver(look, True))
    C.torus("capb", 0.255, 0.014, I.enamel(look), loc=(0, 0, zc + R * 0.88), major=96, minor=8)
    I.engraved_star("star", 0.12, look, loc=(0, 0, zc + R + 0.08), plate_r=0.15, into=[cap])
B = {"wheel": build_wheel, "palace": build_palace, "reliquary": build_reliquary}
if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]; sys.argv.pop(sys.argv.index("--") + 1)
    I.main(B[name], "mem_" + name, dict(el=12.0, az=-14.0))
