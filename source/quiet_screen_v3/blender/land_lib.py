"""The Quiet Screen's landscapes, made as real 3D models in Blender (5.3) and lit by its path tracer (Cycles).

Each landscape is built by a script (land_city.py: the starlit city; land_ancient.py: the ancient cities, with the shapes
of land_kit.py; land_elven.py: the elven valley), seen from the
Quiet Screen's own camera (0.42 m above the water, looking out across it), and rendered as a band of panorama: 90 degrees
across (45 each side of straight ahead) and from 0.75 degrees under the horizon to 21.75 over it, 4096 by 1024 points,
the same angle for each point both ways. Four renders are made of it:
  moon   the land in the light of the moon and the sky (no lamps, no windows), cleaned of grain by Blender's denoiser
  glow   what the lamps light round them (walls, lanes, trees, arches), also cleaned of grain
  emit   the lamps and the lit windows themselves, as the eye sees them
  depth  how far each point is (for the haze and the mist, drawn live)
The lamps are real lights (point lights), so the walls and the lanes round them are lit as they would be; the bulbs the
eye sees are small bright shapes that light nothing themselves. A soft halo is then spread round each bright point, as
the night air and the eye spread it. All this is kept as two pictures: NAME_light.jpg (the lights, in colour) and
NAME_grey.jpg (three grey bands, one under another: the land's shade, how much of each point is land (the rest is sky),
and its distance), with NAME_meta.json (the scales they are stored in). The Quiet Screen colours the land live in each
app's own colours, makes the lights twinkle, lays haze by distance and shows them all in the moving water.

Directions: Blender's X is the screen's right, Y is straight ahead (away from the eye), Z is up. A bearing (az) is the
angle to the right of straight ahead; an elevation (el) the angle above the horizon. In the panorama, x = (az + 45 deg) /
90 deg and y (from the top) = (21.75 deg - el) / 22.5 deg.

For quick looks: LAND_RES=0.5 renders at half the size; LAND_CROP=x0,x1,y0,y1 (fractions, from the left and the top)
renders only that part.
"""
import bpy, math, os, sys, time, json
import numpy as np
import addon_utils

CAM_H = 0.42
AZ_MAX = math.radians(45.0)
EL_MIN = math.radians(-0.75)
EL_MAX = math.radians(21.75)
RES = float(os.environ.get('LAND_RES', '1.0'))
W, H = int(round(4096 * RES)), int(round(1024 * RES))
CROP = [float(v) for v in os.environ['LAND_CROP'].split(',')] if os.environ.get('LAND_CROP') else None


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
def mesh_object(name, verts, faces, mat=None, face_attrs=None, corner_attrs=None, smooth_shade=False, point_attrs=None):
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
    # Blender 4.1 and later make a new mesh's faces smooth unless told otherwise, which rounds the shading of every box
    # (a house looks like a pebble): so say which, always
    me.polygons.foreach_set('use_smooth', np.full(len(sizes), bool(smooth_shade), dtype=bool))
    for k, (dt, arr) in (face_attrs or {}).items():
        a = me.attributes.new(k, dt, 'FACE')
        key = {'FLOAT_COLOR': 'color', 'FLOAT_VECTOR': 'vector'}.get(dt, 'value')
        a.data.foreach_set(key, np.asarray(arr, dtype=np.float32).reshape(-1))
    for k, (dt, arr) in (point_attrs or {}).items():
        a = me.attributes.new(k, dt, 'POINT')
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


def polar_terrain(name, th0, th1, nth, r0, r1, nr, height, mat, rpow=1.0, attrs=None, ths=None, rs=None):
    """the land as a fan of points round the eye (closer together near it); attrs: {name: f(X, Y)} kept on each point;
    ths, rs: the bearings and the distances of the points, if given (in order), instead of th0 to th1 and r0 to r1"""
    th = np.linspace(th0, th1, nth) if ths is None else np.asarray(ths, np.float64)
    if rs is None:
        t = np.linspace(0.0, 1.0, nr) ** rpow
        r = r0 + (r1 - r0) * t
    else:
        r = np.asarray(rs, np.float64)
    nth, nr = len(th), len(r)
    TH, R = np.meshgrid(th, r)
    X = R * np.sin(TH)
    Y = R * np.cos(TH)
    Z = height(X, Y)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    pa = {k: ('FLOAT', f(X, Y).reshape(-1)) for k, f in (attrs or {}).items()}
    return mesh_object(name, v, grid_faces(nr, nth), mat, smooth_shade=True, point_attrs=pa)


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


