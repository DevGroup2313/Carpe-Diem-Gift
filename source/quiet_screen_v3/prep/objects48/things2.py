"""The live 3D things, second version (20 December 2026), made to look real (her words on the first: "cartoonish and not
realistic"). Each builder returns (parts, meta, atlas).

  lotus      Angkor by day: a sacred lotus (Nelumbo nucifera) in full bloom, a bud, a leaf afloat with beads of water on
             it and a leaf held up as a shallow funnel
  alabaster  Thebes by night: a lamp of Egyptian alabaster (calcite) carved as an open lotus, lit from within
  barque     Thebes by day: a gilded sacred barque, its ends bound papyrus bundles, a kiosk with the sun disc, two steering oars
  starlight  Velaris by night: a double-pointed crystal of starlight, hovering, slowly turning, its light breathing

    python3 -I things2.py <out.json> [ids]"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit2 import (Part, Atlas, grid, lathe, tube, rot_x, rot_y, rot_z, rot_axis, align, smoothstep, vnoise, hexc, lerp, export, TAU)

RNG = np.random.default_rng(1220)


# ================================================================ the lotus
def petal_tex(u, v):
    """u across the petal (0.5 its middle), v along it (0 at its foot, 1 at its tip)"""
    a = np.abs(u - 0.5) * 2
    base = lerp(hexc("#efe6c4"), hexc("#fdf9f2"), smoothstep(0.0, 0.22, v))
    col = lerp(base, hexc("#fcf0f2"), smoothstep(0.22, 0.55, v))
    blush = np.clip(smoothstep(0.55, 1.0, v) ** 1.4 + 0.12 * a ** 2 * smoothstep(0.60, 0.98, v), 0, 1)
    col = lerp(col, hexc("#ec8fb0"), blush * 0.80)
    col = lerp(col, hexc("#d65587"), smoothstep(0.86, 1.0, v) ** 1.6 * (0.45 + 0.55 * a))
    # the veins: fine lines along the petal, closer together toward its edges, a little wavy; the midrib plainer
    uu = (u - 0.5) * (1 + 0.15 * np.sin(v * 9.0)) + 0.004 * np.sin(v * 47.0 + u * 13.0)
    k = 15.0
    ph = np.abs(((uu * k) % 1.0) - 0.5)
    line = np.exp(-(ph / 0.075) ** 2)
    mid = np.exp(-((u - 0.5) / 0.012) ** 2)
    vs = (0.10 + 0.22 * smoothstep(0.25, 0.95, v)) * (1 - 0.6 * smoothstep(0.92, 1.0, a))
    dark = np.array([0.90, 0.70, 0.80])
    col = col * (1 - (line * vs + mid * 0.12)[..., None] * (1 - dark))
    n = vnoise(u, v, 6, 10, seed=3, octaves=4)
    col = col * (0.965 + 0.07 * n[..., None])
    col = lerp(col, col * np.array([0.96, 0.88, 0.92]), smoothstep(0.95, 1.0, a) * smoothstep(0.7, 1.0, v))
    rough = 0.56 + 0.06 * n
    return col, rough


def leaf_tex(u, v):
    """u round the leaf (0..1), v from its middle (0) to its rim (1)"""
    n1 = vnoise(u, v, 12, 6, seed=5, octaves=5)
    n2 = vnoise(u, v, 40, 20, seed=9, octaves=3)
    col = lerp(hexc("#4a6f4e"), hexc("#5f845b"), n1 * 0.8)
    col = lerp(col, hexc("#4b6a4a"), smoothstep(0.82, 1.0, v) * 0.6)
    col = lerp(col, hexc("#c9c98e"), 1 - smoothstep(0.02, 0.10, v))
    # the main veins: 21 from the middle, each forking once past mid-leaf; the finer net between them
    k = 21.0
    ph = np.abs(((u * k) % 1.0) - 0.5)
    w0 = 0.05 * (1.15 - 0.6 * v)
    main = np.exp(-(ph / w0) ** 2) * smoothstep(0.05, 0.14, v)
    fork = np.abs(ph - (0.5 - 0.22 * smoothstep(0.45, 1.0, v)))
    fk = np.exp(-(np.minimum(fork, np.abs(ph + 0.0 - (0.5 - 0.22 * smoothstep(0.45, 1.0, v))))/ (w0 * 0.7)) ** 2) * smoothstep(0.45, 0.6, v)
    net = np.exp(-(np.abs(((n2 * 6.0) % 1.0) - 0.5) / 0.06) ** 2) * 0.25
    vein = np.clip(main * 0.75 + fk * 0.45 + net * 0.35 * smoothstep(0.2, 0.5, v), 0, 1)
    col = lerp(col, hexc("#a7bd8c"), vein * 0.55)
    # the waxy bloom, bluish and in patches
    col = lerp(col, hexc("#8fa7a0"), smoothstep(0.55, 0.85, n1) * 0.22)
    rough = 0.40 + 0.08 * n2 - 0.06 * vein
    return col, rough


def stalk_tex(u, v):
    n = vnoise(u, v, 3, 18, seed=11, octaves=3)
    col = lerp(hexc("#86a05c"), hexc("#6d8746"), n)
    streak = np.exp(-(np.abs(((v * 14 + 0.3 * np.sin(u * 7)) % 1.0) - 0.5) / 0.12) ** 2)
    col = lerp(col, hexc("#617b3d"), streak * 0.25)
    rng = np.random.default_rng(13)
    pts = rng.random((260, 2))
    sp = np.zeros_like(u)
    for (px, py) in pts:
        sp = np.maximum(sp, np.exp(-(((u - px) * 220) ** 2 + ((v - py) * 60) ** 2)))
    col = lerp(col, hexc("#4f4a2a"), sp * 0.8)
    return col, 0.55 + 0.05 * n


RIM_V, TOP_R = 0.70, 0.070


def recept_tex(u, v):
    side = lerp(hexc("#8c9a46"), hexc("#cdc967"), smoothstep(0.1, 0.7, v))
    top = lerp(hexc("#d6cf6a"), hexc("#e4dc80"), vnoise(u, v, 8, 8, seed=17, octaves=3))
    col = lerp(side, top, smoothstep(RIM_V - 0.03, RIM_V + 0.02, v))
    r = TOP_R * np.clip(1 - (v - RIM_V) / (1 - RIM_V), 0, 1)
    x, y = r * np.cos(TAU * u), r * np.sin(TAU * u)
    pits = [(0.0, 0.0)] + [(0.022 * math.cos(TAU * i / 7), 0.022 * math.sin(TAU * i / 7)) for i in range(7)] + \
           [(0.043 * math.cos(TAU * (i + 0.5) / 12), 0.043 * math.sin(TAU * (i + 0.5) / 12)) for i in range(12)]
    pit = np.zeros_like(u); stig = np.zeros_like(u)
    for (px, py) in pits:
        d = np.hypot(x - px, y - py)
        pit = np.maximum(pit, smoothstep(0.0072, 0.0052, d))
        stig = np.maximum(stig, smoothstep(0.0026, 0.0012, d))
    on = smoothstep(RIM_V, RIM_V + 0.02, v)
    col = lerp(col, hexc("#6f7428"), pit * on * 0.85)
    col = lerp(col, hexc("#efe6a2"), stig * on)
    return col, 0.62 - 0.1 * pit * on


def stamen_tex(u, v):
    col = lerp(hexc("#f0d77a"), hexc("#e0a92e"), smoothstep(0.55, 0.66, v))
    col = lerp(col, hexc("#f5efd3"), smoothstep(0.90, 0.95, v))
    col = lerp(col, col * 0.85, np.exp(-((u - 0.5) / 0.08) ** 2) * smoothstep(0.66, 0.70, v) * (1 - smoothstep(0.88, 0.9, v)))
    return col, 0.6 + 0 * u


def bud_tex(u, v):
    col = lerp(hexc("#7c8f4e"), hexc("#efe3d6"), smoothstep(0.06, 0.30, v))
    col = lerp(col, hexc("#ef9fbb"), smoothstep(0.38, 0.75, v))
    col = lerp(col, hexc("#c9467a"), smoothstep(0.75, 1.0, v) ** 1.3)
    seam = np.exp(-(np.abs(((u * 5) % 1.0) - 0.5) / 0.035) ** 2)
    col = lerp(col, col * np.array([0.86, 0.74, 0.80]), seam * smoothstep(0.15, 0.4, v) * 0.6)
    ph = np.abs(((u * 70) % 1.0) - 0.5)
    col = col * (1 - (np.exp(-(ph / 0.08) ** 2) * 0.10 * smoothstep(0.3, 0.9, v))[..., None] * (1 - np.array([0.9, 0.7, 0.8])))
    return col, 0.5 + 0 * u


R_PETAL, R_LEAF, R_STALK, R_RECEP, R_STAMEN, R_BUD, R_DROP = (0, 0, 0.5, 0.5), (0.5, 0, 1.0, 0.5), (0, 0.5, 0.25, 0.75), \
    (0.25, 0.5, 0.5, 0.75), (0.5, 0.5, 0.625, 0.75), (0.625, 0.5, 0.875, 0.75), (0.875, 0.5, 1.0, 0.625)


def petal(fc, az, a0, da, L, W, cup, r0, nu=16, nv=11, twist=0.0, lean=0.0, sway=1.0):
    s = np.linspace(0, 1, 200)
    th = a0 - da * s ** 1.3
    rr = r0 + np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * L / 199)])
    yy = np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * L / 199)])
    radial = np.array([math.sin(az), 0, math.cos(az)]); tang = np.array([math.cos(az), 0, -math.sin(az)]); up = np.array([0, 1.0, 0])
    f0 = 0.6 ** 0.6 * 0.4 ** 0.36 / 1.0

    def fn(U, V):
        v = 2 * V - 1
        t = np.interp(U, s, th); r = np.interp(U, s, rr); y = np.interp(U, s, yy)
        um = 0.60
        w = W * np.where(U < um, (np.clip(U, 0, 1) / um) ** 0.55, np.sqrt(np.clip(1 - ((U - um) / (1 - um)) ** 2, 0, 1)) ** 0.85)
        nr_, ny_ = -np.cos(t), np.sin(t)
        c = cup * W * v * v * (0.35 + 0.65 * np.sin(np.pi * U))
        c = c - 0.08 * W * np.abs(v) ** 3 * smoothstep(0.6, 1.0, U)            # the edge turns back a little near the tip
        tw = twist * U * v * w
        ln = lean * U * U * W
        P = (fc + (r[..., None] + c[..., None] * nr_[..., None]) * radial + (y[..., None] + c[..., None] * ny_[..., None] + tw[..., None]) * up
             + (v * w + ln)[..., None] * tang)
        return P[..., 0], P[..., 1], P[..., 2]
    V, F, UV = grid(nu, nv, fn)
    sw = UV[:, 0] ** 1.5 * sway
    p = Part(V, F, UV=np.stack([UV[:, 1], UV[:, 0]], 1), mat=0, w=sw).rect(R_PETAL)
    tint = 0.96 + 0.08 * RNG.random()
    p.C = np.tile([1.0, tint, tint ** 0.5], (len(V), 1))
    return p


def leaf(center, R, shape, tilt=None, seg=56, rings=13, sway=0.6):
    def fn(U, V):
        ph = U * TAU; rho = V
        r = rho * R * (1 + 0.035 * np.sin(5 * ph + 1.0) * rho)
        y = shape(rho, ph) * R
        return r * np.sin(ph), y, r * np.cos(ph)
    V, F, UV = grid(seg, rings, fn, wrap_u=True)
    p = Part(V, F, UV=UV, mat=1, w=UV[:, 1] ** 2 * sway).rect(R_LEAF)
    if tilt is not None:
        p.xf(R=tilt)
    return p.xf(t=center)


def stalk(a, b, bend, r=0.013, n=10, sway=0.0):
    a, b, bend = map(np.asarray, (a, b, bend))
    t = np.linspace(0, 1, n)[:, None]
    P = (1 - t) ** 2 * a + 2 * (1 - t) * t * bend + t ** 2 * b
    V, F, UV = tube(P, r, seg=9)
    hgt = np.clip((V[:, 1] + 0.05) / 0.5, 0, 1)
    return Part(V, F, UV=UV, mat=2, w=hgt ** 2 * sway).rect(R_STALK)


def drop(c, r):
    prof = [(math.sin(a) * r * (1.0 if a < math.pi / 2 else 0.92), -math.cos(a) * r * 0.78) for a in np.linspace(0, math.pi, 9)]
    V, F, UV = lathe(prof, 14)
    p = Part(V + np.asarray(c) + np.array([0, r * 0.7, 0]), F, UV=UV * 0.0 + 0.5, mat=5).rect(R_DROP)
    p.noao = True
    return p


def build_lotus():
    A = Atlas(1024)
    A.paint(R_PETAL, petal_tex); A.paint(R_LEAF, leaf_tex); A.paint(R_STALK, stalk_tex); A.paint(R_RECEP, recept_tex)
    A.paint(R_STAMEN, stamen_tex); A.paint(R_BUD, bud_tex); A.paint(R_DROP, lambda u, v: (np.ones(u.shape + (3,)) * 0.97, 0.06 + 0 * u))
    parts = []
    fc = np.array([0.03, 0.36, -0.02])
    whorls = [(4, 1.62, 0.22, 0.29, 0.20, 0.30, 0.060, 0.12), (6, 1.34, 0.34, 0.36, 0.25, 0.38, 0.058, 0.0),
              (6, 1.06, 0.40, 0.35, 0.24, 0.44, 0.056, 0.5), (5, 0.82, 0.36, 0.31, 0.22, 0.48, 0.054, 0.25)]
    first = len(parts)
    for wi, (n, a0, da, L, W, cup, r0, ph) in enumerate(whorls):
        for i in range(n):
            az = TAU * (i + ph) / n + RNG.normal(0, 0.07)
            parts.append(petal(fc, az, a0 + RNG.normal(0, 0.06), da * (1 + RNG.normal(0, 0.08)), L * (1 + RNG.normal(0, 0.05)), W * (1 + RNG.normal(0, 0.05)),
                               cup, r0, twist=RNG.normal(0, 0.18), lean=RNG.normal(0, 0.10), sway=0.55 + 0.15 * wi))
    # the receptacle
    prof = [(0.026, -0.028), (0.032, -0.006), (0.043, 0.016), (0.055, 0.038), (0.065, 0.057), (0.070, 0.067), (0.070, 0.074),
            (0.061, 0.0775), (0.046, 0.0786), (0.031, 0.0794), (0.015, 0.0798), (0.0, 0.0800)]
    V, F, UV = lathe(prof, 30)
    parts.append(Part(V + fc, F, UV=UV, mat=3, w=0.2).rect(R_RECEP))
    # the stamens
    for i in range(110):
        az = TAU * i / 110 + RNG.normal(0, 0.05)
        lean = 0.50 + 0.50 * RNG.random(); L = 0.050 + 0.026 * RNG.random()
        radial = np.array([math.sin(az), 0, math.cos(az)]); tang = np.array([math.cos(az), 0, -math.sin(az)])
        base = fc + radial * 0.066 + np.array([0, 0.010 + 0.030 * RNG.random(), 0])
        Vs, UVs = [], []
        for k, uu in enumerate((0.0, 0.4, 0.68, 1.0)):
            q = base + L * uu * (math.sin(lean + 0.35 * uu) * radial + math.cos(lean + 0.35 * uu) * np.array([0, 1, 0]))
            w = 0.0028 if uu < 0.6 else 0.0058
            Vs += [q - tang * w, q + tang * w]; UVs += [(0.0, uu), (1.0, uu)]
        Fs = [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4), (4, 5, 7), (4, 7, 6)]
        parts.append(Part(np.array(Vs), np.array(Fs), UV=np.array(UVs), mat=4, w=0.35).rect(R_STAMEN))
    nod = rot_x(0.52) @ rot_z(0.06)
    for p_ in parts[first:]:
        p_.V = (p_.V - fc) @ nod.T + fc
    # the bud
    bc = np.array([0.26, 0.25, 0.20])
    prof = [(0.0, 0.0), (0.016, 0.006), (0.034, 0.024), (0.050, 0.052), (0.060, 0.085), (0.063, 0.112), (0.059, 0.142), (0.050, 0.172),
            (0.037, 0.200), (0.022, 0.224), (0.009, 0.240), (0.0, 0.248)]
    V, F, UV = lathe(prof, 30, fn=lambda ph, k, r, y: (r * (1 + 0.045 * abs(math.cos(2.5 * ph)) ** 1.5), y))
    parts.append(Part(V, F, UV=UV, mat=0, w=0.8 * UV[:, 1]).rect(R_BUD).xf(R=rot_z(-0.24) @ rot_x(0.10), t=bc))
    # the stalks (with their fine prickles, painted)
    parts.append(stalk([0.06, -0.16, 0.02], fc + np.array([0, -0.020, 0]), [0.085, 0.12, 0.0], r=0.0135, sway=0.5))
    parts.append(stalk([0.20, -0.16, 0.16], bc + np.array([0, 0.004, 0]), [0.24, 0.07, 0.18], r=0.011, sway=0.6))
    # the leaves: one afloat, its rim lifting, beads of water on it; one held up as a shallow funnel
    parts.append(leaf(np.array([-0.26, 0.004, 0.17]), 0.37,
                      lambda rho, ph: 0.010 + 0.075 * rho ** 6 + 0.020 * np.sin(5 * ph + 1.0) * rho ** 3, sway=0.25))
    lc2 = np.array([0.35, 0.19, -0.24])
    parts.append(leaf(lc2, 0.25, lambda rho, ph: 0.25 * rho ** 1.5 + 0.035 * np.sin(6 * ph) * rho ** 2,
                      tilt=rot_x(0.40) @ rot_z(-0.25), sway=0.9))
    parts.append(stalk([0.32, -0.16, -0.18], lc2 + np.array([0, -0.004, 0]), [0.37, 0.05, -0.22], r=0.012, sway=0.5))
    for (dx, dz, r) in ((-0.20, 0.10, 0.016), (-0.31, 0.25, 0.011), (-0.14, 0.27, 0.009), (-0.36, 0.06, 0.007), (-0.24, 0.30, 0.006)):
        y = 0.010 + 0.075 * (math.hypot(dx + 0.26, dz - 0.17) / 0.37) ** 6
        parts.append(drop((dx, 0.004 + y, dz), r))
    # materials: roughness scale, metal, translucency, glow; glow colour, sheen; sway (strength, pace), wetness
    mats = [[1.0, 0.0, 0.85, 0.0, 0, 0, 0, 0.35, 1.0, 1.0, 0, 0],      # 0 petal (and the bud), velvety
            [1.0, 0.0, 0.45, 0.0, 0, 0, 0, 0.55, 1.0, 0.8, 0, 0],      # 1 leaf, waxy with its bluish bloom
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0],       # 2 stalk
            [1.0, 0.0, 0.20, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 0, 0],       # 3 receptacle
            [1.0, 0.0, 0.50, 0.0, 0, 0, 0, 0.0, 1.0, 1.4, 0, 0],       # 4 stamens
            [0.5, 0.0, 0.9, 0.0, 0, 0, 0, 0.6, 0.0, 0.0, 0, 0]]        # 5 beads of water: bright, glossy, the light through them
    meta = {"kind": "flower", "mats": mats, "anch": {}, "float": {"rock": 0.45, "lap": 0.25, "sway": 1.0, "dip": 0.26}, "draw": 1.45}
    return parts, meta, A


# ================================================================ the alabaster lamp
A_STONE, A_GOLD, A_OIL = (0, 0, 1.0, 0.75), (0, 0.75, 0.5, 1.0), (0.5, 0.75, 0.75, 1.0)
OUTER = [(0.300, -0.020), (0.313, 0.004), (0.315, 0.022), (0.306, 0.040), (0.278, 0.050), (0.200, 0.058), (0.128, 0.068), (0.098, 0.086),
         (0.086, 0.110), (0.088, 0.136), (0.098, 0.160), (0.122, 0.186), (0.160, 0.222), (0.207, 0.266), (0.255, 0.318), (0.300, 0.378),
         (0.338, 0.440), (0.370, 0.505), (0.396, 0.565), (0.412, 0.612)]
INNER = [(0.398, 0.618), (0.384, 0.572), (0.360, 0.512), (0.328, 0.452), (0.288, 0.396), (0.240, 0.346), (0.186, 0.308), (0.120, 0.284),
         (0.060, 0.276), (0.0, 0.274)]
NO = len(OUTER)


def stone_tex(u, v):
    """calcite: creamy and milky, in wavy bands of honey, with fine veins; u round the lamp, v along its outline"""
    w = vnoise(u, v, 4, 3, seed=21, octaves=3)
    band = 0.5 + 0.5 * np.sin((v * 34.0 + 2.2 * w + 0.35 * np.sin(u * TAU * 2.0)) * 1.0)
    col = lerp(hexc("#f3ead6"), hexc("#e6d3ad"), vnoise(u, v, 10, 8, seed=22, octaves=4) * 0.6)
    col = lerp(col, hexc("#d8b98a"), (band ** 6) * 0.45)
    vein = np.exp(-(np.abs(((vnoise(u, v, 6, 5, seed=23, octaves=5) * 9.0) % 1.0) - 0.5) / 0.03) ** 2)
    col = lerp(col, hexc("#cdb48a"), vein * 0.10)
    return col, np.clip(0.92 - 0.38 * band ** 6 - 0.12 * vein + 0.06 * w, 0, 1)


def gold_tex(u, v):
    n = vnoise(u, v, 30, 30, seed=31, octaves=4)
    col = lerp(hexc("#c58f37"), hexc("#e6b75a"), n)
    return col, 0.26 + 0.12 * n


def oil_tex(u, v):
    return lerp(hexc("#3b1f08"), hexc("#5a3210"), vnoise(u, v, 4, 4, seed=41)), 0.5 + 0 * u


def build_alabaster():
    A = Atlas(1024)
    A.paint(A_STONE, stone_tex); A.paint(A_GOLD, gold_tex); A.paint(A_OIL, oil_tex)
    parts = []
    prof = OUTER + INNER
    seg = 132

    def shape(ph, k, r, y):
        pa = (ph * 12 / TAU) % 1.0                                  # where in its petal (twelve round the bowl)
        d = min(pa, 1 - pa)                                          # from the petal's edge
        hgt = (y - 0.20) / 0.41
        if 11 <= k < NO:                                             # the carved bowl: each petal swells; its edges are cut in
            # each petal's outline narrows to its point near the rim: the cut follows it
            half = 0.5 * (1 - 0.55 * max(0.0, hgt - 0.55) / 0.45)
            edge = abs(pa - 0.5) - half
            g = math.exp(-(edge / 0.035) ** 2) if hgt > 0 else 0.0
            sw = math.sin(math.pi * min(1, max(0, hgt))) * (1 - min(1, abs(pa - 0.5) / max(half, 1e-3)) ** 2)
            r = r + 0.011 * max(0.0, sw) - 0.006 * g
        if k in (NO - 1, NO):                                        # the rim rises to each petal's point
            tip = math.cos(math.pi * (pa - 0.5)) ** 4
            y = y + 0.034 * tip
        return r, y
    V, F, UV = lathe(prof, seg, fn=shape)
    n = len(prof)
    k = np.tile(np.arange(n), seg + 1)
    y = V[:, 1]
    ph = np.arctan2(V[:, 0], V[:, 2]) % TAU
    pa = (ph * 12 / TAU) % 1.0
    edge = np.exp(-((np.minimum(pa, 1 - pa)) / 0.05) ** 2)
    glow = np.where(k < 6, 0.05, np.where(k < 11, 0.10, np.where(k < NO, (0.25 + 0.75 * edge) * smoothstep(0.17, 0.60, y) + 0.07, 0.6 + 0.4 * smoothstep(0.27, 0.62, y))))
    parts.append(Part(V, F, UV=UV, mat=0, w=glow).rect(A_STONE))
    for (R, yy, w) in ((0.0995, 0.161, 0.0105), (0.0885, 0.112, 0.008), (0.316, 0.022, 0.009)):
        P = [(R * math.sin(a), yy, R * math.cos(a)) for a in np.linspace(0, TAU, 73)]
        Vt, Ft, UVt = tube(P, w, seg=10, cap=False)
        parts.append(Part(Vt, Ft, UV=UVt, mat=1).rect(A_GOLD))
    Vo, Fo, UVo = lathe([(0.384, 0.0), (0.25, 0.0004), (0.0, 0.0008)], 64)
    parts.append(Part(Vo + np.array([0, 0.566, 0]), Fo[:, ::-1], UV=UVo, mat=2, w=0.35).rect(A_OIL))
    Vw, Fw, UVw = tube([(0, 0.560, 0), (0, 0.600, 0), (0.004, 0.612, 0)], 0.0075, seg=8)
    parts.append(Part(Vw, Fw, UV=UVw * 0.1, mat=3).rect(A_OIL))
    mats = [[0.36, 0.0, 0.85, 1.0, 1.00, 0.58, 0.26, 0.05, 0, 0, 0, 0],   # 0 alabaster, lit from inside (how much: the sheet's fourth channel)
            [1.0, 1.0, 0.0, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0],               # 1 gold
            [0.05, 0.0, 0.0, 1.0, 1.0, 0.55, 0.15, 0.0, 0, 0, 0, 0],      # 2 oil
            [1.0, 0.0, 0.0, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0]]               # 3 wick
    anch = {"flame": [[0.004, 0.614, 0.0, 0.20]], "light": [0.0, 0.70, 0.0, 1.0], "lightc": [1.0, 0.62, 0.30], "pool": [[0.0, 0.0, 0.0, 1.6]]}
    meta = {"kind": "lamp", "mats": mats, "anch": anch, "float": {"rock": 0.45, "lap": 0.3}, "draw": 1.0}
    return parts, meta, A



# ================================================================ the gilded barque
B_HULL, B_BAND, B_DECK, B_BUNDLE, B_UMBEL, B_COLUMN, B_CORNICE, B_GOLD, B_BLADE, B_WOOD, B_SUN = (
    (0, 0, 1.0, 0.25), (0, 0.25, 1.0, 0.375), (0, 0.375, 0.5, 0.5), (0.5, 0.375, 1.0, 0.5), (0, 0.5, 0.25, 0.625),
    (0.25, 0.5, 0.5, 0.625), (0.5, 0.5, 1.0, 0.5625), (0.5, 0.5625, 0.75, 0.625), (0.75, 0.5625, 1.0, 0.625), (0, 0.625, 0.25, 0.6875),
    (0.25, 0.625, 0.375, 0.6875))


def goldleaf(u, v, fu=40, fv=20, seed=51):
    """gilding: warm gold, a faint crackle of the leaf's squares, worn here and there to the red bole beneath"""
    n = vnoise(u, v, fu, fv, seed=seed, octaves=4)
    m = vnoise(u, v, fu * 0.25, fv * 0.25, seed=seed + 1, octaves=3)
    col = lerp(hexc("#c98d2c"), hexc("#f0c463"), n * 0.9)
    sq = np.minimum(np.abs(((u * fu * 0.8) % 1.0) - 0.5), np.abs(((v * fv * 0.8) % 1.0) - 0.5))
    col = col * (1 - 0.10 * np.exp(-(sq / 0.03) ** 2))[..., None]
    wear = smoothstep(0.70, 0.82, m * 0.7 + n * 0.3)
    col = lerp(col, hexc("#7b3a1e"), wear * 0.75)
    rough = 0.40 + 0.12 * n + 0.35 * wear
    return col, rough


