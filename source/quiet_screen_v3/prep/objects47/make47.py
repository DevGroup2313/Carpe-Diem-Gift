"""The things that may float in the middle of the Quiet Screen's water in place of the lantern (18 December 2026; her words:
"I would like to see another object instead of the lantern in the middle of the water"). Blender 4.5, Cycles. Second version.

    blender -b -P make_objects.py -- <out_dir> [lily,float,boat] [samples] [width]

Each is drawn as the screen sees it: from 10 degrees above the water (the eye 0.42 over the water, the lantern about 2.3 away),
by day and by night (a look of its own for each), and again from as far below the water, which is its reflection (written
already turned over). What is under the water is the screen's to hide: each is kept down to SLAB below the waterline, so that
the screen can let it sink a little, or rise a little, or rock, and hide what is under the water itself. For that, each
picture's front waterline is written too: for 64 columns across the picture, how high in it the water meets the thing's
front (as found by cutting the thing at the water and seeing where the cut lies in the picture).

Written: <id>_<day|night>.png, <id>_<day|night>_r.png and <id>.json: for each picture, how wide and high it is in metres, its
pixels, where the middle of the thing's waterline is in it (ax, ay: from its left and its bottom, as parts of it), and the
front waterline (wl: 64 heights from the bottom, as parts of it; the columns past the waterline's ends repeat its end).

* The water lily (Nymphaea alba, the white water lily of European ponds): four round pads with their slit, waxy, their edges
  a little red; the flower open by day, white about a golden crown of stamens, and closed into a bud by night, as the
  day-flowering water lilies close at dusk; a second bud beside it.
* The glass float (the hollow balls of green glass that held up fishing nets, in a net of tarred cord): a thin shell of
  sea-green, hand-blown glass, its seal at the top, a little under the water.
* The paper boat (folded from one sheet, as children fold them): cream paper, its folds sharp, a little crumpled, darker
  where the water has wet it."""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = A[0] if A else "/tmp/objects"
WHICH = A[1].split(",") if len(A) > 1 else ["lily", "float", "boat"]
SAMPLES = int(A[2]) if len(A) > 2 else 128
RES = int(A[3]) if len(A) > 3 else 768
EL = math.radians(10.0)            # the eye's height over the thing: 10 degrees
SLAB = {"lily": 0.0, "float": 0.014, "boat": 0.010, "quffa": 0.012, "glasslamp": 0.010, "bluelotus": 0.0, "marigolds": 0.008,
        "minoan": 0.008, "lotusfloat": 0.010, "kannot": 0.012, "starorb": 0.020, "leafboat": 0.010, "ship": 0.012}
NCOL = 64
os.makedirs(OUT, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 12; sc.cycles.transmission_bounces = 12; sc.cycles.glossy_bounces = 6
    sc.cycles.transparent_max_bounces = 12
    sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'
    return sc


def mat(name, base, rough=0.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(base) + (1.0,); b.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        b.inputs[k].default_value = v
    return m


def obj_from(bm, name, mats, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def bake(o):
    """its modifiers applied and its place made part of its mesh"""
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)


def waterline(o):
    """the points where the thing meets the water (its mesh cut at the water), in the world: along each edge of the cut, a
    point every half millimetre, so that every column of the picture has the near side of the cut as well as the far"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.0), plane_no=(0, 0, 1))
    pts = []
    for e in r["geom_cut"]:
        if isinstance(e, bmesh.types.BMEdge):
            a, b = e.verts[0].co, e.verts[1].co
            if abs(a.z) < 1e-6 and abs(b.z) < 1e-6:
                n = max(1, int((b - a).length / 0.0005))
                pts += [a.lerp(b, i / n) for i in range(n + 1)]
    bm.free()
    return pts


def cut(o, z0):
    """only what is above z0 is kept"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z0), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(o.data); bm.free()


def tube(bm, pts, r, seg=6, mi=0):
    """a cord along a line of points"""
    rings = []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]; t = (b - a).normalized()
        u = t.cross(Vector((0, 0, 1)))
        if u.length < 1e-4:
            u = t.cross(Vector((1, 0, 0)))
        u.normalize(); v = t.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * r) for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k])); f.material_index = mi


def noise_tex(nt, scale, detail=3.0, rough=0.5):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    return n


# ---------------------------------------------------------------- the water lily
def pad(bm, r, notch, rot, cx, cy, seed, mi=0, rim_mi=5):
    """a round pad with its slit, lying on the water, its edge turned up a little and, along its last few millimetres, red"""
    rnd = random.Random(seed); na, nr = 120, 14; a0 = math.radians(notch / 2)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    c = bm.verts.new((cx, cy, 0.0012)); rings = []
    for i in range(1, nr + 1):
        f = i / nr; ring = []
        for j in range(na + 1):
            a = a0 + (2 * math.pi - 2 * a0) * j / na
            wob = 1 + 0.016 * math.sin(a * 5 + ph[0]) + 0.010 * math.sin(a * 9 + ph[1]) + 0.005 * math.sin(a * 17 + ph[2])
            # the slit's two lobes a little rounded where they meet it
            lobe = 1 - 0.05 * math.exp(-((a - a0) / 0.25) ** 2) - 0.05 * math.exp(-((2 * math.pi - a0 - a) / 0.25) ** 2)
            x, y = r * f * wob * lobe * math.cos(a), r * f * wob * lobe * math.sin(a)
            x, y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
            z = 0.0012 + 0.0030 * f ** 8 + 0.0010 * math.sin(a * 3 + ph[3]) * f ** 2
            ring.append(bm.verts.new((cx + x, cy + y, z)))
        rings.append(ring)
    for j in range(na):
        bm.faces.new((c, rings[0][j], rings[0][j + 1])).material_index = mi
    for i in range(nr - 1):
        for j in range(na):
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1])).material_index = mi if i < nr - 2 else rim_mi


def petal(bm, L, W, rise, curl, cup, az, r0, z0, mi, nu=18, nv=8):
    """one petal: a pointed blade rising from the centre at `rise`, curling up toward its tip, cupped across"""
    th = rise; px, pz = r0, z0; spine = []
    for i in range(nu + 1):
        spine.append((px, pz, th)); ds = L / nu; px += math.cos(th) * ds; pz += math.sin(th) * ds; th = rise + curl * (i + 1) / nu
    ca, sa = math.cos(az), math.sin(az); grid = []
    for i, (sx, sz, th) in enumerate(spine):
        t = i / nu; w = W * max(0.0, math.sin(math.pi * min(1.0, t ** 0.80))) ** 0.75 * (1.0 - 0.12 * t) + 0.0005
        nrm = (-math.sin(th), math.cos(th)); row = []
        for j in range(nv + 1):
            s = -1 + 2 * j / nv; off = cup * s * s * w
            rx, rz = sx + nrm[0] * off, sz + nrm[1] * off; ty = s * w
            row.append(bm.verts.new((rx * ca - ty * sa, rx * sa + ty * ca, rz)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1])).material_index = mi


