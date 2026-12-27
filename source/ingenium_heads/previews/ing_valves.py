"""ing_valves.py : Mentes's chassis of valves (a new option, 27 December 2026): five glass valves, one for each model kept, standing in
steel sockets ringed in violet enamel on a silver chassis; inside each a plate, a grid and a filament that glows lilac (faint by Day,
lit by Night), a silver getter at its crown; on the chassis's face a pearl meter, a cut stone for its lamp and MENTES on a violet enamel
band, a rope along its top edge, a numeral stud before each valve.

The owner's words (27 December 2026): "I want the other pages inside of Ingenium to also receive additional options for me to choose
from as well." Her answers: three new options for each page, each in its page's own theme, in the finish she chose (metal and crystal)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
C = I.C
NUM = ["I", "II", "III", "IV", "V"]
def glass(look):
    m = C.glass(rgb=(0.97, 0.96, 1.0) if look == "day" else (0.9, 0.88, 1.0), rough=0.015, ior=1.47); m.name = "valveglass_" + look; return m
def rope_line(name, p0, p1, r, mat, per=0.06):
    """a twisted silver rope along a straight edge: two strands wound about each other"""
    import mathutils
    a, b = mathutils.Vector(p0), mathutils.Vector(p1); d = (b - a); L = d.length; d.normalize()
    u = d.cross(mathutils.Vector((0, 0, 1))); u = u if u.length > 1e-6 else d.cross(mathutils.Vector((0, 1, 0))); u.normalize(); v = d.cross(u)
    obs = []; n = max(8, int(L / per * 8))
    for ph in (0.0, math.pi):
        pts = [tuple(a + d * (L * k / n) + (u * math.cos(2 * math.pi * k / 8 + ph) + v * math.sin(2 * math.pi * k / 8 + ph)) * r * 0.42) for k in range(n + 1)]
        obs.append(C.tube(name + str(ph), pts, r * 0.58, mat, res=4))
    return C.join(name, obs)
def stand_up(obs, at, ang=90):
    from mathutils import Matrix
    M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(ang), 4, "X"); bpy.context.view_layer.update()
    seen = set()
    for o in obs:   # (each part once, though a caller name it twice)
        if o.name in seen: continue
        seen.add(o.name); o.matrix_world = M @ o.matrix_world
def build(s, look):
    W, D, H = 2.3, 0.78, 0.4
    C.box("chassis", (W, D, H), I.body(look), loc=(0, 0, H / 2), bevel=0.03)
    C.box("deck", (W - 0.1, D - 0.1, 0.02), I.steel(look), loc=(0, 0, H + 0.005), bevel=0.008)
    rope_line("rope", (-W / 2 + 0.02, -D / 2 - 0.005, H - 0.005), (W / 2 - 0.02, -D / 2 - 0.005, H - 0.005), 0.032, I.silver(look, True))
    # the face: a violet enamel band with MENTES, a pearl meter and a cut stone for its lamp
    C.box("band", (W - 0.16, 0.02, 0.15), I.enamel(look), loc=(0, -D / 2 - 0.006, 0.12), bevel=0.01)
    w = I.text_flat("word", "MENTES", (0, 0, 0), 0.075, I.silver(look, True), "caps"); stand_up([w], (-0.55, -D / 2 - 0.02, 0.115))
    mf = C.cyl("meter", 0.062, 0.016, I.face(look), verts=64); mr = C.torus("mrim", 0.062, 0.009, I.silver(look, True), major=64, minor=8)
    ticks = [C.box("mt%d" % k, (0.018, 0.003, 0.003), I.ink(look), loc=(0.046 * math.cos(math.radians(150 - k * 15)), 0.046 * math.sin(math.radians(150 - k * 15)) - 0.016, 0.01), rot=(0, 0, math.radians(150 - k * 15))) for k in range(9)]
    nd = C.box("needle", (0.004, 0.06, 0.003), I.violet_metal(look), loc=(0.012, 0.007, 0.013), rot=(0, 0, -0.4))
    stand_up([mf, mr, nd] + ticks, (0.5, -D / 2 - 0.01, 0.12))
    I.stone("lamp", 0.032, look, (0, 0, 0)); stand_up([s.objects["lamp"]], (0.85, -D / 2 - 0.028, 0.12))
    C.torus("lampr", 0.04, 0.008, I.silver(look, True), loc=(0.85, -D / 2 - 0.014, 0.12), rot=(math.radians(90), 0, 0), major=48, minor=8)
    # the five valves
    for i in range(5):
        x = -0.84 + i * 0.42; z0 = H + 0.015
        C.lathe("sock%d" % i, [(0, z0), (0.14, z0), (0.145, z0 + 0.03), (0.13, z0 + 0.07), (0.11, z0 + 0.08), (0, z0 + 0.08)], 72, I.steel(look)).location = (x, 0.05, 0)
        C.torus("sring%d" % i, 0.142, 0.014, I.enamel(look), loc=(x, 0.05, z0 + 0.03), major=72, minor=10)
        g = C.lathe("bulb%d" % i, [(0.1, z0 + 0.08), (0.12, z0 + 0.14), (0.12, z0 + 0.5), (0.1, z0 + 0.6), (0.06, z0 + 0.66), (0.015, z0 + 0.69), (0, z0 + 0.7)], 72, glass(look)); g.location = (x, 0.05, 0)
        so = g.modifiers.new("wall", "SOLIDIFY"); so.thickness = 0.006; so.offset = -1
        C.lathe("getter%d" % i, [(0.1, z0 + 0.6), (0.06, z0 + 0.655), (0.015, z0 + 0.683), (0, z0 + 0.69)], 72, I.silver(look, True)).location = (x, 0.05, 0)
        C.box("plate%d" % i, (0.13, 0.05, 0.3), I.steel(look), loc=(x, 0.05, z0 + 0.32), bevel=0.006)
        C.tube("grid%d" % i, [(x - 0.045 + 0.09 * ((k % 2)), 0.05 - 0.03, z0 + 0.18 + k * 0.025) for k in range(13)], 0.003, I.silver(look, True))
        C.tube("fil%d" % i, [(x - 0.02, 0.05 - 0.032, z0 + 0.16), (x - 0.02, 0.05 - 0.032, z0 + 0.48), (x + 0.02, 0.05 - 0.032, z0 + 0.48), (x + 0.02, 0.05 - 0.032, z0 + 0.16)], 0.006, I.glow(look, 1.0 if look == "night" else 0.5))
        C.cyl("mica%d" % i, 0.095, 0.006, I.faint(look), loc=(x, 0.05, z0 + 0.5), verts=48)
        st = I.stud("stud%d" % i, (0, 0, 0), 0.03, look, None); nm = I.text_flat("num%d" % i, NUM[i], (0, 0, 0.025), 0.024, I.ink(look), "caps"); stand_up([st, nm], (x, -D / 2 - 0.02, 0.305))
if __name__ == "__main__":
    I.main(build, "valves", dict(el=16.0, az=-14.0))
