"""The Quiet Screen's far shore, rendered as a band (Blender 4.5 LTS, Cycles), 13 December 2026.

Every place of the Quiet Screen is seen from a lantern afloat on the water: the eye 0.42 m over it, looking north, and the place
on the far shore. Blender renders it as a band 80 degrees across (bearings -40 to +40, to the right of north positive) and from
-0.75 degrees up to the top of the land, 45.5 pixels a degree, with an equirectangular camera (each column one bearing, each row
one height), so that the screen can lay it over its own sky and mirror it in its own water (thoughts/quiet_v3/places.py).

Three renders of the same scene, each with its own light:
  night   the land under the moon, its lamps and fires out          -> <id>_land.jpg, and the coverage and haze (<id>_mask.png)
  lamps   only the lamps, windows and fires, the moon and sky dark  -> <id>_lights.jpg, the glow in the air (<id>_glow.jpg),
                                                                       and the brightest lamps for the water (glints)
  day     the land in the sun                                       -> <id>_day_land.jpg
and the distance of each point (from the night render) for the haze. export_band.py turns them into the screen's files.

Used from a place's own script:  import land_common as LC ... LC.render_all(out_dir, tag, top, ...)."""
import bpy, bmesh, math, os, sys, time
import numpy as np
from mathutils import Vector

PXD = 45.5        # pixels a degree, as every city of the screen
AZ = 40.0         # the band's half width, degrees of bearing
FOOT = -0.75      # the band's lowest elevation, degrees
EYE = 0.42        # the eye over the water, metres
T0 = time.time()


def tick(what):
    print("[%6.1fs] %s" % (time.time() - T0, what), flush=True)


def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    return sc


def band_camera(top, scale=1.0):
    """the equirectangular band camera at the lantern's eye; returns the render's width and height"""
    sc = bpy.context.scene
    W, H = int(round(2 * AZ * PXD * scale)), int(round((top - FOOT) * PXD * scale))
    top = FOOT + H / (PXD * scale)              # the top the whole rows of pixels reach, exactly
    cd = bpy.data.cameras.new("band")
    cd.type = 'PANO'; cd.panorama_type = 'EQUIRECTANGULAR'
    cd.longitude_min, cd.longitude_max = math.radians(-AZ), math.radians(AZ)
    cd.latitude_min, cd.latitude_max = math.radians(FOOT), math.radians(top)
    cd.clip_start, cd.clip_end = 0.5, 80000.0
    co = bpy.data.objects.new("band", cd); sc.collection.objects.link(co); sc.camera = co
    co.location = (0.0, 0.0, EYE); co.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
    return W, H


def cycles(samples=64, adaptive=0.02):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; cy = sc.cycles
    cy.device = 'CPU'; cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = adaptive
    cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 12
    cy.filter_width = 1.2; cy.light_sampling_threshold = 0.01
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0; sc.view_settings.gamma = 1.0
    th = int(os.environ.get("LAND_THREADS", "0"))
    sc.render.threads_mode = 'FIXED' if th else 'AUTO'
    if th:
        sc.render.threads = th
    sc.render.use_persistent_data = True       # the scene is built once for its three renders


# ------------------------------------------------------------------ materials
MATS = {}


