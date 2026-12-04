"""The Quiet Screen's landscapes, made as real 3D models in Blender (5.3) and lit by its path tracer (Cycles).

Each landscape is built by a script (land_city.py: the starlit city; land_elven.py: the elven valley), seen from the
Quiet Screen's own camera (0.42 m above the water, looking out across it), and rendered as a band of panorama: 90 degrees
across (45 each side of straight ahead) and from 0.75 degrees under the horizon to 10.5 over it, 2048 by 256 points, the
same angle for each point both ways. Four renders are made of it:
  moon   the land in the light of the moon and the sky (no lamps, no windows)
  warm   the light of the warm windows and lamps alone, with what it lights round it
  cool   the light of the cool (silver) lamps and windows alone
  depth  how far each point is (for the haze and the mist, drawn live)
and made into five channels, kept as one grey picture of five bands (land.jpg): the land's shade, the warm light, the cool
light, how much of each point is land (the rest is sky), and its distance. The Quiet Screen colours them live in each
app's own colours, makes the lights twinkle, lays mist in the valleys and shows them all in the moving water.

Directions: Blender's X is the screen's right, Y is straight ahead (away from the eye), Z is up. A bearing (az) is the
angle to the right of straight ahead; an elevation (el) the angle above the horizon. In the panorama, x = (az + 45 deg) /
90 deg and y (from the top) = (10.5 deg - el) / 11.25 deg.
"""
import bpy, math, os, sys, time
import numpy as np
import addon_utils

