"""ing_common.py : what every rendered preview of Ingenium's instruments shares (Blender, Cycles; in preparation, 26 December 2026).

The owner's words (26 December 2026), of a first live attempt: "These are too light on Day mode and too dark on Night mode, They are
overly smooth and glossy and you have basically violated all of my ways of working and dsesign rules." Her measures of refinement are
Vocatio's compass and the Adamas diamond. So these previews are made in their family: by Day bright silver with a twisted rope edge,
violet enamel bands with words engraved in Cormorant and Cinzel capitals, pearl faces turned with fine engine lines, faceted two-tone
points and Roman numeral studs; by Night the silver becomes gunmetal, the faces deep violet with stars, the points lit lilac. Satin
and brushed metal, never a mirror; enamel with its own faint ripple, never plastic. Three finishes (FINISH): "metal" (the compass's
metalwork), "both" (the metalwork with Adamas's faceted crystal for the jewels and centres) and "crystal" (mostly dark faceted crystal).

    blender -b -P ing_<name>.py -- OUT_DIR [day|night|both] [SIZE]     (FINISH=metal|both|crystal in the environment; default both)
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "vendor") if os.path.isdir(os.path.join(HERE, "..", "vendor")) else os.path.join(HERE, "..", "..", "phaistos_heads", "instruments", "previews"))   # (Ingenium's own copy first)
import ipv_common as C   # noqa: E402  (reset, shapes, camera, fit; its materials and lights are Phaistos's and are not used here)
FINISH = os.environ.get("FINISH", "both")
# ING_LOOK: "v1" is the look the owner approved on 27 December 2026; "v2" (the default) is that look refined at her word the same day:
# "the light silver metal is too smooth and glossy and [lacks] colour contrast and definition for the Settings page instrument and the
# control panel, basically they all need to be sharpened and look more crisp and sharp, this goes for all of the pages and their
# instruments." So in v2 the silver is satin, turned with fine lines that break its light; the markings are darker; the edges catch a
# smaller, crisper light; and the pictures are rendered larger and sharper.
V2 = os.environ.get("ING_LOOK", "v2") != "v1"
FONTS = os.environ.get("ING_FONTS", "")
_F = {}
def font(kind):
    if kind in _F: return _F[kind]
    names = {"serif": "Cormorant_Garamond_Light_SemiBold", "caps": "Cinzel_Regular", "italic": "Cormorant_Garamond_Light_Medium_Italic"}
    p = None
    for f in sorted(os.listdir(FONTS)) if FONTS and os.path.isdir(FONTS) else []:
        if names[kind] in f: p = os.path.join(FONTS, f)
    _F[kind] = bpy.data.fonts.load(p) if p else None
    return _F[kind]

# ---------- materials, by Day and by Night ----------
def _bump(nt, b, scale, strength, kind="noise"):
    t = nt.nodes.new("ShaderNodeTexNoise" if kind == "noise" else "ShaderNodeTexWave"); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength
    if kind == "noise": t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 8
    else:
        t.wave_type = "RINGS"; t.inputs["Scale"].default_value = scale; t.inputs["Distortion"].default_value = 0.6; t.inputs["Detail"].default_value = 2
    nt.links.new(t.outputs["Fac"] if "Fac" in t.outputs else t.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"]); return t
def _grain(nt, b, period=0.010, strength=0.05, distortion=2.0, kind="rings", tangent=True, profile="SIN"):
    """the metal's own grain (v2): fine lines turned round the part's own centre (or drawn straight across it), cut so shallow that they
    only break the light, as on a turned or brushed watch part; and its sheen drawn out along them"""
    tc = nt.nodes.new("ShaderNodeTexCoord"); w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "RINGS" if kind == "rings" else "BANDS"
    try:
        if kind == "rings": w.rings_direction = "Z"
        else: w.bands_direction = "X"
    except Exception: pass
    w.inputs["Scale"].default_value = 0.314 / period; w.inputs["Distortion"].default_value = distortion; w.inputs["Detail"].default_value = 3
    try: w.wave_profile = profile
    except Exception: pass
    try: w.inputs["Detail Scale"].default_value = 1.5
    except Exception: pass
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength
    try: bp.inputs["Distance"].default_value = 0.01
    except Exception: pass
    nt.links.new(w.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if tangent and kind == "rings":
        tg = nt.nodes.new("ShaderNodeTangent"); tg.direction_type = "RADIAL"; tg.axis = "Z"
        try: nt.links.new(tg.outputs["Tangent"], b.inputs["Tangent"])
        except Exception: pass
    return w
def silver(look, polish=False):
    if look == "night": rgb, r = ((0.42, 0.41, 0.47) if polish else (0.30, 0.29, 0.34)), (0.18 if polish else 0.30)
    else: rgb, r = ((0.95, 0.95, 0.97) if polish else (0.86, 0.86, 0.90)), (0.16 if polish else 0.28)
    if V2: r = (0.27 if polish else 0.40) + (0.02 if look == "night" else 0.0)
    m, nt, b = C._bsdf("silver%s_%s" % ("p" if polish else "", look)); C._set(b, "Base Color", (*rgb, 1)); C._set(b, "Metallic", 1.0); C._set(b, "Roughness", r)
    if V2:
        g = float(os.environ.get("ING_GRAIN", "1")); C._set(b, "Anisotropic", 0.45 if polish else 0.6); _grain(nt, b, 0.011 if polish else 0.014, (0.07 if polish else 0.13) * g, 1.2); return m
    C._set(b, "Anisotropic", 0.35); _bump(nt, b, 900, 0.03); return m
def steel(look):
    """(v2) a darker satin steel beside the bright silver, so that the parts stand apart: grey steel by Day, near black by Night"""
    rgb = (0.36, 0.355, 0.40) if look == "day" else (0.16, 0.155, 0.19)
    m, nt, b = C._bsdf("steel_" + look); C._set(b, "Base Color", (*rgb, 1)); C._set(b, "Metallic", 1.0); C._set(b, "Roughness", 0.36)
    C._set(b, "Anisotropic", 0.5); _grain(nt, b, 0.010, 0.05); return m
def violet_metal(look):
    m, nt, b = C._bsdf("vmetal_" + look); C._set(b, "Base Color", ((0.50, 0.33, 0.90, 1) if look == "day" else (0.46, 0.29, 0.86, 1))); C._set(b, "Metallic", 1.0); C._set(b, "Roughness", 0.26); return m
def enamel(look):
    m, nt, b = C._bsdf("enamel_" + look); C._set(b, "Base Color", ((0.052, 0.016, 0.175, 1) if look == "day" else (0.038, 0.011, 0.13, 1))); C._set(b, "Roughness", 0.24)
    C._set(b, "Coat Weight", 0.55); C._set(b, "Coat Roughness", 0.12); C._set(b, "Subsurface Weight", 0.06); _bump(nt, b, 260, 0.04); return m
def face(look, turned=True):
    """a pearl dial turned with fine engine lines by Day; deep violet with the same lines by Night"""
    m, nt, b = C._bsdf("face_" + look + ("" if turned else "_paper"))
    if V2:
        # (v2) the pearl a shade deeper, so that it never washes out; turned with a fine guilloche of waved rings (paper stays plain)
        if look == "day": C._set(b, "Base Color", (0.88, 0.87, 0.93, 1)); C._set(b, "Roughness", 0.40); C._set(b, "Sheen Weight", 0.4); C._set(b, "Coat Weight", 0.15)
        else: C._set(b, "Base Color", (0.075, 0.04, 0.17, 1)); C._set(b, "Roughness", 0.40); C._set(b, "Coat Weight", 0.2)
        if turned: _grain(nt, b, 0.016, 0.10, 3.5, tangent=False)
        else: _bump(nt, b, 260, 0.02)
        return m
    if look == "day": C._set(b, "Base Color", (0.93, 0.92, 0.97, 1)); C._set(b, "Roughness", 0.42); C._set(b, "Sheen Weight", 0.5); C._set(b, "Coat Weight", 0.15)
    else: C._set(b, "Base Color", (0.075, 0.04, 0.17, 1)); C._set(b, "Roughness", 0.40); C._set(b, "Coat Weight", 0.2)
    _bump(nt, b, 42, 0.06, "wave"); return m
def crystal(look, dark=False):
    m, nt, b = C._bsdf("crystal_%s%s" % (look, "_d" if dark else ""))
    C._set(b, "Base Color", ((0.16, 0.09, 0.30, 1) if dark else (0.80, 0.70, 1.0, 1))); C._set(b, "Transmission Weight", 1.0); C._set(b, "Roughness", 0.0)
    C._set(b, "IOR", 2.2 if dark else 1.75); C._set(b, "Dispersion", 0.05); return m
def glow(look, k=1.0):
    m, nt, b = C._bsdf("glow_%s_%g" % (look, k)); C._set(b, "Base Color", (0.78, 0.66, 1.0, 1)); C._set(b, "Emission Color", (0.72, 0.58, 1.0, 1))
    C._set(b, "Emission Strength", (2.4 if look == "night" else 0.25) * k); C._set(b, "Roughness", 0.3); return m
def ink(look):
    m, nt, b = C._bsdf("ink_" + look); C._set(b, "Base Color", ((0.16, 0.10, 0.34, 1) if look == "day" else (0.78, 0.70, 0.98, 1))); C._set(b, "Roughness", 0.5)
    if V2 and look == "day": C._set(b, "Base Color", (0.075, 0.04, 0.20, 1))
    if look == "night": C._set(b, "Emission Color", (0.70, 0.58, 1.0, 1)); C._set(b, "Emission Strength", 0.6)
    return m
def jewel(look):
    """the centres and jewels: faceted crystal in the 'both' and 'crystal' finishes, a violet enamel cabochon in 'metal'"""
    return enamel(look) if FINISH == "metal" else crystal(look)
def body(look):
    """the instrument's main body: silver (gunmetal by Night), or dark crystal in the 'crystal' finish"""
    return crystal(look, dark=True) if FINISH == "crystal" else silver(look)