def principled(name, color, rough=0.85, spec=0.35, emit=None, emit_k=0.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(color) + (1.0,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    if emit is not None:
        b.inputs["Emission Color"].default_value = tuple(emit) + (1.0,)
        b.inputs["Emission Strength"].default_value = emit_k
    MATS[name] = m
    return m


def varied(name, colors, scale=0.02, rough=0.85, spec=0.3, bump=0.0, bump_scale=1.0, coord="Object", detail=4.0):
    """a material whose colour wanders between several colours with a noise (weathered stone, foliage, earth)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0 / max(1e-6, scale) / 100.0
    nz.inputs["Detail"].default_value = detail; nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs[coord], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    n = len(colors)
    while len(cr.elements) < n:
        cr.elements.new(0.5)
    for i, c in enumerate(colors):
        cr.elements[i].position = 0.25 + 0.5 * i / max(1, n - 1); cr.elements[i].color = tuple(c) + (1.0,)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if bump:
        bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = bump; bn.inputs["Distance"].default_value = bump_scale
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = nz.inputs["Scale"].default_value * 7.0
        n2.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs[coord], n2.inputs["Vector"]); nt.links.new(n2.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    MATS[name] = m
    return m


def lamp_material(name, color, strength):
    """a lamp's own light (a window, a fire): emission only, in the 'lamps' set, out in the night and day renders"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = tuple(color) + (1.0,)
    em.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0])
    m["lamp_strength"] = strength
    LAMPS.append(m)
    MATS[name] = m
    return m


LAMPS = []          # every lamp material (their strength is turned up or down for each render)
DAY_DARK = {}       # materials whose colour by day differs (a window is dark glass by day, not a light)


def holdout_water(size=90000.0):
    """the water: held out, so the land below the waterline is hidden and the screen draws its own water there"""
    me = bpy.data.meshes.new("water"); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("holdout"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    ho = nt.nodes.new("ShaderNodeHoldout"); out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(ho.outputs[0], out.inputs[0])
    me.materials.append(m)
    o = bpy.data.objects.new("water", me); bpy.context.scene.collection.objects.link(o); o.location = (0, size / 2 - 200.0, 0.0)
    return o


# ------------------------------------------------------------------ meshes
def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def collection(name, hidden=False):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    if hidden:
        lc = bpy.context.view_layer.layer_collection.children[name]; lc.exclude = False
        c.hide_render = False
    return c


def grid_mesh(name, X, Y, Z, mat, coll=None, smooth=True):
    """a terrain from three 2D arrays of the same shape (metres), rows along y"""
    ny, nx = Z.shape
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1).astype(np.float32)
    ii, jj = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1))
    a = (jj * nx + ii).ravel(); faces = np.stack([a, a + 1, a + nx + 1, a + nx], -1).astype(np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), 4, dtype=np.int32))
    me.update(calc_edges=True); me.validate()
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); link(o, coll)
    return o


def attr(o, name, w):
    """a float attribute on the points of a mesh, from an array with one value a vertex (where a kind of plant grows, 0 to 1)"""
    me = o.data
    a = me.attributes.get(name) or me.attributes.new(name, 'FLOAT', 'POINT')
    a.data.foreach_set("value", np.clip(np.asarray(w, dtype=np.float32).ravel(), 0.0, 1.0))
    return a


def _sock(sockets, ident):
    """a socket by its identifier; in Blender 5 the Random Value node has one Min, Max and Value for every type (in 4.5 each type
    had its own, Min_001, Max_002 and so on), so the name without its number, among the sockets shown, serves there"""
    for s in sockets:
        if s.identifier == ident:
            return s
    base = ident.split("_")[0]
    for s in sockets:
        if s.identifier == base and getattr(s, "enabled", True):
            return s
    raise KeyError(ident)