CAM_H = 0.42
AZ_MAX = math.radians(45.0)
EL_MIN = math.radians(-0.75)
EL_MAX = math.radians(10.5)
W, H = 2048, 256


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable('cycles', default_set=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    return sc


# ---------- soft noise, all at once over arrays ----------
class Noise:
    def __init__(self, seed):
        r = np.random.RandomState(seed)
        p = r.permutation(256)
        self.p = np.concatenate([p, p])
        self.g = r.rand(512)

    def value(self, x, y):
        xi = np.floor(x).astype(np.int64)
        yi = np.floor(y).astype(np.int64)
        xf = x - xi
        yf = y - yi
        u = xf * xf * (3 - 2 * xf)
        v = yf * yf * (3 - 2 * yf)
        p, g = self.p, self.g

        def h(i, j):
            return g[p[(p[i & 255] + j) & 255]]
        a = h(xi, yi)
        b = h(xi + 1, yi)
        c = h(xi, yi + 1)
        d = h(xi + 1, yi + 1)
        ab = a + (b - a) * u
        cd = c + (d - c) * u
        return ab + (cd - ab) * v

    def fbm(self, x, y, octaves=5, gain=0.5, lac=2.03):
        s = 0.0
        a = 1.0
        n = 0.0
        for i in range(octaves):
            s = s + a * self.value(x, y)
            n += a
            a *= gain
            x = x * lac + 31.7
            y = y * lac + 17.3
        return s / n

    def ridged(self, x, y, octaves=6, gain=0.52, lac=2.07):
        s = 0.0
        a = 1.0
        n = 0.0
        w = 1.0
        for i in range(octaves):
            r = 1.0 - np.abs(2.0 * self.value(x, y) - 1.0)
            r = r * r * w
            w = np.clip(r * 1.6, 0.0, 1.0)
            s = s + a * r
            n += a
            a *= gain
            x = x * lac + 11.1
            y = y * lac + 47.9
        return s / n


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---------- meshes from arrays ----------
def mesh_object(name, verts, faces, mat=None, face_attrs=None, corner_attrs=None, smooth_shade=False):
    """verts (n,3) float; faces: list of index arrays, or an (m,k) int array of equal-sized faces"""
    me = bpy.data.meshes.new(name)
    verts = np.asarray(verts, dtype=np.float32)
    if isinstance(faces, np.ndarray):
        sizes = np.full(len(faces), faces.shape[1], dtype=np.int32)
        flat = faces.reshape(-1).astype(np.int32)
    else:
        sizes = np.array([len(f) for f in faces], dtype=np.int32)
        flat = np.concatenate([np.asarray(f, dtype=np.int32) for f in faces]) if len(faces) else np.zeros(0, np.int32)
    starts = np.zeros(len(sizes), dtype=np.int32)
    if len(sizes):
        starts[1:] = np.cumsum(sizes)[:-1]
    me.vertices.add(len(verts))
    me.vertices.foreach_set('co', verts.reshape(-1))
    me.loops.add(len(flat))
    me.loops.foreach_set('vertex_index', flat)
    me.polygons.add(len(sizes))
    me.polygons.foreach_set('loop_start', starts)
    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    if smooth_shade:
        me.polygons.foreach_set('use_smooth', np.ones(len(sizes), dtype=bool))
    for k, (dt, arr) in (face_attrs or {}).items():
        a = me.attributes.new(k, dt, 'FACE')
        a.data.foreach_set('value', np.asarray(arr, dtype=np.float32).reshape(-1))
    for k, (dt, arr) in (corner_attrs or {}).items():
        a = me.attributes.new(k, dt, 'CORNER')
        a.data.foreach_set('vector' if dt == 'FLOAT2' else 'value', np.asarray(arr, dtype=np.float32).reshape(-1))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def grid_faces(nr, nc):
    i = np.arange(nr - 1)[:, None] * nc
    j = np.arange(nc - 1)[None, :]
    a = (i + j).reshape(-1)
    return np.stack([a, a + 1, a + nc + 1, a + nc], -1)


def polar_terrain(name, th0, th1, nth, r0, r1, nr, height, mat, rpow=1.0):
    th = np.linspace(th0, th1, nth)
    t = np.linspace(0.0, 1.0, nr) ** rpow
    r = r0 + (r1 - r0) * t
    TH, R = np.meshgrid(th, r)
    X = R * np.sin(TH)
    Y = R * np.cos(TH)
    Z = height(X, Y)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    return mesh_object(name, v, grid_faces(nr, nth), mat, smooth_shade=True)


# ---------- shader nodes, briefly ----------
class Nodes:
    def __init__(self, mat):
        self.nt = mat.node_tree
        for n in list(self.nt.nodes):
            self.nt.nodes.remove(n)
        self.out = self.nt.nodes.new('ShaderNodeOutputMaterial')

    def n(self, kind, *ins, **kw):
        node = self.nt.nodes.new(kind)
        for k, v in kw.items():
            if k.startswith('_'):
                continue
            setattr(node, k, v)
        for i, v in enumerate(ins):
            if v is None:
                continue
            s = node.inputs[i]
            if hasattr(v, 'is_output') or isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, s)
            else:
                s.default_value = v
        return node

    def math(self, op, a, b=None, c=None):
        node = self.nt.nodes.new('ShaderNodeMath')
        node.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, node.inputs[i])
            else:
                node.inputs[i].default_value = v
        return node.outputs[0]

    def vmath(self, op, a, b=None):
        node = self.nt.nodes.new('ShaderNodeVectorMath')
        node.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, node.inputs[i])
            else:
                node.inputs[i].default_value = v
        return node.outputs[0]

    def value(self, v, name):
        node = self.nt.nodes.new('ShaderNodeValue')
        node.outputs[0].default_value = v
        node.name = name
        node.label = name
        return node

    def link(self, a, b):
        self.nt.links.new(a, b)


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m


def diffuse_emit(name, colour, rough=0.85, emit_colour=None, emit=None):
    """a plain surface; with emit (a socket) it also gives light of emit_colour"""
    m = new_mat(name)
    N = Nodes(m)
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = colour
    b.inputs['Roughness'].default_value = rough
    if emit is None:
        N.link(b.outputs[0], N.out.inputs['Surface'])
    return m, N, b


# the switches for the four renders: every material that gives light multiplies it by FW (warm) or FC (cool)
SWITCHES = []


def switches(N):
    fw = N.value(1.0, 'FW')
    fc = N.value(1.0, 'FC')
    SWITCHES.append((fw, fc))
    return fw.outputs[0], fc.outputs[0]


def lamp_material(name, colour, strength, warm):
    m = new_mat(name)
    N = Nodes(m)
    fw, fc = switches(N)
    e = N.n('ShaderNodeEmission')
    e.inputs['Color'].default_value = colour
    N.link(N.math('MULTIPLY', fw if warm else fc, strength), e.inputs['Strength'])
    N.link(e.outputs[0], N.out.inputs['Surface'])
    return m