# ---------- parts in the compass's family ----------
def rope(name, R, r, mat, twists=None, z=0.0):
    """a twisted silver rope round a ring: two strands wound about each other"""
    tw = twists or int(R * 90); obs = []; light = bool(os.environ.get("ING_EXPORT")); N = 4 * tw * 3 if light else 1440
    for ph in (0.0, math.pi):
        pts = []
        for k in range(0, N + 1):
            t = k / N * 2 * math.pi; a = tw * t + ph; rad = R + r * 0.42 * math.cos(a); pts.append((rad * math.cos(t), rad * math.sin(t), z + r * 0.42 * math.sin(a)))
        tb = C.tube(name + str(ph), pts, r * 0.58, mat, closed=True, res=2 if light else 6)
        if light: tb.data.resolution_u = 1     # (for the app: a few points to each twist, made round by its normals)
        obs.append(tb)
    return C.join(name, obs)
def letters(name, text, R, z, size, mat, kind="caps", start=90.0, inward=False, spacing=1.0, depth=0.006):
    """words set round a circle, each letter standing on the ring, read from left to right across the top (or the foot)"""
    f = font(kind); obs = []; n = len(text); per = size * 0.78 * spacing / R
    a0 = math.radians(start) + per * (n - 1) / 2 * (1 if not inward else -1)
    for i, ch in enumerate(text):
        if ch == " ": continue
        cu = bpy.data.curves.new(name + str(i), "FONT"); cu.body = ch; cu.size = size; cu.extrude = depth; cu.align_x = "CENTER"; cu.align_y = "CENTER"
        if os.environ.get("ING_EXPORT"): cu.resolution_u = 3
        if f: cu.font = f
        o = bpy.data.objects.new(name + str(i), cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat)
        a = a0 - per * i * (1 if not inward else -1); o.location = (R * math.cos(a), R * math.sin(a), z)
        o.rotation_euler = (0, 0, a - math.pi / 2 if not inward else a + math.pi / 2); obs.append(o)
    return obs
