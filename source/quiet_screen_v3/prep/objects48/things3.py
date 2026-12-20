"""The flowers made more real (21 December 2026; her words: "Make the dahlia and flowers look more realistic"), and the new ones:
  dahlia2    Tenochtitlan: a red decorative dahlia, its broad velvety florets in a spiral, each folded along its midrib, the inner
             ones curled over a tight heart, the outer ones bent back
  wl2_white, wl2_blue    water lilies with broader, softly pointed petals and a full golden crown of stamens
  mlily2     the Minoan town's white lily (Lilium candidum): flared trumpets, recurved tips, orange anthers, on a stem with its leaves
  moonflower Velaris: a white moonflower (Ipomoea alba), its flat round face with five pale bands, its heart-shaped leaves
  cereus     Velaris: the night-blooming cereus (queen of the night): a cup of broad white petals inside a ring of narrow
             amber ones, a fountain of fine stamens, its star of a stigma
  pomegranate  Babylon: a pomegranate blossom: crumpled scarlet petals out of a waxy red-orange cup, golden stamens, its leaves
Each with its night version (_glow), glowing from within.    python3 -I things3.py <out.json> [ids]"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit2 import Part, Atlas, grid, lathe, tube, rot_x, rot_y, rot_z, align, smoothstep, vnoise, hexc, lerp, export, TAU
import things2 as T2

RNG = np.random.default_rng(2112)


# ---------------------------------------------------------------- one petal, more natural
def width_profile(U, shape):
    Uc = np.clip(U, 0, 1)
    if shape == "lance":
        return np.sin(np.pi * Uc ** 0.75) ** 0.8 * (1 - 0.25 * Uc ** 3)
    if shape == "ellip":                         # elliptic, its tip softly pointed
        return np.sin(np.pi * Uc ** 0.82) ** 0.62
    if shape == "obov":                          # obovate: a narrow foot, a broad rounded tip
        um = 0.62
        return np.where(Uc < um, (Uc / um) ** 0.6, np.sqrt(np.clip(1 - ((Uc - um) / (1 - um)) ** 2, 0, 1)) ** 0.85)
    if shape == "spat":                          # spatulate: broadest near the rounded tip
        um = 0.74
        return np.where(Uc < um, 0.22 + 0.78 * (Uc / um) ** 1.3, np.sqrt(np.clip(1 - ((Uc - um) / (1 - um)) ** 2, 0, 1)))
    if shape == "linear":
        return np.sin(np.pi * Uc ** 0.6) ** 0.35 * (1 - 0.7 * Uc ** 5)
    raise ValueError(shape)


def petal2(base, az, lean0, curl, L, W, shape="obov", cup=0.3, keel=0.0, wave=0.0, wfreq=6.0, twist=0.0, r0=0.0, nu=18, nv=11,
           rect=(0, 0, 1, 1), mat=0, sway=0.8, lift=0.0, seed=0.0, back=None, crumple=0.0):
    """one petal: its midline leaves the ring of radius r0 about `base` leaning lean0 (radians from upright, outward) and bends by
    `curl` along its length (positive: in toward the axis; negative: back); across it, cupped (cup), folded along its midrib (keel),
    its edge waved (wave, wfreq), crumpled all over (crumple); turned about its own length by `twist`"""
    s_ = np.linspace(0, 1, 180)
    th = lean0 - curl * s_ ** 1.4
    rr = r0 + np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * L / 179)])
    yy = np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * L / 179)])
    radial = np.array([math.sin(az), 0, math.cos(az)]); tang = np.array([math.cos(az), 0, -math.sin(az)]); up = np.array([0, 1.0, 0])
    ph1, ph2 = seed * 2.3, seed * 5.1

    def fn(U, V, off=0.0):
        v = 2 * V - 1
        Uc = np.clip(U, 0, 1)
        t = np.interp(U, s_, th); r = np.interp(U, s_, rr); y = np.interp(U, s_, yy)
        w = W * width_profile(U, shape)
        nr_, ny_ = -np.cos(t), np.sin(t)
        prof = cup * W * v * v * (0.3 + 0.7 * np.sin(np.pi * Uc)) - keel * W * np.abs(v) * np.sin(np.pi * Uc ** 0.7)
        prof = prof + wave * W * np.sin(v * wfreq + ph1 + U * 3.0) * np.abs(v) ** 1.5 * smoothstep(0.35, 1.0, U)
        if crumple:
            prof = prof + crumple * W * (np.sin(U * 23.0 + v * 9.0 + ph2) * np.sin(v * 17.0 - U * 11.0 + ph1)) * smoothstep(0.1, 0.4, U)
        prof = prof + off
        ang = twist * U
        ct, st_ = np.cos(ang), np.sin(ang)
        a_t = v * w * ct - prof * st_
        a_n = v * w * st_ + prof * ct
        P = (base + (r[..., None] + a_n[..., None] * nr_[..., None]) * radial + (y + lift * U * U + a_n * ny_)[..., None] * up
             + a_t[..., None] * tang)
        return P[..., 0], P[..., 1], P[..., 2]
    V, F, UV = grid(nu, nv, fn)
    out = [Part(V, F, UV=np.stack([UV[:, 1], UV[:, 0]], 1), mat=mat, w=UV[:, 0] ** 1.4 * sway).rect(rect)]
    if back is not None:
        V2, F2, UV2 = grid(nu, nv, lambda U, V: fn(U, V, off=-0.0022 * L / 0.3))
        out.append(Part(V2, F2[:, ::-1], UV=np.stack([UV2[:, 1], UV2[:, 0]], 1), mat=back[1], w=UV2[:, 0] ** 1.4 * sway).rect(back[0]))
    return out


def tilt_about(parts, c, R):
    for p_ in parts:
        p_.V = (p_.V - c) @ R.T + c
    return parts


def leaf_blade(L, Wr, shape="ovate", serr=0.0, nu=14, nv=9, rect=(0, 0, 1, 1), mat=1, droop=0.0, fold=0.02):
    """a leaf lying on the water along +x from the origin: ovate, lanceolate or heart-shaped, its edge toothed (serr), a little folded"""
    def fn(U, V):
        v = 2 * V - 1
        Uc = np.clip(U, 0, 1)
        if shape == "lanceolate":
            w = Wr * L * np.sin(np.pi * Uc ** 0.7) ** 0.9
        elif shape == "cordate":
            w = Wr * L * (np.sin(np.pi * np.clip(Uc * 0.85 + 0.15, 0, 1) ** 0.9) ** 0.8)
        else:
            w = Wr * L * np.sin(np.pi * Uc ** 0.8) ** 0.75
        teeth = serr * L * np.abs(np.sin(Uc * 34.0)) ** 2 * smoothstep(0.1, 0.25, Uc)
        x = Uc * L
        if shape == "cordate":
            x = x - 0.12 * L * (np.abs(v) ** 2) * (1 - Uc) ** 3     # the two lobes at its foot
        y = 0.008 + fold * L * np.abs(v) + 0.015 * L * v * v * (1 - Uc) - droop * L * Uc * Uc
        return x, y, v * (w + teeth * np.abs(v))
    V, F, UV = grid(nu, nv, fn)
    return Part(V, F, UV=np.stack([UV[:, 1], UV[:, 0]], 1), mat=mat, w=UV[:, 0] ** 2 * 0.3).rect(rect)


def leaf_tex(dark, light, seed, side_k=8.0):
    def f(u, v):
        n = vnoise(u, v, 6, 12, seed=seed, octaves=4)
        col = lerp(hexc(dark), hexc(light), n * 0.6)
        mid = np.exp(-((u - 0.5) / 0.018) ** 2)
        side = np.exp(-(np.abs((((v - np.abs(u - 0.5) * 0.8) * side_k) % 1.0) - 0.5) / 0.06) ** 2) * (np.abs(u - 0.5) > 0.02)
        col = lerp(col, hexc(light) * 1.15, np.clip(mid * 0.7 + side * 0.25, 0, 1))
        return col, 0.26 + 0.08 * n
    return f


# ================================================================ the dahlia, decorative
DH_PETAL, DH_LEAF, DH_STEM = (0, 0, 0.5, 0.5), (0.5, 0, 1.0, 0.5), (0, 0.5, 0.25, 0.75)


def dh2_tex(glow):
    def f(u, v):
        a = np.abs(u - 0.5) * 2
        n = vnoise(u, v, 6, 10, seed=241, octaves=4); n2 = vnoise(u, v, 24, 30, seed=243, octaves=3)
        col = lerp(hexc("#6a0612"), hexc("#a80f1e"), smoothstep(0.0, 0.40, v))
        col = lerp(col, hexc("#c91c2c"), smoothstep(0.40, 0.95, v) * (0.7 + 0.3 * n))
        col = lerp(col, col * np.array([0.80, 0.70, 0.74]), np.exp(-(a / 0.10) ** 2) * 0.55)       # the midrib's fold, darker
        ph = np.abs((((u - 0.5) * 11.0) % 1.0) - 0.5)
        col = col * (1 - 0.06 * np.exp(-(ph / 0.07) ** 2))[..., None] * (0.97 + 0.06 * n2)[..., None]
        if glow:
            return col, np.clip(0.45 + 0.45 * (1 - smoothstep(0.0, 0.8, v)) + 0.1 * n, 0, 1)
        return col, 0.46 + 0.08 * n
    return f


def build_dahlia2(glow=False):
    A = Atlas(1024)
    A.paint(DH_PETAL, dh2_tex(glow)); A.paint(DH_LEAF, leaf_tex("#20401b", "#3c6b2c", 245))
    A.paint(DH_STEM, lambda u, v: (lerp(hexc("#2f5223"), hexc("#46703a"), vnoise(u, v, 4, 16, seed=247)), 0.4 + 0 * u))
    parts = []
    fc = np.array([0.0, 0.07, 0.0]); tilt = rot_x(0.42)
    N = 140
    fl = []
    for i in range(N):
        t = (i + 1) / N
        az = i * 2.39996323 + RNG.normal(0, 0.03)
        L = 0.045 + 0.30 * t ** 0.62
        W = L * (0.64 - 0.14 * t)
        lean0 = 0.05 + 1.60 * t ** 1.05 + RNG.normal(0, 0.04)
        curl = 0.95 - 1.45 * t
        fl += petal2(fc + np.array([0, 0.06 * (1 - t) ** 1.2, 0]), az, lean0, curl, L * (1 + RNG.normal(0, 0.05)), W, "obov",
                     cup=0.95 - 0.62 * t, keel=0.10 + 0.28 * t, wave=0.03 * t, twist=RNG.normal(0, 0.12) * t, r0=0.006 + 0.085 * t ** 0.5,
                     nu=10, nv=7, rect=DH_PETAL, mat=0, sway=0.25 + 0.45 * t, seed=i)
    parts += tilt_about(fl, fc, tilt)
    # a short stem under it, and two leaves of three leaflets each, toothed, beside it
    Vs, Fs, UVs = tube([(0.0, -0.10, 0.10), (0.0, -0.02, 0.06), fc + np.array([0, -0.03, 0])], 0.014, seg=8)
    parts.append(Part(Vs, Fs, UV=UVs, mat=2, w=0.2).rect(DH_STEM))
    for (cx, cz, yaw) in ((-0.30, 0.20, 2.7), (0.36, -0.12, -0.4)):
        for (dl, da, L) in ((0.0, 0.0, 0.30), (0.10, 0.75, 0.22), (0.10, -0.75, 0.22)):
            off = np.array([math.cos(yaw), 0, -math.sin(yaw)]) * dl
            parts.append(leaf_blade(L, 0.30, "ovate", serr=0.010, rect=DH_LEAF, mat=1).xf(R=rot_y(yaw + da), t=(cx + off[0], 0, cz + off[2])))
    mats = [[1.0, 0.0, 0.62, 0.0, 0, 0, 0, 0.55, 1.0, 1.0, 0.8, 0],   # 0 florets: velvet, a satin sheen; they fold in when touched
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0],      # 1 leaves
            [1.0, 0.0, 0.25, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0]]          # 2 stem
    ax = tilt @ np.array([0.0, 1.0, 0.0])
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(fc[0]), float(fc[1]), float(fc[2]), 0.0], "axc": [float(x) for x in ax]},
            "float": {"rock": 0.4, "lap": 0.4, "sway": 1.0}, "draw": 2.1}
    if glow:
        T2.glowify(meta, mats, (0,), ([1.0, 0.13, 0.17],), [1.0, 0.22, 0.25], fc + np.array([0, 0.05, 0]), 0.55)
    return parts, meta, A


# ================================================================ water lilies, second version
def build_waterlily2(colour="white", glow=False):
    A = Atlas(1024)
    A.paint(T2.WL_PETAL, T2.wl_petal_tex(colour, glow)); A.paint(T2.WL_SEPAL_IN, T2.wl_petal_tex(colour, glow)); A.paint(T2.WL_SEPAL_OUT, T2.wl_sepal_out)
    A.paint(T2.WL_PAD, T2.wl_pad_tex); A.paint(T2.WL_STAMEN, T2.wl_stamen_tex); A.paint(T2.WL_DISC, T2.wl_disc_tex)
    parts = []
    hold = 0.10 if colour == "blue" else 0.03
    fc = np.array([0.02, hold, 0.04]); tilt = rot_x(0.34)
    fl = []
    for i in range(4):
        fl += petal2(fc, TAU * i / 4 + 0.39, 1.46, 0.22, 0.34, 0.120, "ellip", cup=0.22, keel=0.05, r0=0.045, rect=T2.WL_SEPAL_IN, mat=0,
                     back=(T2.WL_SEPAL_OUT, 4), sway=0.5, seed=i)
    for (n, a0, cu, L, W, ph) in ((9, 1.30, 0.30, 0.35, 0.128, 0.0), (9, 0.98, 0.36, 0.34, 0.122, 0.5), (8, 0.66, 0.36, 0.31, 0.112, 0.25)):
        for i in range(n):
            az = TAU * (i + ph) / n + RNG.normal(0, 0.05)
            fl += petal2(fc, az, a0 + RNG.normal(0, 0.05), cu, L * (1 + RNG.normal(0, 0.04)), W * (1 + RNG.normal(0, 0.05)), "ellip",
                         cup=0.26, keel=0.07, wave=0.02, twist=RNG.normal(0, 0.12), r0=0.040, rect=T2.WL_PETAL, mat=0, sway=0.7, seed=i + 10 * n)
    for i in range(72):                          # the golden crown: broad staminodes outside, fine stamens within, curving in
        az = TAU * i / 72 + RNG.normal(0, 0.03)
        k = i % 3
        fl += petal2(fc, az, 0.62 - 0.14 * k + RNG.normal(0, 0.05), 0.85, 0.085 - 0.012 * k, 0.016 - 0.004 * k, "lance", cup=0.2,
                     r0=0.034 - 0.005 * k, nu=7, nv=3, rect=T2.WL_STAMEN, mat=1, sway=0.4, seed=i)
    Vd, Fd, UVd = lathe([(0.0, 0.0), (0.012, -0.0005), (0.026, -0.002), (0.032, -0.0035)], 28)
    UVd2 = np.stack([0.5 + 0.5 * Vd[:, 0] / 0.032, 0.5 + 0.5 * Vd[:, 2] / 0.032], 1)
    fl.append(Part(Vd + fc + np.array([0, 0.020, 0]), Fd[:, ::-1], UV=UVd2, mat=2, w=0.3).rect(T2.WL_DISC))
    parts += tilt_about(fl, fc, tilt)
    if hold > 0.05:
        Vs, Fs, UVs = tube([(0.06, -0.10, 0.10), (0.04, hold * 0.5, 0.06), fc + np.array([0, -0.02, 0])], 0.012, seg=8)
        parts.append(Part(Vs, Fs, UV=UVs * 0.05 + np.array([0.5, 0.75]), mat=3, w=0.3).rect(T2.WL_PAD))
    parts.append(T2.pad((-0.40, 0.0, 0.10), 0.46, 0.33, 2.2))
    parts.append(T2.pad((0.42, 0.0, -0.22), 0.30, 0.38, -0.7))
    mats = [[1.0, 0.0, 0.85, 0.0, 0, 0, 0, 0.28, 1.0, 1.0, 1.0, 0],
            [1.0, 0.0, 0.45, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 0.6, 0],
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0],
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0],
            [1.0, 0.0, 0.40, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 1.0, 0]]
    ax = tilt @ np.array([0.0, 1.0, 0.0])
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(fc[0]), float(fc[1]), float(fc[2]), 0.0], "axc": [float(x) for x in ax]},
            "float": {"rock": 0.4, "lap": 0.4, "sway": 1.0}, "draw": 2.0}
    if glow:
        g = [0.62, 0.64, 0.70] if colour == "white" else [0.40, 0.58, 0.85]
        T2.glowify(meta, mats, (0, 1, 2), (g, [1.0, 0.78, 0.32], [1.0, 0.70, 0.30]), [0.80, 0.86, 1.0] if colour == "white" else [0.50, 0.72, 1.0],
                   fc + np.array([0, 0.05, 0]), 0.52)
    return parts, meta, A


# ================================================================ the Minoan town's white lily, second version
def build_madonna_lily2(glow=False):
    A = Atlas(1024)
    A.paint(T2.ML_TEPAL, T2.ml_tepal_tex(glow))
    A.paint(T2.ML_STEM, lambda u, v: (lerp(hexc("#4f7a35"), hexc("#6b9446"), vnoise(u, v, 4, 20, seed=221)), 0.45 + 0 * u))
    A.paint(T2.ML_LEAF, leaf_tex("#355f28", "#5b8a3f", 253, side_k=0.0))
    A.paint(T2.ML_ANTHER, lambda u, v: (lerp(hexc("#cf7a0e"), hexc("#ec9e22"), vnoise(u, v, 4, 4, seed=227)), 0.6 + 0 * u))
    parts = []
    stem = [np.array([-0.70 + 1.42 * t, 0.014 + 0.05 * max(0.0, t - 0.7) ** 2, 0.05 * math.sin(t * 2.6) - 0.04 * t]) for t in np.linspace(0, 1, 16)]
    Vs, Fs, UVs = tube(stem, 0.012, seg=8)
    parts.append(Part(Vs, Fs, UV=UVs, mat=1, w=0.15).rect(T2.ML_STEM))
    for k in range(16):
        t = 0.04 + 0.88 * k / 15; base = stem[0] + (stem[-1] - stem[0]) * t
        ang = (1 if k % 2 else -1) * (0.7 + 0.3 * RNG.random())
        parts.append(leaf_blade(0.17 + 0.06 * RNG.random(), 0.11, "lanceolate", rect=T2.ML_LEAF, mat=2, fold=0.04).xf(R=rot_y(ang + 0.2), t=base + np.array([0, 0.004, 0])))
    heads = [(np.array([-0.02, 0.06, 0.02]), rot_x(-0.95) @ rot_y(0.25), 1.0), (np.array([0.44, 0.07, -0.02]), rot_x(-0.75) @ rot_z(-0.55) @ rot_y(1.1), 0.92)]
    first = None
    for (c, R, sc) in heads:
        fl = []
        for i in range(6):                         # a trumpet flaring wide, the tips rolled back
            az = TAU * i / 6 + (0.0 if i % 2 == 0 else 0.04)
            outer = i % 2 == 0
            fl += petal2(np.zeros(3), az, 0.22, -1.35, 0.31 * sc * (0.97 if outer else 1.0), 0.088 * sc * (0.86 if outer else 1.0), "obov",
                         cup=0.30, keel=0.10, wave=0.03, twist=RNG.normal(0, 0.1), r0=0.016 * sc, nu=20, nv=10, rect=T2.ML_TEPAL, mat=0, sway=0.6, seed=i)
        for i in range(6):
            az = TAU * (i + 0.5) / 6
            d = np.array([math.sin(az) * 0.38, 1.0, math.cos(az) * 0.38]); d /= np.linalg.norm(d)
            P = [d * 0.21 * sc * t + np.array([0, 0.01, 0]) + np.array([math.sin(az), 0, math.cos(az)]) * 0.02 * t * t for t in np.linspace(0, 1, 7)]
            Vf, Ff, UVf = tube(P, 0.0020 * sc, seg=5)
            fl.append(Part(Vf, Ff, UV=UVf * 0.02 + np.array([0.1, 0.1]), mat=0, w=0.5).rect(T2.ML_TEPAL))
            Va, Fa, UVa = lathe([(0.0, -0.013), (0.0042, -0.008), (0.0042, 0.008), (0.0, 0.013)], 6)
            fl.append(Part((Va * sc) @ rot_x(1.3).T + P[-1], Fa, UV=UVa, mat=3, w=0.5).rect(T2.ML_ANTHER))
        Vp, Fp, UVp = tube([np.array([0, 0.01, 0]) + np.array([0, 1.0, 0.06]) * 0.24 * sc * t for t in np.linspace(0, 1, 7)], 0.0032 * sc, seg=6)
        fl.append(Part(Vp, Fp, UV=UVp * 0.02 + np.array([0.12, 0.12]), mat=0, w=0.5).rect(T2.ML_TEPAL))
        for p_ in fl:
            p_.V = p_.V @ R.T + c
        parts += fl
        if first is None:
            first = (c, R @ np.array([0.0, 1.0, 0.0]))
    Vb, Fb, UVb = lathe([(0.0, 0.0), (0.02, 0.02), (0.031, 0.06), (0.029, 0.10), (0.017, 0.14), (0.0, 0.165)], 18)
    parts.append(Part(Vb @ rot_z(-1.30).T + stem[-1] + np.array([0.02, 0.01, 0.0]), Fb, UV=UVb, mat=0, w=0.4).rect(T2.ML_TEPAL))
    mats = [[1.0, 0.0, 0.85, 0.0, 0, 0, 0, 0.32, 1.0, 1.0, 1.0, 0],
            [1.0, 0.0, 0.25, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0],
            [1.0, 0.0, 0.35, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0],
            [1.0, 0.0, 0.20, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 0, 0]]
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(first[0][0]), float(first[0][1]), float(first[0][2]), 0.0],
            "axc": [float(x) for x in first[1]]}, "float": {"rock": 0.35, "lap": 0.4, "sway": 1.0}, "draw": 2.0}
    if glow:
        T2.glowify(meta, mats, (0, 3), ([0.80, 0.78, 0.70], [1.0, 0.62, 0.18]), [1.0, 0.92, 0.78], first[0], 0.45)
    return parts, meta, A


# ================================================================ Velaris: the moonflower
MF_FACE, MF_TUBE, MF_LEAF = (0, 0, 0.5, 0.5), (0.5, 0, 0.75, 0.5), (0.5, 0.5, 1.0, 1.0)


def mf_face_tex(glow):
    def f(u, v):
        """u round the face (five bands at 0, 1/5 ...), v from the throat (0) to the rim (1)"""
        n = vnoise(u, v, 10, 6, seed=261, octaves=4)
        col = lerp(hexc("#efe9cf"), hexc("#fdfdf8"), smoothstep(0.02, 0.30, v))
        d = np.abs(((u * 5.0) % 1.0) - 0.5)                 # 0.5 on a band, 0 between bands
        band = np.exp(-((0.5 - d) / (0.07 * (1.2 - 0.7 * v))) ** 2)
        col = lerp(col, hexc("#d5e0b0"), band * 0.85 * (1 - smoothstep(0.88, 1.0, v)))
        ph = np.abs(((u * 60.0) % 1.0) - 0.5)
        col = col * (1 - 0.03 * np.exp(-(ph / 0.1) ** 2) * smoothstep(0.2, 0.8, v))[..., None] * (0.985 + 0.03 * n)[..., None]
        if glow:
            return col, np.clip(0.55 + 0.35 * (1 - smoothstep(0.0, 0.9, v)) + 0.1 * n - 0.15 * band, 0, 1)
        return col, 0.40 + 0.06 * n
    return f


def build_moonflower(glow=False):
    A = Atlas(1024)
    A.paint(MF_FACE, mf_face_tex(glow))
    A.paint(MF_TUBE, lambda u, v: (lerp(hexc("#dfe6c6"), hexc("#f5f6ea"), smoothstep(0.0, 1.0, u)), 0.45 + 0 * u))
    A.paint(MF_LEAF, leaf_tex("#26491f", "#4a7a35", 263))
    parts = []
    fc = np.array([0.0, 0.31, 0.02]); tilt = rot_x(0.95)
    R = 0.36

    def face(U, V):
        ph = U * TAU; v = V
        d = np.abs(((U * 5.0) % 1.0) - 0.5)
        band = np.exp(-((0.5 - d) / 0.06) ** 2)
        Rr = R * (1 - 0.045 * (1 - band) ** 2 + 0.015 * band)             # the edge drawn in between the bands
        r = 0.025 + (Rr - 0.025) * v
        y = -0.05 * (1 - smoothstep(0.0, 0.35, v)) ** 1.6 + 0.018 * v ** 2 + 0.006 * band * v + 0.006 * np.sin(ph * 10 + 1.0) * v ** 3
        return r * np.sin(ph), y, r * np.cos(ph)
    V, F, UV = grid(80, 22, face, wrap_u=True)
    fl = [Part(V + fc, F, UV=UV, mat=0, w=UV[:, 1] ** 1.4 * 0.7).rect(MF_FACE)]
    # the long tube behind the face, going down into the water; five little stamens' tips in the throat
    tb = [fc + np.array([0, -0.045 - 0.42 * t, -0.03 * t]) for t in np.linspace(0, 1, 10)]
    Vt, Ft, UVt = tube(tb, np.linspace(0.024, 0.010, 10), seg=12)
    fl.append(Part(Vt, Ft, UV=UVt, mat=2, w=0.2).rect(MF_TUBE))
    for i in range(5):
        az = TAU * (i + 0.5) / 5
        Va, Fa, UVa = lathe([(0.0, -0.006), (0.004, -0.002), (0.004, 0.004), (0.0, 0.008)], 6)
        fl.append(Part(Va + fc + np.array([math.sin(az) * 0.008, -0.030, math.cos(az) * 0.008]), Fa, UV=UVa * 0.02 + 0.3, mat=2, w=0.3).rect(MF_TUBE))
    parts += tilt_about(fl, fc, tilt)
    for (cx, cz, yaw, L) in ((-0.46, 0.14, 2.5, 0.40), (0.42, -0.20, -0.5, 0.34)):
        parts.append(leaf_blade(L, 0.42, "cordate", rect=MF_LEAF, mat=1, fold=0.01).xf(R=rot_y(yaw), t=(cx, 0, cz)))
    mats = [[1.0, 0.0, 0.85, 0.0, 0, 0, 0, 0.35, 1.0, 1.0, 1.0, 0],   # 0 the face: white, satiny, thin; it folds in when touched
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0],      # 1 leaves
            [1.0, 0.0, 0.40, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0]]          # 2 tube
    ax = tilt @ np.array([0.0, 1.0, 0.0])
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(fc[0]), float(fc[1]), float(fc[2]), 0.0], "axc": [float(x) for x in ax]},
            "float": {"rock": 0.35, "lap": 0.4, "sway": 1.0}, "draw": 2.0}
    if glow:
        T2.glowify(meta, mats, (0,), ([0.42, 0.47, 0.56],), [0.62, 0.70, 0.90], fc + np.array([0, 0.04, 0]), 0.50)
    return parts, meta, A


# ================================================================ Velaris: the night-blooming cereus
CR_IN, CR_OUT, CR_ST, CR_TUBE = (0, 0, 0.5, 0.5), (0.5, 0, 1.0, 0.5), (0, 0.5, 0.25, 0.75), (0.25, 0.5, 0.5, 0.75)


def cr_in_tex(glow):
    def f(u, v):
        n = vnoise(u, v, 6, 10, seed=271, octaves=4)
        col = lerp(hexc("#f1efe0"), hexc("#fefdf9"), smoothstep(0.0, 0.4, v))
        ph = np.abs((((u - 0.5) * 14.0) % 1.0) - 0.5)
        col = col * (1 - 0.03 * np.exp(-(ph / 0.08) ** 2))[..., None] * (0.985 + 0.03 * n)[..., None]
        if glow:
            return col, np.clip(0.6 + 0.3 * (1 - smoothstep(0.0, 0.9, v)) + 0.1 * n, 0, 1)
        return col, 0.40 + 0.06 * n
    return f


def cr_out_tex(u, v):
    n = vnoise(u, v, 6, 10, seed=273, octaves=4)
    col = lerp(hexc("#efe3c4"), hexc("#c98d55"), smoothstep(0.2, 0.9, v))
    col = lerp(col, hexc("#9c4f2c"), smoothstep(0.75, 1.0, v) * 0.6)
    return col, 0.45 + 0.06 * n


def build_cereus(glow=False):
    A = Atlas(1024)
    A.paint(CR_IN, cr_in_tex(glow)); A.paint(CR_OUT, cr_out_tex)
    A.paint(CR_ST, lambda u, v: (lerp(hexc("#f3eedb"), hexc("#efe1a8"), smoothstep(0.8, 1.0, v)), 0.5 + 0 * u))
    A.paint(CR_TUBE, lambda u, v: (lerp(hexc("#7a4a2e"), hexc("#a9785a"), vnoise(u, v, 4, 16, seed=275)), 0.5 + 0 * u))
    parts = []
    fc = np.array([0.0, 0.10, 0.0]); tilt = rot_x(0.62)
    fl = []
    for i in range(16):                             # the outer tepals: narrow, amber, spreading and bending back
        az = TAU * i / 16 + RNG.normal(0, 0.05)
        fl += petal2(fc, az, 1.20 + RNG.normal(0, 0.06), -0.55, 0.30 * (1 + RNG.normal(0, 0.06)), 0.030, "linear", cup=0.25, r0=0.030,
                     rect=CR_OUT, mat=1, sway=0.7, seed=i, nu=14, nv=5)
    for (n, a0, cu, L, W, ph) in ((10, 0.78, 0.30, 0.27, 0.095, 0.0), (9, 0.52, 0.30, 0.24, 0.090, 0.5)):   # the cup of broad white ones
        for i in range(n):
            az = TAU * (i + ph) / n + RNG.normal(0, 0.04)
            fl += petal2(fc, az, a0 + RNG.normal(0, 0.05), cu, L * (1 + RNG.normal(0, 0.05)), W, "spat", cup=0.30, keel=0.04, wave=0.03,
                         r0=0.026, rect=CR_IN, mat=0, sway=0.6, seed=i + 40, nu=16, nv=9)
    for i in range(64):                             # a fountain of fine stamens, curving out of the throat
        az = TAU * i / 64 + RNG.normal(0, 0.05)
        d0 = np.array([math.sin(az) * 0.30, 1.0, math.cos(az) * 0.30])
        P = [fc + np.array([0, 0.01, 0]) + d0 * 0.10 * t + np.array([math.sin(az), -0.6, math.cos(az)]) * 0.05 * t * t for t in np.linspace(0, 1, 6)]
        Vf, Ff, UVf = tube(P, 0.0016, seg=4, cap=False)
        fl.append(Part(Vf, Ff, UV=UVf, mat=2, w=0.5).rect(CR_ST))
    st = [fc + np.array([0, 0.01 + 0.16 * t, 0.03 * t]) for t in np.linspace(0, 1, 8)]     # the style, and its star of a stigma
    Vs, Fs, UVs = tube(st, 0.0035, seg=6)
    fl.append(Part(Vs, Fs, UV=UVs, mat=2, w=0.5).rect(CR_ST))
    for i in range(12):
        fl += petal2(st[-1], TAU * i / 12, 1.0, -0.3, 0.022, 0.004, "linear", cup=0.0, r0=0.002, rect=CR_ST, mat=2, nu=5, nv=3, sway=0.5)
    parts += tilt_about(fl, fc, tilt)
    tb = [fc + tilt @ np.array([0, -0.01, 0]) + np.array([0, -0.20 * t, 0.06 * t * t]) for t in np.linspace(0, 1, 12)]
    Vt, Ft, UVt = tube(tb, np.linspace(0.020, 0.012, 12), seg=10)
    parts.append(Part(Vt, Ft, UV=UVt, mat=3, w=0.2).rect(CR_TUBE))
    mats = [[1.0, 0.0, 0.85, 0.0, 0, 0, 0, 0.32, 1.0, 1.0, 1.0, 0],   # 0 the white cup
            [1.0, 0.0, 0.60, 0.0, 0, 0, 0, 0.2, 1.0, 1.0, 1.0, 0],    # 1 the amber outer tepals
            [1.0, 0.0, 0.50, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 0.4, 0],    # 2 stamens, style, stigma
            [1.0, 0.0, 0.25, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0]]          # 3 the tube
    ax = tilt @ np.array([0.0, 1.0, 0.0])
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(fc[0]), float(fc[1]), float(fc[2]), 0.0], "axc": [float(x) for x in ax]},
            "float": {"rock": 0.35, "lap": 0.4, "sway": 1.0}, "draw": 1.6}
    if glow:
        T2.glowify(meta, mats, (0, 2), ([0.52, 0.52, 0.47], [0.9, 0.84, 0.6]), [1.0, 0.95, 0.85], fc + np.array([0, 0.04, 0]), 0.50)
    return parts, meta, A


# ================================================================ Babylon: the pomegranate blossom
PG_PETAL, PG_CUP, PG_LEAF, PG_ST = (0, 0, 0.5, 0.5), (0.5, 0, 1.0, 0.5), (0, 0.5, 0.5, 1.0), (0.5, 0.5, 0.75, 0.75)


def pg_petal_tex(glow):
    def f(u, v):
        n = vnoise(u, v, 8, 10, seed=281, octaves=4); n2 = vnoise(u, v, 30, 40, seed=283, octaves=3)
        col = lerp(hexc("#d3301a"), hexc("#f0461e"), n * 0.6 + 0.4 * smoothstep(0.2, 0.9, v))
        col = col * (0.92 + 0.16 * n2)[..., None]
        if glow:
            return col, np.clip(0.5 + 0.4 * (1 - smoothstep(0.0, 0.8, v)) + 0.1 * n, 0, 1)
        return col, 0.42 + 0.1 * n2
    return f


def build_pomegranate(glow=False):
    A = Atlas(1024)
    A.paint(PG_PETAL, pg_petal_tex(glow))
    A.paint(PG_CUP, lambda u, v: (lerp(hexc("#b8381a"), hexc("#e0592a"), vnoise(u, v, 8, 6, seed=285) * 0.6 + 0.4 * v), 0.30 + 0 * u))
    A.paint(PG_LEAF, leaf_tex("#2b5a1f", "#4f8a35", 287, side_k=10.0))
    A.paint(PG_ST, lambda u, v: (lerp(hexc("#c8381d"), hexc("#f2c23a"), smoothstep(0.75, 0.9, v)), 0.5 + 0 * u))
    parts = []
    fc = np.array([0.0, 0.10, 0.0]); tilt = rot_x(0.60)
    fl = []
    # the waxy cup (the calyx), its six sepals pointed and spreading at its mouth
    prof = [(0.0, -0.06), (0.030, -0.055), (0.048, -0.030), (0.052, 0.0), (0.044, 0.025), (0.040, 0.040), (0.050, 0.055), (0.066, 0.075), (0.080, 0.090)]

    def cup(ph, k, r, y):
        if k >= 6:
            pt = math.cos(3 * ph) ** 8                    # six points
            return r * (0.8 + 0.5 * pt), y + 0.030 * pt * (k - 5) / 3.0
        return r, y
    Vc, Fc, UVc = lathe(prof, 48, fn=cup)
    fl.append(Part(Vc + fc, Fc, UV=UVc, mat=1, w=0.2).rect(PG_CUP))
    for i in range(6):                                    # six crumpled scarlet petals between the sepals
        az = TAU * (i + 0.5) / 6 + RNG.normal(0, 0.05)
        fl += petal2(fc + np.array([0, 0.05, 0]), az, 0.85 + RNG.normal(0, 0.08), -0.10, 0.19 * (1 + RNG.normal(0, 0.06)), 0.16, "obov",
                     cup=0.45, keel=0.0, wave=0.10, wfreq=9.0, crumple=0.05, twist=RNG.normal(0, 0.2), r0=0.040, nu=20, nv=15,
                     rect=PG_PETAL, mat=0, sway=0.6, seed=i)
    for i in range(90):                                   # the stamens, filling the cup's mouth
        az = TAU * i / 90 * 3.0 + RNG.normal(0, 0.1)
        rr = 0.010 + 0.030 * RNG.random()
        b = fc + np.array([math.sin(az) * rr, 0.05, math.cos(az) * rr])
        d = np.array([math.sin(az) * 0.4, 1.0, math.cos(az) * 0.4]); d /= np.linalg.norm(d)
        Vf, Ff, UVf = tube([b, b + d * (0.035 + 0.02 * RNG.random())], 0.0018, seg=4)
        fl.append(Part(Vf, Ff, UV=np.stack([UVf[:, 1], UVf[:, 0]], 1), mat=2, w=0.4).rect(PG_ST))
    parts += tilt_about(fl, fc, tilt)
    # a twig with its glossy, narrow leaves, lying on the water
    tw = [np.array([0.05 - 0.55 * t, 0.012 + 0.03 * (1 - t), 0.02 + 0.10 * t]) for t in np.linspace(0, 1, 10)]
    Vt, Ft, UVt = tube(tw, 0.010, seg=8)
    parts.append(Part(Vt, Ft, UV=UVt * 0.2, mat=3, w=0.2).rect(PG_CUP))
    for k in range(8):
        t = 0.15 + 0.8 * k / 7; base = tw[0] + (tw[-1] - tw[0]) * t
        ang = (1 if k % 2 else -1) * 0.8 + math.pi
        parts.append(leaf_blade(0.15 + 0.04 * RNG.random(), 0.16, "lanceolate", rect=PG_LEAF, mat=4, fold=0.03).xf(R=rot_y(ang), t=base + np.array([0, 0.004, 0])))
    mats = [[1.0, 0.0, 0.75, 0.0, 0, 0, 0, 0.25, 1.0, 1.0, 1.0, 0],   # 0 petals, crumpled, thin; they fold in when touched
            [1.0, 0.0, 0.20, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0],          # 1 the waxy cup
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 0.3, 0],    # 2 stamens
            [1.0, 0.0, 0.20, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0],          # 3 twig
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0]]      # 4 leaves, glossy
    ax = tilt @ np.array([0.0, 1.0, 0.0])
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(fc[0]), float(fc[1] + 0.05), float(fc[2]), 0.0], "axc": [float(x) for x in ax]},
            "float": {"rock": 0.35, "lap": 0.4, "sway": 1.0}, "draw": 2.0}
    if glow:
        T2.glowify(meta, mats, (0, 2), ([1.0, 0.30, 0.12], [1.0, 0.7, 0.25]), [1.0, 0.40, 0.20], fc + np.array([0, 0.06, 0]), 0.5)
    return parts, meta, A


BUILD = {"dahlia2": build_dahlia2, "dahlia2_glow": lambda: build_dahlia2(True),
         "wl2_white": lambda: build_waterlily2("white"), "wl2_white_glow": lambda: build_waterlily2("white", True),
         "wl2_blue": lambda: build_waterlily2("blue"), "wl2_blue_glow": lambda: build_waterlily2("blue", True),
         "mlily2": build_madonna_lily2, "mlily2_glow": lambda: build_madonna_lily2(True),
         "moonflower": build_moonflower, "moonflower_glow": lambda: build_moonflower(True),
         "cereus": build_cereus, "cereus_glow": lambda: build_cereus(True),
         "pomegranate": build_pomegranate, "pomegranate_glow": lambda: build_pomegranate(True)}

if __name__ == "__main__":
    out = sys.argv[1]
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else list(BUILD)
    rec = json.load(open(out)) if os.path.exists(out) else {}
    for k in only:
        parts, meta, A = BUILD[k]()
        for row in meta.get("mats", []):        # petals and leaves: the fine relief of their sheets catches the light
            if len(row) >= 12 and row[8] > 0:
                row[11] = 1.0
        r = export(parts, meta, A, ao=(36, 0.20, 0.38))
        rec[k] = r
        print(k, r["n"], "vertices", r["t"], "triangles", "texture", r.get("texb"), "bytes")
    json.dump(rec, open(out, "w"), separators=(",", ":"))
    print("wrote", out, os.path.getsize(out))
