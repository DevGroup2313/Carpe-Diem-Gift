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