def text_flat(name, s, loc, size, mat, kind="caps", rot=0.0, depth=0.006):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.extrude = depth; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if os.environ.get("ING_EXPORT"): cu.resolution_u = 3
    f = font(kind)
    if f: cu.font = f
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat); o.location = loc; o.rotation_euler = (0, 0, rot); return o
def stud(name, loc, r, look, numeral=None):
    """a domed silver stud, its Roman numeral engraved on it"""
    s = C.lathe(name, [(0, 0), (r, 0), (r * 1.02, r * 0.25), (r * 0.9, r * 0.55), (r * 0.55, r * 0.75), (0, r * 0.8)], 48, silver(look, True)); s.location = loc
    if numeral: text_flat(name + "n", numeral, (loc[0], loc[1], loc[2] + r * 0.8), r * 0.9, ink(look), "caps")
    return s
def point(name, length, width, height, mats, rot=0.0, loc=(0, 0, 0)):
    """one faceted point of a rose: two triangles meeting at a ridge, one face dark, one bright"""
    bm = bmesh.new(); v = [bm.verts.new(p) for p in ((0, 0, height), (length, 0, 0), (0, width, 0), (0, -width, 0))]
    f1 = bm.faces.new((v[0], v[2], v[1])); f2 = bm.faces.new((v[0], v[1], v[3])); f1.material_index = 0; f2.material_index = 1
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    o.location = loc; o.rotation_euler = (0, 0, rot); return o
def _crisp_cut(o):
    """after a cut: the faces either side of a sharp edge keep their own shading, so that a flat face stays flat right up to the cut (without
    it the cut's long thin faces borrow the walls' shading and the face shows streaks fanning out from the cut)"""
    if not any(m.type == "EDGE_SPLIT" for m in o.modifiers):
        es = o.modifiers.new("crisp", "EDGE_SPLIT"); es.split_angle = math.radians(50); es.use_edge_sharp = False