def flower(bm, open_, M, seed=7, size=1.0):
    """M: material indices (sepal, petal, stamen, centre). Open: four green sepals lying out, then four whorls of white petals,
    each rising more steeply than the one outside it, about a golden crown. Closed: all of them drawn up into a pointed bud"""
    rnd = random.Random(seed)
    if open_:
        whorls = [(4, 0.058, 0.021, 4, 0.40, 0.20, 0.0, M[0]), (6, 0.062, 0.022, 12, 0.50, 0.24, 0.40, M[1]),
                  (7, 0.058, 0.021, 26, 0.55, 0.26, 0.10, M[1]), (7, 0.050, 0.019, 42, 0.55, 0.28, 0.55, M[1]),
                  (6, 0.040, 0.016, 60, 0.45, 0.28, 0.25, M[1])]
    else:
        whorls = [(4, 0.056, 0.022, 70, 0.32, 0.32, 0.0, M[0]), (6, 0.056, 0.021, 76, 0.26, 0.32, 0.40, M[1]),
                  (7, 0.052, 0.019, 80, 0.22, 0.32, 0.10, M[1]), (7, 0.046, 0.017, 83, 0.18, 0.32, 0.55, M[1]),
                  (6, 0.038, 0.015, 85, 0.14, 0.32, 0.25, M[1])]
    for n, L, W, rise, curl, cup, off, mi in whorls:
        for k in range(n):
            az = 2 * math.pi * (k + off) / n + rnd.uniform(-0.07, 0.07)
            petal(bm, L * size * rnd.uniform(0.92, 1.05), W * size * rnd.uniform(0.90, 1.06), math.radians(rise + rnd.uniform(-5, 5)),
                  curl, cup, az, 0.004 * size, 0.004, mi)
    if open_:
        for k in range(80):                                                          # the stamens, a golden crown
            az = 2 * math.pi * k / 80 + rnd.uniform(-0.03, 0.03); rr = (0.0070 + 0.0040 * (k % 3) / 2) * size
            el = math.radians(62 + rnd.uniform(-8, 8)); Ls = (0.012 + rnd.uniform(-0.002, 0.002)) * size
            a = Vector((rr * math.cos(az), rr * math.sin(az), 0.007))
            b = a + Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))) * Ls
            tube(bm, [a, (a + b) / 2, b], 0.00048 * size, seg=4, mi=M[2])
        c = bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=0.0074 * size)
        for v in c["verts"]:
            v.co.z = 0.0105 - 0.0018 * (1 - (v.co.x ** 2 + v.co.y ** 2) / (0.0074 * size) ** 2)
        for f in {f for v in c["verts"] for f in v.link_faces}:
            f.material_index = M[3]


def build_lily(look):
    open_ = look == "day"
    bm = bmesh.new()
    pad(bm, 0.110, 22, 0.6, -0.040, 0.045, 1, 0)
    pad(bm, 0.085, 24, 2.4, 0.112, -0.004, 2, 0)
    pad(bm, 0.064, 20, -1.2, -0.125, -0.062, 3, 0)
    pad(bm, 0.048, 26, 4.0, 0.066, 0.125, 4, 0)
    for (fx, fy, op, sd, sz) in ((0.010, -0.020, open_, 7, 1.22), (-0.150, 0.040, False, 11, 0.70)):
        fb = bmesh.new(); flower(fb, op, (1, 2, 3, 4), seed=sd, size=sz)
        bmesh.ops.translate(fb, verts=fb.verts, vec=(fx, fy, 0.0))
        tmp = bpy.data.meshes.new("tmp"); fb.to_mesh(tmp); fb.free(); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
    pm = bpy.data.materials.new("lilypad"); pm.use_nodes = True; nt = pm.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.30; b.inputs["Specular IOR Level"].default_value = 0.55
    tc = N.new("ShaderNodeTexCoord")
    nz = noise_tex(nt, 140.0, 4.0); Lk.new(tc.outputs["Object"], nz.inputs["Vector"])
    nz2 = noise_tex(nt, 22.0, 2.0); Lk.new(tc.outputs["Object"], nz2.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.6
    Lk.new(nz.outputs["Fac"], mx.inputs[0]); Lk.new(nz2.outputs["Fac"], mx.inputs[2])
    ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.45; cr.elements[0].color = (0.040, 0.085, 0.022, 1)
    cr.elements[1].position = 1.05; cr.elements[1].color = (0.105, 0.175, 0.045, 1)
    Lk.new(mx.outputs[0], ramp.inputs["Fac"]); Lk.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.0004
    Lk.new(nz.outputs["Fac"], bump.inputs["Height"]); Lk.new(bump.outputs["Normal"], b.inputs["Normal"])
    rim = mat("rim", (0.15, 0.060, 0.035), 0.38)
    sepal = mat("sepal", (0.20, 0.27, 0.12), 0.50, **{"Subsurface Weight": 0.20})
    pet = mat("petal", (0.94, 0.93, 0.90), 0.50, **{"Subsurface Weight": 0.50, "Subsurface Scale": 0.004})
    sta = mat("stamen", (0.95, 0.66, 0.08), 0.55)
    cen = mat("centre", (0.88, 0.70, 0.14), 0.45)
    o = obj_from(bm, "lily", [pm, sepal, pet, sta, cen, rim])
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.0007; so.offset = 0
    return [o]


# ---------------------------------------------------------------- the glass float
def build_float(look):
    R = 0.085; zc = 0.40 * R
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=R, location=(0, 0, zc))
    g = bpy.context.active_object; g.name = "glass"
    rnd = random.Random(5)
    for v in g.data.vertices:                                                     # hand-blown: not quite round
        p = v.co; a = math.atan2(p.y, p.x); e = math.asin(max(-1, min(1, p.z / R)))
        v.co = p * (1 + 0.010 * math.sin(3 * a + 0.7) * math.cos(e) + 0.006 * math.sin(2 * e + 1.3))
    for p in g.data.polygons:
        p.use_smooth = True
    gm = bpy.data.materials.new("glass"); gm.use_nodes = True; nt = gm.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.50, 0.84, 0.70, 1); b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.52; b.inputs["Roughness"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = noise_tex(nt, 18.0, 2.0); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.06; bump.inputs["Distance"].default_value = 0.002
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    g.data.materials.append(gm)
    sol = g.modifiers.new("shell", 'SOLIDIFY'); sol.thickness = 0.0045; sol.offset = -1; sol.use_even_offset = True
    bake(g)
    # the seal: a small button of glass at the top
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.013, depth=0.006, location=(0, 0, zc + R + 0.0012))
    s = bpy.context.active_object; s.data.materials.append(gm)
    for p in s.data.polygons:
        p.use_smooth = True
    bv = s.modifiers.new("bevel", 'BEVEL'); bv.width = 0.002; bv.segments = 3
    bake(s)
    # the net: tarred cord in diamonds over the ball, gathered at the top, a little uneven
    bm = bmesh.new(); n = 8; Rn = R + 0.0024
    for fam in (-1, 1):
        for k in range(n):
            pts = []; j0 = rnd.uniform(-0.04, 0.04)
            for i in range(64):
                lat = -0.62 + (math.pi / 2 - 0.17 + 0.62) * i / 63
                lon = 2 * math.pi * k / n + j0 + fam * 0.92 * (lat + 0.62)
                pts.append(Vector((Rn * math.cos(lat) * math.cos(lon), Rn * math.cos(lat) * math.sin(lon), zc + Rn * math.sin(lat))))
            tube(bm, pts, 0.0017, seg=6)
    for lat in (-0.62, 0.02, math.pi / 2 - 0.17):
        pts = []
        for i in range(129):
            lon = 2 * math.pi * i / 128
            pts.append(Vector((Rn * math.cos(lat) * math.cos(lon), Rn * math.cos(lat) * math.sin(lon), zc + Rn * math.sin(lat))))
        tube(bm, pts, 0.0020, seg=6)
    cord = bpy.data.materials.new("cord"); cord.use_nodes = True; nt = cord.node_tree; cb = nt.nodes["Principled BSDF"]
    cb.inputs["Roughness"].default_value = 0.80
    nz = noise_tex(nt, 900.0)
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.055, 0.040, 0.026, 1)
    ramp.color_ramp.elements[1].color = (0.16, 0.115, 0.072, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], cb.inputs["Base Color"])
    net = obj_from(bm, "net", [cord])
    return [g, s, net]


