"""What the scenes of near cliffs share (26 December 2026): photo-scanned rocks set as cliffs, scanned trees with their own colours, window glass lit
from within, the great light's reach, a quick picture for the eye. First written for the hidden valley (land_hidden.py, which keeps its own
copy, so that its approved pictures stay as they are); land_starlight.py uses these."""
import os, math, random, time
import numpy as np
import bpy
import land_lib as L
import land_kit as K
import land_real as LR

DAY = os.environ.get('LAND_DAY') == '1'
SKIP = tuple(os.environ.get('SKIP', '-').split(','))          # (for measuring: kinds of plants left out)


def pane_mat(name='glass', E0=1.0):
    """window glass: dark, a little of the sky shining in it; lit from within, a warm room, brightest low (as land_real's openings, without
    their shutters)"""
    m = L.new_mat(name)
    N = L.Nodes(m)
    fw, fc = L.switches(N)
    fs = N.value(0.0, 'SPILL')
    LR.SPILL.append(fs)
    sep = N.n('ShaderNodeSeparateXYZ', N.n('ShaderNodeAttribute', attribute_name='fac').outputs['Vector'])
    u, v = sep.outputs['X'], sep.outputs['Y']
    lit, col = LR.attr(N, 'lit'), LR.attr(N, 'col', 'Color')
    geo = N.n('ShaderNodeNewGeometry')
    b = N.n('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.018, 0.017, 0.016, 1.0)
    b.inputs['Roughness'].default_value = 0.34 if DAY else 0.14
    # old glass is never flat: each pane throws the sky a little its own way
    wob = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 1.6, 3.0, 0.5).outputs['Factor']
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.25
    bn.inputs['Distance'].default_value = 0.10
    N.link(wob, bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    prof = N.math('MULTIPLY', N.math('ADD', 0.50, N.math('MULTIPLY', N.math('SUBTRACT', 1.0, v), 0.60)),
                  N.math('SUBTRACT', 1.0, N.math('MULTIPLY', N.math('ABSOLUTE', N.math('SUBTRACT', u, 0.5)), 0.6)))
    nn = N.n('ShaderNodeTexNoise', geo.outputs['Position'], None, 1.1, 2.0, 0.5).outputs['Factor']
    s = N.math('MULTIPLY', N.math('MULTIPLY', N.math('MAXIMUM', lit, 0.0), prof), N.math('MULTIPLY', N.math('ADD', 0.55, nn), E0))
    cam = N.n('ShaderNodeLightPath').outputs['Is Camera Ray']
    sw = LR.fmix(N, cam, fs.outputs[0], fw)
    e = N.n('ShaderNodeEmission')
    N.link(col, e.inputs['Color'])
    N.link(N.math('MULTIPLY', s, sw), e.inputs['Strength'])
    N.link(N.n('ShaderNodeAddShader', b.outputs[0], e.outputs[0]).outputs[0], N.out.inputs['Surface'])
    return m


def peak_mat(lie_=(0.50, 0.66), high_=(95.0, 250.0), rough_=0.62, snow=None, rock_=((0.070, 0.068, 0.072), (0.235, 0.222, 0.214))):
    """a far mountain: rock in broad and fine tones, darker runs down its faces, snow where it can lie. No photo scan: on a far face a
    scan's repeat shows as a net"""
    m = L.new_mat('peak')
    N = L.Nodes(m)
    geo = N.n('ShaderNodeNewGeometry')
    pos = geo.outputs['Position']
    z = N.n('ShaderNodeSeparateXYZ', pos).outputs['Z']
    up = N.n('ShaderNodeSeparateXYZ', geo.outputs['Normal']).outputs['Z']
    n1 = N.n('ShaderNodeTexNoise', pos, None, 1.0 / 85.0, 9.0, 0.66).outputs['Factor']
    sv = N.vmath('MULTIPLY', pos, (1.0 / 13.0, 1.0 / 13.0, 1.0 / 130.0))
    n2 = N.n('ShaderNodeTexNoise', sv, None, 1.0, 6.0, 0.62).outputs['Factor']
    rock = LR.cmix(N, LR.smoothstep(N, n1, 0.34, 0.68), *rock_)
    rock = LR.cscale(N, rock, N.math('ADD', 0.55, N.math('MULTIPLY', n2, 0.95)))
    n3 = N.n('ShaderNodeTexNoise', pos, None, 1.0 / 42.0, 8.0, 0.64).outputs['Factor']
    lie = LR.smoothstep(N, N.math('ADD', up, N.math('MULTIPLY', N.math('SUBTRACT', n3, 0.5), rough_)), *lie_)
    high = LR.smoothstep(N, N.math('ADD', z, N.math('MULTIPLY', N.math('SUBTRACT', n1, 0.5), 260.0)), *high_)
    where = N.math('MULTIPLY', lie, high)
    if snow:                                                   # (the scene says how readily snow lies at each point; here its edge is torn, finely, and in runs down the faces)
        fr = N.n('ShaderNodeTexNoise', pos, None, 1.0 / 11.0, 9.0, 0.66).outputs['Factor']
        rn = N.n('ShaderNodeTexNoise', N.vmath('MULTIPLY', pos, (1.0 / 4.0, 1.0 / 4.0, 1.0 / 34.0)), None, 1.0, 5.0, 0.60).outputs['Factor']
        t = N.math('ADD', N.math('MULTIPLY', N.math('SUBTRACT', fr, 0.5), 0.62), N.math('MULTIPLY', N.math('SUBTRACT', rn, 0.5), 0.42))
        where = LR.smoothstep(N, N.math('ADD', LR.attr(N, snow), t), 0.37, 0.47)
        ck = N.n('ShaderNodeTexNoise', N.vmath('MULTIPLY', pos, (1.0 / 6.0, 1.0 / 6.0, 1.0 / 15.0)), None, 1.0, 8.0, 0.70).outputs['Factor']
        rock = LR.cscale(N, rock, N.math('ADD', 0.35, N.math('MULTIPLY', LR.smoothstep(N, ck, 0.30, 0.66), 1.0)))     # (cracks and shades in the bare rock)
    col = LR.cmix(N, where, rock, (0.86, 0.88, 0.93))
    b = N.n('ShaderNodeBsdfPrincipled')
    N.link(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    bn = N.n('ShaderNodeBump')
    bn.inputs['Strength'].default_value = 1.0
    bn.inputs['Distance'].default_value = 9.0
    N.link(N.math('ADD', n3, N.math('MULTIPLY', n2, 0.35)), bn.inputs['Height'])
    N.link(bn.outputs['Normal'], b.inputs['Normal'])
    N.link(b.outputs[0], N.out.inputs['Surface'])
    return m


class Rocks:
    """scanned cliffs and boulders, placed many times; their colours brought together (grey, a little warm), moss and grass on what
    faces up"""
    LIB = dict(sea=('coastal_cliff_02', '2k', 'coastal_cliff_02_LOD2'), sea4=('coastal_cliff_04', '2k', 'coastal_cliff_04_LOD3'),
               mount=('mountainside', '2k', 'mountainside_LOD1'), face1=('rock_face_01', '2k', 'rock_face_01'), face2=('rock_face_02', '2k', 'rock_face_02'),
               round1=('namaqualand_cliff_01', '1k', 'namaqualand_cliff_01_LOD1'), round2=('namaqualand_cliff_02', '2k', 'namaqualand_cliff_02_LOD2'),
               boulder=('boulder_01', '1k', 'boulder_01_LOD2'))
    TINT = dict(sea=((0.62, 0.62, 0.61), 0.40), sea4=((1.10, 1.08, 1.06), 0.55), mount=((1.05, 1.06, 1.10), 0.50), face1=((1.0, 1.0, 1.0), 0.55),
                face2=((1.05, 1.02, 1.0), 0.65), round1=((0.92, 0.96, 1.0), 0.45), round2=((0.90, 0.95, 1.0), 0.45), boulder=((0.95, 0.98, 1.0), 0.45))

    def __init__(self, sc, seed=31):
        self.sc, self.rnd = sc, random.Random(seed)
        self.mesh, self.box = {}, {}
        self.n = 0

    def load(self, key):
        asset, res, obj = self.LIB[key]
        path = os.path.join(LR.ASSETS, 'models', asset, '%s_%s.blend' % (asset, res))
        before = set(bpy.data.images.keys())
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == obj]
        for name in set(bpy.data.images.keys()) - before:
            im = bpy.data.images[name]
            if im.filepath.startswith('//'):
                im.filepath = os.path.join(os.path.dirname(path), im.filepath[2:])
        me = dst.objects[0].data
        c = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', c)
        c = c.reshape(-1, 3)
        self.box[key] = (c.min(0), c.max(0))
        for m in me.materials:
            self.dress(m, *self.TINT[key])
        self.mesh[key] = me
        bpy.data.objects.remove(dst.objects[0])

    def dress(self, m, tint, sat):
        nt = m.node_tree
        N = L.Nodes.__new__(L.Nodes)
        N.nt = nt
        b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
        inp = b.inputs['Base Color']
        src = inp.links[0].from_socket
        nt.links.remove(inp.links[0])
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = sat
        nt.links.new(src, hs.inputs['Color'])
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        pos = geo.outputs['Position']
        up = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Normal'], up.inputs[0])
        col = LR.cmul(N, hs.outputs['Color'], tuple(tint))
        # broad patches paler and darker, dark runs where water has gone down the face
        big = N.n('ShaderNodeTexNoise', pos, None, 1.0 / 26.0, 4.0, 0.6).outputs['Factor']
        col = LR.cscale(N, col, N.math('ADD', 0.62, N.math('MULTIPLY', big, 0.80)))
        sv = N.vmath('MULTIPLY', pos, (1.0 / 3.2, 1.0 / 3.2, 1.0 / 60.0))
        run = N.n('ShaderNodeTexNoise', sv, None, 1.0, 4.0, 0.55).outputs['Factor']
        col = LR.cscale(N, col, N.math('SUBTRACT', 1.0, N.math('MULTIPLY', LR.smoothstep(N, run, 0.54, 0.70), 0.55)))
        mn = N.n('ShaderNodeTexNoise', pos, None, 0.35, 5.0, 0.6).outputs['Factor']
        mk = N.math('MULTIPLY', LR.smoothstep(N, up.outputs['Z'], 0.30, 0.72), LR.smoothstep(N, mn, 0.34, 0.58))
        gr = LR.cmix(N, LR.smoothstep(N, mn, 0.45, 0.65), (0.075, 0.085, 0.030), (0.12, 0.11, 0.045))
        col = LR.cmix(N, mk, col, gr)
        N.link(col, inp)

    def place(self, key, x, y, z, sx, sy, sz, turn=0.0, lean=0.0, flip=False):
        """its foot at z, its front to the eye (turned by turn), sx, sy, sz times its size"""
        if key not in self.mesh:
            self.load(key)
        lo, hi = self.box[key]
        ob = bpy.data.objects.new('rock_' + key, self.mesh[key])
        yaw = -math.atan2(x, y) + turn
        ob.scale = (-sx if flip else sx, sy, sz)
        ob.rotation_euler = (lean, 0.0, yaw)
        ob.location = (x, y, z - lo[2] * sz)
        self.sc.collection.objects.link(ob)
        self.n += 1
        return ob

    # each scan's own height and width, and how deep in its box its face lies, on the whole (measured)
    TALL = dict(mount=10.4, face1=4.9, face2=4.7, round2=7.0, round1=4.8, sea=9.0, sea4=10.0)
    WIDE = dict(mount=10.2, face1=7.2, face2=4.9, round2=20.2, round1=8.3, sea=40.9, sea4=86.7)
    FACE = dict(mount=-0.18, face1=2.24, face2=1.48, round2=0.30, round1=0.25, sea=-1.07, sea4=-3.0)

    def crag(self, x, y, yaw, key, z0, z1, wide=1.0, deep=0.85, lean=0.0):
        """a scanned rock from z0 to z1, kept near its own proportions, its face at (x, y)"""
        s_ = (z1 - z0) / self.TALL[key]
        x, y = x + math.sin(yaw) * self.FACE[key] * s_ * deep, y - math.cos(yaw) * self.FACE[key] * s_ * deep
        ob = self.place(key, x, y, z0, s_ * wide, s_ * deep, s_, flip=self.rnd.random() < 0.5)
        ob.rotation_euler = (lean, 0.0, yaw)
        return ob


class Trees(LR.Plants):
    """each kind of tree once in memory, whatever its colours: its leaves take their turn of hue (0.5: none), their strength and their
    lightness from each tree's own colour"""
    LIB = dict(LR.Plants.LIB, jac=('jacaranda_tree', 'jacaranda_tree_LOD1'))

    def load(self, key):
        if key in self.mesh:
            return
        LR.Plants.load(self, key)
        for m in self.mesh[key].materials:
            if m is not None and m.node_tree is not None and any(w in m.name for w in ('leaves', 'leaf', 'twig')):
                self.dress(m.node_tree)
        if key.startswith('bush'):
            self.plain_leaves(key)

    def plain_leaves(self, key):
        """a bush for far away: its leaves small whole shapes instead of pictures with cut-out edges (which cost a ray dozens of looks)"""
        me = self.mesh[key]
        leaf = [i for i, m in enumerate(me.materials) if m is not None and 'leaves' in m.name]
        nf, nv, nl = len(me.polygons), len(me.vertices), len(me.loops)
        mi, ls, lt, lv = np.empty(nf, np.int32), np.empty(nf, np.int32), np.empty(nf, np.int32), np.empty(nl, np.int32)
        me.polygons.foreach_get('material_index', mi)
        me.polygons.foreach_get('loop_start', ls)
        me.polygons.foreach_get('loop_total', lt)
        me.loops.foreach_get('vertex_index', lv)
        fl = np.repeat(np.arange(nf), lt)                            # each corner's face
        on = np.isin(mi, leaf)[fl]
        fc, vc = fl[on], lv[on]
        lab = np.arange(nv)
        for it in range(24):                                         # leaves whose faces share corners are one leaf
            fm = np.full(nf, nv)
            np.minimum.at(fm, fc, lab[vc])
            new = lab.copy()
            np.minimum.at(new, vc, fm[fc])
            if np.array_equal(new, lab):
                break
            lab = new
        co = np.empty(nv * 3, np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        vs = np.unique(vc)
        cen, cnt = np.zeros((nv, 3)), np.zeros(nv)
        np.add.at(cen, lab[vs], co[vs])
        np.add.at(cnt, lab[vs], 1.0)
        c = cen[lab[vs]] / np.maximum(cnt[lab[vs]], 1.0)[:, None]
        co[vs] = c + (co[vs] - c) * 0.74
        me.vertices.foreach_set('co', co.reshape(-1))
        me.update()
        for i in leaf:
            nt = me.materials[i].node_tree
            for q in nt.nodes:
                for inp in q.inputs:
                    if inp.name in ('Alpha', 'Opacity') and inp.is_linked:
                        nt.links.remove(inp.links[0])
                        inp.default_value = 1.0

    @staticmethod
    def dress(nt):
        for q in nt.nodes:
            for inp in q.inputs:
                if inp.name in ('Diffuse', 'Base Color') and inp.is_linked:
                    lk = inp.links[0]
                    src = lk.from_socket
                    nt.links.remove(lk)
                    hs, oi, sp = nt.nodes.new('ShaderNodeHueSaturation'), nt.nodes.new('ShaderNodeObjectInfo'), nt.nodes.new('ShaderNodeSeparateColor')
                    nt.links.new(oi.outputs['Color'], sp.inputs[0])
                    for i, w in enumerate(('Hue', 'Saturation', 'Value')):
                        nt.links.new(sp.outputs[i], hs.inputs[w])
                    nt.links.new(src, hs.inputs['Color'])
                    nt.links.new(hs.outputs['Color'], inp)
                    return

    def place(self, key, x, y, z, height, yaw=0.0, lean=0.0, squash=1.0, tint=(0.5, 1.0, 1.0)):
        if isinstance(key, tuple):
            key, tint = key
        if key.startswith(SKIP):
            return None
        self.load(key)
        ob = LR.Plants.place(self, key, x, y, z, height, yaw, lean, squash)
        ob.color = (tint[0], tint[1], tint[2], 1.0)
        return ob
