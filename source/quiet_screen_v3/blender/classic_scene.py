"""classic_scene.py: what the scenes of the classical cities share (26 December 2026): the two views, the lamps, the hands that build, the ground, the
trees, the light, the ways to render. land_rome.py, land_athens.py and land_pharos.py each lay out their own city on it.

usage of a scene: land_rome.py OUT look|draft|test|wide|final
    LAND_VIEW=screen   the Quiet Screen's band: 90 degrees by 22.5, the eye 0.42 m over the water (the default)
    LAND_VIEW=head     a page head's band: 160 degrees by 20, the eye 7 m over the water, so that the squares and streets are seen
    (wide: the page heads' final pictures, large, with fewer samples each)
    LAND_DAY=1 for the day; LAND_RES for the size; LAND_CROP=x0,x1,y0,y1 (shares of the picture) for a part of it"""
import json, math, os, random, sys, time
import numpy as np
import bpy
import land_lib as L
import land_kit as K
import land_real as LR
import elven_kit as E
import town_kit as T
import land_crag as C
import grove_kit as G
import classic_kit as CK
from elven_kit import At

S = L.smooth
T0 = time.time()
# the lamps: watts, the bulb's radius (0: the light alone), how bright the bulb itself is
LAMP = dict(cella=(620.0, 0.0, 0.0), porch=(210.0, 0.0, 0.0), aisle=(170.0, 0.0, 0.0), arcade=(200.0, 0.10, 20.0), stoa=(130.0, 0.10, 22.0), fire=(900.0, 0.24, 60.0), stand=(300.0, 0.13, 40.0), street=(200.0, 0.15, 34.0),
            boat=(26.0, 0.12, 36.0), tree=(26.0, 0.12, 38.0), window=(60.0, 0.0, 0.0), altar=(1500.0, 0.40, 60.0), beacon=(9000.0, 1.3, 120.0), wash=(900.0, 0.0, 0.0), great=(2600.0, 0.0, 0.0))


def say(*a):
    print('  %5.0f s' % (time.time() - T0), *a, flush=True)


def loc(at, X, Y):
    dx, dy = np.asarray(X, float) - at.x, np.asarray(Y, float) - at.y
    return dx * at.c + dy * at.s, -dx * at.s + dy * at.c


def poly_dist(P, U, V):
    """how far outside a closed outline (less than 0: within)"""
    U, V = np.asarray(U, float), np.asarray(V, float)
    best = np.full(U.shape, 1e18)
    inside = np.zeros(U.shape, bool)
    n = len(P)
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0
        t = np.clip(((U - x0) * ex + (V - y0) * ey) / (ex * ex + ey * ey), 0.0, 1.0)
        best = np.minimum(best, (U - x0 - t * ex) ** 2 + (V - y0 - t * ey) ** 2)
        c = ((y0 > V) != (y1 > V)) & (U < (x1 - x0) * (V - y0) / ((y1 - y0) if y1 != y0 else 1e-9) + x0)
        inside ^= c
    return np.where(inside, -1.0, 1.0) * np.sqrt(best)