def hull_tex(u, v):
    return goldleaf(u, v, 60, 16)


def band_tex(u, v):
    """the band of lapis along each side, its frieze in gold: lotus flowers and buds in turn, red lines above and below"""
    col = lerp(hexc("#173a86"), hexc("#21489a"), vnoise(u, v, 30, 4, seed=61, octaves=3))
    k = 26.0
    x = (u * k) % 1.0; idx = np.floor(u * k) % 2
    yy = (v - 0.5) / 0.32
    # a lotus flower: a fan of three petals; a bud: a drop
    fl = np.zeros_like(u)
    for ang in (-0.55, 0.0, 0.55):
        dx = (x - 0.5) - np.sin(ang) * (yy + 0.6) * 0.30
        fl = np.maximum(fl, np.exp(-(dx / 0.07) ** 2) * smoothstep(-0.75, -0.35, yy) * (1 - smoothstep(0.55 - 0.25 * abs(ang), 0.75 - 0.25 * abs(ang), yy)))
    bud = np.exp(-(((x - 0.5) / (0.10 * np.clip(1 - (yy + 0.2) ** 2, 0, 1) + 1e-3)) ** 2)) * smoothstep(-0.75, -0.4, yy) * (1 - smoothstep(0.35, 0.55, yy))
    stem = np.exp(-((x - 0.5) / 0.025) ** 2) * (1 - smoothstep(-0.8, -0.7, -yy - 0.0)) * 0
    motif = np.where(idx < 1, fl, bud * 0.9)
    gold = lerp(hexc("#c9953d"), hexc("#e7bd61"), vnoise(u, v, 60, 8, seed=62))
    col = lerp(col, gold, np.clip(motif * 1.2, 0, 1))
    edge = smoothstep(0.86, 0.90, v) + (1 - smoothstep(0.10, 0.14, v))
    col = lerp(col, hexc("#9b2f17"), np.clip(edge, 0, 1))
    rough = 0.42 - 0.12 * motif
    return col, rough


