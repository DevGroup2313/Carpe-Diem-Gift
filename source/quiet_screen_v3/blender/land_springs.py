"""land_springs.py: what land_water.py needs of a landscape: the rock's relief as the eye sees it, where each stream leaves the rock, where the
great light (the moon by night, the sun by day) reaches, the lamps, the banks of mist. (The valley of the elves, land_hidden.py, has its own
of the same kind, made first.)

A scene makes a Springs when its rock stands and before its first house or tree does, asks it for the streams' lips (rim, shelf, notch, spring),
and calls save() just before it renders. Nothing of the water stands in the scene itself: it is laid over the finished render.
"""
import json
import math
import mmap
import os
import bpy
import numpy as np

HANDS = min(4, os.cpu_count() or 1)


def shared_out(n, work, dtype=np.float32):
    """n numbers, each asked of work(i), by several processes at once (each a copy of this one, that only reads the scene); what one of them
    leaves undone is done here"""
    m = mmap.mmap(-1, max(n, 1) * 4)
    out, done = np.frombuffer(m, dtype, n), mmap.mmap(-1, HANDS)
    kids = []
    for h in range(HANDS):
        pid = os.fork()
        if pid == 0:
            try:
                for i in range(h, n, HANDS):
                    out[i] = work(i)
                done[h:h + 1] = b'1'
            finally:
                os._exit(0)
        kids.append(pid)
    for h, pid in enumerate(kids):
        os.waitpid(pid, 0)
        if done[h:h + 1] != b'1':
            print('  (one part of the measuring is done again)', flush=True)
            for i in range(h, n, HANDS):
                out[i] = work(i)
    return np.array(out)


