"""grove_kit.py: the trees of the classical cities (26 December 2026): stone pines and cypresses grown here from the twigs of a photo-scanned
pine (Poly Haven's pine_tree_01, CC0), old olives (its island trees), and the broad trees and bushes the other landscapes share.

A stone pine (Pinus pinea) is a bare trunk that forks high up and carries a wide, flat crown; a cypress is a tall dark flame. Each kind is grown
three times, each time its own way, as one mesh, and then placed many times. Lengths in metres."""
import math, os
import numpy as np
import bpy
import land_lib as L
import land_real as LR
import land_crag as C


def _read(me):
    """a mesh as plain arrays: corners, each face's first loop and size, loops, uv, each face's material"""
    nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons)
    co, lv = np.empty(nv * 3, np.float32), np.empty(nl, np.int32)
    ls, lt, mi = np.empty(nf, np.int32), np.empty(nf, np.int32), np.empty(nf, np.int32)
    me.vertices.foreach_get('co', co)
    me.loops.foreach_get('vertex_index', lv)
    me.polygons.foreach_get('loop_start', ls)
    me.polygons.foreach_get('loop_total', lt)
    me.polygons.foreach_get('material_index', mi)
    uv = np.zeros(nl * 2, np.float32)
    if me.uv_layers:
        me.uv_layers[0].data.foreach_get('uv', uv)
    return dict(co=co.reshape(-1, 3), lv=lv, ls=ls, lt=lt, mi=mi, uv=uv.reshape(-1, 2), mats=[m for m in me.materials])


def _join(name, parts, mats):
    """one mesh of many: parts [(arrays, 3x3, shift, material index or None), ...]"""
    CO, LV, LT, UV, MI = [], [], [], [], []
    nv = 0
    for (a, R, t, m) in parts:
        CO.append(a['co'] @ R.T + t)
        LV.append(a['lv'] + nv)
        LT.append(a['lt'])
        UV.append(a['uv'])
        MI.append(np.full(len(a['lt']), m, np.int32) if m is not None else a['mi'])
        nv += len(a['co'])
    CO, LV, LT, UV, MI = (np.concatenate(x) for x in (CO, LV, LT, UV, MI))
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(CO))
    me.vertices.foreach_set('co', CO.astype(np.float32).reshape(-1))
    me.loops.add(len(LV))
    me.loops.foreach_set('vertex_index', LV.astype(np.int32))
    me.polygons.add(len(LT))
    st = np.zeros(len(LT), np.int32)
    st[1:] = np.cumsum(LT)[:-1]
    me.polygons.foreach_set('loop_start', st)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', MI)
    lay = me.uv_layers.new(name='UVMap')
    lay.data.foreach_set('uv', UV.astype(np.float32).reshape(-1))
    me.update(calc_edges=True)
    me.validate()
    return me


def _tube(P, r, seg=8):
    """a limb along points P with radii r, as arrays"""
    P = np.asarray(P, float)
    n = len(P)
    V, U = [], []
    s = 0.0
    for i in range(n):
        t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        t /= max(np.linalg.norm(t), 1e-9)
        h = np.array((1.0, 0.0, 0.0)) if abs(t[2]) > 0.8 else np.array((0.0, 0.0, 1.0))
        a = np.cross(t, h)
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        s += np.linalg.norm(P[i] - P[max(i - 1, 0)])
        for k in range(seg):
            q = 2 * math.pi * k / seg
            V.append(P[i] + r[i] * (math.cos(q) * a + math.sin(q) * b))
            U.append((k / seg, 0.12 + 0.76 * abs(((s / 9.0) % 2.0) - 1.0)))
    F, FU = [], []
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            F += [i * seg + k, (i + 1) * seg + k, (i + 1) * seg + k2, i * seg + k2]
            FU += [(k / seg, U[i * seg][1]), (k / seg, U[(i + 1) * seg][1]), ((k + 1) / seg, U[(i + 1) * seg][1]), ((k + 1) / seg, U[i * seg][1])]
    nf = (n - 1) * seg
    return dict(co=np.asarray(V, np.float32), lv=np.asarray(F, np.int32), lt=np.full(nf, 4, np.int32), uv=np.asarray(FU, np.float32), mi=np.zeros(nf, np.int32))


def _turn(d, roll):
    """the turn that lays a twig's own length (its +Y) along d, rolled about it"""
    d = d / max(np.linalg.norm(d), 1e-9)
    h = np.array((0.0, 0.0, 1.0)) if abs(d[2]) < 0.95 else np.array((1.0, 0.0, 0.0))
    x = np.cross(d, h)
    x /= np.linalg.norm(x)
    z = np.cross(x, d)
    c, s = math.cos(roll), math.sin(roll)
    x2, z2 = c * x + s * z, -s * x + c * z
    return np.stack([x2, d, z2], 1)