def deck_tex(u, v):
    n = vnoise(u, v, 6, 30, seed=71, octaves=4)
    col = lerp(hexc("#5b3b20"), hexc("#7a5330"), n)
    plank = np.exp(-(np.abs(((v * 9) % 1.0) - 0.5) / 0.04) ** 2)
    col = col * (1 - 0.35 * (1 - plank * 0 - (1 - plank)))[..., None] if False else col * (1 - 0.35 * plank)[..., None]
    return col, 0.62 + 0.1 * n


def bundle_tex(u, v):
    """a bound papyrus bundle in gold: the stems' ribs along it, the bindings round it in lapis, turquoise and red"""
    col, rough = goldleaf(u, v, 50, 30, seed=81)
    rib = 0.5 + 0.5 * np.cos(v * TAU * 24)
    col = col * (0.88 + 0.12 * rib)[..., None]
    for (c0, c1, cc) in ((0.18, 0.24, "#1f4a9c"), (0.25, 0.27, "#a8341c"), (0.28, 0.34, "#2f8f86"),
                         (0.58, 0.63, "#1f4a9c"), (0.64, 0.66, "#a8341c"), (0.67, 0.72, "#2f8f86"), (0.90, 0.95, "#1f4a9c")):
        m = smoothstep(c0, c0 + 0.006, u) * (1 - smoothstep(c1 - 0.006, c1, u))
        col = lerp(col, hexc(cc) * (0.92 + 0.08 * rib)[..., None], m)
        rough = rough * (1 - m) + 0.4 * m
    return col, rough


def umbel_tex(u, v):
    """the open papyrus head: gold, its sepals painted in green and blue as long triangles"""
    col, rough = goldleaf(u, v, 24, 10, seed=91)
    x = (u * 16) % 1.0
    tri = (np.abs(x - 0.5) < 0.45 * (1 - v)) & (v > 0.25) & (v < 0.92)
    col = lerp(col, np.where((np.floor(u * 16) % 2)[..., None] > 0, hexc("#2f8f86"), hexc("#1f4a9c")), tri * 1.0)
    rough = np.where(tri, 0.42, rough)
    return col, rough


def column_tex(u, v):
    col, rough = goldleaf(u, v, 16, 30, seed=95)
    rib = 0.5 + 0.5 * np.cos(u * TAU * 8)
    col = col * (0.86 + 0.14 * rib)[..., None]
    for (c0, c1, cc) in ((0.70, 0.75, "#1f4a9c"), (0.76, 0.78, "#a8341c"), (0.79, 0.84, "#2f8f86")):
        m = smoothstep(c0, c0 + 0.008, v) * (1 - smoothstep(c1 - 0.008, c1, v))
        col = lerp(col, hexc(cc), m); rough = rough * (1 - m) + 0.4 * m
    return col, rough


def cornice_tex(u, v):
    """the cornice: tall stripes, blue, gold, red and gold in turn, under a gold edge"""
    k = (np.floor(u * 72) % 4).astype(int)
    cols = np.array([hexc("#1f4a9c"), hexc("#d7a84e"), hexc("#a8341c"), hexc("#d7a84e")])
    col = cols[k]
    sep = np.exp(-(np.abs(((u * 72) % 1.0) - 0.0) / 0.06) ** 2)
    col = col * (1 - 0.25 * sep)[..., None]
    col = lerp(col, hexc("#e2b55a"), smoothstep(0.82, 0.86, v))
    rough = np.where((k == 1) | (k == 3), 0.32, 0.42)
    return col, rough