# ---------------------------------------------------------------- the paper boat
def build_boat(look):
    """the classic boat folded from a sheet: a hull with two pointed ends and a flat bottom, and in its middle the doubled
    paper standing up as a sail. Its facets are flat (the folds are sharp); each is cut into small pieces and moved a
    fraction of a millimetre, as paper that has been handled is"""
    L, hT, hB = 0.100, 0.040, -0.006                # half length at the top, the top edge's height, the bottom's height
    bx, by, gy, sh, sx, sy = 0.050, 0.022, 0.034, 0.092, 0.046, 0.004
    P = {"T-": (-L, 0, hT), "T+": (L, 0, hT), "G+": (0, gy, hT), "G-": (0, -gy, hT),
         "B-+": (-bx, by, hB), "B++": (bx, by, hB), "B--": (-bx, -by, hB), "B+-": (bx, -by, hB),
         "S-+": (-sx, sy, hT - 0.002), "S++": (sx, sy, hT - 0.002), "S--": (-sx, -sy, hT - 0.002), "S+-": (sx, -sy, hT - 0.002),
         "A+": (0, 0.0015, sh), "A-": (0, -0.0015, sh)}
    tris = [("T-", "B-+", "G+"), ("B-+", "B++", "G+"), ("B++", "T+", "G+"),            # the sides
            ("T-", "G-", "B--"), ("B--", "G-", "B+-"), ("B+-", "G-", "T+"),
            ("T-", "B--", "B-+"), ("T+", "B++", "B+-"),                                  # the ends
            ("B--", "B+-", "B++"), ("B--", "B++", "B-+"),                                # the bottom
            ("S-+", "S++", "A+"), ("S--", "A-", "S+-"),                                  # the sail, both leaves
            ("G+", "S-+", "T-"), ("G+", "T+", "S++"), ("G+", "S++", "S-+"),              # the hull's top folded in to the sail
            ("G-", "T-", "S--"), ("G-", "S+-", "T+"), ("G-", "S--", "S+-")]
    # the creases left by the folding: down the middle of each leaf of the sail, and along each side of the hull where the brim
    # was folded up (each a shallow groove, about a millimetre wide)
    creases = [(Vector((0, sy, sh - 0.004)), Vector((0, sy * 0.5, hT)), 1), (Vector((0, -sy, sh - 0.004)), Vector((0, -sy * 0.5, hT)), 1),
               (Vector((-0.070, gy * 0.55, hT - 0.013)), Vector((0.070, gy * 0.55, hT - 0.013)), -1),
               (Vector((-0.070, -gy * 0.55, hT - 0.013)), Vector((0.070, -gy * 0.55, hT - 0.013)), -1),
               (Vector((-0.032, sy, hT + 0.016)), Vector((0.032, sy, hT + 0.016)), 1),
               (Vector((-0.032, -sy, hT + 0.016)), Vector((0.032, -sy, hT + 0.016)), 1)]

    def crease(p, nrm):
        d = Vector((0, 0, 0))
        for a, b, sg in creases:
            ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); q = a + ab * t
            d += nrm * (-sg * 0.00035 * math.exp(-((p - q).length / 0.0011) ** 2))
        return d
    rnd = random.Random(3); bm = bmesh.new()
    for tri in tris:
        a, b, c = (Vector(P[k]) for k in tri); n = 16; V = {}; nrm = (b - a).cross(c - a).normalized()
        for i in range(n + 1):
            for j in range(n + 1 - i):
                p = a + (b - a) * (i / n) + (c - a) * (j / n); V[(i, j)] = bm.verts.new(p + crease(p, nrm))
        for i in range(n):
            for j in range(n - i):
                bm.faces.new((V[(i, j)], V[(i + 1, j)], V[(i, j + 1)]))
                if j < n - i - 1:
                    bm.faces.new((V[(i + 1, j)], V[(i + 1, j + 1)], V[(i, j + 1)]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    for v in bm.verts:                                                         # handled paper: never quite flat
        p = v.co
        d = 0.00045 * math.sin(p.x * 210 + 1.1) * math.sin(p.y * 260 + 0.4) + 0.00035 * math.sin(p.x * 95 - p.z * 180 + 2.0)
        v.co = p + Vector((0, 0, d)) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.00008
    pm = bpy.data.materials.new("paper"); pm.use_nodes = True; nt = pm.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.78; b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Subsurface Scale"].default_value = 0.002
    geo = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Position"], sp.inputs[0])
    wet = N.new("ShaderNodeMapRange"); wet.inputs["From Min"].default_value = 0.010; wet.inputs["From Max"].default_value = 0.0
    Lk.new(sp.outputs["Z"], wet.inputs["Value"])                                   # 0 above a centimetre, 1 at the water
    fib = noise_tex(nt, 700.0, 6.0, 0.6); tc = N.new("ShaderNodeTexCoord"); Lk.new(tc.outputs["Object"], fib.inputs["Vector"])
    dry = N.new("ShaderNodeValToRGB"); dry.color_ramp.elements[0].color = (0.80, 0.765, 0.68, 1); dry.color_ramp.elements[1].color = (0.90, 0.865, 0.78, 1)
    Lk.new(fib.outputs["Fac"], dry.inputs["Fac"])
    mixc = N.new("ShaderNodeMix"); mixc.data_type = 'RGBA'; mixc.inputs["B"].default_value = (0.52, 0.50, 0.45, 1)
    Lk.new(wet.outputs["Result"], mixc.inputs["Factor"]); Lk.new(dry.outputs["Color"], mixc.inputs["A"])
    Lk.new(mixc.outputs["Result"], b.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.10; bump.inputs["Distance"].default_value = 0.0002
    Lk.new(fib.outputs["Fac"], bump.inputs["Height"]); Lk.new(bump.outputs["Normal"], b.inputs["Normal"])
    tr = N.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = (0.85, 0.82, 0.74, 1)
    mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.18
    Lk.new(b.outputs[0], mx.inputs[1]); Lk.new(tr.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], N["Material Output"].inputs[0])
    o = obj_from(bm, "boat", [pm], smooth=False)
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.00025; so.offset = 0
    o.rotation_euler = (0, 0, math.radians(-24))
    return [o]


# ---------------------------------------------------------------- light, camera, renders
def world(day):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, Lk = nt.nodes, nt.links
    N.clear(); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Generated"], sp.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.25; mr.inputs["From Max"].default_value = 0.6
    Lk.new(sp.outputs["Z"], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    if day:
        cols = [(0.0, (0.035, 0.075, 0.085)), (0.30, (0.10, 0.16, 0.20)), (0.33, (0.62, 0.70, 0.78)), (1.0, (0.34, 0.52, 0.80))]
    else:
        cols = [(0.0, (0.003, 0.005, 0.010)), (0.30, (0.010, 0.014, 0.030)), (0.33, (0.040, 0.046, 0.085)), (1.0, (0.012, 0.016, 0.040))]
    while len(cr.elements) < len(cols):
        cr.elements.new(0.5)
    for e, (p, c) in zip(cr.elements, cols):
        e.position = p; e.color = c + (1.0,)
    Lk.new(mr.outputs["Result"], ramp.inputs["Fac"])
    bg = N.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.0
    out = N.new("ShaderNodeOutputWorld"); Lk.new(ramp.outputs["Color"], bg.inputs["Color"]); Lk.new(bg.outputs[0], out.inputs[0])


def sun(day):
    ld = bpy.data.lights.new("key", 'SUN'); o = bpy.data.objects.new("key", ld); bpy.context.scene.collection.objects.link(o)
    if day:
        ld.energy = 3.2; ld.color = (1.0, 0.95, 0.88); ld.angle = math.radians(1.5); az, el = math.radians(-50), math.radians(38)
    else:
        ld.energy = 1.1; ld.color = (0.72, 0.80, 1.0); ld.angle = math.radians(1.0); az, el = math.radians(-35), math.radians(26)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))        # toward the light: left, front, above
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return o


def camera(objs, below):
    sc = bpy.context.scene; cd = bpy.data.cameras.new("cam"); cd.type = 'ORTHO'
    co = bpy.data.objects.new("cam", cd); sc.collection.objects.link(co); sc.camera = co
    s = -1 if below else 1
    fwd = Vector((0, math.cos(EL), -s * math.sin(EL)))                               # the way the camera looks
    rot = fwd.to_track_quat('-Z', 'Y'); co.rotation_euler = rot.to_euler()
    bpy.context.view_layer.update()
    r = rot @ Vector((1, 0, 0)); u = rot @ Vector((0, 1, 0))
    xs, ys = [], []
    for o in objs:
        for v in o.data.vertices:
            p = o.matrix_world @ v.co; xs.append(p.dot(r)); ys.append(p.dot(u))
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); m = 0.04 * max(x1 - x0, y1 - y0)
    x0 -= m; x1 += m; y0 -= m; y1 += m
    W_, H_ = x1 - x0, y1 - y0; cd.ortho_scale = max(W_, H_)
    sc.render.resolution_x = RES if W_ >= H_ else int(round(RES * W_ / H_))
    sc.render.resolution_y = int(round(RES * H_ / W_)) if W_ >= H_ else RES
    c = r * ((x0 + x1) / 2) + u * ((y0 + y1) / 2)
    co.location = c - fwd * 3.0; cd.clip_start = 0.01; cd.clip_end = 10.0
    bpy.context.view_layer.update()
    a = world_to_camera_view(sc, co, Vector((0, 0, 0)))
    return co, {"w": W_, "h": H_, "px": sc.render.resolution_x, "py": sc.render.resolution_y, "ax": a.x, "ay": a.y}