def scatter(o, name, coll, density, attr_name, scale=(0.8, 1.25), seed=1):
    """plants on a terrain (geometry nodes): points spread at `density` a square metre times the attribute `attr_name`, each one
    an upright member of `coll` chosen at random, turned at random about the vertical and sized between scale[0] and scale[1].
    The terrain itself is kept."""
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, Lk = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    na = N.new("GeometryNodeInputNamedAttribute"); na.data_type = 'FLOAT'; na.inputs["Name"].default_value = attr_name
    mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = float(density)
    Lk.new(na.outputs["Attribute"], mul.inputs[0])
    dp = N.new("GeometryNodeDistributePointsOnFaces"); dp.distribute_method = 'RANDOM'
    dp.inputs["Seed"].default_value = int(seed)
    Lk.new(gi.outputs[0], dp.inputs["Mesh"]); Lk.new(mul.outputs[0], dp.inputs["Density"])
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    ip = N.new("GeometryNodeInstanceOnPoints"); ip.inputs["Pick Instance"].default_value = True
    Lk.new(dp.outputs["Points"], ip.inputs["Points"]); Lk.new(ci.outputs["Instances"], ip.inputs["Instance"])
    ri = N.new("FunctionNodeRandomValue"); ri.data_type = 'INT'
    _sock(ri.inputs, "Min_002").default_value = 0; _sock(ri.inputs, "Max_002").default_value = max(0, len(coll.objects) - 1)
    _sock(ri.inputs, "Seed").default_value = int(seed) + 1
    Lk.new(_sock(ri.outputs, "Value_002"), ip.inputs["Instance Index"])
    rr = N.new("FunctionNodeRandomValue"); rr.data_type = 'FLOAT_VECTOR'
    _sock(rr.inputs, "Min").default_value = (0.0, 0.0, 0.0); _sock(rr.inputs, "Max").default_value = (0.0, 0.0, 2 * math.pi)
    _sock(rr.inputs, "Seed").default_value = int(seed) + 2
    Lk.new(_sock(rr.outputs, "Value"), ip.inputs["Rotation"])
    rs = N.new("FunctionNodeRandomValue"); rs.data_type = 'FLOAT'
    _sock(rs.inputs, "Min_001").default_value = scale[0]; _sock(rs.inputs, "Max_001").default_value = scale[1]
    _sock(rs.inputs, "Seed").default_value = int(seed) + 3
    Lk.new(_sock(rs.outputs, "Value_001"), ip.inputs["Scale"])
    jg = N.new("GeometryNodeJoinGeometry")
    Lk.new(gi.outputs[0], jg.inputs[0]); Lk.new(ip.outputs[0], jg.inputs[0]); Lk.new(jg.outputs[0], go.inputs[0])
    mod = o.modifiers.new(name, 'NODES'); mod.node_group = ng
    return mod


def parked(coll_name):
    """a collection whose members are only patterns for scatter(): kept out of the render where they stand"""
    c = bpy.data.collections.new(coll_name)
    bpy.context.scene.collection.children.link(c)
    bpy.context.view_layer.layer_collection.children[coll_name].exclude = True
    return c


# ------------------------------------------------------------------ light
def world_color(color, strength):
    w = bpy.data.worlds.new("world") if not bpy.context.scene.world else bpy.context.scene.world
    bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Color"].default_value = tuple(color) + (1.0,)
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], out.inputs[0])


def world_sky(sun_el, sun_az, strength=1.0):
    """by day: a physical sky (Nishita) for the light from the sky; the screen draws its own sky over it"""
    w = bpy.context.scene.world or bpy.data.worlds.new("world"); bpy.context.scene.world = w
    w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = 'NISHITA'
    sk.sun_elevation = math.radians(sun_el); sk.sun_rotation = math.radians(90.0 - sun_az)
    sk.sun_disc = False; sk.air_density = 1.0; sk.dust_density = 1.4; sk.ozone_density = 1.0; sk.altitude = 0.0
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sk.outputs[0], bg.inputs["Color"]); nt.links.new(bg.outputs[0], out.inputs[0])


SUN = {}


def sun_lamp(name, az, el, strength, color, angle=0.6):
    """a sun lamp from bearing az (degrees clockwise from north, the way the eye looks) and elevation el"""
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = strength; ld.color = color; ld.angle = math.radians(angle)
    o = bpy.data.objects.new(name, ld); link(o)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e)))   # towards the light
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    SUN[name] = o
    return o


def lamps(k):
    for m in LAMPS:
        nt = m.node_tree
        for n in nt.nodes:
            if n.type == 'EMISSION':
                n.inputs["Strength"].default_value = m["lamp_strength"] * k