def blade_tex(u, v):
    """a steering oar's blade: lapis, an eye painted on it in white, black and gold"""
    col = lerp(hexc("#1d3f8f"), hexc("#264d9f"), vnoise(u, v, 8, 4, seed=97))
    x, y = (u - 0.55) / 0.22, (v - 0.5) / 0.30
    eye = (x ** 2 + (y * 1.6) ** 2) < 1.0
    iris = ((x - 0.05) ** 2 + (y * 1.0) ** 2) < 0.18
    brow = (np.abs(y + 0.95 - 0.25 * x ** 2) < 0.12) & (np.abs(x) < 1.1)
    col = np.where(eye[..., None], hexc("#f2ead8"), col)
    col = np.where(iris[..., None], hexc("#151515"), col)
    col = np.where(brow[..., None], hexc("#151515"), col)
    rim = (np.abs(u - 0.5) > 0.46) | (np.abs(v - 0.5) > 0.44)
    col = np.where(rim[..., None], hexc("#d7a84e"), col)
    return col, np.where(rim, 0.3, 0.45)


def wood_tex(u, v):
    n = vnoise(u, v, 4, 40, seed=99, octaves=4)
    col = lerp(hexc("#4a2e18"), hexc("#6e4627"), n)
    return col, 0.55 + 0.1 * n


def sun_tex(u, v):
    n = vnoise(u, v, 12, 12, seed=101)
    return lerp(hexc("#c8461c"), hexc("#e2672c"), n), 0.30 + 0.1 * n


def build_barque():
    A = Atlas(1024)
    for r, f in ((B_HULL, hull_tex), (B_BAND, band_tex), (B_DECK, deck_tex), (B_BUNDLE, bundle_tex), (B_UMBEL, umbel_tex), (B_COLUMN, column_tex),
                 (B_CORNICE, cornice_tex), (B_GOLD, lambda u, v: goldleaf(u, v, 30, 30, 103)), (B_BLADE, blade_tex), (B_WOOD, wood_tex), (B_SUN, sun_tex)):
        A.paint(r, f)
    parts = []

    def bw(x): return 0.19 * np.clip(1 - (np.abs(x) / 0.86) ** 2.6, 0, 1) ** 0.50 + 0.012
    def dp(x): return 0.065 * np.clip(1 - (np.abs(x) / 0.9) ** 2, 0, 1)
    def sh(x): return 0.075 + 0.26 * smoothstep(0.30, 0.82, np.abs(x)) ** 1.7

    def hull_at(U, V, out=0.0):
        x = (U * 2 - 1) * 0.80
        a = (V * 2 - 1) * (np.pi / 2)
        b, d, s = bw(x), dp(x), sh(x)
        z = (b + out) * np.sin(a)
        y = s - (s + d) * np.abs(np.cos(a)) ** 0.75 + out * 0.2 * np.abs(np.sin(a))
        return x, y, z
    V, F, UV = grid(60, 26, lambda U, Vv: hull_at(U, Vv))
    parts.append(Part(V, F, UV=UV, mat=0).rect(B_HULL))
    # the painted bands: a strip along each side near the gunwale, laid on the gilding
    for (v0, v1) in ((0.055, 0.215), (0.785, 0.945)):
        Vb, Fb, UVb = grid(60, 6, lambda U, Vv: hull_at(U, v0 + (v1 - v0) * Vv, out=0.0016))
        Ub = UVb.copy()
        if v0 > 0.5:
            Ub[:, 1] = 1 - Ub[:, 1]
        x = (UVb[:, 0] * 2 - 1) * 0.80
        keep = np.abs(x) < 0.66
        parts.append(Part(Vb, Fb, UV=Ub, mat=1).rect(B_BAND))
    def deck(U, Vv):
        x = (U * 2 - 1) * 0.78
        z = (Vv * 2 - 1) * bw(x) * 0.97
        return x, sh(x) - 0.012 + 0 * z, z
    V, F, UV = grid(50, 5, deck)
    parts.append(Part(V, F[:, ::-1], UV=np.stack([UV[:, 0], UV[:, 1]], 1), mat=2).rect(B_DECK))
    for sgn, path in ((-1, [(-0.79, 0.31, 0), (-0.86, 0.42, 0), (-0.905, 0.53, 0), (-0.915, 0.62, 0), (-0.895, 0.69, 0), (-0.85, 0.735, 0)]),
                      (1, [(0.79, 0.31, 0), (0.86, 0.40, 0), (0.92, 0.49, 0), (0.965, 0.56, 0), (0.995, 0.615, 0)])):
        P = np.array(path, float)
        t = np.linspace(0, 1, 24)
        Pp = np.stack([np.interp(t, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)], 1)
        r = np.linspace(0.042, 0.022, len(Pp))
        Vt, Ft, UVt = tube(Pp, r, seg=16)
        parts.append(Part(Vt, Ft, UV=UVt, mat=0).rect(B_BUNDLE))
        d = Pp[-1] - Pp[-2]; d /= np.linalg.norm(d)
        prof = [(0.020, 0.0), (0.026, 0.012), (0.036, 0.026), (0.050, 0.045), (0.064, 0.066), (0.072, 0.080), (0.066, 0.084), (0.040, 0.080), (0.0, 0.076)]
        Vu, Fu, UVu = lathe(prof, 32)
        parts.append(Part(Vu, Fu, UV=UVu, mat=0).rect(B_UMBEL).xf(R=align((0, 1, 0), d), t=Pp[-1] - d * 0.01))
    kx = -0.04; ky = float(sh(np.array([-0.04]))[0]) - 0.012
    def boxp(cx, cy, cz, sx, sy, sz, rect, mat):
        Vb = []; Fb = []; UVb = []
        for (nrm, ax1, ax2) in (((1, 0, 0), (0, 0, 1), (0, 1, 0)), ((-1, 0, 0), (0, 0, -1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, -1)),
                                ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (-1, 0, 0), (0, 1, 0)), ((0, 0, -1), (1, 0, 0), (0, 1, 0))):
            nrm, ax1, ax2 = map(np.array, (nrm, ax1, ax2))
            c = np.array([cx, cy, cz]) + nrm * np.array([sx, sy, sz]) / 2
            h1 = np.abs(ax1) @ np.array([sx, sy, sz]) / 2; h2 = np.abs(ax2) @ np.array([sx, sy, sz]) / 2
            base = len(Vb)
            for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                Vb.append(c + ax1 * a * h1 + ax2 * b * h2); UVb.append(((a + 1) / 2, (b + 1) / 2))
            Fb += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        p = Part(np.array(Vb), np.array(Fb), UV=np.array(UVb), mat=mat).rect(rect)
        p.flat_ = True
        return p
    parts.append(boxp(kx, ky + 0.012, 0, 0.40, 0.024, 0.25, B_GOLD, 0))
    for cxx in (-0.15, 0.15):
        for czz in (-0.085, 0.085):
            prof = [(0.016, 0.0), (0.014, 0.03), (0.0135, 0.10), (0.0128, 0.150), (0.0110, 0.165), (0.016, 0.172), (0.024, 0.182), (0.028, 0.190), (0.0, 0.192)]
            Vc, Fc, UVc = lathe(prof, 16)
            parts.append(Part(Vc + np.array([kx + cxx, ky + 0.022, czz]), Fc, UV=np.stack([UVc[:, 0], UVc[:, 1]], 1), mat=0).rect(B_COLUMN))
    parts.append(boxp(kx, ky + 0.085, 0, 0.17, 0.13, 0.11, B_GOLD, 0))
    parts.append(boxp(kx + 0.0855, ky + 0.08, 0, 0.004, 0.09, 0.05, B_BAND, 1))
    ry = ky + 0.216
    parts.append(boxp(kx, ry, 0, 0.36, 0.018, 0.23, B_GOLD, 0))
    # the cornice: a gorge flaring outward all round, striped
    hx, hz = 0.18, 0.115
    per = []
    for i in range(160):
        t = i / 160 * 4
        if t < 1: per.append((-hx + 2 * hx * t, -hz, (0, -1)))
        elif t < 2: per.append((hx, -hz + 2 * hz * (t - 1), (1, 0)))
        elif t < 3: per.append((hx - 2 * hx * (t - 2), hz, (0, 1)))
        else: per.append((-hx, hz - 2 * hz * (t - 3), (-1, 0)))
    prof = [(0.0, 0.0), (0.003, 0.008), (0.009, 0.017), (0.018, 0.025), (0.030, 0.031), (0.034, 0.033), (0.034, 0.038)]
    Vc, UVc = [], []
    for i, (px, pz, nn) in enumerate(per + [per[0]]):
        for j, (o, h) in enumerate(prof):
            Vc.append((kx + px + nn[0] * o, ry + 0.009 + h, pz + nn[1] * o)); UVc.append((i / 160, j / (len(prof) - 1)))
    n = len(prof); Fc = []
    for i in range(160):
        for j in range(n - 1):
            a_, b_, c_, d_ = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
            Fc += [(a_, b_, c_), (a_, c_, d_)]
    parts.append(Part(np.array(Vc), np.array(Fc), UV=np.array(UVc), mat=1).rect(B_CORNICE))
    parts.append(boxp(kx, ry + 0.050, 0, 0.43, 0.010, 0.30, B_GOLD, 0))
    Vs, Fs, UVs = lathe([(0.0, -0.007), (0.052, -0.007), (0.060, -0.004), (0.060, 0.004), (0.052, 0.007), (0.0, 0.007)], 40)
    parts.append(Part(Vs @ rot_x(math.pi / 2).T + np.array([kx, ry + 0.112, 0]), Fs, UV=UVs, mat=3).rect(B_SUN))
    Vr, Fr, UVr = tube([(0.061 * math.sin(a_), 0.061 * math.cos(a_), 0.0) for a_ in np.linspace(0, TAU, 49)], 0.006, seg=8, cap=False)
    parts.append(Part(Vr + np.array([kx, ry + 0.112, 0]), Fr, UV=UVr, mat=0).rect(B_GOLD))
    for zz in (-1, 1):
        Vp_, Fp_, UVp = tube([(-0.60, 0.12, zz * 0.11), (-0.60, 0.35, zz * 0.11)], 0.010, seg=10)
        parts.append(Part(Vp_, Fp_, UV=UVp, mat=0).rect(B_GOLD))
        a = np.array([-0.56, 0.34, zz * 0.10]); b = np.array([-0.95, -0.02, zz * 0.17])
        Vo, Fo, UVo = tube([a, b], 0.0085, seg=10)
        parts.append(Part(Vo, Fo, UV=UVo, mat=2).rect(B_WOOD))
        d = (b - a) / np.linalg.norm(b - a)
        side = np.cross(np.array([0, 0, 1.0]), d); side /= np.linalg.norm(side)
        def blade(U, Vv):
            t = U; w = 0.048 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.6
            P = b[None, None, :] - d * (0.18 * (1 - t))[..., None] + side * (w * (2 * Vv - 1))[..., None]
            return P[..., 0], P[..., 1], P[..., 2]
        Vbl, Fbl, UVbl = grid(10, 4, blade)
        parts.append(Part(Vbl, Fbl, UV=UVbl, mat=1).rect(B_BLADE))
    mats = [[1.0, 0.88, 0.0, 0.0, 0, 0, 0, 0, 0, 0, 0, 0],      # 0 gold leaf (its wear in the sheet)
            [1.0, 0.0, 0.0, 0.0, 0, 0, 0, 0.1, 0, 0, 0, 0],     # 1 paint: lapis, red, the frieze
            [1.0, 0.0, 0.0, 0.0, 0, 0, 0, 0, 0, 0, 0, 0],       # 2 wood
            [1.0, 0.0, 0.05, 0.0, 0, 0, 0, 0.1, 0, 0, 0, 0]]    # 3 the sun disc
    meta = {"kind": "boat", "mats": mats, "anch": {}, "float": {"rock": 0.7, "lap": 0.5, "dip": 0.12}, "draw": 1.75}
    return parts, meta, A

