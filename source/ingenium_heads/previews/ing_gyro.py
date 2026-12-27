"""ing_gyroscope.py : Settings's gyroscope: a rotor in violet enamel with a silver rim spinning inside two engraved silver rings, the outer
ring bearing a stud for each of Settings's eight rooms, on a silver stand with a rope collar."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import ing_common as I
C = I.C
NUM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
def build(s, look):
    Z = 1.25
    C.torus("outer", 1.0, 0.05, I.silver(look, True), loc=(0, 0, Z), rot=(math.radians(90), 0, 0), major=220, minor=18)
    C.torus("outer_e", 1.0, 0.035, I.enamel(look), loc=(0, -0.02, Z), rot=(math.radians(90), 0, 0), major=220, minor=12)
    for i in range(8):
        a = math.radians(90 - i * 45); I.stud("s%d" % i, (1.0 * math.cos(a), -0.06, Z + 1.0 * math.sin(a)), 0.05, look, NUM[i])
    for o in [ob for ob in s.objects if ob.name.startswith("s") and ob.type in ("MESH", "FONT")]:
        o.rotation_euler = (math.radians(90), 0, o.rotation_euler[2]) if o.type == "MESH" else (math.radians(90), 0, 0)
    C.torus("mid", 0.82, 0.04, I.silver(look), loc=(0, 0, Z), rot=(math.radians(90), 0, math.radians(35)), major=200, minor=16)
    rotor = C.cyl("rotor", 0.56, 0.12, I.enamel(look), verts=96)
    # her star engraved flush in the rotor's face, so that it whirls as the rotor spins (27 December 2026)
    obs = [rotor] + I.engraved_star("rstar", 0.3, look, loc=(0, 0, 0.06), plate_r=0.38, into=[rotor])
    from mathutils import Matrix, Euler
    M = Matrix.Translation((0, 0, Z)) @ Euler((math.radians(90), 0, math.radians(35))).to_matrix().to_4x4(); bpy.context.view_layer.update()
    for o in obs: o.matrix_world = M @ o.matrix_world
    C.torus("rrim", 0.56, 0.035, I.silver(look, True), loc=(0, 0, Z), rot=(math.radians(90), 0, math.radians(35)), major=160, minor=12)
    C.cyl("axle", 0.03, 1.66, I.silver(look, True), loc=(0, 0, Z), rot=(math.radians(90), 0, math.radians(35)), verts=24)
    C.sphere("j1", 0.05, I.jewel(look), loc=(0.83 * math.sin(math.radians(35)), -0.83 * math.cos(math.radians(35)), Z), segs=8)
    C.tube("fork", [(-1.06, 0, Z), (-1.06, 0, Z - 0.7), (-0.5, 0, Z - 1.08), (0.5, 0, Z - 1.08), (1.06, 0, Z - 0.7), (1.06, 0, Z)], 0.04, I.silver(look))
    C.lathe("foot", [(0, 0), (0.6, 0), (0.64, 0.05), (0.58, 0.11), (0.14, 0.16), (0.08, 0.2), (0, 0.2)], 96, I.body(look)); I.rope("rope", 0.62, 0.035, I.silver(look, True), z=0.06)
    C.cyl("post", 0.05, 0.05, I.silver(look, True), loc=(0, 0, 0.2), verts=24)
if __name__ == "__main__":
    I.main(build, "gyro", dict(el=10.0, az=-20.0))