def star_metal(look):
    """the engraved star's own colour, as her picture drew it and the turret's centre filled it (r304: violet by Day, pale lilac by Night)"""
    m, nt, b = C._bsdf("starm_" + look); C._set(b, "Base Color", ((0.141, 0.052, 0.497, 1) if look == "day" else (0.716, 0.617, 0.955, 1)))
    C._set(b, "Metallic", 0.85); C._set(b, "Roughness", 0.24); return m
def engraved_star(name, R, look, loc=(0, 0, 0), plate_r=None, plate_mat=None, depth=None, rings=True, into=()):
    """Ingenium's star, engraved flush, as the original turret's centre was (r304; the owner's words of 15 November 2026: "I want the inside
    of the turret where the logo drawing is to be flat and not pop out. I want the drawing to look engraved and not just pasted on top of
    the turret"): four long points and four short, each point a V-cut whose two halves take the light the other way round, filled with the
    star's violet, cut into a flat disc of the instrument's own metal with two hairline rings, nothing standing proud of it; a point of
    light at its heart. The disc lies in the XY plane at loc, its face up (+Z)."""
    x0, y0, z0 = loc; d = depth or R * 0.07; pr = plate_r or R * 1.25; pm = plate_mat or silver(look)
    disc = C.cyl(name + "disc", pr, 0.03, pm, loc=(x0, y0, z0 - 0.015), verts=128)
    cutters, obs = [], [disc]
    pts = [(math.pi / 2 + k * math.pi / 2, R, R * 0.17) for k in range(4)] + [(math.pi / 2 + math.pi / 4 + k * math.pi / 2, R * 0.48, R * 0.11) for k in range(4)]
    bm = bmesh.new(); mats = []
    for k, (a, L, wd) in enumerate(pts):
        ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
        tip = (x0 + ux * L, y0 + uy * L); sa = (x0 + vx * wd, y0 + vy * wd); sb = (x0 - vx * wd, y0 - vy * wd)
        # the cutter: the point's triangle, from above the face to below the cut
        cb = bmesh.new(); vs = [cb.verts.new((px, py, z0 + 0.02)) for px, py in (sa, tip, sb)]; f = cb.faces.new(vs)
        ex = bmesh.ops.extrude_face_region(cb, geom=[f]); bmesh.ops.translate(cb, verts=[e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, -(0.02 + d * 1.6)))
        cme = bpy.data.meshes.new(name + "cut%d" % k); cb.to_mesh(cme); cb.free(); co = bpy.data.objects.new(name + "cut%d" % k, cme); bpy.context.scene.collection.objects.link(co); cutters.append(co)
        # the cut itself: two facets falling from the outline to the point's spine, deepest at the heart
        c = bm.verts.new((x0, y0, z0 - d)); tv = bm.verts.new((tip[0], tip[1], z0 - 0.0004)); va = bm.verts.new((sa[0], sa[1], z0 - 0.0004)); vb = bm.verts.new((sb[0], sb[1], z0 - 0.0004))
        bm.faces.new((c, tv, va)); bm.faces.new((c, vb, tv))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = False
    st = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(st); st.data.materials.append(star_metal(look)); obs.append(st)
    cut(disc, cutters); _crisp_cut(disc)
    if into:   # the part it lies in is cut round to take the disc, so that the disc lies level with it
        rc = C.cyl(name + "seat", pr + 0.002, 0.06, None, loc=(x0, y0, z0 - 0.03 + 0.012), verts=128)
        for o in into: cut(o, [rc]); _crisp_cut(o)
        cutters.append(rc)
    if rings:
        for k, rr in enumerate((pr * 0.92, pr * 0.97)): obs.append(C.torus(name + "ring%d" % k, rr, 0.0022, faint(look), loc=(x0, y0, z0 + 0.0003), major=160, minor=6))
    obs.append(C.sphere(name + "pin", R * 0.06, silver(look, True), loc=(x0, y0, z0 - d * 0.4), segs=16))
    return obs + cutters