# ================================================================ the starlight (Velaris by night)
S_CRYSTAL = (0, 0, 0.5, 0.5)


def crystal_tex(u, v):
    """inside the crystal: a cool body, its light strongest in a band at its heart, threads and veils of light through it
    (colour in red, green and blue; how much each point glows in the fourth channel)"""
    n = vnoise(u, v, 8, 8, seed=111, octaves=5)
    col = lerp(hexc("#8fa6cf"), hexc("#c9d7f2"), n)
    th = np.exp(-(np.abs(((vnoise(u, v, 5, 5, seed=112, octaves=4) * 7.0) % 1.0) - 0.5) / 0.035) ** 2)
    core = np.exp(-((v - 0.5) / 0.20) ** 2)
    glow = np.clip(0.18 + 0.55 * core + 0.55 * th + 0.15 * n, 0, 1)
    col = lerp(col, hexc("#f4f8ff"), np.clip(th * 0.7 + core * 0.4, 0, 1))
    return col, glow


def build_starlight():
    A = Atlas(512)
    A.paint(S_CRYSTAL, crystal_tex)
    parts = []
    r, L, tip = 0.070, 0.30, 0.10
    c = np.array([0.0, 0.30, 0.0])
    ring = [(r * math.cos(TAU * i / 6 + 0.26), r * math.sin(TAU * i / 6 + 0.26)) for i in range(6)]
    top = c + np.array([0, L / 2 + tip, 0]); bot = c - np.array([0, L / 2 + tip * 0.8, 0])
    Vs, Fs, UVs, Ws = [], [], [], []
    def tri(a, b, cc, ua, ub, uc, wa, wb, wc):
        base = len(Vs); Vs.extend([a, b, cc]); UVs.extend([ua, ub, uc]); Ws.extend([wa, wb, wc]); Fs.append((base, base + 1, base + 2))
    for i in range(6):
        j = (i + 1) % 6
        a0 = c + np.array([ring[i][0], -L / 2, ring[i][1]]); a1 = c + np.array([ring[j][0], -L / 2, ring[j][1]])
        b0 = c + np.array([ring[i][0], L / 2, ring[i][1]]); b1 = c + np.array([ring[j][0], L / 2, ring[j][1]])
        u0, u1 = i / 6, (i + 1) / 6
        # the prism's side (two triangles), brighter at its middle
        tri(a0, a1, b1, (u0, 0.2), (u1, 0.2), (u1, 0.8), 0.75, 0.75, 0.75)
        tri(a0, b1, b0, (u0, 0.2), (u1, 0.8), (u0, 0.8), 0.75, 0.75, 0.75)
        tri(b0, b1, top, (u0, 0.8), (u1, 0.8), ((u0 + u1) / 2, 1.0), 0.75, 0.75, 1.0)
        tri(a1, a0, bot, (u1, 0.2), (u0, 0.2), ((u0 + u1) / 2, 0.0), 0.75, 0.75, 0.9)
    p = Part(np.array(Vs), np.array(Fs), UV=np.array(UVs), mat=0, w=np.array(Ws)).rect(S_CRYSTAL)
    p.flat_ = True
    p.noao = True
    parts.append(p)
    mats = [[0.05, 0.0, 0.0, 1.0, 0.78, 0.88, 1.0, 0.0, 0, 0, 0, 0]]
    anch = {"glow": [[0.0, 0.30, 0.0, 0.30]], "light": [0.0, 0.30, 0.0, 1.0], "lightc": [0.80, 0.88, 1.0], "motes": [[0.0, 0.30, 0.0, 0.26]],
            "pool": [[0.0, 0.0, 0.0, 0.55]]}
    meta = {"kind": "light", "mats": mats, "anch": anch, "float": {"rock": 0.25, "lap": 0.0, "hover": 1, "dip": 0.45}, "draw": 0.95, "normR": 0.30}
    return parts, meta, A

# ================================================================ La Citadelle: the hibiscus (day) and the fireflies (night)
H_PETAL, H_LEAF, H_COLUMN, H_CALYX = (0, 0, 0.5, 0.5), (0.5, 0, 1.0, 0.5), (0, 0.5, 0.25, 0.75), (0.25, 0.5, 0.5, 0.75)


def hib_petal_tex(u, v):
    """u across the petal, v from its foot (0) to its rim (1): a deep red, darker crimson toward the foot where the flower's eye
    is, dark streaks running out from it along the veins, fine veins fanning to the rim, the rim a little lighter and warmer"""
    a = np.abs(u - 0.5) * 2
    n = vnoise(u, v, 8, 8, seed=131, octaves=4)
    n2 = vnoise(u, v, 30, 30, seed=133, octaves=3)
    col = lerp(hexc("#b8101c"), hexc("#dc2234"), n * 0.7 + 0.3 * smoothstep(0.3, 0.9, v))
    col = lerp(col, hexc("#ef4a40"), smoothstep(0.78, 1.0, v) * 0.30)
    ang = (u - 0.5) * (0.55 + 0.9 * v)
    ph = np.abs(((ang * 46.0 + 0.04 * np.sin(v * 31.0)) % 1.0) - 0.5)
    fine = np.exp(-(ph / 0.06) ** 2)
    eye = 1 - smoothstep(0.10, 0.24, v)
    streak = fine * (1 - smoothstep(0.18, 0.40 + 0.08 * n, v))
    col = lerp(col, hexc("#560513"), np.clip(eye + 0.85 * streak, 0, 1))
    vein = fine * smoothstep(0.25, 0.45, v) * (1 - smoothstep(0.88, 1.0, v))
    col = col * (1 - 0.14 * vein)[..., None]
    col = col * (0.97 + 0.06 * n2)[..., None]
    col = col * (1 - 0.18 * smoothstep(0.95, 1.0, a) * smoothstep(0.5, 1.0, v))[..., None]
    return col, 0.42 + 0.08 * n


def hib_leaf_tex(u, v):
    """a glossy dark leaf: u across (0.5 the midrib), v along it; the side veins run out and forward"""
    n = vnoise(u, v, 6, 10, seed=141, octaves=4)
    col = lerp(hexc("#1f4a1c"), hexc("#2f6327"), n)
    mid = np.exp(-((u - 0.5) / 0.012) ** 2)
    side = np.exp(-(np.abs((((v - np.abs(u - 0.5) * 0.9) * 9.0) % 1.0) - 0.5) / 0.05) ** 2) * (np.abs(u - 0.5) > 0.02)
    col = lerp(col, hexc("#5d8a3e"), np.clip(mid * 0.8 + side * 0.35, 0, 1))
    return col, 0.22 + 0.10 * n


def hib_column_tex(u, v):
    """the staminal column: red along it, the stamens' yellow pollen on its last third"""
    col = lerp(hexc("#c11a24"), hexc("#d82634"), vnoise(u, v, 20, 4, seed=151))
    return col, 0.45 + 0 * u


def hib_glow_tex(u, v):
    """by night the same petal, its fourth channel how much it glows: most at its crimson heart, along its veins, softly at its rim"""
    col, _ = hib_petal_tex(u, v)
    ang = (u - 0.5) * (0.6 + 0.8 * v)
    ph = np.abs(((ang * 34.0) % 1.0) - 0.5)
    vein = np.exp(-(ph / 0.09) ** 2) * smoothstep(0.1, 0.4, v)
    glow = np.clip(0.42 + 0.58 * (1 - smoothstep(0.05, 0.75, v)) + 0.12 * vein, 0, 1)
    return col, glow