def eye_only(N, strength):
    """a strength (socket) that only the eye sees: windows and lamps drawn as they look, lighting nothing round them
    (their light on the walls and lanes is drawn by the real lamps, in the glow render)"""
    lp = N.n('ShaderNodeLightPath')
    return N.math('MULTIPLY', strength, lp.outputs['Is Camera Ray'])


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
    ld['az'], ld['el'] = float(az_deg), float(el_deg)        # kept, for the sun by day (land_real: LAND_DAY)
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


def render_settings(sc):
    r = sc.render
    r.resolution_x = W
    r.resolution_y = H
    r.resolution_percentage = 100
    r.film_transparent = True
    if CROP:
        r.use_border = True
        r.use_crop_to_border = True
        r.border_min_x, r.border_max_x = CROP[0], CROP[1]
        r.border_min_y, r.border_max_y = 1.0 - CROP[3], 1.0 - CROP[2]
    c = sc.cycles
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.01
    c.max_bounces = 4
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transmission_bounces = 2
    c.volume_bounces = 0
    c.transparent_max_bounces = 6
    c.pixel_filter_type = 'BLACKMAN_HARRIS'
    c.filter_width = 1.5
    c.use_light_tree = True
    c.sample_clamp_indirect = 2.0
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'ACCURATE'
    c.denoising_quality = 'HIGH'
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


def render_to(sc, path, samples, denoise):
    sc.cycles.samples = samples
    sc.cycles.use_denoising = denoise
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('  rendered', os.path.basename(path), samples, 'samples', 'denoised' if denoise else '', '%.1f s' % (time.time() - t), flush=True)


def read_exr(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1]


class Lamps:
    """lamps and lanterns: each a real light (a point light, which lights the walls, the lanes and the trees round it)
    and a small bright bulb that the eye sees (and that lights nothing itself)"""
    def __init__(self):
        self.items = []
        self.data = {}

    def add(self, x, y, z, power, colour, bulb_r=0.22, bulb_e=60.0, soft=0.12):
        """power in Blender's watts (0: a bulb alone, which lights nothing); colour (r, g, b)"""
        self.items.append((float(x), float(y), float(z), float(power), tuple(colour[:3]), float(bulb_r), float(bulb_e), float(soft)))

    def build(self, sc):
        m = new_mat('bulb')
        fs = Nodes(m)
        try:
            m.cycles.emission_sampling = 'NONE'
        except Exception:
            pass
        fw, fc = switches(fs)
        col = fs.n('ShaderNodeAttribute', attribute_name='lc')
        stn = fs.n('ShaderNodeAttribute', attribute_name='le')
        lp = fs.n('ShaderNodeLightPath')
        e = fs.n('ShaderNodeEmission')
        fs.link(col.outputs['Color'], e.inputs['Color'])
        fs.link(fs.math('MULTIPLY', stn.outputs['Factor'], fw), e.inputs['Strength'])
        tr = fs.n('ShaderNodeBsdfTransparent')
        mix = fs.n('ShaderNodeMixShader')
        # to anything but the eye (and to the eye too, when the bulbs are off) the bulb is not there: no shadow, no light
        fs.link(fs.math('MULTIPLY', lp.outputs['Is Camera Ray'], fw), mix.inputs[0])
        fs.link(tr.outputs[0], mix.inputs[1])
        fs.link(e.outputs[0], mix.inputs[2])
        fs.link(mix.outputs[0], fs.out.inputs['Surface'])
        v, f, lc, le = [], [], [], []
        oct_v = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
        oct_f = ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))
        n_light = 0
        for (x, y, z, p, c, br, be, soft) in self.items:
            o = len(v)
            if br > 0 and be > 0:
                for (dx, dy, dz) in oct_v:
                    v.append((x + dx * br, y + dy * br, z + dz * br))
                for t in oct_f:
                    f.append([o + t[0], o + t[1], o + t[2]])
                    lc.append((c[0], c[1], c[2], 1.0))
                    le.append(be)
            if p > 0:
                key = (round(p, 1), tuple(round(q, 2) for q in c), round(soft, 2))
                ld = self.data.get(key)
                if ld is None:
                    ld = bpy.data.lights.new('lamp%d' % len(self.data), 'POINT')
                    ld.color = key[1]
                    ld.shadow_soft_size = key[2]
                    ld['on'] = key[0]
                    ld.energy = key[0]
                    self.data[key] = ld
                ob = bpy.data.objects.new('lamp', ld)
                ob.location = (x, y, z)
                try:
                    ob.visible_camera = False
                except Exception:
                    pass
                sc.collection.objects.link(ob)
                n_light += 1
        if f:
            mesh_object('bulbs', np.array(v, dtype=np.float32), np.array(f, dtype=np.int32), m,
                        face_attrs={'lc': ('FLOAT_COLOR', np.array(lc, dtype=np.float32)), 'le': ('FLOAT', np.array(le, dtype=np.float32))})
        print('  lamps: %d bulbs, %d lights in %d kinds' % (len(self.items), n_light, len(self.data)), flush=True)

    def set(self, on):
        for ld in self.data.values():
            ld.energy = ld['on'] if on else 0.0


