"""ing_export.py NAME OUT.glb : one approved instrument (finish 1, metal and crystal) exported for the app as glTF (27 December 2026).

The owner approved the rendered previews; so that the app draws the very models she approved, each is built by its own script, its
words and edges turned into meshes, its materials named by their role (silver, enamel, crystal...: the app gives each its own live
material by Day and by Night), and each part that moves gathered under a named pivot whose own up axis is the axis it turns about."""
import importlib, json, math, os, re, sys
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ["FINISH"] = "both"
import ing_common as I
C = I.C
off = 0.58 + 0.31 - 0.055
# the parts that move: pivot name -> (name prefixes of its parts, its centre, its rotation (the axis it turns about is its local Z))
SPEC = {
  "turret": {"rot_drum": (["drum", "floor", "lip", "bowl", "jewel", "stud", "eng", "heart"], (0, 0, 0), (0, 0, 0))},
  "movement": {"rot_big": (["big", "ring", "heart"], (0, 0, 0), (0, 0, 0)), "rot_left": (["side0", "boss0", "ph0", "pv0"], (-off, 0, 0), (0, 0, 0)),
               "rot_right": (["side1", "boss1", "ph1", "pv1"], (off, 0, 0), (0, 0, 0))},
  "starchart": {"rot_wheel": (["wheel", "st", "con", "eng"], (0, 0, 0), (0, 0, 0))},
  "orrery": dict(("rot_p%d" % i, (["arm%d" % i, "pl%d" % i] + (["ringp"] if i == 2 else []), (0, 0, 0), (0, 0, 0))) for i in range(6)),
  "book": {},
  "globe": {"rot_globe": (["globe", "cl", "cs", "st"], (0, 0, 1.2), (0, 0, 0))},
  "watch": {"rot_g1": (["g1"], (-0.3, 0.3, 0), (0, 0, 0)), "rot_g2": (["g2"], (0.33, 0.38, 0), (0, 0, 0)), "rot_g3": (["g3"], (0.22, -0.08, 0), (0, 0, 0)),
            "rot_bal": (["bal", "arm", "ts", "hair"], (-0.15, -0.55, 0), (0, 0, 0))},
  "dial": {"rot_dial": (["face", "t", "n", "eng", "knob", "kn", "cap", "heart"], (0, 0, 0), (0, 0, 0)), "rot_lever": (["lever", "lb"], (1.48, -0.25, 0), (0, 0, 0))},
  "gyro": {"rot_outer": (["outer", "outer_e", "s"], (0, 0, 1.25), (math.radians(90), 0, 0)), "rot_rotor": (["rotor", "rrim", "axle", "j1"], (0, 0, 1.25), (math.radians(90), 0, math.radians(35)))},
  "panel": {"rot_sel": (["sel", "sk", "pointer"], (-0.6, -0.05, 0), (0, 0, 0)), "rot_kb0": (["kb0", "kd0"], (0.5, 0.48, 0), (0, 0, 0)), "rot_kb1": (["kb1", "kd1"], (0.98, 0.48, 0), (0, 0, 0)),
            "rot_tg0": (["tg0", "tt0"], (0.38, -0.45, 0.08), (0, math.radians(90), 0)), "rot_tg1": (["tg1", "tt1"], (0.74, -0.45, 0.08), (0, math.radians(90), 0)),
            "rot_tg2": (["tg2", "tt2"], (1.1, -0.45, 0.08), (0, math.radians(90), 0)), "rot_needle": (["needle"], (0.74, -0.07, 0), (0, 0, 0))}}
def role(name):
    n = re.sub(r"\.[0-9]{3}$", "", name)
    n = re.sub(r"_(day|night)(_d)?(_[0-9.]+)?$", lambda m: "_d" if m.group(2) else "", n)
    return n
def san(n):
    """a name as three.js's glTF loader gives it (spaces to _, no [ ] . : /)"""
    return re.sub(r"[\[\]\.:/]", "", re.sub(r"\s", "_", n))
def roles_of(s):
    return {san(ob.name): [role(sl.material.name) if sl.material else None for sl in ob.material_slots] for ob in s.objects if ob.type in ("MESH", "CURVE", "FONT") and not ob.hide_render}