def build_hibiscus(glow=False):
    A = Atlas(1024)
    A.paint(H_PETAL, hib_glow_tex if glow else hib_petal_tex); A.paint(H_LEAF, hib_leaf_tex); A.paint(H_COLUMN, hib_column_tex)
    A.paint(H_CALYX, lambda u, v: (lerp(hexc("#3d6b2a"), hexc("#5a8a3a"), vnoise(u, v, 6, 6, seed=161)), 0.4 + 0 * u))
    parts = []
    fc = np.array([0.0, 0.05, 0.0])
    tilt = rot_x(0.46)                     # the flower lies open on the water, its face turned toward the eye
    for i in range(5):
        az = TAU * i / 5 + 0.3
        L, W = 0.50, 0.60
        radial = np.array([math.sin(az), 0, math.cos(az)]); tang = np.array([math.cos(az), 0, -math.sin(az)]); up = np.array([0, 1.0, 0])
        def fn(U, V, az=az, radial=radial, tang=tang):
            v = 2 * V - 1
            Uc = np.clip(U, 0, 1)
            w = np.where(Uc < 0.58, W * (Uc / 0.58) ** 0.65, W * np.sqrt(np.clip(1 - ((Uc - 0.58) / 0.42) ** 2, 0, 1)) ** 0.8)
            lean = 0.62 + 0.95 * U ** 0.5                       # a shallow trumpet at the foot, opening flat toward the rim
            r = U * L * np.sin(lean) * 0.95 + 0.02
            y = U * L * np.cos(lean) * 0.55
            ruff = 0.020 * np.sin(v * 6.0 + az * 3.0) * smoothstep(0.55, 1.0, U) * (0.4 + 0.6 * np.abs(v)) + 0.012 * np.sin(v * 15.0 + az) * smoothstep(0.82, 1.0, U)
            cup = 0.05 * W * v * v * (1 - U) - 0.025 * W * np.abs(v) ** 3 * U
            P = fc + r[..., None] * radial + (y + ruff + cup)[..., None] * up + (v * w * 1.05)[..., None] * tang
            return P[..., 0], P[..., 1], P[..., 2]
        V, F, UV = grid(28, 23, fn)
        p = Part(V, F, UV=np.stack([UV[:, 1], UV[:, 0]], 1), mat=0, w=UV[:, 0] ** 1.5 * 0.7).rect(H_PETAL)
        p.V = (p.V - fc) @ tilt.T + fc
        parts.append(p)
    # the staminal column, rising and leaning out from the heart, the stamens' pollen and the five stigma pads at its end
    col = [fc + (tilt @ np.array([0.0, 0.02 + 0.36 * t, 0.12 * t ** 2])) for t in np.linspace(0, 1, 14)]
    Vc, Fc, UVc = tube(col, np.linspace(0.013, 0.008, 14), seg=12)
    parts.append(Part(Vc, Fc, UV=UVc, mat=0, w=0.6).rect(H_COLUMN))
    for k in range(62):
        t = 0.55 + 0.37 * RNG.random(); base = fc + tilt @ np.array([0.0, 0.02 + 0.36 * t, 0.12 * t ** 2])
        d = tilt @ np.array([math.cos(k * 2.4), 0.6, math.sin(k * 2.4)]); d /= np.linalg.norm(d)
        Vs, Fs, UVs = tube([base, base + d * 0.028], 0.0018, seg=5)
        parts.append(Part(Vs, Fs, UV=UVs * 0.1 + 0.02, mat=0, w=0.6).rect(H_COLUMN))
        Va, Fa, UVa = lathe([(0.0, -0.006), (0.0065, -0.0025), (0.0065, 0.0025), (0.0, 0.006)], 7)
        pa = Part(Va * np.array([1.0, 1.0, 0.6]) + base + d * 0.03, Fa, UV=UVa, mat=1, w=0.6).rect((0.5, 0.75, 0.5625, 0.8125))
        parts.append(pa)
    tipc = fc + tilt @ np.array([0.0, 0.39, 0.12])
    for k in range(5):
        d = tilt @ np.array([math.cos(k * TAU / 5) * 0.8, 0.6, math.sin(k * TAU / 5) * 0.8]); d /= np.linalg.norm(d)
        Va, Fa, UVa = lathe([(0.0, -0.006), (0.007, -0.002), (0.007, 0.003), (0.0, 0.007)], 8)
        parts.append(Part(Va + tipc + d * 0.022, Fa, UV=UVa, mat=2, w=0.6).rect((0.5625, 0.75, 0.625, 0.8125)))
    # the calyx under the flower, and two glossy leaves afloat beside it
    Vk, Fk, UVk = lathe([(0.0, -0.06), (0.04, -0.05), (0.07, -0.02), (0.08, 0.01), (0.06, 0.03)], 20,
                        fn=lambda ph, k, r, y: (r * (1 + 0.12 * abs(math.cos(2.5 * ph)) * (k > 2)), y))
    parts.append(Part((Vk @ tilt.T) + fc, Fk, UV=UVk, mat=3).rect(H_CALYX))
    for (cx, cz, yaw, L) in ((-0.55, 0.18, 2.4, 0.62), (0.42, -0.30, -0.6, 0.55)):
        def lf(U, V, L=L):
            v = 2 * V - 1
            w = 0.42 * L * np.sin(np.pi * np.clip(U, 0, 1) ** 0.8) ** 0.8
            serr = 0.012 * (np.abs(np.sin(U * 40.0)) ** 2) * smoothstep(0.1, 0.3, U)
            x = U * L; z = v * (w + serr * np.abs(v))
            y = 0.012 + 0.03 * v * v * (1 - U) + 0.02 * np.sin(U * 3.0) * U
            return x, y, z
        V, F, UV = grid(16, 9, lf)
        parts.append(Part(V, F, UV=np.stack([UV[:, 1], UV[:, 0]], 1), mat=4, w=UV[:, 0] ** 2 * 0.3).rect(H_LEAF).xf(R=rot_y(yaw), t=(cx, 0, cz)))
    A.paint((0.5, 0.75, 0.5625, 0.8125), lambda u, v: (lerp(hexc("#f2b41e"), hexc("#ffd34a"), vnoise(u, v, 4, 4, seed=171)), 0.6 + 0 * u))
    A.paint((0.5625, 0.75, 0.625, 0.8125), lambda u, v: (lerp(hexc("#b0101c"), hexc("#d01c2a"), vnoise(u, v, 4, 4, seed=172)), 0.7 + 0 * u))
    mats = [[1.0, 0.0, 0.80, 0.0, 0, 0, 0, 0.36, 1.0, 1.0, 1.0, 0],  # 0 petals and column, satiny, the light through them (they fold in when touched)
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 0, 0],     # 1 pollen
            [1.0, 0.0, 0.40, 0.0, 0, 0, 0, 0.4, 1.0, 1.0, 0, 0],     # 2 stigma pads
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0],         # 3 calyx
            [1.0, 0.0, 0.35, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0]]     # 4 leaves, glossy
    ax = tilt @ np.array([0.0, 1.0, 0.0])
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(fc[0]), float(fc[1]), float(fc[2]), 0.0], "axc": [float(x) for x in ax]},
            "float": {"rock": 0.5, "lap": 0.4, "dip": 0.22, "sway": 1.0}, "draw": 2.3}
    if glow:
        # by night it glows from within (her words, 20 December: "keep the same flower in Night mode and make it glow"): its petals
        # a deep rose light, strongest at the heart; the pollen gold; the leaves and the water lit by it
        mats[0] = [0.5, 0.0, 0.80, 1.0, 1.00, 0.12, 0.15, 0.36, 1.0, 1.0, 1.0, 0]
        mats[1] = [0.6, 0.0, 0.30, 1.0, 1.00, 0.72, 0.30, 0.0, 1.0, 1.0, 0, 0]
        mats[2] = [0.7, 0.0, 0.40, 1.0, 1.00, 0.30, 0.36, 0.4, 1.0, 1.0, 0, 0]
        meta["kind"] = "glow"
        meta["anch"].update({"light": [0.0, 0.16, 0.05, 1.0], "lightc": [1.0, 0.22, 0.26], "glow": [[0.0, 0.12, 0.04, 0.62]], "pool": [[0.0, 0.0, 0.0, 1.25]]})
    return parts, meta, A


def build_fireflies():
    """the koukouy: a cloud of fireflies over the water, each flashing in its own time (drawn as lights; a speck of a body)"""
    A = Atlas(64)
    V = np.array([[0.0, 0.40, 0.0], [0.001, 0.40, 0.0], [0.0, 0.401, 0.0]]); F = np.array([[0, 1, 2]])
    parts = [Part(V, F, UV=np.zeros((3, 2)), mat=0)]
    mats = [[1.0, 0.0, 0.0, 0.0, 0, 0, 0, 0, 0, 0, 0, 0]]
    anch = {"flies": [[0.0, 0.36, 0.0, 0.55, 34]], "light": [0.0, 0.36, 0.0, 1.0], "lightc": [0.78, 1.0, 0.42],
            "glow": [[0.0, 0.36, 0.0, 0.0]], "pool": [[0.0, 0.0, 0.0, 0.9]]}
    meta = {"kind": "light", "mats": mats, "anch": anch, "float": {"rock": 0.0, "lap": 0.0, "hover": 1, "dip": 0.30}, "draw": 1.0, "normR": 0.55}
    return parts, meta, A

# ================================================================ water lilies, the Minoan lily, the dahlia (20 December, her choices)
def glowify(meta, mats, which, colours, lightc, centre, radius):
    """the night's version of a flower: the materials `which` glow in `colours` (their sheet's fourth channel how much), the
    flower's own light on its leaves and on the water"""
    for i, c in zip(which, colours):
        m = list(mats[i]); m[0] = min(m[0], 0.6); m[3] = 1.0; m[4:7] = c; mats[i] = m
    meta["kind"] = "glow"
    an = dict(meta.get("anch") or {})
    an.update({"light": [centre[0], centre[1] + 0.06, centre[2], 1.0], "lightc": lightc, "glow": [[centre[0], centre[1], centre[2], radius]],
               "pool": [[centre[0], 0.0, centre[2], radius * 2.1]]})
    meta["anch"] = an
    return meta


WL_PETAL, WL_SEPAL_IN, WL_SEPAL_OUT, WL_PAD, WL_STAMEN, WL_DISC = (0, 0, 0.5, 0.5), (0.5, 0, 0.75, 0.25), (0.75, 0, 1.0, 0.25), \
    (0.5, 0.25, 1.0, 0.75), (0, 0.5, 0.25, 0.75), (0.25, 0.5, 0.5, 0.75)


def wl_petal_tex(colour, glow):
    def f(u, v):
        a = np.abs(u - 0.5) * 2
        n = vnoise(u, v, 6, 12, seed=181, octaves=4)
        if colour == "blue":
            col = lerp(hexc("#f1f6fb"), hexc("#a8cdee"), smoothstep(0.12, 0.55, v))
            col = lerp(col, hexc("#6f9fdc"), smoothstep(0.55, 1.0, v) ** 1.2 * (0.7 + 0.3 * a))
        else:
            col = lerp(hexc("#e6ecd0"), hexc("#fcfbf6"), smoothstep(0.04, 0.30, v))
            col = lerp(col, hexc("#ffffff"), smoothstep(0.5, 1.0, v) * 0.6)
        ph = np.abs((((u - 0.5) * (1.2 - 0.5 * v) * 22.0) % 1.0) - 0.5)
        vein = np.exp(-(ph / 0.07) ** 2) * smoothstep(0.1, 0.5, v) * (1 - smoothstep(0.85, 1.0, v))
        col = col * (1 - 0.06 * vein)[..., None] * (0.975 + 0.05 * n)[..., None]
        if glow:
            return col, np.clip(0.55 + 0.30 * (1 - smoothstep(0.0, 0.8, v)) + 0.1 * n, 0, 1)
        return col, 0.46 + 0.08 * n
    return f


def wl_sepal_out(u, v):
    n = vnoise(u, v, 6, 10, seed=191, octaves=4)
    col = lerp(hexc("#3d6a31"), hexc("#5b8a45"), n)
    col = lerp(col, hexc("#7a3b2e"), smoothstep(0.85, 1.0, v) * 0.25)
    return col, 0.40 + 0.08 * n


def wl_pad_tex(u, v):
    """the floating pad: u round it (from one side of its notch to the other), v from its middle to its rim; glossy, its veins
    running out from the middle, branching, its rim a little darker and reddened"""
    n1 = vnoise(u, v, 14, 6, seed=201, octaves=5); n2 = vnoise(u, v, 50, 20, seed=203, octaves=3)
    col = lerp(hexc("#2f5a2a"), hexc("#4a7a39"), n1 * 0.8)
    k = 24.0
    ph = np.abs(((u * k) % 1.0) - 0.5)
    main = np.exp(-(ph / (0.05 * (1.2 - 0.6 * v))) ** 2) * smoothstep(0.03, 0.12, v)
    ph2 = np.abs(((u * k * 2 + 0.5) % 1.0) - 0.5)
    sec = np.exp(-(ph2 / 0.05) ** 2) * smoothstep(0.45, 0.65, v)
    col = lerp(col, hexc("#6f9d55"), np.clip(main * 0.55 + sec * 0.35, 0, 1))
    col = lerp(col, hexc("#5a3326"), smoothstep(0.90, 1.0, v) * 0.45)
    col = lerp(col, hexc("#7fa06a"), 1 - smoothstep(0.0, 0.05, v))
    return col, 0.24 + 0.06 * n2