def rose(name, R, look, n=8, z=0.0):
    """Ingenium's star as a compass rose: the four long points violet and silver, the four short ones silver"""
    obs = []
    for i in range(n):
        long = i % 2 == 0; L = R if long else R * 0.55
        obs.append(point(name + str(i), L, R * (0.13 if long else 0.09), R * (0.10 if long else 0.07), [violet_metal(look), silver(look, True)] if long else [silver(look), silver(look, True)], rot=i * 2 * math.pi / n + math.pi / 2, loc=(0, 0, z)))
    return obs
def faint(look):
    """an engraved line: grey silver by Day, a faint lilac by Night (never a bright ring)"""
    m, nt, b = C._bsdf("faint_" + look); C._set(b, "Base Color", ((0.55, 0.54, 0.60, 1) if look == "day" else (0.30, 0.24, 0.46, 1))); C._set(b, "Metallic", 0.6); C._set(b, "Roughness", 0.4)
    if V2 and look == "day": C._set(b, "Base Color", (0.36, 0.35, 0.42, 1))
    return m
def engine_rings(name, r0, r1, n, z, look, width=0.0025, skip=None):
    """fine engraved circles across a face, as the compass's dial has; none across the openings listed in skip ((radius, half width))"""
    out = []
    for k in range(n):
        r = r0 + (r1 - r0) * k / max(1, n - 1)
        if skip and any(abs(r - sr) < sw for sr, sw in skip): continue
        out.append(C.torus(name + str(k), r, width * (0.7 if look == "night" else 1.0), faint(look), major=160, minor=6, loc=(0, 0, z)))
    return out