def depth_material():
    dm = new_mat('depth')
    # not a light: otherwise the renderer would make every face of the scene a light to sample (slow in a large scene)
    try:
        dm.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    N = Nodes(dm)
    cdn = N.n('ShaderNodeCameraData')
    e = N.n('ShaderNodeEmission')
    N.link(N.math('DIVIDE', cdn.outputs['View Distance'], 1000.0), e.inputs['Strength'])
    e.inputs['Color'].default_value = (1, 1, 1, 1)
    N.link(e.outputs[0], N.out.inputs['Surface'])
    return dm


def render_all(sc, out, moon_light, world_bg, world_strength, lamps, spp=None):
    """the four renders; returns the channels: S (shade), A (land), D (distance, km), Lr, Lg, Lb (all the lamps' light:
    what they light, and themselves) and Er, Eg, Eb (the lamps and windows themselves, for their halos)"""
    spp = dict(dict(moon=64, glow=128, emit=24, depth=6), **(spp or {}))
    os.makedirs(out, exist_ok=True)
    render_settings(sc)
    vl = sc.view_layers[0]
    # 1: the moon and the sky alone
    set_switches(0.0, 0.0)
    lamps.set(False)
    moon_light.energy = moon_light['on']
    world_bg.inputs['Strength'].default_value = world_strength
    render_to(sc, os.path.join(out, 'moon.exr'), spp['moon'], True)
    # 2: what the lamps light
    moon_light.energy = 0.0
    world_bg.inputs['Strength'].default_value = 0.0
    lamps.set(True)
    render_to(sc, os.path.join(out, 'glow.exr'), spp['glow'], True)
    # 3: the lamps and the windows themselves, as the eye sees them (no light bounced: what the windows light is too
    # faint to matter, and would only sprinkle grain)
    lamps.set(False)
    set_switches(1.0, 1.0)
    mb = sc.cycles.max_bounces
    sc.cycles.max_bounces = 0
    render_to(sc, os.path.join(out, 'emit.exr'), spp['emit'], False)
    sc.cycles.max_bounces = mb
    # 4: how far
    set_switches(0.0, 0.0)
    vl.material_override = depth_material()
    render_to(sc, os.path.join(out, 'depth.exr'), spp['depth'], False)
    vl.material_override = None
    mo = read_exr(os.path.join(out, 'moon.exr'))
    gl = read_exr(os.path.join(out, 'glow.exr'))
    em = read_exr(os.path.join(out, 'emit.exr'))
    de = read_exr(os.path.join(out, 'depth.exr'))
    lum = lambda a: 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    A = np.clip(mo[..., 3], 0.0, 1.0)
    D = np.where(de[..., 3] > 0.02, de[..., 0] / np.maximum(de[..., 3], 1e-4), 60.0)
    ch = dict(S=np.maximum(lum(mo), 0.0), A=A, D=D,
              Gr=np.maximum(gl[..., 0], 0), Gg=np.maximum(gl[..., 1], 0), Gb=np.maximum(gl[..., 2], 0),
              Er=np.maximum(em[..., 0], 0), Eg=np.maximum(em[..., 1], 0), Eb=np.maximum(em[..., 2], 0))
    np.savez_compressed(os.path.join(out, 'channels.npz'), **ch)
    return ch