def wl_stamen_tex(u, v):
    col = lerp(hexc("#e9c23c"), hexc("#f6d860"), smoothstep(0.0, 1.0, v))
    col = lerp(col, hexc("#fff0a6"), smoothstep(0.85, 1.0, v))
    return col, 0.55 + 0 * u


def wl_disc_tex(u, v):
    ang = np.arctan2(v - 0.5, u - 0.5); r = np.hypot(u - 0.5, v - 0.5) * 2
    ray = 0.5 + 0.5 * np.cos(ang * 14)
    col = lerp(hexc("#d9a521"), hexc("#f1cf4a"), ray * smoothstep(0.2, 0.9, r))
    return col, 0.5 + 0 * u


def lance_petal(fc, az, a0, da, L, W, cup, r0, rect, mat, nu=16, nv=9, tw=0.0, sway=0.8, lift=0.0, two=None, round_tip=False):
    """a lanceolate petal (or sepal): narrow, pointed, a little cupped, rising from a ring of radius r0 about fc"""
    s_ = np.linspace(0, 1, 160)
    th = a0 - da * s_ ** 1.3
    rr = r0 + np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * L / 159)])
    yy = np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * L / 159)])
    radial = np.array([math.sin(az), 0, math.cos(az)]); tang = np.array([math.cos(az), 0, -math.sin(az)]); up = np.array([0, 1.0, 0])

    def fn(U, V, off=0.0):
        v = 2 * V - 1
        t = np.interp(U, s_, th); r = np.interp(U, s_, rr); y = np.interp(U, s_, yy)
        Uc = np.clip(U, 0, 1)
        w = (W * np.where(Uc < 0.62, (Uc / 0.62) ** 0.6, np.sqrt(np.clip(1 - ((Uc - 0.62) / 0.38) ** 2, 0, 1)) ** 0.9) if round_tip
             else W * np.sin(np.pi * Uc ** 0.75) ** 0.8 * (1 - 0.25 * U ** 3))
        nr_, ny_ = -np.cos(t), np.sin(t)
        c = cup * W * v * v * np.sin(np.pi * np.clip(U, 0, 1)) + off
        P = (fc + (r[..., None] + c[..., None] * nr_[..., None]) * radial + (y + lift * U * U + c * ny_ + tw * U * v * w)[..., None] * up
             + (v * w)[..., None] * tang)
        return P[..., 0], P[..., 1], P[..., 2]
    V, F, UV = grid(nu, nv, fn)
    out = [Part(V, F, UV=np.stack([UV[:, 1], UV[:, 0]], 1), mat=mat, w=UV[:, 0] ** 1.4 * sway).rect(rect)]
    if two is not None:                    # its other face (a sepal: green outside), a hair's breadth behind
        V2, F2, UV2 = grid(nu, nv, lambda U, V: fn(U, V, off=-0.0025))
        out.append(Part(V2, F2[:, ::-1], UV=np.stack([UV2[:, 1], UV2[:, 0]], 1), mat=two[1], w=UV2[:, 0] ** 1.4 * sway).rect(two[0]))
    return out


def pad(center, R, notch, yaw, rings=12, seg=60):
    def fn(U, V):
        ph = notch / 2 + U * (TAU - notch); rho = V
        r = rho * R * (1 + 0.025 * np.sin(7 * ph + 1.0) * rho)
        y = 0.004 + 0.012 * rho ** 8 + 0.006 * np.sin(5 * ph) * rho ** 4
        return r * np.sin(ph + yaw), y, r * np.cos(ph + yaw)
    V, F, UV = grid(seg, rings, fn)
    return Part(V + np.asarray(center), F, UV=UV, mat=3, w=UV[:, 1] ** 3 * 0.25).rect(WL_PAD)


def build_waterlily(colour="white", glow=False):
    A = Atlas(1024)
    A.paint(WL_PETAL, wl_petal_tex(colour, glow)); A.paint(WL_SEPAL_IN, wl_petal_tex(colour, glow)); A.paint(WL_SEPAL_OUT, wl_sepal_out)
    A.paint(WL_PAD, wl_pad_tex); A.paint(WL_STAMEN, wl_stamen_tex); A.paint(WL_DISC, wl_disc_tex)
    parts = []
    hold = 0.10 if colour == "blue" else 0.03          # the blue lotus of the Nile holds its flower a little over the water
    fc = np.array([0.02, hold, 0.04])
    tilt = rot_x(0.30)
    fl = []
    for i in range(4):                                  # the sepals, green outside
        fl += lance_petal(fc, TAU * i / 4 + 0.39, 1.50, 0.30, 0.33, 0.115, 0.30, 0.045, WL_SEPAL_IN, 0, two=(WL_SEPAL_OUT, 4), sway=0.5)
    for (n, a0, da, L, W, cup, ph) in ((8, 1.36, 0.32, 0.34, 0.118, 0.38, 0.0), (8, 1.02, 0.42, 0.33, 0.112, 0.42, 0.5), (7, 0.66, 0.40, 0.29, 0.100, 0.46, 0.25)):
        for i in range(n):
            az = TAU * (i + ph) / n + RNG.normal(0, 0.05)
            fl += lance_petal(fc, az, a0 + RNG.normal(0, 0.05), da, L * (1 + RNG.normal(0, 0.04)), W, cup, 0.040, WL_PETAL, 0,
                              tw=RNG.normal(0, 0.15), sway=0.7)
    # the stamens: yellow straps curving in about the centre, the outer ones broader
    for i in range(46):
        az = TAU * i / 46 + RNG.normal(0, 0.04)
        k = i % 3
        fl += lance_petal(fc, az, 0.55 - 0.15 * k + RNG.normal(0, 0.05), 0.65, 0.075 - 0.010 * k, 0.012 - 0.002 * k, 0.2, 0.030 - 0.004 * k,
                          WL_STAMEN, 1, nu=6, nv=3, sway=0.4)
    Vd, Fd, UVd = lathe([(0.0, 0.0), (0.012, -0.0005), (0.026, -0.002), (0.034, -0.0035)], 28)
    UVd2 = np.stack([0.5 + 0.5 * Vd[:, 0] / 0.034, 0.5 + 0.5 * Vd[:, 2] / 0.034], 1)
    fl.append(Part(Vd + fc + np.array([0, 0.018, 0]), Fd[:, ::-1], UV=UVd2, mat=2, w=0.3).rect(WL_DISC))
    for p_ in fl:
        p_.V = (p_.V - fc) @ tilt.T + fc
    parts += fl
    if hold > 0.05:                                     # its stalk, out of the water
        Vs, Fs, UVs = tube([(0.06, -0.10, 0.10), (0.04, hold * 0.5, 0.06), fc + np.array([0, -0.02, 0])], 0.012, seg=8)
        parts.append(Part(Vs, Fs, UV=UVs * 0.05 + np.array([0.5, 0.75]), mat=3, w=0.3).rect(WL_PAD))
    parts.append(pad((-0.40, 0.0, 0.10), 0.46, 0.33, 2.2))
    parts.append(pad((0.42, 0.0, -0.22), 0.30, 0.38, -0.7))
    mats = [[1.0, 0.0, 0.70, 0.0, 0, 0, 0, 0.30, 1.0, 1.0, 1.0, 0],   # 0 petals (and the sepals' inner faces), they fold in when touched
            [1.0, 0.0, 0.40, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 0.6, 0],    # 1 stamens
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0],          # 2 the centre's disc
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0],      # 3 pads, glossy
            [1.0, 0.0, 0.40, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 1.0, 0]]    # 4 the sepals' outer faces
    ax = tilt @ np.array([0.0, 1.0, 0.0])
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(fc[0]), float(fc[1]), float(fc[2]), 0.0], "axc": [float(x) for x in ax]},
            "float": {"rock": 0.4, "lap": 0.4, "sway": 1.0}, "draw": 2.0}
    if glow:
        g = [0.62, 0.64, 0.70] if colour == "white" else [0.40, 0.58, 0.85]
        glowify(meta, mats, (0, 1, 2), (g, [1.0, 0.78, 0.32], [1.0, 0.70, 0.30]), [0.80, 0.86, 1.0] if colour == "white" else [0.50, 0.72, 1.0],
                fc + np.array([0, 0.05, 0]), 0.52)
    return parts, meta, A


ML_TEPAL, ML_STEM, ML_LEAF, ML_ANTHER = (0, 0, 0.5, 0.5), (0.5, 0, 0.75, 0.25), (0.5, 0.25, 1.0, 0.5), (0.75, 0, 1.0, 0.25)


def ml_tepal_tex(glow):
    def f(u, v):
        n = vnoise(u, v, 6, 12, seed=211, octaves=4)
        col = lerp(hexc("#d9e2b4"), hexc("#fcfbf4"), smoothstep(0.02, 0.28, v))
        mid = np.exp(-((u - 0.5) / 0.03) ** 2) * (1 - smoothstep(0.15, 0.5, v))
        col = lerp(col, hexc("#c6d48c"), mid * 0.6)
        ph = np.abs((((u - 0.5) * 18.0) % 1.0) - 0.5)
        col = col * (1 - 0.04 * np.exp(-(ph / 0.08) ** 2))[..., None] * (0.98 + 0.04 * n)[..., None]
        if glow:
            return col, np.clip(0.5 + 0.4 * (1 - smoothstep(0.0, 0.7, v)) + 0.1 * n, 0, 1)
        return col, 0.42 + 0.06 * n
    return f