class Stage:
    def __init__(self, name, seed=1, sun=(214.0, 34.0, (1.0, 0.87, 0.70)), moon=(222.0, 34.0), haze_km=7.0, eye=7.0):
        self.name, self.moon_at, self.haze_km = name, moon, haze_km
        self.out = sys.argv[1] if len(sys.argv) > 1 else 'out_' + name
        self.mode = sys.argv[2] if len(sys.argv) > 2 else 'final'
        self.day = os.environ.get('LAND_DAY') == '1'
        self.view = os.environ.get('LAND_VIEW', 'screen')
        os.makedirs(self.out, exist_ok=True)
        if self.view == 'head':
            L.CAM_H, L.AZ_MAX, L.EL_MIN, L.EL_MAX = eye, math.radians(80.0), math.radians(-4.5), math.radians(15.5)
            L.W, L.H = int(round(4096 * L.RES)), int(round(512 * L.RES))
        LR.TEX.update(roof_slates_02=3.0, mossy_rock=3.0, forest_ground_04=3.2)
        LR.install()
        LR.SUN_AZ, LR.SUN_EL, LR.SUN_COL = sun
        LR.CLEAR = 56
        self.spp = dict(draft=dict(moon=24, glow=48, emit=8, depth=2), test=dict(moon=48, glow=96, emit=16, depth=4), wide=dict(moon=64, glow=112, emit=16, depth=6), final=dict(moon=128, glow=224, emit=32, depth=8)).get(self.mode, dict(moon=16, glow=32, emit=8, depth=2))
        self.rnd = random.Random(seed)
        self.sc = L.reset()
        self.cam = L.setup_camera(self.sc)
        self.M = CK.materials()
        self.LA = L.Lamps()
        self.pads, self.keep = [], []
        self.B1, self.B2, self.F = LR.Builder(seed=seed + 20), LR.Builder(seed=seed + 21), LR.Builder(seed=seed + 22)      # the town, the monuments, the figures
        self.H, self.HM = E.Hands(self.B1, self.lamp, seed + 30, 0.62), E.Hands(self.B2, self.lamp, seed + 31, 0.80)
        self.H.F = self.HM.F = self.F
        self.grove = G.Grove(self.sc)
        self.horses = CK.Horses(self.sc)
        self.trees_n = {}
        self.water()

    def water(self):
        """the water's level: nothing of the land shows under it. In the pictures for the app the water itself is not drawn (the app draws it, alive);
        in a quick look a plain dark mirror stands for it"""
        ob = L.mesh_object('water', [(-9000, -300, 0), (9000, -300, 0), (9000, 9000, 0), (-9000, 9000, 0)], [[0, 1, 2, 3]], None)
        if self.mode == 'look':
            m = bpy.data.materials.new('w')
            m.use_nodes = True
            nt = m.node_tree
            b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
            b.inputs['Base Color'].default_value = (0.010, 0.022, 0.030, 1.0)
            b.inputs['Roughness'].default_value = 0.04
            tx, bn = nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeBump')
            geo, mp = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeVectorMath')
            mp.operation = 'MULTIPLY'
            mp.inputs[1].default_value = (0.25, 0.9, 1.0)
            nt.links.new(geo.outputs['Position'], mp.inputs[0])
            nt.links.new(mp.outputs[0], tx.inputs['Vector'])
            bn.inputs['Strength'].default_value, bn.inputs['Distance'].default_value = 0.10, 0.12
            nt.links.new(tx.outputs[0], bn.inputs['Height'])
            nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
            ob.data.materials.append(m)
        else:
            ob.is_holdout = True
            ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = ob.visible_transmission = False

    def lamp(self, x, y, z, kind, colour):
        w, br, be = LAMP[kind]
        self.LA.add(x, y, z, w * self.rnd.uniform(0.85, 1.15), colour, bulb_r=br, bulb_e=be, soft=0.15)

    # ---------- the ground ----------
    def pad(self, at, a0, a1, d0, d1, z, margin=6.0):
        """level ground for a building: the rectangle of its place, the land eased into it"""
        self.pads.append((at, a0, a1, d0, d1, z, margin))

    def keep_off(self, at, a0, a1, d0, d1, margin=1.0):
        """no house and no tree here"""
        self.keep.append((at, a0 - margin, a1 + margin, d0 - margin, d1 + margin))

    def free(self, x, y, r=0.0):
        for (at, a0, a1, d0, d1) in self.keep:
            dx, dy = x - at.x, y - at.y
            a, d = dx * at.c + dy * at.s, -dx * at.s + dy * at.c
            if a0 - r < a < a1 + r and d0 - r < d < d1 + r:
                return False
        return True

    def flat(self, h):
        """the land's height h(X, Y), with the pads laid into it"""
        def g(X, Y):
            X, Y = np.asarray(X, float), np.asarray(Y, float)
            Z = h(X, Y)
            for (at, a0, a1, d0, d1, z, m) in self.pads:
                dx, dy = X - at.x, Y - at.y
                a, d = dx * at.c + dy * at.s, -dx * at.s + dy * at.c
                q = np.hypot(np.maximum(np.maximum(a0 - a, a - a1), 0.0), np.maximum(np.maximum(d0 - d, d - d1), 0.0))
                w = 1.0 - S(0.0, m, q)
                Z = Z * (1.0 - w) + z * w
            return Z
        self.z = g
        return g

    def z1(self, x, y):
        return float(self.z(np.array(float(x)), np.array(float(y))))

    def ground(self, name, x0, x1, y0, y1, step, mat, attrs=None, cut=None):
        xs, ys = np.arange(x0, x1 + step * 0.5, step), np.arange(y0, y1 + step * 0.5, step)
        X, Y = np.meshgrid(xs, ys)
        Z = self.z(X, Y)
        F = L.grid_faces(len(ys), len(xs))
        if cut is not None:
            F = F[cut(X, Y).reshape(-1)[F].all(1)]
        return L.mesh_object(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F, mat, smooth_shade=True, point_attrs={k: ('FLOAT', np.asarray(f(X, Y), np.float32).reshape(-1)) for k, f in (attrs or {}).items()})

    # ---------- trees ----------
    def tree(self, what, x, y, h, z=None, lean=0.03, sq=1.0, r=1.0):
        if not self.free(x, y, r):
            return False
        self.grove.tree(self.rnd, what, x, y, (self.z1(x, y) if z is None else z) - 0.1, h, lean, sq)
        self.trees_n[what] = self.trees_n.get(what, 0) + 1
        return True

    # ---------- the light, and the pictures ----------
    def finish(self):
        sc = self.sc
        for (b, n, sm) in ((self.B1, 'town', False), (self.B2, 'monuments', False), (self.F, 'figures', True)):
            ob = b.obj(n, self.M)
            if sm:
                CK.smooth(ob)
        self.LA.build(sc)
        say('built; trees', self.trees_n, 'lamps', len(self.LA.items))
        moon = L.sun(sc, self.moon_at[0], self.moon_at[1], 0.0, colour=(0.72, 0.81, 1.0, 1.0), angle_deg=0.55)
        moon['on'] = 1.35
        bg = L.setup_world(sc, (0.012, 0.018, 0.038, 1.0), 1.0)
        json.dump(dict(scene=self.name, view=self.view, eye=L.CAM_H, lon=math.degrees(L.AZ_MAX), latMin=math.degrees(L.EL_MIN), latMax=math.degrees(L.EL_MAX), haze_km=self.haze_km, moon_colour=(0.72, 0.81, 1.0), moon=self.moon_at),
                  open(os.path.join(self.out, 'info.json'), 'w'))
        if self.mode != 'look':
            LR.render_all(sc, self.out, moon, bg, 0.9, self.LA, self.spp)
            return
        from mathutils import Vector
        L.render_settings(sc)
        c = sc.cycles
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 4, 2, 1, 20
        az, el = (LR.SUN_AZ, LR.SUN_EL) if self.day else self.moon_at
        ob = [o for o in bpy.data.objects if o.data == moon][0]
        ob.rotation_euler = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))).to_track_quat('Z', 'Y').to_euler()
        moon.energy = 4.2 if self.day else 0.16
        moon.color = LR.SUN_COL if self.day else (0.70, 0.80, 1.0)
        bg.inputs['Color'].default_value = (0.42, 0.56, 0.86, 1.0) if self.day else (0.020, 0.030, 0.062, 1.0)
        bg.inputs['Strength'].default_value = 0.62 if self.day else 0.75
        L.set_switches(0.0 if self.day else 1.0, 0.0 if self.day else 1.0)
        LR.set_spill(not self.day)
        self.LA.set(not self.day)
        if not self.day:
            for ld in self.LA.data.values():
                ld.energy = ld['on'] * 0.30
        sc.render.film_transparent = False
        sc.render.image_settings.file_format = 'PNG'
        sc.render.image_settings.color_depth = '8'
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
        L.render_to(sc, os.path.join(self.out, 'look_%s.png' % ('day' if self.day else 'night')), int(os.environ.get('LOOK_SPP', '12')), True)