def setup_world(sc, colour, strength):
    w = bpy.data.worlds.new('night')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = [n for n in nt.nodes if n.type == 'BACKGROUND'][0]
    bg.inputs['Color'].default_value = colour
    bg.inputs['Strength'].default_value = strength
    return bg


def setup_camera(sc):
    cd = bpy.data.cameras.new('quiet')
    cd.type = 'PANO'
    cd.panorama_type = 'EQUIRECTANGULAR'
    cd.longitude_min = -AZ_MAX
    cd.longitude_max = AZ_MAX
    cd.latitude_min = EL_MIN
    cd.latitude_max = EL_MAX
    cd.clip_start = 0.5
    cd.clip_end = 60000.0
    cam = bpy.data.objects.new('quiet', cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = (0.0, 0.0, CAM_H)
    cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    return cam


def sun(sc, az_deg, el_deg, strength, colour=(0.75, 0.82, 1.0, 1.0), angle_deg=0.6):
    """a light far off, at bearing az_deg and elevation el_deg (where it shines from)"""
    ld = bpy.data.lights.new('moon', 'SUN')
    ld.energy = strength
    ld.color = colour[:3]
    ld.angle = math.radians(angle_deg)
    ob = bpy.data.objects.new('moon', ld)
    sc.collection.objects.link(ob)
    az = math.radians(az_deg)
    el = math.radians(el_deg)
    d = np.array([math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)])
    # a sun shines along its local -Z: point -Z away from d
    z = -d
    from mathutils import Vector
    ob.rotation_euler = Vector((-z[0], -z[1], -z[2])).to_track_quat('Z', 'Y').to_euler()
    return ld


def render_settings(sc, samples):
    r = sc.render
    r.resolution_x = W
    r.resolution_y = H
    r.resolution_percentage = 100
    r.film_transparent = True
    c = sc.cycles
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.max_bounces = 4
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transmission_bounces = 0
    c.volume_bounces = 0
    c.transparent_max_bounces = 4
    c.pixel_filter_type = 'BLACKMAN_HARRIS'
    c.filter_width = 1.5
    c.use_light_tree = True
    try:
        c.use_denoising = False
    except Exception:
        pass
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    s = r.image_settings
    s.file_format = 'OPEN_EXR'
    s.color_depth = '32'
    s.color_mode = 'RGBA'


def set_switches(fw, fc):
    for a, b in SWITCHES:
        a.outputs[0].default_value = fw
        b.outputs[0].default_value = fc


def render_to(sc, path):
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('  rendered', os.path.basename(path), '%.1f s' % (time.time() - t), flush=True)


def read_exr(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1]