def build_madonna_lily(glow=False):
    """the white lily of the Minoan wall paintings (Lilium candidum): a stem lying on the water, two open trumpets and a bud on
    it, its narrow leaves along it"""
    A = Atlas(1024)
    A.paint(ML_TEPAL, ml_tepal_tex(glow))
    A.paint(ML_STEM, lambda u, v: (lerp(hexc("#4f7a35"), hexc("#6b9446"), vnoise(u, v, 4, 20, seed=221)), 0.45 + 0 * u))
    A.paint(ML_LEAF, lambda u, v: (lerp(hexc("#3c6a2c"), hexc("#5d8c40"), vnoise(u, v, 6, 20, seed=223) * 0.7 + 0.3 * np.exp(-((u - 0.5) / 0.04) ** 2)), 0.35 + 0 * u))
    A.paint(ML_ANTHER, lambda u, v: (lerp(hexc("#d88a12"), hexc("#f0b030"), vnoise(u, v, 4, 4, seed=227)), 0.6 + 0 * u))
    parts = []
    # the stem, lying on the water from left to right, rising a little at its tip
    stem = [np.array([-0.75 + 1.5 * t, 0.012 + 0.10 * max(0.0, t - 0.6) ** 2, 0.04 * math.sin(t * 3.0)]) for t in np.linspace(0, 1, 14)]
    Vs, Fs, UVs = tube(stem, 0.014, seg=8)
    parts.append(Part(Vs, Fs, UV=UVs, mat=1, w=0.15).rect(ML_STEM))
    for k in range(12):                                      # narrow leaves along it
        t = 0.05 + 0.85 * k / 11; base = np.array([-0.75 + 1.5 * t, 0.014, 0.04 * math.sin(t * 3.0)])
        ang = (1 if k % 2 else -1) * (0.9 + 0.2 * RNG.random()); L = 0.16 + 0.06 * RNG.random()
        def lf(U, V, L=L):
            v = 2 * V - 1; w = 0.022 * np.sin(np.pi * np.clip(U, 0, 1) ** 0.7)
            return U * L, 0.004 + 0.01 * U + 0.008 * v * v, v * w
        V, F, UV = grid(10, 5, lf)
        parts.append(Part(V, F, UV=np.stack([UV[:, 1], UV[:, 0]], 1), mat=2, w=UV[:, 0] * 0.4).rect(ML_LEAF).xf(R=rot_y(ang + 0.3), t=base))
    heads = [(np.array([-0.05, 0.05, 0.0]), rot_z(0.95) @ rot_y(0.3), 1.0), (np.array([0.42, 0.07, 0.05]), rot_z(1.15) @ rot_x(-0.5) @ rot_y(1.2), 0.92)]
    first = None
    for (c, R, sc) in heads:
        fl = []
        for i in range(6):                                # six tepals, a trumpet flaring out, their tips turned back
            az = TAU * i / 6 + (0.0 if i % 2 == 0 else 0.05)
            L = 0.30 * sc * (1.0 if i % 2 else 0.96); W = 0.085 * sc * (1.0 if i % 2 else 0.86)
            fl += lance_petal(np.zeros(3), az, 0.18, -1.55, L, W, 0.35, 0.018 * sc, ML_TEPAL, 0, nu=18, nv=9, sway=0.6)
        for i in range(6):                                # six stamens with their anthers, and the pistil
            az = TAU * (i + 0.5) / 6
            d = np.array([math.sin(az) * 0.35, 1.0, math.cos(az) * 0.35]); d /= np.linalg.norm(d)
            P = [d * 0.20 * sc * t + np.array([0, 0.01, 0]) for t in np.linspace(0, 1, 6)]
            Vf, Ff, UVf = tube(P, 0.0022 * sc, seg=5)
            fl.append(Part(Vf, Ff, UV=UVf * 0.02 + np.array([0.1, 0.1]), mat=0, w=0.5).rect(ML_TEPAL))
            Va, Fa, UVa = lathe([(0.0, -0.012), (0.004, -0.008), (0.004, 0.008), (0.0, 0.012)], 6)
            fl.append(Part((Va * sc) @ rot_x(1.2).T + P[-1], Fa, UV=UVa, mat=3, w=0.5).rect(ML_ANTHER))
        Vp, Fp, UVp = tube([np.array([0, 0.01, 0]) + np.array([0, 1.0, 0.05]) * 0.22 * sc * t for t in np.linspace(0, 1, 6)], 0.0035 * sc, seg=6)
        fl.append(Part(Vp, Fp, UV=UVp * 0.02 + np.array([0.12, 0.12]), mat=0, w=0.5).rect(ML_TEPAL))
        for p_ in fl:
            p_.V = p_.V @ R.T + c
        parts += fl
        if first is None:
            first = (c, R @ np.array([0.0, 1.0, 0.0]))
    # a bud at the stem's tip
    Vb, Fb, UVb = lathe([(0.0, 0.0), (0.02, 0.02), (0.032, 0.06), (0.030, 0.10), (0.018, 0.14), (0.0, 0.165)], 18)
    parts.append(Part(Vb @ rot_z(1.35).T + np.array([0.76, 0.07, 0.04]), Fb, UV=UVb, mat=0, w=0.4).rect(ML_TEPAL))
    mats = [[1.0, 0.0, 0.75, 0.0, 0, 0, 0, 0.30, 1.0, 1.0, 1.0, 0],   # 0 tepals, white and waxy
            [1.0, 0.0, 0.25, 0.0, 0, 0, 0, 0.0, 0, 0, 0, 0],          # 1 stem
            [1.0, 0.0, 0.35, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0],      # 2 leaves
            [1.0, 0.0, 0.20, 0.0, 0, 0, 0, 0.0, 1.0, 1.0, 0, 0]]      # 3 anthers
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(first[0][0]), float(first[0][1]), float(first[0][2]), 0.0],
            "axc": [float(x) for x in first[1]]}, "float": {"rock": 0.35, "lap": 0.4, "sway": 1.0}, "draw": 1.9}
    if glow:
        glowify(meta, mats, (0, 3), ([1.0, 0.97, 0.88], [1.0, 0.62, 0.18]), [1.0, 0.92, 0.78], first[0], 0.45)
    return parts, meta, A


DH_PETAL, DH_LEAF = (0, 0, 0.5, 0.5), (0.5, 0, 1.0, 0.5)


def dh_petal_tex(glow):
    def f(u, v):
        n = vnoise(u, v, 6, 10, seed=231, octaves=4)
        col = lerp(hexc("#7c0714"), hexc("#bf1424"), smoothstep(0.0, 0.5, v))
        col = lerp(col, hexc("#d8243a"), smoothstep(0.55, 1.0, v) * (0.6 + 0.4 * n))
        ph = np.abs((((u - 0.5) * 9.0) % 1.0) - 0.5)
        col = col * (1 - 0.07 * np.exp(-(ph / 0.08) ** 2))[..., None]
        if glow:
            return col, np.clip(0.45 + 0.45 * (1 - smoothstep(0.0, 0.8, v)) + 0.1 * n, 0, 1)
        return col, 0.40 + 0.08 * n
    return f


def build_dahlia(glow=False):
    """a red dahlia, double, its many florets in a spiral from a tight heart to a wide, flat rim; two leaves beside it"""
    A = Atlas(1024)
    A.paint(DH_PETAL, dh_petal_tex(glow))
    A.paint(DH_LEAF, lambda u, v: (lerp(hexc("#24451d"), hexc("#3a6a2a"), vnoise(u, v, 6, 10, seed=233) * 0.7 + 0.3 * np.exp(-((u - 0.5) / 0.03) ** 2)), 0.28 + 0 * u))
    parts = []
    fc = np.array([0.0, 0.06, 0.0]); tilt = rot_x(0.42)
    N = 150
    fl = []
    for i in range(N):
        t = (i + 1) / N
        az = i * 2.39996323
        r0 = 0.010 + 0.10 * math.sqrt(t)
        L = 0.045 + 0.25 * t ** 0.8; W = L * (0.50 - 0.12 * t)
        lean = 0.12 + 1.42 * t ** 0.9
        fl += lance_petal(fc + np.array([0, 0.05 * (1 - t), 0]), az, lean, 0.30 - 0.60 * t, L, W, 1.45 - 0.75 * t, r0, DH_PETAL, 0, nu=8, nv=6,
                          sway=0.3 + 0.4 * t, round_tip=True)
    for p_ in fl:
        p_.V = (p_.V - fc) @ tilt.T + fc
    parts += fl
    for (cx, cz, yaw, L) in ((-0.48, 0.16, 2.6, 0.42), (0.44, -0.18, -0.5, 0.38)):
        for j, (dl, da) in enumerate(((0.0, 0.0), (0.18, 0.7), (0.18, -0.7))):
            def lf(U, V, L=L):
                v = 2 * V - 1; w = 0.38 * L * np.sin(np.pi * np.clip(U, 0, 1) ** 0.8) ** 0.8 * 0.5
                serr = 0.006 * np.abs(np.sin(U * 30.0)) * smoothstep(0.1, 0.3, U)
                return U * L * (0.9 if j else 1.0), 0.010 + 0.02 * v * v * (1 - U), v * (w + serr * np.abs(v))
            V, F, UV = grid(12, 7, lf)
            off = np.array([math.cos(yaw), 0, -math.sin(yaw)]) * dl
            parts.append(Part(V, F, UV=np.stack([UV[:, 1], UV[:, 0]], 1), mat=1, w=UV[:, 0] ** 2 * 0.3).rect(DH_LEAF).xf(R=rot_y(yaw + da), t=(cx + off[0], 0, cz + off[2])))
    mats = [[1.0, 0.0, 0.65, 0.0, 0, 0, 0, 0.35, 1.0, 1.0, 0.8, 0],   # 0 florets, velvety, they fold in when touched
            [1.0, 0.0, 0.30, 0.0, 0, 0, 0, 0.0, 1.0, 0.8, 0, 0]]      # 1 leaves
    ax = tilt @ np.array([0.0, 1.0, 0.0])
    meta = {"kind": "flower", "mats": mats, "anch": {"heart": [float(fc[0]), float(fc[1]), float(fc[2]), 0.0], "axc": [float(x) for x in ax]},
            "float": {"rock": 0.4, "lap": 0.4, "sway": 1.0}, "draw": 2.0}
    if glow:
        glowify(meta, mats, (0,), ([1.0, 0.14, 0.18],), [1.0, 0.24, 0.26], fc + np.array([0, 0.05, 0]), 0.55)
    return parts, meta, A


BUILD = {"lotus": build_lotus, "alabaster": build_alabaster, "barque": build_barque, "starlight": build_starlight,
         "hibiscus": build_hibiscus, "hibiscus_glow": lambda: build_hibiscus(True), "fireflies": build_fireflies,
         "wl_white": lambda: build_waterlily("white"), "wl_white_glow": lambda: build_waterlily("white", True),
         "wl_blue": lambda: build_waterlily("blue"), "wl_blue_glow": lambda: build_waterlily("blue", True),
         "mlily": build_madonna_lily, "mlily_glow": lambda: build_madonna_lily(True),
         "dahlia": build_dahlia, "dahlia_glow": lambda: build_dahlia(True), "lotus_glow": lambda: lotus_glow()}


def lotus_glow():
    parts, meta, A = build_lotus()
    mats = meta["mats"]
    glowify(meta, mats, (0, 3, 4), ([1.0, 0.55, 0.70], [1.0, 0.80, 0.35], [1.0, 0.78, 0.30]), [1.0, 0.62, 0.74], [0.03, 0.40, 0.02], 0.55)
    return parts, meta, A

if __name__ == "__main__":
    out = sys.argv[1]
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else list(BUILD)
    rec = json.load(open(out)) if os.path.exists(out) else {}
    for k in only:
        parts, meta, A = BUILD[k]()
        for row in meta.get("mats", []):        # petals and leaves: the fine relief of their sheets catches the light
            if len(row) >= 12 and row[8] > 0:
                row[11] = 1.0
        r = export(parts, meta, A, ao=(40, 0.22, {"lotus": 0.45, "lotus_glow": 0.45, "barque": 0.7}.get(k, 0.40)))
        rec[k] = r
        print(k, r["n"], "vertices", r["t"], "triangles", "texture", r.get("texb"), "bytes")
    json.dump(rec, open(out, "w"), separators=(",", ":"))
    print("wrote", out, os.path.getsize(out))
