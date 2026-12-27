"""ing_hold.py : the three new Adamas holders (ing_holders.py) as the app draws them, beneath the live diamond (Ingenium 8.93).

The owner's words (27 December 2026): "I don't want the diamond to be osbtructed, I want it in full view and with all of its clickability
and animation preserved". Her choices: "Armillary bowl (Recommended), The low coronet, The halo plinth". The diamond stays the page's own
live scene (modules/r292.js); a holder is drawn beneath it from these pictures. So each holder is built here without its stone, in the
scene's own world (Y up there; here Z up, the same place), seen through the scene's own camera (at 0, 1.62, 6.9 looking at 0, 0.8, 0,
thirty degrees high), at the size the approved previews gave it beside the stone (the scene's stone is a girdle of radius 1), lowered so
that the stone floats over it as approved, and the whole raised (LIFT, the stone with it) as far as it needs to stand in the frame.
build(s, look) is called by ing_layers.py, which reads LIFT back from the scene ("lift" in layers.json)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import ing_common as I
import ing_holders as HO
C = I.C
CAM = dict(loc=(0.0, -6.9, 1.62), target=(0.0, 0.0, 0.80), fov=30.0)   # (r292.js: CP, TG, FOV; Y up there)
GIRDLE = 1.22; R_STONE = 1.0; CULET = 1.22 - 0.012 - math.tan(math.radians(41.0))   # (r292.js: DC, R, G and the pavilion's 41 degrees)
SPEC = {"hcradle": ("build_cradle", 0.62, 0.64), "hcrown": ("build_crown", 0.62, 0.74), "hhalo": ("build_halo", 0.66, 0.5)}
def shader_camera(s):
    cam = bpy.data.objects.get("Camera") or C.camera(s, dist=7.0, el=10.0, az=0.0, lens=80)
    cam.location = CAM["loc"]; d = Vector(CAM["target"]) - Vector(CAM["loc"]); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit = "VERTICAL"; cam.data.angle_y = math.radians(CAM["fov"]); cam.data.shift_x = cam.data.shift_y = 0.0; cam.data.clip_end = 100.0
    s.render.resolution_x = s.render.resolution_y = 1000; s.render.pixel_aspect_x = s.render.pixel_aspect_y = 1.0   # (square, as every layer is)
    s.camera = cam; return cam
def build_for(name):
    fn, Rb, top = SPEC[name]
    def build(s, look):
        getattr(HO, fn)(s, look)
        st = s.objects.get("stone")
        if st: bpy.data.objects.remove(st, do_unlink=True)   # the stone is the page's own live one
        for o in s.objects:   # (the halo's stones turn on a layer of their own: in faceted violet, as the preview showed them, since a
            if o.name.startswith("halo") and o.name[4:].isdigit() and o.type == "MESH":   #  clear crystal alone on a layer lets the light through to nothing)
                o.data.materials.clear(); o.data.materials.append(I.violet_metal(look))
        cam = shader_camera(s); bpy.context.view_layer.update()
        k = R_STONE / Rb; Zg = HO.float_at(top, Rb)
        # beneath the scene's stone as approved: its point GAP (at this size) above the holder's top
        def place(lift, f):
            M = Matrix.Translation((0, 0, GIRDLE + lift - (Zg * k) * f)) @ Matrix.Rotation(math.radians(14.0), 4, "Z") @ Matrix.Scale(k * f, 4)
            return M
        roots = [o for o in s.objects if o.parent is None and o.type not in ("CAMERA", "LIGHT")]
        base_mw = {o.name: o.matrix_world.copy() for o in roots}
        from bpy_extras.object_utils import world_to_camera_view
        def low_y(M):   # the lowest point in the frame (0 at its foot, 1 at its top), every vertex of the holder
            lo = 1.0
            dg = bpy.context.evaluated_depsgraph_get()
            for o in roots:
                if o.type != "MESH" or o.hide_render: continue
                me = o.evaluated_get(dg).to_mesh(); W = M @ base_mw[o.name]
                for j, v in enumerate(me.vertices):
                    if j % 5: continue
                    q = world_to_camera_view(s, cam, W @ v.co); lo = min(lo, q.y)
                o.evaluated_get(dg).to_mesh_clear()
            return lo
        f = 1.0; lift = 0.0
        for _ in range(6):
            lo = low_y(place(0.0, f)); need = max(0.0, 0.035 - lo)   # (a margin of three and a half hundredths of the frame at its foot)
            # raising by L moves the foot up by about L / (2 tan 15 * distance) of the frame
            lift = need * 2 * math.tan(math.radians(15.0)) * 7.0 * 1.04
            table = GIRDLE + lift + 0.31   # the stone's table, raised with it: kept below 0.80 of the frame (clear of the label at its top right)
            q = world_to_camera_view(s, cam, Vector((0, 0, table)))
            if q.y <= 0.80: break
            f *= 0.94
        M = place(lift, f); lo = low_y(M)
        for o in roots: o.matrix_world = M @ base_mw[o.name]
        bpy.context.view_layer.update(); s["ing_lift"] = lift; s["ing_fit"] = f; s["ing_M"] = [v for row in M for v in row]
        print("HOLD", name, "lift %.3f fit %.3f low %.3f" % (lift, f, lo))
    return build