def render_all(sc, out, samples, moon_light, world_bg, world_strength):
    """the four renders; returns the five channels as arrays (H, W)"""
    os.makedirs(out, exist_ok=True)
    render_settings(sc, samples)
    vl = sc.view_layers[0]
    # moon: the land in the moon's and the sky's light alone
    set_switches(0.0, 0.0)
    moon_light.energy = moon_light['on']
    world_bg.inputs['Strength'].default_value = world_strength
    render_to(sc, os.path.join(out, 'moon.exr'))
    # warm, then cool: the lamps alone
    moon_light.energy = 0.0
    world_bg.inputs['Strength'].default_value = 0.0
    set_switches(1.0, 0.0)
    render_to(sc, os.path.join(out, 'warm.exr'))
    set_switches(0.0, 1.0)
    render_to(sc, os.path.join(out, 'cool.exr'))
    # depth: every surface gives light equal to its distance (in km)
    dm = new_mat('depth')
    N = Nodes(dm)
    cdn = N.n('ShaderNodeCameraData')
    e = N.n('ShaderNodeEmission')
    N.link(N.math('DIVIDE', cdn.outputs['View Distance'], 1000.0), e.inputs['Strength'])
    e.inputs['Color'].default_value = (1, 1, 1, 1)
    N.link(e.outputs[0], N.out.inputs['Surface'])
    vl.material_override = dm
    sc.cycles.samples = max(8, samples // 4)
    render_to(sc, os.path.join(out, 'depth.exr'))
    vl.material_override = None
    mo = read_exr(os.path.join(out, 'moon.exr'))
    wa = read_exr(os.path.join(out, 'warm.exr'))
    co = read_exr(os.path.join(out, 'cool.exr'))
    de = read_exr(os.path.join(out, 'depth.exr'))
    lum = lambda a: 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    A = np.clip(mo[..., 3], 0.0, 1.0)
    D = np.where(de[..., 3] > 0.02, de[..., 0] / np.maximum(de[..., 3], 1e-4), 60.0)
    np.savez_compressed(os.path.join(out, 'channels.npz'), S=lum(mo), Gw=lum(wa), Gc=lum(co), A=A, D=D)
    return dict(S=lum(mo), Gw=lum(wa), Gc=lum(co), A=A, D=D)


# ---------- placing things on the land ----------
def bearing_dist(X, Y):
    return np.arctan2(X, Y), np.hypot(X, Y)


def box_faces(base, nverts=8):
    """the 5 faces of a box from 8 corners (no floor): b0..b3 bottom, t0..t3 top, counter-clockwise from above"""
    b = base
    return [[b + 0, b + 1, b + 5, b + 4], [b + 1, b + 2, b + 6, b + 5], [b + 2, b + 3, b + 7, b + 6], [b + 3, b + 0, b + 4, b + 7]]


class Builder:
    """gathers many small shapes into one mesh, with the facade coordinates (fac: along the wall, up the wall, in metres;
    roofs and other parts without windows have fac (-1,-1)) and a number for each building (bid, 0..1)"""
    def __init__(self):
        self.v = []
        self.f = []
        self.fac = []
        self.bid = []
        self.nv = 0

    def add(self, verts, faces, facs, bid):
        self.v.append(np.asarray(verts, dtype=np.float32))
        for k, fc in enumerate(faces):
            self.f.append([i + self.nv for i in fc])
            self.fac.append(facs[k] if facs is not None else [(-1.0, -1.0)] * len(fc))
            self.bid.append(bid)
        self.nv += len(verts)

    def obj(self, name, mat):
        if not self.v:
            return None
        V = np.concatenate(self.v)
        fac = np.array([uv for f in self.fac for uv in f], dtype=np.float32)
        return mesh_object(name, V, self.f, mat, face_attrs={'bid': ('FLOAT', np.array(self.bid))}, corner_attrs={'fac': ('FLOAT2', fac)})


def rot(x, y, c, s):
    return x * c - y * s, x * s + y * c


def house(B, cx, cy, z0, w, d, h, yaw, bid, roof='gable', roof_h=None, sink=4.0):
    """a building: centre (cx,cy), ground z0, width w (along its face), depth d, wall height h, turned by yaw (0: its face
    looks back at the eye, along -Y)"""
    c, s = math.cos(yaw), math.sin(yaw)
    hw, hd = w / 2.0, d / 2.0
    corners = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    zb, zt = z0 - sink, z0 + h
    verts = []
    for (x, y) in corners:
        X, Y = rot(x, y, c, s)
        verts.append((cx + X, cy + Y, zb))
    for (x, y) in corners:
        X, Y = rot(x, y, c, s)
        verts.append((cx + X, cy + Y, zt))
    faces = box_faces(0)
    lens = [w, d, w, d]
    facs = []
    for k in range(4):
        L = lens[k]
        facs.append([(0.0, -sink), (L, -sink), (L, h), (0.0, h)])
    rh = roof_h if roof_h is not None else min(w, d) * 0.42
    if roof == 'flat':
        faces.append([4, 5, 6, 7])
        facs.append([(-1, -1)] * 4)
    elif roof == 'gable':
        # ridge along the face (x), at the middle of the depth
        verts += [(cx + rot(-hw, 0, c, s)[0], cy + rot(-hw, 0, c, s)[1], zt + rh), (cx + rot(hw, 0, c, s)[0], cy + rot(hw, 0, c, s)[1], zt + rh)]
        faces += [[4, 5, 9, 8], [6, 7, 8, 9], [5, 6, 9], [7, 4, 8]]
        facs += [[(-1, -1)] * 4, [(-1, -1)] * 4, [(-1, -1)] * 3, [(-1, -1)] * 3]
    elif roof == 'hip' or roof == 'spire':
        top = (cx, cy, zt + (rh if roof == 'hip' else rh * 3.2))
        verts.append(top)
        faces += [[4, 5, 8], [5, 6, 8], [6, 7, 8], [7, 4, 8]]
        facs += [[(-1, -1)] * 3] * 4
    B.add(verts, faces, facs, bid)


def dome(B, cx, cy, z0, r, bid, seg=14, rings=6, stretch=1.0, spike=0.0):
    verts = []
    faces = []
    for i in range(rings + 1):
        a = (math.pi / 2) * i / rings
        for j in range(seg):
            t = 2 * math.pi * j / seg
            verts.append((cx + r * math.cos(a) * math.cos(t), cy + r * math.cos(a) * math.sin(t), z0 + r * math.sin(a) * stretch))
    for i in range(rings):
        for j in range(seg):
            a = i * seg + j
            b = i * seg + (j + 1) % seg
            faces.append([a, b, b + seg, a + seg])
    if spike > 0:
        top = len(verts)
        verts.append((cx, cy, z0 + r * stretch + spike))
        base = rings * seg
        for j in range(seg):
            faces.append([base + j, base + (j + 1) % seg, top])
    B.add(verts, faces, None, bid)


class Trees:
    """many firs gathered into one mesh: tiers of jagged cones on a short trunk"""
    def __init__(self):
        self.v = []
        self.f = []
        self.nv = 0

    def fir(self, x, y, z, h, r, tiers=2, seg=6, trunk=0.12):
        crown = h * (1.0 - trunk)
        zc = z + h * trunk
        for t in range(tiers):
            f0 = t / tiers
            f1 = (t + 1) / tiers
            zb = zc + crown * f0 * 0.72
            zt = z + h if t == tiers - 1 else zc + crown * (0.18 + f1 * 0.86)
            rb = r * (1.0 - f0 * 0.58)
            o = self.nv
            for j in range(seg):
                a = 2 * math.pi * (j + 0.5 * t) / seg
                self.v.append((x + rb * math.cos(a), y + rb * math.sin(a), zb))
            self.v.append((x, y, zt))
            for j in range(seg):
                self.f.append((o + j, o + (j + 1) % seg, o + seg))
            self.nv += seg + 1

    def broad(self, x, y, z, h, r, seg=7):
        """a tall broad tree: a trunk and a round crown (two cones back to back)"""
        o = self.nv
        zc = z + h * 0.62
        for j in range(seg):
            a = 2 * math.pi * j / seg
            self.v.append((x + r * math.cos(a), y + r * math.sin(a), zc))
        self.v += [(x, y, z + h), (x, y, z + h * 0.30)]
        for j in range(seg):
            self.f.append((o + j, o + (j + 1) % seg, o + seg))
            self.f.append((o + (j + 1) % seg, o + j, o + seg + 1))
        self.nv += seg + 2

    def obj(self, name, mat):
        if not self.v:
            return None
        return mesh_object(name, np.array(self.v, dtype=np.float32), np.array(self.f, dtype=np.int32), mat)


def mix_rgb(N, fac, a, b):
    """a colour from a to b by fac (a socket)"""
    m = N.nt.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    N.link(fac, m.inputs[0])
    ins = [s for s in m.inputs if s.type == 'RGBA']
    ins[0].default_value = a
    ins[1].default_value = b
    return [s for s in m.outputs if s.type == 'RGBA'][0]


def save_channels(ch, out_jpg, quality=90, smax=0.35, gk=0.9):
    """the five channels as one grey picture of five bands, each 2048 x 256: shade, warm, cool, land, distance"""
    from PIL import Image
    S = np.clip(ch['S'] / smax, 0.0, 1.0) ** (1 / 2.2)
    enc = lambda g: np.sqrt(np.maximum(g, 0.0) / (np.maximum(g, 0.0) + gk))
    Dn = np.clip(np.log(np.clip(ch['D'], 0.05, 20.0) / 0.05) / math.log(400.0), 0.0, 1.0)
    bands = [S, enc(ch['Gw']), enc(ch['Gc']), ch['A'], Dn]
    img = np.concatenate([np.round(np.clip(b, 0, 1) * 255).astype(np.uint8) for b in bands], 0)
    Image.fromarray(img, 'L').save(out_jpg, quality=quality, optimize=True, progressive=False)
    return os.path.getsize(out_jpg)