def profile(sc, co, pts, flip):
    """the front waterline in the picture: for each of NCOL columns, the lowest point of the cut (as parts of the picture's
    height, from its bottom; for the reflection, from the bottom of the picture once turned over)"""
    col = [None] * NCOL
    for p in pts:
        q = world_to_camera_view(sc, co, p); x, y = q.x, (1 - q.y) if flip else q.y
        i = int(x * NCOL)
        if 0 <= i < NCOL:
            col[i] = y if col[i] is None else min(col[i], y)
    have = [i for i in range(NCOL) if col[i] is not None]
    if not have:                                  # nothing reaches the water: nothing of it is ever hidden (the lily's pads lie on it)
        return [2.0 if flip else -1.0] * NCOL
    for i in range(NCOL):                                                         # gaps filled between, ends repeated
        if col[i] is None:
            lo = max([j for j in have if j < i], default=None); hi = min([j for j in have if j > i], default=None)
            if lo is None:
                col[i] = col[hi]
            elif hi is None:
                col[i] = col[lo]
            else:
                f = (i - lo) / (hi - lo); col[i] = col[lo] * (1 - f) + col[hi] * f
    return [round(v, 5) for v in col]


# Quiet Screen 4.7: each place's own thing on the water (her words, 20 December 2026: "I also don't like the fact every city
# landscape has the same lantern in the middle of the water, please switch it up and give each city landscape its own unique
# object that better fits the theme and visuals of the page"). Ten things, each modelled here from nothing (no outside model),
# in the manner of the lily, the float and the paper boat above. Those that carry a flame light themselves with it.
# This text is put into make_objects.py before its BUILD table (make47.py).