def matches(obname, prefixes):
    for p in prefixes:
        if obname == p or (obname.startswith(p) and (obname[len(p):][:1].isdigit() or obname[len(p):] in ("", "c", "n", "s") or p in ("lip", "bowl", "jewel", "stud", "eng", "st", "con", "cl", "cs", "t", "n", "kn", "sk", "s", "ts", "arm", "heart"))):
            return True
    return False
def main():
    name, out = sys.argv[sys.argv.index("--") + 1:][:2]
    mod = importlib.import_module("ing_" + name)
    # the Day build first: which material each part wears by Day (where it differs from the Night's), and which parts are the Night's alone
    C.reset(); I._F.clear(); s = bpy.context.scene; mod.build(s, "day"); day = roles_of(s)
    C.reset(); I._F.clear(); s = bpy.context.scene; mod.build(s, "night")     # (the night build: it holds every part, the stars of the night included)
    night = roles_of(s)
    dmap = {k: v[0] for k, v in day.items() if k in night and v != night[k] and len(v) == 1}
    multi = [k for k, v in day.items() if k in night and v != night[k] and len(v) > 1]
    nonly = sorted(k for k in night if k not in day); donly = sorted(k for k in day if k not in night)
    side = os.path.splitext(out)[0] + ".day.json"; json.dump({"d": dmap, "n": nonly}, open(side, "w"), separators=(",", ":"))
    print("DAYMAP", name, len(dmap), "parts change by Day;", len(nonly), "Night only;", "Day only:", donly[:8], "multi:", multi[:6])
    # drawn for a screen, not a print: the curves' sampling lightened (a rope's thousand points need one step each), words at three steps
    for cu in bpy.data.curves:
        if cu.id_type == "CURVE" if hasattr(cu, "id_type") else True: pass
        if isinstance(cu, bpy.types.TextCurve): cu.resolution_u = 3; continue
        n = max((len(sp.points) for sp in cu.splines), default=0)
        cu.resolution_u = 1 if n > 300 else (3 if n > 40 else 8); cu.bevel_resolution = min(cu.bevel_resolution, 3 if n > 300 else 4)
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in list(s.objects):                                              # words and edges as meshes, every modifier applied
        if ob.hide_render and ob.type == "MESH" and ob.name.startswith(("hole", "h")) and not ob.data.polygons: pass
    for ob in list(s.objects):
        if ob.type in ("FONT", "CURVE") or (ob.type == "MESH" and ob.modifiers):
            ev = ob.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev); nm = ob.name; mats = [sl.material for sl in ob.material_slots]
            new = bpy.data.objects.new(nm + "_m", me); s.collection.objects.link(new); new.matrix_world = ob.matrix_world.copy()
            if not me.materials and mats:
                for m in mats: me.materials.append(m)
            bpy.data.objects.remove(ob); new.name = nm
    for ob in list(s.objects):                                              # the cutters are gone once applied
        if ob.type == "MESH" and (ob.hide_render or ob.display_type == "WIRE"): bpy.data.objects.remove(ob)
    # one material for each role: the duplicates the scripts made are merged
    keep = {}
    for m in list(bpy.data.materials):
        r = role(m.name)
        if r not in keep: keep[r] = m
    for ob in s.objects:
        if ob.type == "MESH":
            for sl in ob.material_slots:
                if sl.material: sl.material = keep[role(sl.material.name)]
    for r, m in keep.items(): m.name = r
    for piv, (prefixes, centre, rot) in SPEC.get(name, {}).items():
        e = bpy.data.objects.new(piv, None); s.collection.objects.link(e); e.location = centre; e.rotation_euler = rot; bpy.context.view_layer.update()
        for ob in list(s.objects):
            if ob is e or ob.type != "MESH" or ob.parent is not None or ob.name.startswith("rot_"): continue
            if matches(ob.name, prefixes):
                mw = ob.matrix_world.copy(); ob.parent = e; ob.matrix_parent_inverse = e.matrix_world.inverted(); ob.matrix_world = mw
    for m in bpy.data.materials:                     # (the app gives every role its own material: only the names travel, no extensions)
        m.use_nodes = False
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_yup=True, export_texcoords=False, export_normals=True,
                              export_materials="EXPORT", export_cameras=False, export_lights=False, export_extras=False)
    print("exported", name, out, os.path.getsize(out), "bytes;", sum(1 for o in s.objects if o.type == "MESH"), "meshes;", sorted(set(role(m.name) for m in bpy.data.materials)))
if __name__ == "__main__":
    main()