def cut(ob, cutters):
    """holes cut through a part (each cutter a cylinder, removed after)"""
    for c in cutters:
        m = ob.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c; c.hide_render = True; c.display_type = "WIRE"
    return ob

def striped(look):
    """a movement's plate: satin silver turned with broad, fine stripes (as the finest watch plates are), gunmetal by Night"""
    m, nt, b = C._bsdf("striped_" + look); C._set(b, "Base Color", ((0.84, 0.84, 0.88, 1) if look == "day" else (0.33, 0.32, 0.38, 1))); C._set(b, "Metallic", 1.0)
    C._set(b, "Roughness", 0.3); C._set(b, "Anisotropic", 0.6)
    if V2:
        # (v2) a darker plate, so that the bright bridges and wheels stand out on it, its broad stripes (Geneva waves) cut deeper
        C._set(b, "Base Color", ((0.40, 0.40, 0.45, 1) if look == "day" else (0.20, 0.195, 0.235, 1))); C._set(b, "Roughness", 0.34); C._set(b, "Anisotropic", 0.0)
        _grain(nt, b, 0.15, 0.24 * float(os.environ.get("ING_GRAIN", "1")), 0.0, kind="bands", tangent=False, profile="SAW"); return m
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.inputs["Scale"].default_value = 7.0; w.inputs["Distortion"].default_value = 0.0
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; nt.links.new(w.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"]); return m
def satin_enamel(look):
    m, nt, b = C._bsdf("senamel_" + look); C._set(b, "Base Color", ((0.052, 0.016, 0.175, 1) if look == "day" else (0.038, 0.011, 0.13, 1))); C._set(b, "Roughness", 0.42)
    C._set(b, "Coat Weight", 0.2); C._set(b, "Coat Roughness", 0.3); _bump(nt, b, 180, 0.03); return m
def gem(name, r, mat, loc=(0, 0, 0), n=16):
    """a brilliant-cut stone, as the Adamas diamond: a flat table, a crown of facets, a deep pavilion to a point; flat-shaded to sparkle"""
    bm = bmesh.new(); h_c, h_p, t = r * 0.38, r * 0.95, 0.56
    gird = [bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
    tab = [bm.verts.new((r * t * math.cos(2 * math.pi * (k + 0.5) / n), r * t * math.sin(2 * math.pi * (k + 0.5) / n), h_c)) for k in range(n)]
    apex = bm.verts.new((0, 0, -h_p)); bm.faces.new(tab)
    for k in range(n):
        j = (k + 1) % n; bm.faces.new((gird[k], gird[j], tab[k])); bm.faces.new((gird[j], tab[j], tab[k])); bm.faces.new((gird[j], gird[k], apex))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = False
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat); o.location = loc; return o
def heart(name, r, look, loc):
    """an instrument's heart: Ingenium's star in the metalwork finish; a faceted violet stone in a silver collet in the other two"""
    x, y, z = loc
    if FINISH == "metal":
        C.lathe(name + "d", [(0, z - 0.01), (r * 1.05, z - 0.01), (r * 1.12, z + 0.015), (r * 1.05, z + 0.04), (0, z + 0.035)], 72, enamel(look)).location = (x, y, 0)
        obs = rose(name, r, look, z=z + 0.04)
        for o in obs: o.location = (x, y, z + 0.04)
        return obs
    C.lathe(name + "c", [(r * 0.86, z - 0.02), (r * 1.1, z - 0.02), (r * 1.14, z + 0.02), (r * 1.08, z + 0.07), (r * 0.98, z + 0.07)], 72, silver(look, True)).location = (x, y, 0)
    for k in range(6):
        a = k * math.pi / 3; C.box(name + "p%d" % k, (r * 0.16, r * 0.08, r * 0.3), silver(look, True), loc=(x + r * 1.0 * math.cos(a), y + r * 1.0 * math.sin(a), z + 0.09), rot=(0, 0, a), bevel=r * 0.03)
    return [gem(name, r, crystal(look), (x, y, z + 0.06))]
def stone(name, r, look, loc):
    """a small jewel: a cut stone in the crystal finishes, an enamel cabochon in the metalwork one"""
    if FINISH == "metal": return C.sphere(name, r, enamel(look), loc=loc, segs=24)
    return gem(name, r, crystal(look), loc)
def band_mat(look):
    return crystal(look, dark=True) if FINISH == "crystal" else enamel(look)
def face_mat(look):
    return crystal(look, dark=True) if FINISH == "crystal" else face(look)

# ---------- light: bright with depth by Day, lit and readable by Night ----------
def lights(s, look):
    w = bpy.data.worlds.new(look); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
    def area(name, energy, size, rgb, loc, aim=(0, 0, 0)):
        L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size; L.color = rgb; o = bpy.data.objects.new(name, L); s.collection.objects.link(o); o.location = loc
        d = Vector(aim) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); return o
    # a studio's sky for the metal to mirror: bright above, a soft band at the horizon, darker below, so that silver shows its depth
    nt = w.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1.0; mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sp.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    E = ramp.color_ramp.elements
    if look == "day": cols = [(0.0, (0.20, 0.19, 0.25)), (0.46, (0.55, 0.53, 0.62)), (0.52, (0.86, 0.84, 0.92)), (1.0, (1.0, 0.99, 1.0))]
    if look == "day" and V2:
        # (v2) a studio with a darker wall where the faces look, so that silver shows a defined dark band beside its bright edges
        cols = [(0.0, (0.10, 0.10, 0.13)), (0.45, (0.30, 0.29, 0.35)), (0.50, (0.70, 0.69, 0.76)), (0.535, (0.42, 0.41, 0.48)), (0.64, (0.30, 0.29, 0.35)), (0.80, (0.62, 0.61, 0.68)), (1.0, (1.0, 0.99, 1.0))]
    else: cols = [(0.0, (0.008, 0.007, 0.012)), (0.47, (0.04, 0.035, 0.06)), (0.53, (0.16, 0.15, 0.22)), (1.0, (0.03, 0.028, 0.045))]
    E[0].position, E[0].color = cols[0][0], (*cols[0][1], 1); E[1].position, E[1].color = cols[-1][0], (*cols[-1][1], 1)
    for pos, c in cols[1:-1]: e = E.new(pos); e.color = (*c, 1)
    if look == "day":
        bg.inputs["Strength"].default_value = 0.75
        if V2:   # (v2) a smaller key for crisper edges and shadows; a strip light high behind for a bright line on every rim
            area("key", 600, 2.0, (1.0, 0.99, 0.97), (-3.0, -3.2, 4.2)); area("fill", 150, 4.0, (0.90, 0.88, 1.0), (3.6, -2.4, 1.2)); area("rim", 300, 2.4, (0.86, 0.84, 1.0), (1.0, 4.0, 3.0))
            area("floor", 50, 6.0, (0.85, 0.82, 0.95), (0, -1.0, -3.0)); st = area("strip", 220, 0.4, (1.0, 1.0, 1.0), (0.0, 2.0, 5.0)); st.data.shape = "RECTANGLE"; st.data.size = 4.0; st.data.size_y = 0.35
        else:
            area("key", 520, 3.5, (1.0, 0.99, 0.97), (-3.0, -3.2, 4.2)); area("fill", 160, 5.0, (0.90, 0.88, 1.0), (3.6, -2.4, 1.2)); area("rim", 260, 3.0, (0.86, 0.84, 1.0), (1.0, 4.0, 3.0))
            area("floor", 60, 6.0, (0.85, 0.82, 0.95), (0, -1.0, -3.0))
    else:
        bg.inputs["Strength"].default_value = 1.0
        # neutral light by Night, as on the compass: the metal stays gunmetal with white highlights; only the enamel and the glow are violet
        area("key", 420 if not V2 else 460, 2.6 if not V2 else 1.8, (0.95, 0.95, 1.0), (-3.0, -3.0, 4.0)); area("rim", 300, 3.0 if not V2 else 2.4, (0.86, 0.82, 1.0), (1.4, 4.0, 2.6)); area("fill", 70, 5.0, (0.80, 0.78, 0.95), (3.8, -2.6, 0.6))
        area("under", 40, 4.0, (0.70, 0.60, 1.0), (0, -1.5, -2.5))
        if V2: st = area("strip", 160, 0.4, (0.92, 0.92, 1.0), (0.0, 2.0, 5.0)); st.data.shape = "RECTANGLE"; st.data.size = 4.0; st.data.size_y = 0.35
