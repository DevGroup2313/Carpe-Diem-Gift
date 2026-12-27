"""ing_globe.py : the Guide's celestial globe: a star globe in satin violet enamel engraved with constellations and silver stars, held in a
silver meridian ring marked with its degrees and a horizon ring naming the six rooms, on a silver stand with a rope collar."""
import math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
C = I.C
ROOMS = ["START HERE", "CHAT AND CODE", "MODELS AND DEVICES", "MAKING AND STUDY", "AROUND THE APP", "MORE"]
def onsphere(r, th, ph, Z): return (r * math.sin(ph) * math.cos(th), r * math.sin(ph) * math.sin(th), Z + r * math.cos(ph))
def build(s, look):
    Z, R = 1.2, 0.78
    C.sphere("globe", R, I.crystal(look, dark=True) if I.FINISH == "crystal" else I.satin_enamel(look), loc=(0, 0, Z), segs=128)
    rnd = random.Random(5)
    for c in range(14):   # constellations: a few stars joined by engraved silver lines on the globe
        th0, ph0 = rnd.random() * 6.283, math.acos(rnd.uniform(-0.85, 0.85)); pts = []
        for j in range(4 + rnd.randint(0, 2)): pts.append((th0 + rnd.uniform(-0.25, 0.25) + j * 0.12, ph0 + rnd.uniform(-0.2, 0.2)))
        C.tube("cl%d" % c, [onsphere(R * 1.004, a, b, Z) for a, b in pts], 0.0035, I.silver(look, True))
        for k, (a, b) in enumerate(pts): C.sphere("cs%d_%d" % (c, k), 0.011 + rnd.random() * 0.01, I.glow(look, 0.9) if look == "night" else I.silver(look, True), loc=onsphere(R * 1.006, a, b, Z), segs=10)
    for k in range(70): a, b = rnd.random() * 6.283, math.acos(rnd.uniform(-1, 1)); C.sphere("st%d" % k, 0.004 + rnd.random() * 0.005, I.silver(look, True), loc=onsphere(R * 1.004, a, b, Z), segs=6)
    tilt = math.radians(23.4)
    C.torus("meridian", R + 0.08, 0.03, I.silver(look, True), loc=(0, 0, Z), rot=(math.radians(90), tilt, 0), major=220, minor=16)
    for k in range(72):
        a = k * 2 * math.pi / 72; L = 0.05 if k % 6 == 0 else 0.028; x = (R + 0.115) * math.cos(a); zz = (R + 0.115) * math.sin(a)
        tk = C.box("dg%d" % k, (L, 0.006, 0.012), I.ink(look), loc=(x * math.cos(tilt), x * math.sin(tilt) * 0 - 0.0, Z + zz), rot=(0, -a, 0)); tk.rotation_euler.rotate_axis("Z", tilt)
    C.lathe("horizon", [(0.9, -0.014), (1.1, -0.014), (1.11, 0.0), (1.1, 0.014), (0.9, 0.014)], 220, I.band_mat(look)).location = (0, 0, Z)
    C.torus("hz_o", 1.11, 0.013, I.silver(look, True), loc=(0, 0, Z + 0.014), major=220, minor=8); C.torus("hz_i", 0.9, 0.01, I.silver(look, True), loc=(0, 0, Z + 0.014), major=200, minor=8)
    for i, r in enumerate(ROOMS): I.letters("r%d" % i, r, 1.0, Z + 0.016, 0.045, I.silver(look, True), "caps", start=90 - i * 60, inward=i in (2, 3, 4))
    for sx in (-1, 1): C.tube("leg%d" % sx, [(sx * 1.02, 0, Z - 0.02), (sx * 0.82, 0, Z - 0.62), (sx * 0.36, 0, 0.12)], 0.03, I.silver(look))
    C.lathe("foot", [(0, 0), (0.56, 0), (0.59, 0.04), (0.53, 0.1), (0.15, 0.14), (0, 0.14)], 96, I.body(look)); I.rope("rope", 0.58, 0.035, I.silver(look, True), z=0.05)
    I.heart("pole", 0.05, look, (0, 0, Z + R + 0.02))
if __name__ == "__main__":
    I.main(build, "globe", dict(el=14.0, az=-18.0))
