"""Rocks and trees from photo scans (Poly Haven, CC0), for the wild parts of any land of the Quiet Screen (25 December 2026): cliffs and
boulders brought to one colour, with moss on what faces up; trees kept once in memory, each placed with its own turn of colour; and a
forest of a hundred thousand trees as one light mesh whose every small face carries a tree. First written for the hidden valley of the
elves (land_hidden.py); used by the lake (land_lake.py)."""
import os, math
import numpy as np
import bpy
import land_lib as L
import land_real as LR


class Rocks:
    """scanned cliffs and boulders, placed many times; their colours brought together (grey, a little warm), moss and grass on what
    faces up"""
    LIB = dict(sea=('coastal_cliff_02', '2k', 'coastal_cliff_02_LOD2'), sea4=('coastal_cliff_04', '2k', 'coastal_cliff_04_LOD3'),
               mount=('mountainside', '2k', 'mountainside_LOD1'), face1=('rock_face_01', '2k', 'rock_face_01'), face2=('rock_face_02', '2k', 'rock_face_02'),
               round1=('namaqualand_cliff_01', '1k', 'namaqualand_cliff_01_LOD1'), round2=('namaqualand_cliff_02', '2k', 'namaqualand_cliff_02_LOD2'),
               boulder=('boulder_01', '1k', 'boulder_01_LOD2'))
    TINT = dict(sea=((0.62, 0.62, 0.61), 0.40), sea4=((1.10, 1.08, 1.06), 0.55), mount=((1.05, 1.06, 1.10), 0.50), face1=((1.0, 1.0, 1.0), 0.55),
                face2=((1.05, 1.02, 1.0), 0.65), round1=((0.92, 0.96, 1.0), 0.45), round2=((0.90, 0.95, 1.0), 0.45), boulder=((0.95, 0.98, 1.0), 0.45))

    def __init__(self, sc):
        self.sc, self.mesh, self.box = sc, {}, {}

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
        self.load(key)
        ob = LR.Plants.place(self, key, x, y, z, height, yaw, lean, squash)
        ob.color = (tint[0], tint[1], tint[2], 1.0)
        return ob


def scatter(sc, name, child, P, size, yaw):
    """child (an object, not yet in the scene) placed at each point of P (n, 3), size times its own size, turned by yaw: one mesh of small
    level squares, each of which carries it (Blender's instancing on faces: a hundred thousand trees weigh a few megabytes)"""
    P, k, yaw = np.asarray(P, np.float64).reshape(-1, 3), np.asarray(size, np.float64) * 0.5, np.asarray(yaw, np.float64)
    c, s = np.cos(yaw) * k, np.sin(yaw) * k
    q = np.stack([np.stack([-c + s, -s - c], -1), np.stack([c + s, s - c], -1), np.stack([c - s, s + c], -1), np.stack([-c - s, -s + c], -1)], 1)
    V = np.concatenate([P[:, None, :2] + q, np.repeat(P[:, None, 2:], 4, 1)], -1).reshape(-1, 3)
    ob = L.mesh_object(name, V, np.arange(len(P) * 4).reshape(-1, 4))
    ob.instance_type = 'FACES'
    ob.use_instance_faces_scale = True
    ob.instance_faces_scale = 1.0
    ob.show_instancer_for_render = False
    ob.show_instancer_for_viewport = False
    ob.color = child.color                          # (Blender gives each carried thing its carrier's colour)
    sc.collection.objects.link(child)
    child.parent = ob
    return ob


def look(sc, moon, bg, lamps, out, day, az, el, moon_e=0.16, sky_night=(0.020, 0.030, 0.062, 1.0), stops=0.0):
    """one picture for the eye, quickly: out/look_day.png or look_night.png (stops: how much longer the eye looks by night, in stops)"""
    from mathutils import Vector
    L.render_settings(sc)
    c = sc.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 4, 2, 1, min(LR.CLEAR, 24)
    a, e = math.radians(az), math.radians(el)
    ob = [o for o in bpy.data.objects if o.data == moon][0]
    ob.rotation_euler = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
    moon.energy = 4.2 if day else moon_e
    moon.color = LR.SUN_COL if day else (0.70, 0.80, 1.0)
    bg.inputs['Color'].default_value = (0.42, 0.56, 0.86, 1.0) if day else sky_night
    bg.inputs['Strength'].default_value = 0.62 if day else 0.75
    L.set_switches(0.0 if day else 1.0, 0.0 if day else 1.0)
    LR.set_spill(not day)
    lamps.set(not day)
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '8'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = 0.0 if day else stops
    L.render_to(sc, os.path.join(out, 'look_%s.png' % ('day' if day else 'night')), int(os.environ.get('LOOK_SPP', '14')), True)
