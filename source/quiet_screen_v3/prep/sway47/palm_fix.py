"""palm_fix.py LAND_REAL.py: the date palms made real (Quiet Screen 4.7; her word of 20 December 2026, on Angkor's moat:
"These trees look really fake"). Writes the file in place.

Before: each frond was a midrib with leaflets as separate slivers 7 cm wide, in a green of about 5 per cent brightness, so that
from the far shore the crowns all but vanished and the trunks stood as bare poles. Now each frond is a feather: a ribbon set in a
V along its arching midrib, as wide as its leaflets are long, its leaflets a comb cut in its transparency (so that up close it
is a frond of separate leaflets, and from afar a crown full and feathery, with sky showing through), green as a palm's fronds
are (about 10 to 14 per cent), lit through from behind; more fronds, the young ones upright, the old ones arching down; the
hanging dead ones straw-coloured; and at the top of the trunk the boots of the cut fronds."""
import sys

path = sys.argv[1]
s = open(path, encoding="utf-8").read()
i = s.index("def palm_mesh(")
j = s.index("class Palms:")

NEW = r'''def palm_mesh(name, rs, h, fronds=18, dead=5, mats=None):
    """a date palm h tall (its crown included): a ringed trunk leaning a little, the boots of old fronds at its top, a full
    crown of fronds, each a feather (a V-shaped ribbon along its arching midrib, its leaflets cut as a comb in the leaf
    material's transparency), and the old fronds hanging dead below. The 'fac' attribute: on the trunk its bark's place; on a
    frond, how far along it (x) and how far out from the midrib (y)"""
    v, f, mi, uv = [], [], [], []
    fronds = int(round(fronds * 2.0))
    lean = rs.uniform(0.02, 0.09) * h
    la = rs.uniform(0, 2 * math.pi)
    th = h * rs.uniform(0.78, 0.84)
    nr = max(4, int(th / 0.45) + 1)
    seg = 8
    for i in range(nr):
        t = i / (nr - 1)
        z = th * t
        cx, cy = lean * t ** 1.6 * math.cos(la), lean * t ** 1.6 * math.sin(la)
        r = (0.32 - 0.08 * t) * (1.08 if i % 2 else 0.95) * (1.0 + 0.9 * max(0.0, t - 0.9) / 0.1)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            v.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for i in range(nr - 1):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            f.append([a, b, b + seg, a + seg])
            mi.append(0)
            z0, z1 = th * i / (nr - 1), th * (i + 1) / (nr - 1)
            u0, u1 = j * 0.27, (j + 1) * 0.27
            uv.append([(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
    top = np.array((lean * math.cos(la), lean * math.sin(la), th))
    up = np.array((0.0, 0.0, 1.0))
    ns = 14
    for k in range(fronds + dead):
        live = k < fronds
        # the young fronds stand up in the middle, the older arch out and down round them
        age = rs.random() if live else 1.0
        az = 2 * math.pi * k * 0.618034 + rs.uniform(-0.2, 0.2) if live else rs.uniform(0, 2 * math.pi)
        e0 = (1.25 - 1.15 * age + rs.uniform(-0.12, 0.12)) if live else rs.uniform(-1.40, -1.05)
        Lf = rs.uniform(3.4, 4.6) * (h / 12.0) ** 0.25 * ((0.75 + 0.35 * age) if live else 0.8)
        droop = (0.15 + 0.55 * age) * rs.uniform(0.8, 1.2) if live else 0.05
        d0 = np.array((math.cos(e0) * math.cos(az), math.cos(e0) * math.sin(az), math.sin(e0)))

        def pos(t):
            return top + d0 * Lf * t + np.array((0.0, 0.0, -droop * Lf * t * t))
        rows = []
        for i in range(ns):
            t = 0.08 + 0.92 * i / (ns - 1)
            p = pos(t)
            tg = pos(min(1.0, t + 0.01)) - pos(max(0.0, t - 0.01))
            tg /= max(np.linalg.norm(tg), 1e-6)
            sd = np.cross(tg, up)
            if np.linalg.norm(sd) < 1e-4:
                sd = np.array((1.0, 0.0, 0.0))
            sd /= np.linalg.norm(sd)
            # the leaflets: longest a third of the way along, short at the base and the tip
            ln = 0.88 * (Lf / 4.0) * max(0.12, math.sin(math.pi * min(1.0, (t - 0.02) / 0.99))) ** 0.55
            sides = []
            for side in (-1, 1):
                dirv = side * sd * 0.82 + up * 0.40 + tg * 0.30 if live else side * sd * 0.45 + tg * 0.6 - up * 0.35
                dirv = dirv / np.linalg.norm(dirv)
                sides.append(p + dirv * ln)
            rows.append((p, sides, t))
        for i in range(ns - 1):
            p0, s0, t0 = rows[i]
            p1, s1, t1 = rows[i + 1]
            for si, side in enumerate((-1.0, 1.0)):
                o = len(v)
                v += [tuple(p0), tuple(p1), tuple(s1[si]), tuple(s0[si])]
                f.append([o, o + 1, o + 2, o + 3] if side > 0 else [o + 3, o + 2, o + 1, o])
                mi.append(1 if live else 2)
                q = [(t0, 0.0), (t1, 0.0), (t1, 1.0), (t0, 1.0)]
                uv.append(q if side > 0 else q[::-1])
    V = np.array(v, dtype=np.float32)
    ob = L.mesh_object(name, V, f, None, corner_attrs={'fac': ('FLOAT2', np.array([c for x in uv for q in x for c in q], dtype=np.float32))})
    me = ob.data
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', np.array(mi, dtype=np.int32))
    data = ob.data
    bpy.data.objects.remove(ob)
    return data


def palm_mats():
    trunk = L.new_mat('palm_trunk')
    N = L.Nodes(trunk)
    fac = N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector']
    sep = N.n('ShaderNodeSeparateXYZ', fac)
    dn, r, hh = scans(N, ('palm_tree_bark',), sep.outputs['X'], sep.outputs['Y'], 0.0)
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(cmul(N, dn, (0.20, 0.16, 0.12)), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.7
    N.link(hh, bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    out = [trunk]
    for nm, c0, c1, n_leaf in (('palm_frond', (0.075, 0.105, 0.040), (0.115, 0.135, 0.052), 46.0),
                               ('palm_dead', (0.30, 0.235, 0.14), (0.38, 0.30, 0.18), 30.0)):
        m = L.new_mat(nm)
        try:
            m.blend_method = 'HASHED'
        except Exception:
            pass
        N = L.Nodes(m)
        fac = N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector']
        sep = N.n('ShaderNodeSeparateXYZ', fac)
        oi = N.n('ShaderNodeObjectInfo')
        geo = N.n('ShaderNodeNewGeometry')
        # the comb: leaflets set slantwise along the frond (each a band across the ribbon, raked forward toward its tip), a
        # gap between each, the tips narrowing; seen from afar, about seven parts in ten leaf
        s = N.math('FRACT', N.math('SUBTRACT', N.math('MULTIPLY', sep.outputs['X'], n_leaf), N.math('MULTIPLY', sep.outputs['Y'], 0.45)))
        w = N.math('SUBTRACT', 0.86, N.math('MULTIPLY', sep.outputs['Y'], 0.36))
        band = smoothstep(N, N.math('SUBTRACT', w, s), -0.06, 0.06)
        tip = N.math('SUBTRACT', 1.0, smoothstep(N, sep.outputs['Y'], 0.92, 1.0))
        alpha = N.math('MULTIPLY', band, tip)
        k = N.math('FRACT', N.math('ADD', N.math('MULTIPLY', geo.outputs['Random Per Island'], 0.6), oi.outputs['Random']))
        c = cmix(N, k, c0, c1)
        # a little lighter toward the leaflets' tips, as the sun bleaches them
        c = cmix(N, N.math('MULTIPLY', sep.outputs['Y'], 0.5), c, tuple(min(1.0, x * 1.35) for x in c1))
        b = N.n('ShaderNodeBsdfPrincipled')
        N.link(c, b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.50
        t = N.n('ShaderNodeBsdfTranslucent')
        N.link(cscale(N, c, 1.1), t.inputs['Color'])
        mx = N.n('ShaderNodeMixShader', 0.30, b.outputs[0], t.outputs[0])
        tr = N.n('ShaderNodeBsdfTransparent')
        mx2 = N.n('ShaderNodeMixShader', alpha, tr.outputs[0], mx.outputs[0])
        N.link(mx2.outputs[0], N.out.inputs['Surface'])
        out.append(m)
    return out


'''
s = s[:i] + NEW + s[j:]
open(path, "w", encoding="utf-8").write(s)
print("palms rebuilt in", path)