class Springs:
    def __init__(self, sc, cam, el_top=15.9, step=0.045, el_low=-0.25, far=1e9):
        """measures the relief: how far each point of the rock is, over the ground (m), for every bearing and height in steps of step degrees"""
        self.sc, self.cam = sc, cam
        bpy.context.view_layer.update()
        self.dg = bpy.context.evaluated_depsgraph_get()
        self.step = step
        self.az, self.el = np.arange(-41.0, 41.001, step), np.arange(el_low, el_top, step)
        self.rel = np.full((len(self.el), len(self.az)), np.nan, np.float32)
        o = (0.0, 0.0, cam)
        na = len(self.az)

        def one(k):
            e, t = math.radians(float(self.el[k // na])), math.radians(float(self.az[k % na]))
            ok, p, *_ = sc.ray_cast(self.dg, o, (math.sin(t) * math.cos(e), math.cos(t) * math.cos(e), math.sin(e)))
            r = math.hypot(p[0], p[1]) if ok else far
            return r if r < far else np.nan
        for k in range(0, self.rel.size, 997):                 # (every rock is made ready once, before the work is shared out)
            one(k)
        self.rel = shared_out(self.rel.size, one).reshape(self.rel.shape)
        self.waters = []
        print('  the relief measured', self.rel.shape, flush=True)

    # ---------- where the water leaves the rock ----------
    def col(self, az):
        return self.rel[:, int(np.clip(round((az - self.az[0]) / self.step), 0, len(self.az) - 1))]

    def rim(self, az, near, far, el_max=90.0, el_min=0.4):
        """the top of the rock at this bearing that stands between near and far: (degrees up, how far), or None"""
        c = self.col(az)
        ok = np.isfinite(c) & (c > near) & (c < far) & (self.el < el_max) & (self.el > el_min)
        if not ok.any():
            return None
        j = int(np.nonzero(ok)[0][-1])
        return float(self.el[j]), float(c[j])

    def shelf(self, az, el0=0.6, back=7.0):
        """the front edge of the lowest ledge at this bearing above el0: up its face, to where the rock draws back by more than back"""
        c = self.col(az)
        j = int(np.searchsorted(self.el, el0))
        while j + 1 < len(c) and np.isfinite(c[j + 1]) and c[j + 1] - c[j] < back:
            j += 1
        return float(self.el[j]), float(c[j])

    def notch(self, find, az, half):
        """the lowest place of an edge within half degrees of a bearing: there the water leaves"""
        best = None
        for a in np.arange(az - half, az + half + 1e-6, 2 * self.step):
            q = find(a)
            if q and np.isfinite(q[1]):
                c = q[0] + 0.25 * abs(a - az) / max(half, 0.1)
                if best is None or c < best[0]:
                    best = (c, float(a), q[0], q[1])
        return best[1:] if best else None

    def spring(self, kind, az, el, r, w, q, v0=1.6, foot=0.0, seed=0):
        """a stream that leaves the rock at (az, el), r metres off, w metres wide; q: how much water (1: a full stream); v0: how fast it leaves;
        foot: how high it lands (m). kind: p a cliff's, e a ledge's, v a far wall's, r a river's own, g from under a floor"""
        t = math.radians(az)
        self.waters.append(dict(kind=kind, x=r * math.sin(t), y=r * math.cos(t), z=self.cam + r * math.tan(math.radians(el)), w=w, q=q, v0=v0, seed=seed, foot=foot, az=az, el=el, r=r))

    def path(self):
        """points down every stream, on the face of the rock (for keeping lamps and trees out of the water)"""
        out = []
        for w in self.waters:
            c = self.col(w['az'])
            for el in np.arange(w['el'], 0.0, -4 * self.step):
                j = int(round((el - self.el[0]) / self.step))
                if j < 0 or j >= len(c):
                    continue
                r = float(c[j]) if np.isfinite(c[j]) and c[j] > w['r'] * 0.90 else w['r']
                r = min(r, w['r'])
                z = self.cam + r * math.tan(math.radians(el))
                if z < w['foot']:
                    break
                out.append((r * math.sin(math.radians(w['az'])), r * math.cos(math.radians(w['az'])), z))
        return np.array(out)

    # ---------- the light ----------
    def reaches(self, x, y, z, to, dist):
        ok, *_ = self.sc.ray_cast(self.dg, (x, y, z), to, distance=dist)
        return 0.0 if ok else 1.0

    def light(self, az, el, air_x, air_y, air_z, dist=900.0, every=4, off=1.6, far=900.0):
        """where the great light, from (az, el) in degrees, reaches: on the rock's face, and through the air (on a net)"""
        a, e = math.radians(az), math.radians(el)
        self.to = to = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
        r_ = self.rel[::every, ::every]
        E_, A_ = np.radians(self.el[::every]), np.radians(self.az[::every])

        def face(k):
            j, i = divmod(k, r_.shape[1])
            r = float(r_[j, i])
            if not (np.isfinite(r) and r < far):
                return 1.0
            r -= off
            return self.reaches(r * math.sin(A_[i]), r * math.cos(A_[i]), self.cam + r * math.tan(E_[j]), to, dist)

        def air(k):
            k, i = divmod(k, len(air_x))
            k, j = divmod(k, len(air_y))
            return self.reaches(float(air_x[i]), float(air_y[j]), float(air_z[k]), to, dist)
        for k in range(0, r_.size, 499):
            face(k)
        self.face = shared_out(r_.size, face).reshape(r_.shape)
        self.air_x, self.air_y, self.air_z = air_x, air_y, air_z
        self.air = shared_out(len(air_x) * len(air_y) * len(air_z), air).reshape(len(air_z), len(air_y), len(air_x))
        print('  the light through the air measured', self.air.shape, round(float(self.air.mean()), 2), flush=True)

    # ---------- what the scene hands on ----------
    def save(self, out, lamps, banks, day, **more):
        """lamps: (x, y, z, watts, colour, ...) each; banks: bearing, how far, the height of their foot, half width, half depth, how high, how
        thick (1/m), their billows' size (m), how worn; more: bed (the lake's level), net (nx, ny, nz, x, y, z, step: where the lamps' light
        is measured), near (a kind's nearest rock), pools: see land_water.py"""
        np.savez_compressed(os.path.join(out, 'water_scene.npz'), rel=self.rel, rel_az=self.az, rel_el=self.el, face_lit=self.face, air_lit=self.air, air_x=self.air_x,
                            air_y=self.air_y, air_z=self.air_z, lamps=np.array([(i[0], i[1], i[2], i[3], i[4][0], i[4][1], i[4][2]) for i in lamps], np.float32), to_light=np.array(self.to, np.float32))
        json.dump(dict(waters=self.waters, banks=banks, day=day, cam=self.cam, **more), open(os.path.join(out, 'waters.json'), 'w'), indent=0)