def halos(ch, glow=1.0, emit=1.0, air_km=28.0, rings=((1.1, 0.22), (3.5, 0.060), (12.0, 0.018), (44.0, 0.006))):
    """the lights as the night air and the eye see them: what the lamps light (times glow) and the lamps themselves
    (times emit), each far light a little dimmer (air_km: the distance at which a light is dimmed by 1/e), and round each
    bright point a soft halo, in rings of (width in points at 4096 across, strength). Returns (r, g, b)."""
    from scipy.ndimage import gaussian_filter
    scale = ch['A'].shape[1] / 4096.0
    att = np.exp(-np.minimum(ch['D'], 60.0) / air_km)
    att = np.where(ch['A'] > 0.02, att, 1.0)
    out = []
    for c in 'rgb':
        G = ch['G' + c] * att * glow
        E = ch['E' + c] * att * emit
        b = np.zeros_like(G)
        for (sg, k) in rings:
            b += k * gaussian_filter(E, sg * scale, mode='nearest')
        out.append(G + E + b)
    return out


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
    def __init__(self, extras=()):
        self.v = []
        self.f = []
        self.fac = []
        self.bid = []
        self.nv = 0
        self.ex = {k: [] for k in extras}
        self.cur = {k: 0.0 for k in extras}

    def add(self, verts, faces, facs, bid):
        self.v.append(np.asarray(verts, dtype=np.float32))
        for k, fc in enumerate(faces):
            self.f.append([i + self.nv for i in fc])
            self.fac.append(facs[k] if facs is not None else [(-1.0, -1.0)] * len(fc))
            self.bid.append(bid)
            for key in self.ex:
                self.ex[key].append(self.cur[key])
        self.nv += len(verts)

    def obj(self, name, mat):
        if not self.v:
            return None
        V = np.concatenate(self.v)
        fac = np.array([uv for f in self.fac for uv in f], dtype=np.float32)
        fa = {'bid': ('FLOAT', np.array(self.bid))}
        for key, vals in self.ex.items():
            fa[key] = ('FLOAT', np.array(vals, dtype=np.float32))
        return mesh_object(name, V, self.f, mat, face_attrs=fa, corner_attrs={'fac': ('FLOAT2', fac)})


def rot(x, y, c, s):
    return x * c - y * s, x * s + y * c


def house(B, cx, cy, z0, w, d, h, yaw, bid, roof='gable', roof_h=None, sink=4.0, floor=False, blank=False):
    """a building: centre (cx,cy), ground z0, width w (along its face), depth d, wall height h, turned by yaw (0: its face
    looks back at the eye, along -Y). blank: plain wall, no windows (parapets, plinths)"""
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
        if blank:
            facs.append([(0.0, -0.3)] * 4)
        else:
            facs.append([(0.0, -sink), (L, -sink), (L, h), (0.0, h)])
    if floor:
        faces.append([3, 2, 1, 0])
        facs.append([(-1, -1)] * 4)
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


GK = 0.9         # the lights, stored as sqrt(L / (L + GK)) in each colour
DNEAR, DFAR = 0.05, 20.0   # the distance in km, stored as log(D / DNEAR) / log(DFAR / DNEAR)


def save_channels(ch, lights, out_prefix, quality=90, smax=None):
    """NAME_light.jpg: the lights in colour; NAME_grey.jpg: shade, land and distance, three grey bands one under another;
    NAME_meta.json: the scales. The shade is stored as (S / smax) ** (1 / 2.2), smax a little over its brightest."""
    from PIL import Image
    A = ch['A']
    if smax is None:
        smax = float(np.percentile(ch['S'][A > 0.5], 99.9)) * 1.1
    S = np.clip(ch['S'] / smax, 0.0, 1.0) ** (1 / 2.2)
    enc = lambda g: np.sqrt(np.maximum(g, 0.0) / (np.maximum(g, 0.0) + GK))
    Dn = np.clip(np.log(np.clip(ch['D'], DNEAR, DFAR) / DNEAR) / math.log(DFAR / DNEAR), 0.0, 1.0)
    to8 = lambda b: np.round(np.clip(b, 0, 1) * 255).astype(np.uint8)
    grey = np.concatenate([to8(S), to8(A), to8(Dn)], 0)
    Image.fromarray(grey, 'L').save(out_prefix + '_grey.jpg', quality=quality, optimize=True)
    rgb = np.stack([to8(enc(lights[0])), to8(enc(lights[1])), to8(enc(lights[2]))], -1)
    Image.fromarray(rgb, 'RGB').save(out_prefix + '_light.jpg', quality=quality, optimize=True, subsampling=0)
    h, w = A.shape
    meta = dict(w=w, h=h, az=45.0, el0=-0.75, el1=21.75, smax=round(smax, 5), gk=GK, dnear=DNEAR, dfar=DFAR)
    with open(out_prefix + '_meta.json', 'w') as fh:
        json.dump(meta, fh)
    return os.path.getsize(out_prefix + '_grey.jpg'), os.path.getsize(out_prefix + '_light.jpg'), meta