def render(s, out, look, size=900, samples=128):
    """Cycles, denoised, its background left clear for the head behind; AgX at a medium high contrast, so that by Day nothing washes out
    and by Night the metal still shows its light"""
    s.render.engine = "CYCLES"
    try: s.cycles.device = "CPU"
    except Exception: pass
    if os.environ.get("ING_THREADS"): s.render.threads_mode = "FIXED"; s.render.threads = int(os.environ["ING_THREADS"])
    s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.02
    try: s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    s.cycles.max_bounces = 12; s.cycles.transmission_bounces = 12; s.cycles.glossy_bounces = 8
    if V2:   # (v2) crisper: a narrower pixel filter and the denoiser's careful prefilter, which keeps fine lines and letters sharp
        s.cycles.filter_width = 1.0; s.cycles.adaptive_threshold = 0.01
        try: s.cycles.denoising_prefilter = "ACCURATE"; s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        except Exception: pass
    s.render.film_transparent = True
    try: s.cycles.film_transparent_glass = True
    except Exception: pass
    s.render.resolution_x = s.render.resolution_y = size; s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "AgX"
    for lk in ((os.environ.get("ING_AGX"),) if os.environ.get("ING_AGX") else ()) + ("AgX - Medium High Contrast", "AgX - Punchy"):
        try: s.view_settings.look = lk; break
        except Exception: pass
    s.view_settings.exposure = -0.15 if look == "day" else 0.35
    if os.environ.get("ING_BORDER"):   # (a test of one part of the picture, at full size)
        x0, y0, x1, y1 = [float(v) for v in os.environ["ING_BORDER"].split(",")]; s.render.use_border = True; s.render.use_crop_to_border = True
        s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = x0, y0, x1, y1
    s.render.filepath = out; bpy.ops.render.render(write_still=True)
