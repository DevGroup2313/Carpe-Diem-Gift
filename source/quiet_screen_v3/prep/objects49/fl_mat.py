"""Materials for the path-traced flowers (Blender 4.5, Cycles). Colours are given as the eye sees them (sRGB, 0..1) and turned
to linear here."""
import math
import bpy


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


class NT:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.N = self.m.node_tree.nodes; self.L = self.m.node_tree.links; self.N.clear()
        self.out = self.N.new("ShaderNodeOutputMaterial")

    def n(self, t, **kw):
        x = self.N.new(t)
        for k, v in kw.items():
            setattr(x, k, v)
        return x

    def ln(self, a, b):
        self.L.new(a, b)

    def put(self, sock, v):
        if v is None:
            return
        if isinstance(v, (int, float)):
            sock.default_value = v
        elif isinstance(v, tuple) and len(v) in (3, 4) and not hasattr(v, "is_linked"):
            sock.default_value = tuple(v) + ((1.0,) if len(v) == 3 else ())
        else:
            self.ln(v, sock)

    def math(self, op, a, b=None, clamp=False):
        x = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.put(x.inputs[0], a)
        if b is not None:
            self.put(x.inputs[1], b)
        return x.outputs[0]

    def mix(self, fac, a, b, blend="MIX"):
        x = self.n("ShaderNodeMixRGB", blend_type=blend)
        self.put(x.inputs["Fac"], fac); self.put(x.inputs["Color1"], a); self.put(x.inputs["Color2"], b)
        return x.outputs[0]

    def ramp(self, fac, stops, interp="LINEAR", linear=True):
        r = self.n("ShaderNodeValToRGB"); cr = r.color_ramp; cr.interpolation = interp
        st = sorted(stops, key=lambda s: s[0])
        cv = lambda c: (lin(c) if linear else tuple(c)) + (1.0,)
        cr.elements[0].position = st[0][0]; cr.elements[0].color = cv(st[0][1])
        cr.elements[1].position = st[-1][0]; cr.elements[1].color = cv(st[-1][1])
        for p, c in st[1:-1]:
            e = cr.elements.new(p); e.color = cv(c)
        self.put(r.inputs["Fac"], fac)
        return r.outputs["Color"]

    def vramp(self, fac, stops):
        """a ramp of values (grey)"""
        return self.ramp(fac, [(p, (v, v, v)) for p, v in stops], linear=False)

    def maprange(self, v, a, b, c=0.0, d=1.0, smooth=True):
        x = self.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP" if smooth else "LINEAR")
        self.put(x.inputs["Value"], v); x.inputs["From Min"].default_value = a; x.inputs["From Max"].default_value = b
        x.inputs["To Min"].default_value = c; x.inputs["To Max"].default_value = d
        return x.outputs["Result"]

    def uv(self):
        tc = self.n("ShaderNodeTexCoord"); s = self.n("ShaderNodeSeparateXYZ"); self.ln(tc.outputs["UV"], s.inputs[0])
        return s.outputs["X"], s.outputs["Y"], tc

    def attr(self, name):
        return self.n("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]

    def principled(self, base, rough=0.5, spec=0.5, sheen=0.0, sheen_tint=(1, 1, 1), sheen_rough=0.4, normal=None, emis=None,
                   emis_k=None, sss=0.0, sss_rad=(0.002, 0.001, 0.0006), coat=0.0, coat_rough=0.1):
        b = self.n("ShaderNodeBsdfPrincipled")
        self.put(b.inputs["Base Color"], base); self.put(b.inputs["Roughness"], rough); self.put(b.inputs["Specular IOR Level"], spec)
        self.put(b.inputs["Sheen Weight"], sheen); b.inputs["Sheen Tint"].default_value = lin(sheen_tint) + (1.0,)
        b.inputs["Sheen Roughness"].default_value = sheen_rough
        if sss:
            self.put(b.inputs["Subsurface Weight"], sss); b.inputs["Subsurface Radius"].default_value = sss_rad
            b.inputs["Subsurface Scale"].default_value = 1.0
        if coat:
            b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = coat_rough
        if normal is not None:
            self.ln(normal, b.inputs["Normal"])
        if emis is not None:
            self.put(b.inputs["Emission Color"], emis); self.put(b.inputs["Emission Strength"], emis_k if emis_k is not None else 1.0)
        return b.outputs[0]

    def done(self, shader):
        self.ln(shader, self.out.inputs["Surface"])
        return self.m


def petal_mat(name, inside, outside, trans=0.35, rough=0.45, spec=0.45, sheen=0.15, veins=None, glow=None, mott=0.06,
              rndv=0.10, bump=0.10, tsat=0.45, edge=None, base_blush=None):
    """a petal: its colour along its length inside (toward the heart) and outside; fine veins; light through it.
    veins: dict(n, k (how much darker), tint (sRGB multiplier), sharp (0.7..0.95), dist, grow (how much stronger to the tip))
    glow: dict(stops (along its length), k): its own light, by night"""
    t = NT(name)
    x, y, _ = t.uv(); rnd = t.attr("rnd")
    geo = t.n("ShaderNodeNewGeometry")
    cin = t.ramp(y, inside); cout = t.ramp(y, outside)
    col = t.mix(geo.outputs["Backfacing"], cin, cout)
    hgt = None
    if veins:
        cx = t.n("ShaderNodeCombineXYZ")
        t.put(cx.inputs["X"], x); t.put(cx.inputs["Y"], t.math("MULTIPLY", y, 0.10)); t.put(cx.inputs["Z"], t.math("MULTIPLY", rnd, 13.0))
        w = t.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", wave_profile="SIN")
        t.ln(cx.outputs[0], w.inputs["Vector"]); w.inputs["Scale"].default_value = veins.get("n", 28) / 3.183
        w.inputs["Distortion"].default_value = veins.get("dist", 1.2); w.inputs["Detail"].default_value = 2.0
        w.inputs["Detail Scale"].default_value = 1.0; w.inputs["Detail Roughness"].default_value = 0.5
        vm = t.maprange(w.outputs["Fac"], veins.get("sharp", 0.80), 1.0)
        g = veins.get("grow", 0.7)
        vs = t.math("MULTIPLY", vm, t.math("ADD", 1.0 - g, t.math("MULTIPLY", y, g)))
        vs = t.math("MULTIPLY", vs, t.maprange(y, 0.0, 0.12, 0.2, 1.0))
        if veins.get("fade"):                          # each vein fades in and out along its length
            fx = t.n("ShaderNodeCombineXYZ"); t.put(fx.inputs["X"], t.math("MULTIPLY", x, 9.0)); t.put(fx.inputs["Y"], t.math("MULTIPLY", y, 2.5))
            t.put(fx.inputs["Z"], t.math("MULTIPLY", rnd, 17.0))
            fn = t.n("ShaderNodeTexNoise"); t.ln(fx.outputs[0], fn.inputs["Vector"]); fn.inputs["Scale"].default_value = 1.0
            fn.inputs["Detail"].default_value = 2.0
            vs = t.math("MULTIPLY", vs, t.maprange(fn.outputs["Fac"], 0.30, 0.70, 1.0 - veins["fade"], 1.0))
        tint = veins.get("tint", (0.80, 0.60, 0.70))
        col = t.mix(t.math("MULTIPLY", vs, veins.get("k", 0.4)), col, t.mix(1.0, col, lin(tint), "MULTIPLY"))
        hgt = vm
    if base_blush:                                     # a stain of colour at the very base, inside (as the lotus's yellow)
        bm = t.maprange(y, base_blush.get("to", 0.18), 0.0)
        bm = t.math("MULTIPLY", bm, t.math("SUBTRACT", 1.0, geo.outputs["Backfacing"]))
        col = t.mix(t.math("MULTIPLY", bm, base_blush.get("k", 0.6)), col, lin(base_blush["col"]))
    if edge:                                           # the rim a little deeper or paler
        ex = t.math("ABSOLUTE", t.math("SUBTRACT", t.math("MULTIPLY", x, 2.0), 1.0))
        em = t.maprange(ex, edge.get("from", 0.80), 1.0)
        col = t.mix(t.math("MULTIPLY", em, edge.get("k", 0.3)), col, lin(edge["col"]))
    if mott:
        nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 160.0; nz.inputs["Detail"].default_value = 4.0
        nz.inputs["Roughness"].default_value = 0.6
        tc = t.n("ShaderNodeTexCoord"); t.ln(tc.outputs["Object"], nz.inputs["Vector"])
        mk = t.math("ADD", 1.0 - mott, t.math("MULTIPLY", nz.outputs["Fac"], 2 * mott))
        col = t.mix(1.0, col, _grey(t, mk), "MULTIPLY")
    if rndv:
        col = t.mix(1.0, col, _grey(t, t.math("ADD", 1.0 - rndv / 2, t.math("MULTIPLY", rnd, rndv))), "MULTIPLY")
    nrm = None
    if hgt is not None and bump:
        b = t.n("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = 0.0004
        t.ln(hgt, b.inputs["Height"]); nrm = b.outputs["Normal"]
    emis = emis_k = None
    if glow:
        emis = t.ramp(y, glow["stops"])
        emis_k = t.math("MULTIPLY", t.vramp(y, glow.get("shape", [(0.0, 1.0), (0.5, 0.62), (1.0, 0.30)])), glow["k"])
    pb = t.principled(col, rough, spec, sheen, normal=nrm, emis=emis, emis_k=emis_k)
    tcol = t.mix(tsat, col, t.mix(1.0, col, col, "MULTIPLY"))
    tr = t.n("ShaderNodeBsdfTranslucent"); t.ln(tcol, tr.inputs["Color"])
    if nrm is not None:
        t.ln(nrm, tr.inputs["Normal"])
    mx = t.n("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = trans
    t.ln(pb, mx.inputs[1]); t.ln(tr.outputs[0], mx.inputs[2])
    out = mx.outputs[0]
    if glow and glow.get("pure", 0):                   # a little pure light besides, unshadowed (the glow's own)
        em = t.n("ShaderNodeEmission"); t.ln(emis, em.inputs["Color"]); t.put(em.inputs["Strength"], t.math("MULTIPLY", emis_k, glow["pure"]))
        ad = t.n("ShaderNodeAddShader"); t.ln(out, ad.inputs[0]); t.ln(em.outputs[0], ad.inputs[1]); out = ad.outputs[0]
    return t.done(out)


def _grey(t, v):
    c = t.n("ShaderNodeCombineColor"); t.put(c.inputs[0], v); t.put(c.inputs[1], v); t.put(c.inputs[2], v)
    return c.outputs[0]


def along_mat(name, stops, rough=0.5, spec=0.4, trans=0.15, sheen=0.0, glow=None, mott=0.05, sss=0.0):
    """a thing coloured along its own length (UV y): stamens, stalks, filaments"""
    t = NT(name)
    x, y, _ = t.uv(); rnd = t.attr("rnd")
    col = t.ramp(y, stops)
    col = t.mix(1.0, col, _grey(t, t.math("ADD", 0.94, t.math("MULTIPLY", rnd, 0.12))), "MULTIPLY")
    if mott:
        nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 400.0; nz.inputs["Detail"].default_value = 3.0
        tc = t.n("ShaderNodeTexCoord"); t.ln(tc.outputs["Object"], nz.inputs["Vector"])
        col = t.mix(1.0, col, _grey(t, t.math("ADD", 1.0 - mott, t.math("MULTIPLY", nz.outputs["Fac"], 2 * mott))), "MULTIPLY")
    emis = emis_k = None
    if glow:
        emis = t.ramp(y, glow["stops"]); emis_k = glow["k"]
    pb = t.principled(col, rough, spec, sheen, emis=emis, emis_k=emis_k, sss=sss)
    if trans:
        tr = t.n("ShaderNodeBsdfTranslucent"); t.ln(col, tr.inputs["Color"])
        mx = t.n("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = trans; t.ln(pb, mx.inputs[1]); t.ln(tr.outputs[0], mx.inputs[2])
        return t.done(mx.outputs[0])
    return t.done(pb)


def pad_mat(name, top, rim, under, rough=0.25, spec=0.5, veins=36, vein_col=(0.36, 0.50, 0.20), vein_k=0.30, sheen=0.0,
            sheen_tint=(1, 1, 1), patches=0.12, coat=0.0, navel=None, glow=None, wet=None):
    """a floating leaf: UV x round it (0..1), UV y from its middle (0) to its rim (1)"""
    t = NT(name)
    x, y, _ = t.uv(); rnd = t.attr("rnd")
    geo = t.n("ShaderNodeNewGeometry")
    ctop = t.ramp(y, top)
    # its veins, running out from its middle, forking (a second, finer set)
    cx = t.n("ShaderNodeCombineXYZ"); t.put(cx.inputs["X"], x); t.put(cx.inputs["Y"], t.math("MULTIPLY", y, 0.04)); t.put(cx.inputs["Z"], t.math("MULTIPLY", rnd, 9.0))
    w = t.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", wave_profile="SIN"); t.ln(cx.outputs[0], w.inputs["Vector"])
    w.inputs["Scale"].default_value = veins / 3.183; w.inputs["Distortion"].default_value = 0.8; w.inputs["Detail"].default_value = 1.0
    vm = t.math("MULTIPLY", t.maprange(w.outputs["Fac"], 0.86, 1.0), t.maprange(y, 0.05, 0.25, 0.0, 1.0))
    vm = t.math("MULTIPLY", vm, t.maprange(y, 1.0, 0.80, 0.25, 1.0))
    w2 = t.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", wave_profile="SIN"); t.ln(cx.outputs[0], w2.inputs["Vector"])
    w2.inputs["Scale"].default_value = 3 * veins / 3.183; w2.inputs["Distortion"].default_value = 1.6; w2.inputs["Detail"].default_value = 2.0
    vm2 = t.math("MULTIPLY", t.maprange(w2.outputs["Fac"], 0.90, 1.0), t.maprange(y, 0.35, 0.6, 0.0, 0.5))
    vv = t.math("ADD", vm, vm2, clamp=True)
    col = t.mix(t.math("MULTIPLY", vv, vein_k), ctop, lin(vein_col))
    # a fine net between the veins
    vo = t.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); vo.inputs["Scale"].default_value = 260.0
    tc = t.n("ShaderNodeTexCoord"); t.ln(tc.outputs["Object"], vo.inputs["Vector"])
    net = t.maprange(vo.outputs["Distance"], 0.06, 0.0, 0.0, 1.0)
    col = t.mix(t.math("MULTIPLY", net, 0.10), col, lin(vein_col))
    if patches:
        nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0; nz.inputs["Detail"].default_value = 3.0
        t.ln(tc.outputs["Object"], nz.inputs["Vector"])
        col = t.mix(1.0, col, _grey(t, t.math("ADD", 1.0 - patches, t.math("MULTIPLY", nz.outputs["Fac"], 2 * patches))), "MULTIPLY")
    rm = t.maprange(y, rim[0], 1.0)
    col = t.mix(rm, col, lin(rim[1]))
    if navel:
        nm = t.maprange(y, navel[0], 0.0)
        col = t.mix(nm, col, lin(navel[1]))
    col = t.mix(geo.outputs["Backfacing"], col, lin(under))
    b = t.n("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.25; b.inputs["Distance"].default_value = 0.0006
    t.ln(t.math("ADD", vv, t.math("MULTIPLY", net, 0.3)), b.inputs["Height"])
    emis = emis_k = None
    if glow:
        emis = lin(glow["col"]); emis_k = glow["k"]
    rgh = rough
    if wet:                                              # where the water lies on it: darker and glossier
        rgh = t.math("SUBTRACT", rough, t.math("MULTIPLY", t.attr("wet"), rough * 0.7))
        col = t.mix(t.math("MULTIPLY", t.attr("wet"), 0.5), col, t.mix(1.0, col, col, "MULTIPLY"))
    pb = t.principled(col, rgh, spec, sheen, sheen_tint=sheen_tint, normal=b.outputs["Normal"], emis=emis, emis_k=emis_k, coat=coat)
    tr = t.n("ShaderNodeBsdfTranslucent"); t.ln(col, tr.inputs["Color"])
    mx = t.n("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = 0.10; t.ln(pb, mx.inputs[1]); t.ln(tr.outputs[0], mx.inputs[2])
    return t.done(mx.outputs[0])


def plain_mat(name, col, rough=0.5, spec=0.5, sss=0.0, trans=0.0, sheen=0.0, glow=None, noise=0.0, nscale=300.0, bump=0.0):
    t = NT(name)
    c = lin(col)
    sock = c
    nrm = None
    if noise or bump:
        nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 4.0
        tc = t.n("ShaderNodeTexCoord"); t.ln(tc.outputs["Object"], nz.inputs["Vector"])
        if noise:
            sock = t.mix(1.0, c, _grey(t, t.math("ADD", 1.0 - noise, t.math("MULTIPLY", nz.outputs["Fac"], 2 * noise))), "MULTIPLY")
        if bump:
            b = t.n("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = 0.0003
            t.ln(nz.outputs["Fac"], b.inputs["Height"]); nrm = b.outputs["Normal"]
    emis = emis_k = None
    if glow:
        emis = lin(glow["col"]); emis_k = glow["k"]
    pb = t.principled(sock, rough, spec, sheen, normal=nrm, emis=emis, emis_k=emis_k, sss=sss)
    if trans:
        tr = t.n("ShaderNodeBsdfTranslucent"); t.put(tr.inputs["Color"], sock)
        mx = t.n("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = trans; t.ln(pb, mx.inputs[1]); t.ln(tr.outputs[0], mx.inputs[2])
        return t.done(mx.outputs[0])
    return t.done(pb)


def water_mat():
    t = NT("water")
    pb = t.principled((0.010, 0.016, 0.018), 0.06, 0.5)
    return t.done(pb)


def glass_mat(name="drop"):
    t = NT(name)
    g = t.n("ShaderNodeBsdfPrincipled")
    g.inputs["Base Color"].default_value = (1, 1, 1, 1); g.inputs["Roughness"].default_value = 0.0
    g.inputs["IOR"].default_value = 1.333; g.inputs["Transmission Weight"].default_value = 1.0
    return t.done(g.outputs[0])