def lathe(bm, prof, seg=32, mi=0, jit=None):
    """a surface of revolution about the upright axis, from a profile of (radius, height) from the bottom up; a radius of 0
    closes the surface in a point. jit(k, i) may move a ring's point k (a function giving a factor on its radius)"""
    rings = []
    for i, (r, z) in enumerate(prof):
        if r <= 1e-7:
            rings.append(bm.verts.new((0.0, 0.0, z)))
        else:
            rings.append([bm.verts.new((r * (jit(k, i) if jit else 1.0) * math.cos(2 * math.pi * k / seg),
                                        r * (jit(k, i) if jit else 1.0) * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(seg):
            k1 = (k + 1) % seg
            if isinstance(a, list) and isinstance(b, list):
                f = bm.faces.new((a[k], a[k1], b[k1], b[k]))
            elif isinstance(a, list):
                f = bm.faces.new((a[k], a[k1], b))
            elif isinstance(b, list):
                f = bm.faces.new((a, b[k1], b[k]))
            else:
                continue
            f.material_index = mi
    return rings


def spin(objs, deg):
    """turn things about the upright axis through the middle (their meshes; lights are placed already turned, with rz)"""
    bpy.context.view_layer.update()
    rot = Matrix.Rotation(math.radians(deg), 4, 'Z')
    for o in objs:
        o.matrix_world = rot @ o.matrix_world


def rz(x, y, deg):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (c * x - s_ * y, s_ * x + c * y)


def flame_mat(look, k=1.0):
    m = bpy.data.materials.new("flame"); m.use_nodes = True; nt = m.node_tree; N, Lk = nt.nodes, nt.links
    N.clear()
    # hotter at its root, redder at its tip: a ramp up the flame's own height
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Generated"], sp.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (1.0, 0.78, 0.42, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (1.0, 0.36, 0.06, 1)
    Lk.new(sp.outputs["Z"], ramp.inputs["Fac"])
    em = N.new("ShaderNodeEmission"); Lk.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = (3.2 if look == "day" else 5.5) * k
    out = N.new("ShaderNodeOutputMaterial"); Lk.new(em.outputs[0], out.inputs[0])
    return m


def flame(x, y, z, look, h=0.032, name="flame", colour=(1.0, 0.62, 0.28), light=0.6):
    """a small flame (a drop of light, narrowing to a point), and the warm light it casts round it"""
    h *= 0.72
    bm = bmesh.new()
    lathe(bm, [(0.0, 0.0), (0.18 * h, 0.12 * h), (0.24 * h, 0.35 * h), (0.17 * h, 0.65 * h), (0.07 * h, 0.88 * h), (0.0, h)], seg=12)
    o = obj_from(bm, name, [flame_mat(look)])
    o.location = (x, y, z)
    ld = bpy.data.lights.new(name + "_l", 'POINT'); ld.energy = light * (1.0 if look == "day" else 1.6); ld.color = colour
    ld.shadow_soft_size = 0.004
    lo = bpy.data.objects.new(name + "_l", ld); bpy.context.scene.collection.objects.link(lo); lo.location = (x, y, z + 0.4 * h)
    return o


def woven(nt, colour, scale=900.0, k=0.25):
    """basketry: two sets of strands crossing (for the colour and the bump)"""
    N, Lk = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord"); w1 = N.new("ShaderNodeTexWave"); w2 = N.new("ShaderNodeTexWave")
    for w, d in ((w1, 'X'), (w2, 'Y')):
        w.wave_type = 'BANDS'; w.bands_direction = d; w.inputs["Scale"].default_value = scale; w.inputs["Distortion"].default_value = 1.5
        Lk.new(tc.outputs["Object"], w.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'; Lk.new(w1.outputs["Fac"], mx.inputs[0]); Lk.new(w2.outputs["Fac"], mx.inputs[1])
    return mx


# ---------------------------------------------------------------- Babylon: a round reed boat with a clay lamp
def build_quffa(look):
    """a small round boat of the river, as boats were made on the Euphrates: a basket of reeds coated with bitumen, its rim a
    bundle of reeds bound round; in it a clay lamp of the city's kind (an open saucer pinched into a spout), its flame burning"""
    bm = bmesh.new()
    R = 0.15
    lathe(bm, [(0.0, -0.012), (0.09, -0.012), (0.13, -0.004), (R, 0.018), (R * 1.04, 0.045), (R * 1.02, 0.062),
               (R * 0.96, 0.064), (R * 0.97, 0.046), (R * 0.93, 0.020), (0.11, 0.004), (0.0, 0.002)], seg=48,
          jit=lambda k, i: 1.0 + 0.012 * math.sin(k * 1.7 + i))
    bmat = bpy.data.materials.new("bitumen"); bmat.use_nodes = True; nt = bmat.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.055, 0.042, 0.030, 1); b.inputs["Roughness"].default_value = 0.46
    wv = woven(nt, None, 300.0); bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.8
    bump.inputs["Distance"].default_value = 0.002; Lk.new(wv.outputs[0], bump.inputs["Height"]); Lk.new(bump.outputs["Normal"], b.inputs["Normal"])
    hull = obj_from(bm, "quffa", [bmat])
    # the rim: a bundle of reeds, lighter where the bitumen has worn off
    bm = bmesh.new()
    pts = [Vector((R * 1.0 * math.cos(2 * math.pi * k / 64), R * 1.0 * math.sin(2 * math.pi * k / 64), 0.064)) for k in range(65)]
    tube(bm, pts, 0.008, seg=10)
    rmat = mat("reed", (0.30, 0.22, 0.12), 0.7)
    rim = obj_from(bm, "rim", [rmat])
    # the lamp, raised on a lump of clay so that its flame shows over the rim
    bm = bmesh.new()
    lathe(bm, [(0.0, 0.0), (0.030, 0.0), (0.042, 0.012), (0.040, 0.020), (0.030, 0.016), (0.0, 0.014)], seg=28,
          jit=lambda k, i: 1.0 + (0.45 if (k in (0, 1, 27) and i >= 2) else 0.0))
    lamp = obj_from(bm, "lamp", [mat("clay", (0.50, 0.27, 0.15), 0.8)])
    lamp.location = (0.0, 0.0, 0.074); lamp.scale = (1.0, 0.75, 1.0)
    bm = bmesh.new(); lathe(bm, [(0.0, 0.0), (0.035, 0.0), (0.03, 0.072), (0.0, 0.076)], seg=16)
    stand = obj_from(bm, "stand", [mat("clay2", (0.42, 0.24, 0.14), 0.85)]); stand.location = (0.0, 0.0, 0.0)
    f = flame(0.058, 0.0, 0.092, look, h=0.036)
    hull.rotation_euler = (0, 0, math.radians(15))
    return [hull, rim, lamp, stand, f]


# ---------------------------------------------------------------- Alexandria: a glass lamp bowl
def build_glasslamp(look):
    """a bowl of the blue-green glass Alexandria's glassmakers blew, floating, oil in it and a wick in a little floating
    holder, its flame lit"""
    bm = bmesh.new()
    lathe(bm, [(0.0, -0.010), (0.050, -0.010), (0.075, 0.004), (0.085, 0.022), (0.088, 0.034), (0.085, 0.035),
               (0.082, 0.023), (0.071, 0.006), (0.048, -0.006), (0.0, -0.006)], seg=56,
          jit=lambda k, i: 1.0 + 0.010 * math.sin(k * 0.9 + 2.0 * i))
    g = bpy.data.materials.new("glass"); g.use_nodes = True; b = g.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.55, 0.82, 0.74, 1); b.inputs["Roughness"].default_value = 0.04
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.50
    bowl = obj_from(bm, "bowl", [g])
    bm = bmesh.new(); lathe(bm, [(0.0, 0.016), (0.074, 0.016), (0.0, 0.0165)], seg=48)
    o = bpy.data.materials.new("oil"); o.use_nodes = True; b = o.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.80, 0.42, 1); b.inputs["Roughness"].default_value = 0.08
    b.inputs["Transmission Weight"].default_value = 0.85; b.inputs["IOR"].default_value = 1.47
    oil = obj_from(bm, "oil", [o])
    bm = bmesh.new(); lathe(bm, [(0.0, 0.0), (0.014, 0.0), (0.014, 0.004), (0.004, 0.006), (0.002, 0.014), (0.0, 0.016)], seg=16)
    wick = obj_from(bm, "wick", [mat("bronze", (0.42, 0.28, 0.12), 0.35, **{"Metallic": 1.0})]); wick.location = (0, 0, 0.016)
    f = flame(0.0, 0.0, 0.031, look, h=0.034)
    return [bowl, oil, wick, f]


# ---------------------------------------------------------------- Thebes: the blue lotus
def build_bluelotus(look):
    """the blue water lily of the Nile (Nymphaea caerulea), sacred in old Egypt: round pads, and a flower of narrow pointed
    petals, sky blue paling to white at their base about a golden heart, open by day; by night closed into a slender bud, as
    it closes"""
    open_ = look == "day"
    bm = bmesh.new()
    pad(bm, 0.11, 0.20, 0.3, 0.0, 0.0, 3, mi=0, rim_mi=0)
    pad(bm, 0.075, 0.22, 2.4, 0.15, 0.10, 5, mi=0, rim_mi=0)
    pad(bm, 0.06, 0.25, 4.2, -0.14, 0.09, 9, mi=0, rim_mi=0)
    pm = mat("lotus_pad", (0.07, 0.17, 0.06), 0.35)
    pads = obj_from(bm, "pads", [pm])
    bm = bmesh.new()
    n = 16
    for ring in range(2):
        for k in range(n // 2 if ring else n):
            az = 2 * math.pi * (k + 0.5 * ring) / (n // 2 if ring else n)
            if open_:
                petal(bm, 0.080 - 0.010 * ring, 0.017, 0.85 - 0.25 * ring, 0.05, 0.30, az, 0.012, 0.045 + 0.008 * ring, 1)
            else:
                petal(bm, 0.068 - 0.006 * ring, 0.015, 1.45 - 0.05 * ring, 0.0, 0.55, az, 0.007, 0.045, 1)
    fm = bpy.data.materials.new("blue"); fm.use_nodes = True; nt = fm.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.45; b.inputs["Subsurface Weight"].default_value = 0.2
    geo = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Position"], sp.inputs[0])
    rr = N.new("ShaderNodeVectorMath"); rr.operation = 'LENGTH'; Lk.new(geo.outputs["Position"], rr.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.03; ramp.color_ramp.elements[0].color = (0.85, 0.88, 0.95, 1)
    ramp.color_ramp.elements[1].position = 0.065; ramp.color_ramp.elements[1].color = (0.30, 0.45, 0.86, 1)
    Lk.new(rr.outputs["Value"], ramp.inputs["Fac"]); Lk.new(ramp.outputs["Color"], b.inputs["Base Color"])
    tr = N.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = (0.40, 0.55, 0.95, 1)
    mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.25; Lk.new(b.outputs[0], mx.inputs[1]); Lk.new(tr.outputs[0], mx.inputs[2])
    Lk.new(mx.outputs[0], N["Material Output"].inputs[0])
    flower_o = obj_from(bm, "lotus", [mat("stem", (0.1, 0.2, 0.08), 0.5), fm])
    flower_o.location = (0.01, -0.01, 0.0)
    out = [pads, flower_o]
    if open_:
        bm = bmesh.new(); lathe(bm, [(0.0, 0.045), (0.016, 0.045), (0.013, 0.064), (0.0, 0.065)], seg=20,
                                jit=lambda k, i: 1.0 + 0.25 * (k % 2) * (i == 2))
        out.append(obj_from(bm, "heart", [mat("gold", (0.95, 0.70, 0.12), 0.5)]))
        out[-1].location = (0.01, -0.01, 0.0)
    return out


# ---------------------------------------------------------------- Tenochtitlan: a raft of marigolds
def build_marigolds(look):
    """a little raft of tied reeds from the lake, heaped with the orange marigolds (cempasuchil) of the Valley of Mexico"""
    bm = bmesh.new()
    for i in range(9):
        y = (i - 4) * 0.017
        pts = [Vector((-0.12 + 0.24 * t, y, 0.004 + 0.003 * math.sin(math.pi * t))) for t in [j / 12 for j in range(13)]]
        tube(bm, pts, 0.0085, seg=8)
    for x in (-0.075, 0.075):
        pts = [Vector((x, -0.080 + 0.16 * t, 0.009 + 0.010 * math.sin(math.pi * t))) for t in [j / 16 for j in range(17)]]
        tube(bm, pts, 0.0022, seg=6, mi=1)
    tm = bpy.data.materials.new("tule"); tm.use_nodes = True; nt_ = tm.node_tree
    bt = nt_.nodes["Principled BSDF"]; bt.inputs["Roughness"].default_value = 0.75
    wvt = nt_.nodes.new("ShaderNodeTexWave"); wvt.wave_type = 'BANDS'; wvt.bands_direction = 'Y'; wvt.inputs["Scale"].default_value = 160.0
    wvt.inputs["Distortion"].default_value = 2.0; tct = nt_.nodes.new("ShaderNodeTexCoord"); nt_.links.new(tct.outputs["Object"], wvt.inputs["Vector"])
    rpt = nt_.nodes.new("ShaderNodeValToRGB"); rpt.color_ramp.elements[0].color = (0.22, 0.17, 0.08, 1); rpt.color_ramp.elements[1].color = (0.40, 0.32, 0.15, 1)
    nt_.links.new(wvt.outputs["Fac"], rpt.inputs["Fac"]); nt_.links.new(rpt.outputs["Color"], bt.inputs["Base Color"])
    raft = obj_from(bm, "raft", [tm, mat("cord", (0.30, 0.22, 0.12), 0.8)])
    rnd = random.Random(11)
    out = [raft]
    om = bpy.data.materials.new("marigold"); om.use_nodes = True; nt = om.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.55; b.inputs["Subsurface Weight"].default_value = 0.15
    nz = noise_tex(nt, 90.0, 4.0, 0.7); ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.92, 0.26, 0.0, 1); ramp.color_ramp.elements[1].color = (1.0, 0.52, 0.0, 1)
    Lk.new(nz.outputs["Fac"], ramp.inputs["Fac"]); Lk.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.inputs["Distance"].default_value = 0.003
    Lk.new(nz.outputs["Fac"], bump.inputs["Height"]); Lk.new(bump.outputs["Normal"], b.inputs["Normal"])
    for j in range(34):
        x, y = rnd.uniform(-0.10, 0.10), rnd.uniform(-0.06, 0.06)
        r = rnd.uniform(0.016, 0.023)
        z = 0.012 + 0.016 * max(0.0, 1 - (abs(x) / 0.11) ** 2 - (abs(y) / 0.07) ** 2)
        bm = bmesh.new()
        # a marigold's head: rings of short, ruffled petals, the outer ones lying out, the inner ones standing up and curling
        for ring, (npet, L_, W_, rise, cup) in enumerate(((13, 1.00, 0.62, 0.15, 0.55), (11, 0.82, 0.58, 0.55, 0.70), (9, 0.62, 0.55, 1.00, 0.85),
                                                          (7, 0.42, 0.50, 1.35, 0.95))):
            for k in range(npet):
                az = 2 * math.pi * (k + 0.37 * ring) / npet + rnd.uniform(-0.15, 0.15)
                petal(bm, r * L_, r * W_, rise + rnd.uniform(-0.1, 0.1), 0.35, cup, az, r * 0.10, r * 0.05 * ring, 0, nu=8, nv=5)
        o = obj_from(bm, "mg%d" % j, [om]); o.location = (x, y, z); out.append(o)
    return out


# ---------------------------------------------------------------- the Minoan town: a painted clay bowl with a flame
def build_minoan(look):
    """a light clay bowl of Crete, painted in the sea style with a dark octopus whose arms coil round it, floating, a small
    flame burning in its oil"""
    bm = bmesh.new()
    lathe(bm, [(0.0, -0.008), (0.032, -0.008), (0.054, 0.004), (0.066, 0.020), (0.070, 0.034), (0.067, 0.036),
               (0.063, 0.022), (0.051, 0.007), (0.030, -0.003), (0.0, -0.003)], seg=64)
    import numpy as _np
    W_, H_ = 1024, 256
    yy, xx = _np.mgrid[0:H_, 0:W_].astype(_np.float32)
    paint = _np.zeros((H_, W_), _np.float32)
    for c0 in (0.25, 0.75):                                  # two octopuses, one each side
        cx, cy = c0 * W_, 0.70 * H_
        paint = _np.maximum(paint, (((xx - cx) / 46.0) ** 2 + ((yy - cy) / 58.0) ** 2 < 1.0).astype(_np.float32))
        for a in range(8):                                   # its arms, each a curl tapering toward its tip
            th0 = math.pi * (0.15 + 0.7 * a / 7.0)
            for t in _np.linspace(0, 1, 260):
                r = 30 + 150 * t
                th = th0 + (2.6 * t * t) * (1 if a % 2 else -1)
                px, py = cx + r * math.cos(th) * (1.0 if a < 4 else -1.0) * 1.0, cy + r * math.sin(th) * 0.55 - 18 * t
                w = 15.0 * (1 - t) + 2.5
                m_ = ((xx - px % W_) ** 2 + (yy - py) ** 2) < w * w
                paint[m_] = 1.0
    img = bpy.data.images.new("octopus", W_, H_)
    buf = _np.zeros((H_, W_, 4), _np.float32); buf[..., 3] = 1.0; buf[..., 0] = paint
    img.pixels.foreach_set(buf.reshape(-1))
    cm = bpy.data.materials.new("painted_clay"); cm.use_nodes = True; nt = cm.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.62
    geo = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Position"], sp.inputs[0])
    at = N.new("ShaderNodeMath"); at.operation = 'ARCTAN2'; Lk.new(sp.outputs["Y"], at.inputs[0]); Lk.new(sp.outputs["X"], at.inputs[1])
    uu = N.new("ShaderNodeMath"); uu.operation = 'MULTIPLY_ADD'; Lk.new(at.outputs[0], uu.inputs[0]); uu.inputs[1].default_value = 1 / (2 * math.pi); uu.inputs[2].default_value = 0.5
    vv = N.new("ShaderNodeMapRange"); vv.inputs["From Min"].default_value = -0.008; vv.inputs["From Max"].default_value = 0.036
    Lk.new(sp.outputs["Z"], vv.inputs["Value"])
    cc = N.new("ShaderNodeCombineXYZ"); Lk.new(uu.outputs[0], cc.inputs["X"]); Lk.new(vv.outputs["Result"], cc.inputs["Y"])
    ti = N.new("ShaderNodeTexImage"); ti.image = img; ti.interpolation = 'Linear'; Lk.new(cc.outputs[0], ti.inputs["Vector"])
    sr = N.new("ShaderNodeSeparateColor"); Lk.new(ti.outputs["Color"], sr.inputs[0])
    out_side = N.new("ShaderNodeMath"); out_side.operation = 'GREATER_THAN'          # painted outside only
    rr = N.new("ShaderNodeVectorMath"); rr.operation = 'DOT_PRODUCT'; Lk.new(geo.outputs["Normal"], rr.inputs[0]); Lk.new(geo.outputs["Position"], rr.inputs[1])
    Lk.new(rr.outputs["Value"], out_side.inputs[0]); out_side.inputs[1].default_value = 0.0
    pm_ = N.new("ShaderNodeMath"); pm_.operation = 'MULTIPLY'; Lk.new(sr.outputs[0], pm_.inputs[0]); Lk.new(out_side.outputs[0], pm_.inputs[1])
    mixc = N.new("ShaderNodeMix"); mixc.data_type = 'RGBA'; mixc.inputs["A"].default_value = (0.74, 0.56, 0.36, 1)
    mixc.inputs["B"].default_value = (0.16, 0.07, 0.04, 1); Lk.new(pm_.outputs[0], mixc.inputs["Factor"]); Lk.new(mixc.outputs["Result"], b.inputs["Base Color"])
    bowl = obj_from(bm, "bowl", [cm])
    bm = bmesh.new(); lathe(bm, [(0.0, 0.016), (0.060, 0.016), (0.0, 0.0165)], seg=48)
    oil = obj_from(bm, "oil", [mat("oil2", (0.35, 0.24, 0.08), 0.1)])
    f = flame(0.0, 0.0, 0.024, look, h=0.032)
    return [bowl, oil, f]


# ---------------------------------------------------------------- Angkor: a banana-leaf float with a lotus bud and a candle
def build_lotusfloat(look):
    """a float folded of banana leaf, as offerings are set on the water at festivals there: a round raft of trunk, a ring of
    pointed folds of green leaf about its edge, and in its middle a lotus bud, pink, with a small candle and three sticks of
    incense, the candle lit"""
    bm = bmesh.new()
    lathe(bm, [(0.0, -0.010), (0.10, -0.010), (0.105, 0.012), (0.0, 0.012)], seg=40)
    base = obj_from(bm, "trunk", [mat("trunk", (0.55, 0.60, 0.40), 0.7)])
    bm = bmesh.new()
    n = 12
    for tier in range(2):
        for k in range(n):
            az = 2 * math.pi * (k + 0.5 * tier) / n
            r0 = 0.095 - 0.022 * tier
            c, s_ = math.cos(az), math.sin(az)
            h = 0.050 + 0.014 * tier
            w = 0.028
            pts = [Vector((r0 * c - w * s_, r0 * s_ + w * c, 0.008)), Vector((r0 * c + w * s_, r0 * s_ - w * c, 0.008)),
                   Vector(((r0 + 0.010) * c, (r0 + 0.010) * s_, h))]
            mid = Vector(((r0 + 0.012) * c, (r0 + 0.012) * s_, 0.010))
            # a fold: two curved leaves of leaf meeting along its ridge, in rows of points
            nr_ = 8
            rows_ = []
            for q_ in range(nr_ + 1):
                u_ = q_ / nr_
                tip = pts[2]
                ridge = mid.lerp(tip, u_) + Vector((c, s_, 0)) * 0.006 * math.sin(math.pi * u_)
                la_ = pts[0].lerp(tip, u_); lb_ = pts[1].lerp(tip, u_)
                rows_.append((bm.verts.new(la_), bm.verts.new(ridge), bm.verts.new(lb_)))
            for q_ in range(nr_):
                (a0, r0_, b0), (a1, r1_, b1) = rows_[q_], rows_[q_ + 1]
                bm.faces.new((a0, r0_, r1_, a1)); bm.faces.new((r0_, b0, b1, r1_))
    folds = obj_from(bm, "folds", [mat("banana", (0.08, 0.30, 0.06), 0.45, **{"Subsurface Weight": 0.1})], smooth=True)
    bm = bmesh.new()
    for k in range(10):
        az = 2 * math.pi * k / 10
        petal(bm, 0.050, 0.020, 1.50, 0.0, 0.55, az, 0.006, 0.012, 0)
    bm2 = bmesh.new()
    bud = obj_from(bm, "bud", [mat("lotus_pink", (0.88, 0.42, 0.52), 0.45, **{"Subsurface Weight": 0.25})])
    bud.location = (0.015, -0.010, 0.0)
    bm = bmesh.new(); lathe(bm, [(0.0, 0.010), (0.007, 0.010), (0.007, 0.088), (0.0, 0.089)], seg=14)
    candle = obj_from(bm, "candle", [mat("wax", (0.92, 0.88, 0.78), 0.4, **{"Subsurface Weight": 0.4})]); candle.location = (-0.030, -0.020, 0.0)
    out = [base, folds, bud, candle, flame(-0.030, -0.020, 0.092, look, h=0.028)]
    bm = bmesh.new()
    for k, (dx, dy) in enumerate(((0.035, 0.035), (0.045, 0.028), (0.040, 0.044))):
        tube(bm, [Vector((dx, dy, 0.010)), Vector((dx + 0.004 * k, dy - 0.002, 0.095))], 0.0016, seg=5)
    out.append(obj_from(bm, "incense", [mat("incense", (0.32, 0.12, 0.06), 0.8)]))
    return out


# ---------------------------------------------------------------- La Citadelle: a painted Haitian boat with a lantern
def hull_loft(L, B, D, n=24, m=12, bow=0.18, stern=0.70, sheer=0.25):
    """a small wooden hull: for each station along it a section like a U, narrowing to a point at the bow and to a transom at
    the stern; its gunwale rising toward both ends. Returns the bmesh and the gunwale's points"""
    bm = bmesh.new(); rows = []; gun = []
    for i in range(n + 1):
        t = i / n
        x = -L / 2 + L * t
        bw = B / 2 * (math.sin(math.pi * min(1.0, t / 0.5) * 0.5) ** 0.6 if t < 0.5 else
                      (stern + (1 - stern) * math.cos(math.pi * (t - 0.5)) ** 1.2) if t < 0.999 else stern)
        if t < bow:
            bw *= (t / bow) ** 0.8
        top = D * (1.0 + sheer * (2 * t - 1) ** 2)
        row = []
        for j in range(m + 1):
            a = math.pi * j / m
            y = -math.cos(a) * bw
            z = top - math.sin(a) * D * (0.9 if t > 0.05 else 0.6)
            row.append(bm.verts.new((x, y, z - D * 0.45)))
        rows.append(row); gun.append((Vector((x, -bw, top - D * 0.45)), Vector((x, bw, top - D * 0.45))))
    for i in range(n):
        for j in range(m):
            bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    bm.faces.new(rows[-1][::-1])
    return bm, gun


def build_kannot(look):
    """a small wooden boat of the northern coast's fishermen, painted bright: blue below, a red band and a yellow line at
    the gunwale; a post at the stern holds a lantern of tin and glass, lit"""
    bm, gun = hull_loft(0.40, 0.14, 0.060)
    pm = bpy.data.materials.new("paint"); pm.use_nodes = True; nt = pm.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.42
    geo = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Position"], sp.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.02, 0.17, 0.52, 1)
    cr.elements[1].position = 0.70; cr.elements[1].color = (0.70, 0.06, 0.05, 1)
    e = cr.elements.new(0.86); e.color = (0.95, 0.72, 0.08, 1)
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.03; mr.inputs["From Max"].default_value = 0.040
    Lk.new(sp.outputs["Z"], mr.inputs["Value"]); Lk.new(mr.outputs["Result"], ramp.inputs["Fac"]); Lk.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nz = noise_tex(nt, 240.0, 5.0, 0.6); bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.12
    Lk.new(nz.outputs["Fac"], bump.inputs["Height"]); Lk.new(bump.outputs["Normal"], b.inputs["Normal"])
    hull = obj_from(bm, "kannot", [pm])
    so = hull.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.004
    bm = bmesh.new()
    tube(bm, [Vector((0.15, 0.0, 0.01)), Vector((0.15, 0.0, 0.17))], 0.004, seg=8)
    post = obj_from(bm, "post", [mat("wood", (0.30, 0.20, 0.11), 0.8)])
    bm = bmesh.new()
    lathe(bm, [(0.0, 0.0), (0.016, 0.0), (0.018, 0.004), (0.018, 0.034), (0.012, 0.040), (0.004, 0.046), (0.0, 0.047)], seg=8)
    gl = bpy.data.materials.new("lglass"); gl.use_nodes = True; b = gl.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.92, 0.85, 1); b.inputs["Roughness"].default_value = 0.15
    b.inputs["Transmission Weight"].default_value = 0.9
    lan = obj_from(bm, "lantern", [gl]); lan.location = (0.15, 0.0, 0.17)
    lan.location = (0.15, 0.0, 0.17)
    spin([hull, post, lan], -20)
    fx, fy = rz(0.15, 0.0, -20)
    return [hull, post, lan, flame(fx, fy, 0.181, look, h=0.020)]


# ---------------------------------------------------------------- Velaris: an orb of starlight
def build_starorb(look):
    """a ball of clear glass, riding high on the water, a soft silver light in its heart and a few small sparks of light about
    it inside, as if it held a little of the night's starlight"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=0.080)
    for v in bm.verts:
        v.co.z += 0.050
    g = bpy.data.materials.new("orb"); g.use_nodes = True; b = g.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.94, 1.0, 1); b.inputs["Roughness"].default_value = 0.02
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.45
    orb = obj_from(bm, "orb", [g])
    em = bpy.data.materials.new("starlight"); em.use_nodes = True; nt = em.node_tree; N, Lk = nt.nodes, nt.links
    N.clear(); e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (0.78, 0.84, 1.0, 1)
    e.inputs["Strength"].default_value = 5.0 if look == "day" else 14.0
    o_ = N.new("ShaderNodeOutputMaterial"); Lk.new(e.outputs[0], o_.inputs[0])
    em.node_tree.nodes["Emission"].inputs["Strength"].default_value = 4.0 if look == "day" else 9.0
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.006)
    for v in bm.verts:
        v.co.z += 0.050
    core = obj_from(bm, "core", [em])
    hm = bpy.data.materials.new("glowmist"); hm.use_nodes = True; nt = hm.node_tree; N, Lk = nt.nodes, nt.links
    N.clear()
    geo = N.new("ShaderNodeNewGeometry"); dv = N.new("ShaderNodeVectorMath"); dv.operation = 'DISTANCE'
    Lk.new(geo.outputs["Position"], dv.inputs[0]); dv.inputs[1].default_value = (0.0, 0.0, 0.050)
    fall = N.new("ShaderNodeMapRange"); fall.inputs["From Min"].default_value = 0.0; fall.inputs["From Max"].default_value = 0.066
    fall.inputs["To Min"].default_value = 1.0; fall.inputs["To Max"].default_value = 0.0; Lk.new(dv.outputs["Value"], fall.inputs["Value"])
    pw = N.new("ShaderNodeMath"); pw.operation = 'POWER'; Lk.new(fall.outputs["Result"], pw.inputs[0]); pw.inputs[1].default_value = 3.0
    st = N.new("ShaderNodeMath"); st.operation = 'MULTIPLY'; Lk.new(pw.outputs[0], st.inputs[0]); st.inputs[1].default_value = 14.0 if look == "day" else 30.0
    ve = N.new("ShaderNodeEmission"); ve.inputs["Color"].default_value = (0.72, 0.80, 1.0, 1); Lk.new(st.outputs[0], ve.inputs["Strength"])
    o3 = N.new("ShaderNodeOutputMaterial"); Lk.new(ve.outputs[0], o3.inputs["Volume"])
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.070)
    for v in bm.verts:
        v.co.z += 0.050
    halo = obj_from(bm, "glowmist", [hm])
    rnd = random.Random(5)
    out = [orb, core, halo]
    for k in range(18):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * rnd.uniform(0.03, 0.065)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.0014)
        sp_ = obj_from(bm, "spark%d" % k, [em]); sp_.location = (d.x, d.y, d.z + 0.050); out.append(sp_)
    ld = bpy.data.lights.new("orb_l", 'POINT'); ld.energy = 1.2 if look == "day" else 2.4; ld.color = (0.78, 0.84, 1.0)
    lo = bpy.data.objects.new("orb_l", ld); bpy.context.scene.collection.objects.link(lo); lo.location = (0, 0, 0.050)
    return out


# ---------------------------------------------------------------- the elven valley: a willow-leaf boat with a white light
def build_leafboat(look):
    """a slender boat in the shape of a willow leaf, of pale silvered wood, its two ends rising and its prow curled; at the
    prow a small lamp of clear crystal, its light white"""
    bm, gun = hull_loft(0.46, 0.13, 0.055, n=28, m=10, bow=0.42, stern=0.06, sheer=0.75)
    wm = bpy.data.materials.new("silverwood"); wm.use_nodes = True; nt = wm.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.40
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs["Scale"].default_value = 60.0; wv.inputs["Distortion"].default_value = 3.0; Lk.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.56, 0.56, 0.52, 1); ramp.color_ramp.elements[1].color = (0.74, 0.74, 0.69, 1)
    Lk.new(wv.outputs["Fac"], ramp.inputs["Fac"]); Lk.new(ramp.outputs["Color"], b.inputs["Base Color"])
    hull = obj_from(bm, "leafboat", [wm])
    so = hull.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003
    bm = bmesh.new()
    pts = [Vector((-0.23 - 0.02 * math.sin(a), 0.0, 0.035 + 0.03 * (1 - math.cos(a)))) for a in [k * 0.25 for k in range(13)]]
    tube(bm, pts, 0.004, seg=8)
    curl = obj_from(bm, "curl", [wm])
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.010)
    lm = bpy.data.materials.new("crystal"); lm.use_nodes = True; nt = lm.node_tree; N, Lk = nt.nodes, nt.links
    N.clear(); e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (0.90, 0.95, 1.0, 1)
    e.inputs["Strength"].default_value = 6.0 if look == "day" else 14.0
    o_ = N.new("ShaderNodeOutputMaterial"); Lk.new(e.outputs[0], o_.inputs[0])
    lamp = obj_from(bm, "crystal", [lm]); lamp.location = (-0.185, 0.0, 0.105)
    bm = bmesh.new(); tube(bm, [Vector((-0.185, 0.0, 0.030)), Vector((-0.185, 0.0, 0.096))], 0.0025, seg=6)
    rod = obj_from(bm, "rod", [wm])
    spin([hull, curl, lamp, rod], 18)
    lx, ly = rz(-0.185, 0.0, 18)
    ld = bpy.data.lights.new("elf_l", 'POINT'); ld.energy = 0.6 if look == "day" else 1.2; ld.color = (0.9, 0.95, 1.0)
    lo = bpy.data.objects.new("elf_l", ld); bpy.context.scene.collection.objects.link(lo); lo.location = (lx, ly, 0.107)
    return [hull, curl, lamp, rod]


# ---------------------------------------------------------------- Numenor: a little white-sailed ship
def build_ship(look):
    """a model of the harbour's tall ships, as a child would set one on the water: a white hull with a band of blue, a mast,
    a square sail of white cloth filled by the wind, and a lantern at the stern, lit"""
    bm, gun = hull_loft(0.36, 0.11, 0.055, n=26, m=12, bow=0.30, stern=0.55, sheer=0.45)
    hm = bpy.data.materials.new("hullpaint"); hm.use_nodes = True; nt = hm.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.40
    geo = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Position"], sp.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.86, 0.86, 0.82, 1)
    cr.elements[1].position = 0.62; cr.elements[1].color = (0.06, 0.18, 0.45, 1)
    e = cr.elements.new(0.78); e.color = (0.86, 0.86, 0.82, 1)
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.03; mr.inputs["From Max"].default_value = 0.035
    Lk.new(sp.outputs["Z"], mr.inputs["Value"]); Lk.new(mr.outputs["Result"], ramp.inputs["Fac"]); Lk.new(ramp.outputs["Color"], b.inputs["Base Color"])
    hull = obj_from(bm, "ship", [hm])
    so = hull.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.004
    bm = bmesh.new()
    tube(bm, [Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.0, 0.34))], 0.0045, seg=8)
    tube(bm, [Vector((0.0, -0.085, 0.27)), Vector((0.0, 0.085, 0.27))], 0.003, seg=6)
    tube(bm, [Vector((0.0, -0.075, 0.08)), Vector((0.0, 0.075, 0.08))], 0.003, seg=6)
    spars = obj_from(bm, "spars", [mat("spar", (0.32, 0.22, 0.12), 0.7)])
    bm = bmesh.new(); nu, nv = 12, 10; V = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, v = i / nu, j / nv
            y = -0.080 + 0.160 * u; z = 0.085 + 0.180 * v
            x = 0.035 * math.sin(math.pi * u) * math.sin(math.pi * (0.15 + 0.85 * v))
            V[(i, j)] = bm.verts.new((x, y, z))
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((V[(i, j)], V[(i + 1, j)], V[(i + 1, j + 1)], V[(i, j + 1)]))
    cl = bpy.data.materials.new("sailcloth"); cl.use_nodes = True; nt = cl.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.90, 0.88, 0.82, 1); b.inputs["Roughness"].default_value = 0.8
    tr = N.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = (0.90, 0.86, 0.78, 1)
    mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.35; Lk.new(b.outputs[0], mx.inputs[1]); Lk.new(tr.outputs[0], mx.inputs[2])
    Lk.new(mx.outputs[0], N["Material Output"].inputs[0])
    sail = obj_from(bm, "sail", [cl])
    sails = [sail]
    bm = bmesh.new()
    lathe(bm, [(0.0, 0.0), (0.011, 0.0), (0.012, 0.022), (0.006, 0.028), (0.0, 0.031)], seg=8)
    gl = bpy.data.materials.new("lglass2"); gl.use_nodes = True; b = gl.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.92, 0.85, 1); b.inputs["Transmission Weight"].default_value = 0.9; b.inputs["Roughness"].default_value = 0.15
    lan = obj_from(bm, "lantern", [gl]); lan.location = (0.16, 0.0, 0.060)
    out = [hull, spars] + sails + [lan]
    spin(out, -58)
    fx, fy = rz(0.16, 0.0, -58)
    return out + [flame(fx, fy, 0.066, look, h=0.016)]


BUILD = {"lily": build_lily, "float": build_float, "boat": build_boat, "quffa": build_quffa, "glasslamp": build_glasslamp,
         "bluelotus": build_bluelotus, "marigolds": build_marigolds, "minoan": build_minoan, "lotusfloat": build_lotusfloat,
         "kannot": build_kannot, "starorb": build_starorb, "leafboat": build_leafboat, "ship": build_ship}
for oid in WHICH:
    meta = {"slab": SLAB[oid]}
    for look in ("day", "night"):
        for below in (False, True):
            reset(); objs = BUILD[oid](look); pts = []
            for o in objs:
                bake(o)
            for o in objs:
                pts += waterline(o)
                cut(o, -SLAB[oid])
            world(look == "day"); sun(look == "day")
            co, info = camera(objs, below)
            sc = bpy.context.scene
            info["wl"] = profile(sc, co, pts, below)
            if below:
                sc.render.resolution_x //= 2; sc.render.resolution_y //= 2
                info["px"], info["py"] = sc.render.resolution_x, sc.render.resolution_y
                info["ay"] = 1 - info["ay"]                                           # the picture is turned over
            path = os.path.join(OUT, "%s_%s%s.png" % (oid, look, "_r" if below else ""))
            sc.render.filepath = path; bpy.ops.render.render(write_still=True)
            meta[look + ("_r" if below else "")] = info
            print("rendered", path, {k: v for k, v in info.items() if k != "wl"}, "waterline points", len(pts), flush=True)
    json.dump(meta, open(os.path.join(OUT, oid + ".json"), "w"), indent=1)
print("done", flush=True)
