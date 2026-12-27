"""ing_turret.py : Mentes's turret, in the compass's family: five chambers round Ingenium's star on a turned pearl drum, an enamel band
engraved with its gauge and how much a model may weigh, a silver bezel with a twisted rope edge, a Roman numeral for each chamber."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ing_common as I
C = I.C
def build(s, look):
    R0 = 1.25
    C.lathe("case", [(0, -0.16), (R0 - 0.05, -0.16), (R0, -0.10), (R0 + 0.02, 0.0), (R0, 0.07), (R0 - 0.06, 0.10), (0, 0.10)], 180, I.body(look))
    I.rope("rope", R0 + 0.035, 0.05, I.silver(look, True), z=0.0)
    C.lathe("band", [(0.86, 0.10), (1.13, 0.10), (1.15, 0.12), (1.13, 0.14), (0.86, 0.14), (0.84, 0.12)], 180, I.band_mat(look))
    C.torus("bandlip_o", 1.155, 0.012, I.silver(look, True), loc=(0, 0, 0.13)); C.torus("bandlip_i", 0.845, 0.012, I.silver(look, True), loc=(0, 0, 0.13))
    for k in range(51):   # the gauge's ticks across the top, its numbers 0 to 10
        a = math.radians(210 - 240 * k / 50); big = k % 5 == 0; L = 0.08 if big else 0.045; r1 = 1.11
        C.box("tick%d" % k, (L, 0.008 if big else 0.005, 0.006), I.silver(look, True), loc=((r1 - L / 2) * math.cos(a), (r1 - L / 2) * math.sin(a), 0.145), rot=(0, 0, a))
        if big: I.text_flat("num%d" % k, str(k // 5), (0.94 * math.cos(a), 0.94 * math.sin(a), 0.143), 0.07, I.silver(look, True), "caps", rot=a - math.pi / 2)
    I.letters("gb", "10.9 GB FOR A MODEL", 0.985, 0.143, 0.06, I.silver(look, True), "caps", start=270.0, inward=True, spacing=1.05)
    tri = I.point("index", 0.16, 0.06, 0.03, [I.silver(look, True), I.glow(look)], rot=-math.pi / 2, loc=(0, 1.30, 0.13))
    # the drum: a turned pearl face, its fine engraved circles, five chambers, and the star at its heart
    drum = C.lathe("drum", [(0, 0.10), (0.80, 0.10), (0.83, 0.13), (0.83, 0.17), (0.80, 0.19), (0, 0.19)], 160, I.face_mat(look))
    I.cut(drum, [C.cyl("hole%d" % i, 0.158, 0.3, None, loc=(0.5 * math.cos(math.pi / 2 + i * 2 * math.pi / 5), 0.5 * math.sin(math.pi / 2 + i * 2 * math.pi / 5), 0.17), verts=64) for i in range(5)])
    C.lathe("floor", [(0, 0.10), (0.79, 0.10), (0.79, 0.105), (0, 0.105)], 120, I.enamel(look))
    I.engine_rings("eng", 0.24, 0.78, 9, 0.192, look, skip=[(0.5, 0.215)])
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5; x, y = 0.5 * math.cos(a), 0.5 * math.sin(a)
        C.lathe("lip%d" % i, [(0.15, 0.17), (0.19, 0.18), (0.2, 0.21), (0.19, 0.235), (0.165, 0.24), (0.155, 0.215)], 72, I.silver(look, True)).location = (x, y, 0)
        C.lathe("bowl%d" % i, [(0.157, 0.215), (0.14, 0.17), (0.09, 0.135), (0, 0.125)], 64, I.enamel(look)).location = (x, y, 0)
        I.stone("jewel%d" % i, 0.05, look, (x, y, 0.15))
        sa = a + math.pi / 5; I.stud("stud%d" % i, (0.70 * math.cos(sa), 0.70 * math.sin(sa), 0.19), 0.05, look, ["I", "II", "III", "IV", "V"][i])
    # the centre (the owner's words, 27 December 2026: "I want Ignenium's logo symbols to be engraved into the turret and some of the other
    # instruments like they were done originally"): her star, engraved flush in a silver disc level with the drum, as r304's centre was
    I.engraved_star("heart", 0.15, look, loc=(0, 0, 0.19), plate_r=0.205, into=[drum])
if __name__ == "__main__":
    I.main(build, "turret", dict(el=14.0, az=-14.0), face=True)