class Grove(C.Trees):
    """C.Trees with the trees of the south: 'pine1'..'pine3' (stone pines), 'cyp1'..'cyp3' (cypresses), 'olive1', 'olive2' (old olives), 'small' (a
    young broad tree on a tall trunk)"""
    LIB = dict(C.Trees.LIB, small=('tree_small_02', 'tree_small_02_LOD1'), olive1=('island_tree_01', 'island_tree_01_LOD1'), olive2=('island_tree_02', 'island_tree_02_LOD1'),
               sear1=('searsia_burchellii', 'searsia_burchellii_medium_LOD2'), sear2=('searsia_burchellii', 'searsia_burchellii_small_LOD2'))
    PARTS = None

    def parts(self):
        """the scanned pine's twigs and bark"""
        if Grove.PARTS is None:
            path = os.path.join(LR.ASSETS, 'models', 'pine_tree_01', 'pine_tree_01_1k.blend')
            want = ['pine_tree_01_twig_%s_LOD2' % k for k in 'abcfg'] + ['pine_tree_01_trunk_c']
            before = set(bpy.data.images.keys())
            with bpy.data.libraries.load(path, link=False) as (src, dst):
                dst.objects = [n for n in src.objects if n in want]
            for nm in set(bpy.data.images.keys()) - before:
                im = bpy.data.images[nm]
                if im.filepath.startswith('//'):
                    im.filepath = os.path.join(os.path.dirname(path), im.filepath[2:])
            tw, bark = [], None
            for ob in list(dst.objects):
                if 'twig' in ob.name:
                    a = _read(ob.data)
                    c = a['co']                                   # its root at the origin, its length along +Y
                    root = c[np.argsort(np.hypot(c[:, 0], np.hypot(c[:, 1], c[:, 2])))[:12]].mean(0)
                    far = c[np.argmax(np.linalg.norm(c - root, axis=1))]
                    d = far - root
                    ln = float(np.linalg.norm(d))
                    a['co'] = ((c - root) @ _turn(d, 0.0)) / ln      # one long
                    tw.append(a)
                    mt = ob.data.materials[0]
                else:
                    bark = ob.data.materials[0]
                bpy.data.objects.remove(ob)
            self.dress(mt.node_tree)
            Grove.PARTS = (tw, mt, bark)
        return Grove.PARTS

    def load(self, key):
        if key in self.mesh:
            return
        if key.startswith('pine') or key.startswith('cyp'):
            rs = np.random.RandomState(7919 + sum(map(ord, key)))
            me = (self.grow_pine if key.startswith('pine') else self.grow_cypress)(key, rs, int(key[-1]))
            z = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get('co', z)
            self.mesh[key], self.h[key] = me, float(z.reshape(-1, 3)[:, 2].max())
            print('  %s: one mesh of %d faces, %.1f m tall' % (key, len(me.polygons), self.h[key]), flush=True)
            return
        C.Trees.load(self, key)

    def grow_pine(self, name, rs, k):
        """a stone pine about 17 m tall: a leaning trunk, limbs that open like ribs, clumps of needles that make a wide low dome"""
        tw, mt, bark = self.parts()
        H, R, th = 16.5, (6.2, 7.0, 5.6)[k - 1], (3.4, 3.0, 3.8)[k - 1]
        zf = H - th - (1.2, 0.8, 1.8)[k - 1]                      # where it forks
        lean = rs.uniform(-0.6, 0.6, 2)
        ts = np.linspace(0, 1, 9)
        trunk = [np.array((lean[0] * t ** 1.6 + 0.22 * math.sin(3.1 * t + k), lean[1] * t ** 1.6 + 0.18 * math.sin(2.4 * t + 2 * k), zf * t - 0.4)) for t in ts]
        P = [(_tube(trunk, [0.44 * (1 - 0.45 * t) + 0.16 * math.exp(-t * 9.0) for t in ts], 12), np.eye(3), np.zeros(3), 1)]
        top = trunk[-1]
        clumps = []
        n1 = 8
        for i in range(n1 + 1):
            a = 2 * math.pi * (i / n1 + rs.uniform(-0.04, 0.04))
            far = R * rs.uniform(0.60, 0.84) if i < n1 else 0.1
            tip = np.array((top[0] + far * math.cos(a), top[1] + far * math.sin(a), H - th * (0.62 + 0.30 * (far / R) ** 2)))
            mid = top + (tip - top) * 0.5 + np.array((0.0, 0.0, 0.55))
            m2 = top + (tip - top) * 0.22 + np.array((0.0, 0.0, 0.62))
            q = [top, m2, mid, tip]
            r0 = rs.uniform(0.15, 0.21)
            P.append((_tube(q, [r0, r0 * 0.82, r0 * 0.6, r0 * 0.3], 7), np.eye(3), np.zeros(3), 1))
            clumps.append((tip, rs.uniform(2.0, 2.7)))
            for j in range(2 if i < n1 else 0):                      # smaller limbs, each with a clump of its own
                b = a + rs.uniform(0.25, 0.60) * (1 if j else -1)
                f2 = R * rs.uniform(0.30, 0.95)
                t2 = np.array((top[0] + f2 * math.cos(b), top[1] + f2 * math.sin(b), H - th * (0.50 + 0.42 * (f2 / R) ** 2)))
                P.append((_tube([mid, (mid + t2) / 2 + np.array((0, 0, 0.25)), t2], [r0 * 0.5, r0 * 0.36, r0 * 0.2], 6), np.eye(3), np.zeros(3), 1))
                clumps.append((t2, rs.uniform(1.5, 2.3)))
        dens = 1500
        w = np.array([c[1] ** 2 for c in clumps])
        pick = rs.choice(len(clumps), dens, p=w / w.sum())
        for i in pick:
            c, cr = clumps[i]
            u, a = math.sqrt(rs.rand()), rs.uniform(0, 2 * math.pi)
            up = rs.rand() < 0.80
            z = (math.sqrt(max(1 - u * u, 0.0)) * 0.62 if up else -0.22 * rs.rand()) * cr
            p = c + np.array((u * cr * math.cos(a), u * cr * math.sin(a), z)) * rs.uniform(0.72, 1.0)
            d = np.array((math.cos(a) * u * 0.9 + rs.uniform(-0.35, 0.35), math.sin(a) * u * 0.9 + rs.uniform(-0.35, 0.35), 0.75 + rs.uniform(-0.2, 0.3) if up else 0.15))
            s = rs.uniform(1.05, 1.65)
            P.append((tw[rs.randint(len(tw))], _turn(d, rs.uniform(0, 6.28)) * s, p, 0))
        return _join(name, P, [mt, bark])

    def grow_cypress(self, name, rs, k):
        """a cypress about 14 m tall: a flame of dense dark sprays that all point up"""
        tw, mt, bark = self.parts()
        H, R = 14.0, (1.05, 1.30, 0.90)[k - 1]
        P = [(_tube([np.array((0, 0, -0.3)), np.array((0.03, 0.02, 1.4)), np.array((0, 0, H * 0.9))], [0.22, 0.17, 0.03], 8), np.eye(3), np.zeros(3), 1)]
        n = 1500
        for i in range(n):
            t = (rs.rand() ** 0.86)
            z = 0.7 + (H - 1.5) * t
            r = R * min(1.0, (t / 0.10 + 0.25)) ** 0.7 * max(1.0 - t, 0.0) ** 0.62 * (1.0 + 0.20 * math.sin(5.0 * t + k * 2.1 + 2.2 * math.sin(t * 9.0)))
            a = rs.uniform(0, 2 * math.pi)
            r *= (0.90 + 0.18 * math.sin(3 * a + 11.0 * t + k)) * math.sqrt(rs.uniform(0.35, 1.0))
            p = np.array((r * math.cos(a), r * math.sin(a), z))
            d = np.array((math.cos(a) * 0.30 + rs.uniform(-0.10, 0.10), math.sin(a) * 0.30 + rs.uniform(-0.10, 0.10), 1.0))
            s = rs.uniform(0.65, 1.05) * (1.0 - 0.30 * t)
            P.append((tw[rs.randint(len(tw))], _turn(d, rs.uniform(0, 6.28)) * s, p, 0))
        return _join(name, P, [mt, bark])

    # ---------- a tree by its name, in the colours it has in the south ----------
    def tree(self, rnd, what, x, y, z, h, lean=0.03, sq=1.0):
        """what: pine, cypress, olive, broad, small, bush"""
        if what == 'pine':
            return self.place('pine%d' % rnd.randint(1, 3), x, y, z, h, rnd.uniform(0, 6.28), lean, sq * rnd.uniform(0.92, 1.12), (rnd.uniform(0.535, 0.575), rnd.uniform(0.95, 1.15), rnd.uniform(1.7, 2.3)))
        if what == 'cypress':
            return self.place('cyp%d' % rnd.randint(1, 3), x, y, z, h, rnd.uniform(0, 6.28), lean * 0.5, sq * rnd.uniform(0.85, 1.15), (rnd.uniform(0.555, 0.60), rnd.uniform(0.80, 1.0), rnd.uniform(1.25, 1.7)))
        if what == 'olive':
            return self.place(rnd.choice(('olive1', 'olive2')), x, y, z, h, rnd.uniform(0, 6.28), lean, sq * rnd.uniform(0.95, 1.2), (rnd.uniform(0.50, 0.54), rnd.uniform(0.38, 0.55), rnd.uniform(1.15, 1.6)))
        if what == 'small':
            return self.place('small', x, y, z, h, rnd.uniform(0, 6.28), lean, sq * rnd.uniform(0.95, 1.25), (rnd.uniform(0.49, 0.52), rnd.uniform(0.7, 0.9), rnd.uniform(0.85, 1.2)))
        if what == 'bush':
            return self.place(rnd.choice(('bush1', 'bush2', 'bush3')), x, y, z, h, rnd.uniform(0, 6.28), 0.0, sq * rnd.uniform(1.0, 1.4), (rnd.uniform(0.485, 0.525), rnd.uniform(0.6, 0.9), rnd.uniform(0.8, 1.2)))
        return self.place(rnd.choice(('tree1', 'tree2', 'tree3', 'jac')), x, y, z, h, rnd.uniform(0, 6.28), lean, sq, (rnd.uniform(0.485, 0.53), rnd.uniform(0.70, 0.95), rnd.uniform(0.85, 1.3)))