# ------------------------------------------------------------------ the renders
def _out_nodes(path_depth):
    sc = bpy.context.scene; sc.use_nodes = True; ct = sc.node_tree; ct.nodes.clear()
    rl = ct.nodes.new("CompositorNodeRLayers"); comp = ct.nodes.new("CompositorNodeComposite")
    ct.links.new(rl.outputs["Image"], comp.inputs["Image"])
    if path_depth:
        fo = ct.nodes.new("CompositorNodeOutputFile"); fo.base_path = os.path.dirname(path_depth)
        fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '32'; fo.format.exr_codec = 'ZIP'
        fo.file_slots[0].path = os.path.basename(path_depth) + "_"
        ct.links.new(rl.outputs["Depth"], fo.inputs[0])


def render_exr(path, depth=False):
    sc = bpy.context.scene
    sc.view_layers[0].use_pass_z = True
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
    sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.exr_codec = 'ZIP'
    sc.render.filepath = path
    _out_nodes(path[:-4] + "_depth" if depth else None)
    tick("render " + os.path.basename(path)); bpy.ops.render.render(write_still=True); tick("rendered")


def exr_array(path):
    im = bpy.data.images.load(path); w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    return px.reshape(h, w, 4)[::-1].copy()      # rows from the top


def sway_material():
    """the sway render's one material (Quiet Screen 4.4): it shines as white as how far up its plant a point is (0 at the
    plant's foot, 1 at its top, eased so that the crown moves more than the trunk), and black for all that is not a plant.
    A plant is an object with a pass index: its height in metres, set by sway_pass()"""
    m = bpy.data.materials.new("sway"); m.use_nodes = True; nt = m.node_tree; N, Lk = nt.nodes, nt.links; N.clear()
    oi = N.new("ShaderNodeObjectInfo"); geo = N.new("ShaderNodeNewGeometry")
    sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Position"], sp.inputs[0])
    sl = N.new("ShaderNodeSeparateXYZ"); Lk.new(oi.outputs["Location"], sl.inputs[0])
    dz = N.new("ShaderNodeMath"); dz.operation = 'SUBTRACT'; Lk.new(sp.outputs["Z"], dz.inputs[0]); Lk.new(sl.outputs["Z"], dz.inputs[1])
    hh = N.new("ShaderNodeMath"); hh.operation = 'MAXIMUM'; Lk.new(oi.outputs["Object Index"], hh.inputs[0]); hh.inputs[1].default_value = 1.0
    fr = N.new("ShaderNodeMath"); fr.operation = 'DIVIDE'; fr.use_clamp = True; Lk.new(dz.outputs[0], fr.inputs[0]); Lk.new(hh.outputs[0], fr.inputs[1])
    pw = N.new("ShaderNodeMath"); pw.operation = 'POWER'; Lk.new(fr.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 1.3
    isp = N.new("ShaderNodeMath"); isp.operation = 'GREATER_THAN'; Lk.new(oi.outputs["Object Index"], isp.inputs[0]); isp.inputs[1].default_value = 0.5
    w = N.new("ShaderNodeMath"); w.operation = 'MULTIPLY'; Lk.new(pw.outputs[0], w.inputs[0]); Lk.new(isp.outputs[0], w.inputs[1])
    cc = N.new("ShaderNodeCombineXYZ")
    for k in ("X", "Y", "Z"):
        Lk.new(w.outputs[0], cc.inputs[k])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0; Lk.new(cc.outputs[0], em.inputs["Color"])
    out = N.new("ShaderNodeOutputMaterial"); Lk.new(em.outputs[0], out.inputs["Surface"])
    return m


def sway_pass(out_dir, tag, samples=8):
    """the sway render (4.4): every plant pattern (a mesh in a collection whose name begins "p_", see parked()) is given its
    height in metres as its pass index, every material is replaced by sway_material(), and the band is rendered once more.
    Saves <tag>_sway.npy (RGBA, linear, premultiplied: the sway in the colour, the coverage in alpha)"""
    for c in bpy.data.collections:
        if c.name.startswith("p_"):
            for o in c.objects:
                if o.type == 'MESH' and len(o.data.vertices):
                    zs = [v.co.z for v in o.data.vertices]
                    o.pass_index = max(1, int(round(max(zs) - min(0.0, min(zs)))))
    sc = bpy.context.scene; vl = bpy.context.view_layer
    old_m, old_s = vl.material_override, sc.cycles.samples
    vl.material_override = sway_material(); sc.cycles.samples = samples
    p = os.path.join(out_dir, "%s_sway.exr" % tag)
    render_exr(p)
    np.save(os.path.join(out_dir, "%s_sway.npy" % tag), exr_array(p))
    vl.material_override = old_m; sc.cycles.samples = old_s


def render_all(out_dir, tag, night, lamps_on, day, which=("night", "lamps", "day")):
    """the three renders; night(), lamps_on() and day() each set the scene's light for theirs. Saves <tag>_<kind>.npy (RGBA, linear,
    premultiplied) and <tag>_dist.npy (metres from the eye, from the night render). With "sway" in `which`, the sway render
    too (sway_pass)"""
    os.makedirs(out_dir, exist_ok=True)
    if "sway" in which:
        sway_pass(out_dir, tag)
    for kind, fn in (("night", night), ("lamps", lamps_on), ("day", day)):
        if kind not in which:
            continue
        fn()
        p = os.path.join(out_dir, "%s_%s.exr" % (tag, kind))
        render_exr(p, depth=(kind == "night"))
        np.save(os.path.join(out_dir, "%s_%s.npy" % (tag, kind)), exr_array(p))
        if kind == "night":
            dp = [f for f in os.listdir(out_dir) if f.startswith("%s_night_depth_" % tag) and f.endswith(".exr")]
            if dp:
                np.save(os.path.join(out_dir, "%s_dist.npy" % tag), exr_array(os.path.join(out_dir, sorted(dp)[-1]))[..., 0])
    tick("saved " + tag)


# ------------------------------------------------------------------ noise for terrain (numpy, the same everywhere)
from land_noise import _hash, value_noise, fbm, ridged, smooth, slope   # noqa: E402,F401 (plain numpy, shared)


# ------------------------------------------------------------------ shared by the places' land
def terrain_material(canopy=False):
    """the land's own colour (an attribute 'C' of its points), its brightness wandering a little with a fine noise; with
    canopy=True, for far forest not built tree by tree: darker, its crowns a bumpy, shaded surface"""
    m = bpy.data.materials.new("canopy" if canopy else "terrain"); m.use_nodes = True; nt = m.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.15
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "C"
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.12
    nz.inputs["Detail"].default_value = 8.0; Lk.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.72; mr.inputs["To Max"].default_value = 1.28
    Lk.new(nz.outputs["Fac"], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
    Lk.new(at.outputs["Color"], mx.inputs[6]); Lk.new(mr.outputs["Result"], mx.inputs[7])
    Lk.new(mx.outputs[2], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.5
    Lk.new(nz.outputs["Fac"], bp.inputs["Height"]); Lk.new(bp.outputs["Normal"], b.inputs["Normal"])
    if canopy:
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 1.0 / 14.0; vo.feature = 'F1'
        Lk.new(tc.outputs["Object"], vo.inputs["Vector"])
        bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 6.0
        Lk.new(vo.outputs["Distance"], bp.inputs["Height"])
        dk = N.new("ShaderNodeMix"); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs["Factor"].default_value = 1.0
        dk.inputs[7].default_value = (0.42, 0.42, 0.42, 1.0)
        Lk.new(mx.outputs[2], dk.inputs[6]); Lk.new(dk.outputs[2], b.inputs["Base Color"])
    MATS[m.name] = m
    return m


def colour_attr(o, C):
    """the land's colours (an array of rows of RGB, one a point) as its attribute 'C'"""
    ca = o.data.color_attributes.new("C", 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set("color", np.concatenate([C, np.ones(C.shape[:2] + (1,))], -1).astype(np.float32).ravel())