def face_on(s):
    """a dial built flat (its face up) is turned to face the eye"""
    root = bpy.data.objects.new("root", None); s.collection.objects.link(root)
    for o in list(s.objects):
        if o is not root and o.parent is None and o.type in ("MESH", "CURVE", "FONT", "EMPTY"): o.parent = root
    root.rotation_euler = (math.radians(90), 0, 0); bpy.context.view_layer.update()
def main(build, name, cam_kw=None, margin=1.08, face=False):
    out = sys.argv[sys.argv.index("--") + 1]; rest = sys.argv[sys.argv.index("--") + 2:]
    looks = ["day", "night"] if not rest or rest[0] == "both" else [rest[0]]; size = int(rest[1]) if len(rest) > 1 else 900
    os.makedirs(out, exist_ok=True)
    for look in looks:
        C.reset(); _F.clear(); s = bpy.context.scene; build(s, look)   # (a reset scene has lost the fonts loaded before it)
        if face: face_on(s)
        lights(s, look)
        kw = dict(dict(dist=7.0, el=18.0, az=-14.0, lens=80), **(cam_kw or {})); cam = C.camera(s, **kw); C.fit(s, cam, margin)
        render(s, os.path.join(out, "%s_%s_%s.png" % (name, FINISH, look)), look, size, int(os.environ.get("ING_SAMPLES", "128")))
