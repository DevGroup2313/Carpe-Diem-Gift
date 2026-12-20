"""La Citadelle on the real mountain, for the Quiet Screen's far shore (18 December 2026). Blender 4.5 LTS, Cycles.

    blender -b -P place_citadelle_real.py -- <out_dir> [scale] [samples] [night,lamps,day,sway]

Her words on the first one, drawn on an invented mountain: "The citadelle looks off and very fake". Here the ground is NASA's
SRTM survey (public domain) of Bonnet a l'Eveque and its hills (terrain_real.py says what is real and what is brought
together for the view: the bay in front, and the palace of Sans-Souci on its far shore).
* The Citadelle Laferriere, built for Henri Christophe after independence and finished about 1820 (UNESCO World Heritage
  site 180, inscribed 1982 with Sans-Souci and Ramiers), on the summit's highest ground: the great prow at the northern end of
  the ridge, its walls about 40 m high in rubble stone and brick, grey-brown and weathered, with rows of gun ports; the
  enclosure running back along the ridge to two rounded bastions; within, the roofless block of the quarters standing a little
  higher than the walls.
* The palace of Sans-Souci (1810 to 1813, ruined by the earthquake of 1842): roofless, its arched ground floor and broken upper
  storeys in cream plaster and red brick, its terrace and double stair; beside it the royal chapel with its dome.
* The plants: the forest thickest in the ravines and hollows of the real ground, thinner on the spurs and ridges with grass
  between the trees; gardens and bananas about Milot; royal and coconut palms and sea grapes along the beach, a thicket
  behind them.
By night: the moon behind the eye and to the left; the windows of Milot and of the village lit, three fires on the beach; the
fortress and the palace dark. By day: the morning sun from the left (the east-south-east), 30 degrees high."""
import bpy, bmesh, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import land_common as LC
import flora as FL
import build_parts as BP
import terrain_real as T

A = LC.args()
OUT = A[0] if A else "/tmp/citadelle"
SCALE = float(A[1]) if len(A) > 1 else 1.0
SAMPLES = int(A[2]) if len(A) > 2 else 48
WHICH = tuple(A[3].split(",")) if len(A) > 3 else ("night", "lamps", "day")
rnd = random.Random(1804)

LC.reset(); LC.cycles(SAMPLES, 0.03)
W, H = LC.band_camera(T.TOP, SCALE)
LC.holdout_water()
LC.tick("scene %dx%d" % (W, H))

TOP, PEAK, FYAW, SS, SS_YAW, PEAK_Z, SS_Z = T.TOP, T.PEAK, T.FYAW, T.SS, T.SS_YAW, T.PEAK_Z, T.SS_Z
FORT, FORT_Z = T.FORT, T.FORT_Z
height, smooth = T.height, T.smooth
TERRAIN = LC.terrain_material()
CANOPY = LC.terrain_material(canopy=True)


def terrain(name, x0, x1, y0, y1, step, plants, seed, keep_y=None, mat=None):
    xs = np.arange(x0, x1 + step * 0.5, step); ys = np.arange(y0, y1 + step * 0.5, step)
    X, Y = np.meshgrid(xs, ys); Z, d, pr, sd = height(X, Y); S = LC.slope(Z, step)
    o = LC.grid_mesh(name, X, Y, Z, mat or TERRAIN)
    P = T.plants(X, Y, Z, S, d, pr, sd, seed, step=step)
    LC.colour_attr(o, T.colours(X, Y, Z, S, d, pr, np.clip(P["forest"] + P["forest_dry"], 0, 1), step=step))
    if plants:
        own = np.ones_like(Y) if keep_y is None else smooth(keep_y - 1, keep_y + 40, Y)    # the overlap with the nearer grid
        for k, v in P.items():
            LC.attr(o, k, v * own)
    return o


# the bay's far shore and the mountain's foot (from about 1.1 km), the mountain and the hills to 10 km, the ranges beyond
# 18 December: the eye 4.6 km from the summit, the bay's far shore about 3 km ahead; the near grid (5 m) holds the shore, the
# foothills and the summit with its fortress
Y0 = T.BAY - 500.0
near = terrain("near", -3900, 3900, Y0, Y0 + 2500, 5.0 / max(SCALE, 0.5), True, 3)
mid = terrain("mid", -7600, 7600, Y0 + 2400, Y0 + 5900, 12.0 / max(SCALE, 0.5), True, 5, keep_y=Y0 + 2500)
mid2 = terrain("mid2", -11800, 11800, Y0 + 5700, Y0 + 10200, 25.0 / max(SCALE, 0.5), True, 9, keep_y=Y0 + 5900)
far = terrain("far", -30000, 30000, Y0 + 9800, Y0 + 32000, 45.0 / max(SCALE, 0.6), False, 7, mat=CANOPY)
LC.tick("terrain (summit %.0f m over the bay, Sans-Souci %.0f m)" % (PEAK_Z, SS_Z))

# ------------------------------------------------------------------ plants
p_forest = LC.parked("p_forest"); FL.broadleaf(p_forest, 10, greens=(0, 1, 3))
p_dry = LC.parked("p_dry"); FL.broadleaf(p_dry, 8, seed=211, greens=(2, 4), H=(6.0, 12.0))
p_edge = LC.parked("p_edge"); FL.broadleaf(p_edge, 6, seed=401, greens=(0, 1, 2), H=(5.0, 10.0), low=1.0, name="edge")
p_under = LC.parked("p_under"); FL.shrub(p_under, 5, seed=421, greens=(0, 3, 2), size=(1.6, 3.6), name="under")
p_palm = LC.parked("p_palm"); FL.royal_palm(p_palm, 2); FL.coconut(p_palm, 5)
p_sg = LC.parked("p_seagrape"); FL.seagrape(p_sg, 6)
p_ban = LC.parked("p_banana"); FL.banana(p_ban, 3)
# 18 December: more kinds of crown among the same number of trees (the scatter picks a member of the collection at random for
# each tree): young yellow-green leaves (mango, breadfruit) and silvery trumpet trees in the forest. No flamboyants in flower:
# in both tests their red came out as a rash over the whole shore
FL.broadleaf(p_forest, 3, seed=611, greens=(5,), H=(9.0, 15.0), name="bright")
FL.broadleaf(p_forest, 1, seed=651, greens=(7,), H=(10.0, 16.0), name="cecropia")
FL.broadleaf(p_dry, 1, seed=641, greens=(5,), H=(7.0, 12.0), name="brightdry")
LC.scatter(near, "forest_near", p_forest, 1 / 55, "forest", (0.8, 1.5) if not os.environ.get("CIT_CLOSE") else (0.55, 1.05), 3)
LC.scatter(near, "dry_near", p_dry, 1 / 50, "forest_dry", (0.8, 1.4), 13)
LC.scatter(near, "edge_near", p_edge, 1 / 40, "edge", (0.8, 1.3), 23)
LC.scatter(near, "scrub_near", p_sg, 1 / 90 if not os.environ.get("CIT_CLOSE") else 1 / 16, "scrub", (0.6, 1.4), 24)
if os.environ.get("CIT_CLOSE"):
    LC.scatter(near, "under_near", p_under, 1 / 18, "scrub", (0.5, 1.2), 25)
LC.scatter(near, "palms_near", p_palm, 1 / 240, "palms", (0.8, 1.2), 4)
LC.scatter(near, "seagrape_near", p_sg, 1 / 18, "seagrape", (0.6, 1.4), 5)
LC.scatter(near, "banana_near", p_ban, 1 / 60, "banana", (0.8, 1.2), 6)
LC.scatter(mid, "forest_mid", p_forest, 1 / 90, "forest", (1.1, 1.9), 7)
LC.scatter(mid, "dry_mid", p_dry, 1 / 85, "forest_dry", (1.1, 1.8), 17)
LC.scatter(mid, "scrub_mid", p_sg, 1 / 220, "scrub", (0.9, 1.4), 19)
LC.scatter(mid, "palms_mid", p_palm, 1 / 700, "palms", (0.9, 1.2), 8)
LC.scatter(mid2, "forest_mid2", p_forest, 1 / 300, "forest", (1.6, 2.6), 27)
LC.scatter(mid2, "dry_mid2", p_dry, 1 / 300, "forest_dry", (1.6, 2.5), 37)
LC.tick("plants")


def ground_at(x, y):
    return float(height(np.array([float(x)]), np.array([float(y)]))[0][0])


# ------------------------------------------------------------------ materials of the buildings
def weathered(name, colors, scale, dark=0.5):
    """old stone walls: their colour wandering between grey-browns, and long dark streaks down them where two centuries of rain
    have run (a noise stretched twenty times upright, in the walls' own metres)"""
    m = LC.varied(name, colors, scale=scale, rough=0.93, bump=0.4, bump_scale=0.3)
    nt = m.node_tree; Nn, Lk = nt.nodes, nt.links
    ramp = [n for n in Nn if n.type == 'VALTORGB'][0]; tc = [n for n in Nn if n.type == 'TEX_COORD'][0]
    mp = Nn.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 0.05)
    Lk.new(tc.outputs["Object"], mp.inputs["Vector"])
    st = Nn.new("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 0.32; st.inputs["Detail"].default_value = 3.0
    Lk.new(mp.outputs["Vector"], st.inputs["Vector"])
    mr = Nn.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.46; mr.inputs["From Max"].default_value = 0.68
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = dark
    Lk.new(st.outputs["Fac"], mr.inputs["Value"])
    mx = Nn.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
    Lk.new(ramp.outputs["Color"], mx.inputs[6]); Lk.new(mr.outputs["Result"], mx.inputs[7])
    Lk.new(mx.outputs[2], Nn["Principled BSDF"].inputs["Base Color"])
    return m


# 18 December, second test: greyer (the warm red-brown made the fortress read pink), with the rain's dark streaks; third test:
# a fifth darker, its grey a little warmer (in the screen it read as a pale block); fourth test: measured in the render, its sunlit
# face came out twice as bright as the brightest hundredth of the land (the beach) and its shaded face brighter than the
# forest in the sun, so both came out near white: about 45 per cent darker, the rain's streaks deeper, as the walls are in
# photographs (grey-brown, blackened by two centuries of weather)
STONE = weathered("stone", [(0.070, 0.064, 0.055), (0.092, 0.085, 0.072), (0.080, 0.073, 0.062), (0.094, 0.077, 0.060),
                            (0.106, 0.098, 0.083), (0.056, 0.051, 0.045)], scale=0.05, dark=0.42)
if os.environ.get("CIT_CLOSE"):
    # 20 December, seen near (her pictures): the walls a pale weathered grey, their rain streaks darker
    STONE = weathered("stone_near", [(0.105, 0.100, 0.090), (0.140, 0.134, 0.120), (0.122, 0.115, 0.102), (0.158, 0.150, 0.134),
                                     (0.176, 0.168, 0.150), (0.088, 0.084, 0.076)], scale=0.035, dark=0.48)
TILE = LC.varied("tile", [(0.30, 0.10, 0.055), (0.40, 0.15, 0.08), (0.27, 0.12, 0.08)], scale=0.03, rough=0.7)
LEAD = LC.varied("roofgrey", [(0.40, 0.40, 0.38), (0.34, 0.34, 0.33)], scale=0.1, rough=0.6)
PLASTER = LC.varied("plaster", [(0.66, 0.6, 0.48), (0.58, 0.52, 0.42), (0.47, 0.27, 0.18), (0.62, 0.56, 0.46)], scale=0.04,
                    rough=0.9, bump=0.25, bump_scale=0.2)
WHITE = LC.varied("whitewash", [(0.74, 0.72, 0.66), (0.68, 0.66, 0.6)], scale=0.06, rough=0.9)
DARK = LC.principled("dark", (0.02, 0.018, 0.016), rough=0.95)
WARM = LC.lamp_material("window", (1.0, 0.6, 0.28), 7.0)
# a fire's flames (13 December): no brighter than keeps their colour, a deep orange, in the lamps' picture (at 26 they came out white)
FIRE = LC.lamp_material("fire", (1.0, 0.42, 0.12), 2.5)
coll = bpy.context.scene.collection


def inset(poly, taper, frac):
    """a footprint moved toward its centre as prism() moves its top: `frac` of the way up a wall that leans in by `taper`"""
    n = len(poly); cx = sum(p[0] for p in poly) / n; cy = sum(p[1] for p in poly) / n
    out = []
    for x, y in poly:
        dx, dy = x - cx, y - cy; dd = math.hypot(dx, dy) or 1.0; k = 1.0 - frac * (1.0 - max(0.0, (dd - taper) / dd))
        out.append((cx + dx * k, cy + dy * k))
    return out


def rim(m, poly, z, h, t, mat):
    """a parapet along the edges of a footprint"""
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx_, by) = poly[i], poly[(i + 1) % n]
        L = math.hypot(bx_ - ax, by - ay)
        m.add(BP.box((ax + bx_) / 2, (ay + by) / 2, z, L + t, t, h, yaw=math.atan2(by - ay, bx_ - ax)), mat)


def ports(m, poly, z0, z1, taper, edges, z, rows, dz, every, size=(1.2, 1.5)):
    """rows of small dark openings (gun ports, windows) on the outer faces of some edges of a prism's footprint"""
    cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
    for r in range(rows):
        zz = z + r * dz
        pl = inset(poly, taper, (zz - z0) / (z1 - z0))
        for i in edges:
            (ax, ay), (bx_, by) = pl[i], pl[(i + 1) % len(pl)]
            L = math.hypot(bx_ - ax, by - ay); k = max(1, int(L / every))
            yaw = math.atan2(by - ay, bx_ - ax); nx, ny = math.sin(yaw), -math.cos(yaw)
            if (cx - (ax + bx_) / 2) * nx + (cy - (ay + by) / 2) * ny > 0:
                nx, ny = -nx, -ny
            for j in range(k):
                if rnd.random() < 0.25:
                    continue
                t = (j + 0.5) / k
                m.add(BP.box(ax + (bx_ - ax) * t + nx * 0.1, ay + (by - ay) * t + ny * 0.1, zz, size[0], 0.6, size[1], yaw=yaw), DARK)



CLOSE = bool(os.environ.get("CIT_CLOSE"))


def merlons(m, poly, z, every=2.7, size=(1.4, 1.2, 1.25)):
    """20 December (her word: the landscape "looks nothing like the pictures that I sent you"): seen near, the walls' tops are
    crenellated, a merlon every few metres along each edge"""
    n_ = len(poly)
    for i in range(n_):
        ax, ay = poly[i]; bx_, by = poly[(i + 1) % n_]
        L = math.hypot(bx_ - ax, by - ay); k = int(L / every)
        for j in range(k):
            t = (j + 0.5) / max(k, 1)
            m.add(BP.box(ax + (bx_ - ax) * t, ay + (by - ay) * t, z, size[0], size[1], size[2], yaw=math.atan2(by - ay, bx_ - ax)), STONE)


def path_up():
    """a path winding up the slope to the fortress's gate, of beaten earth and old stones, a little raised on the ground"""
    import bmesh as _bm
    pts = list(T.PATH)
    bm = _bm.new(); prev = None
    rows = []
    for i, p in enumerate(pts):
        q = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; q = q / max(np.linalg.norm(q), 1e-6)
        nrm = np.array([-q[1], q[0]]) * 2.3
        a, b = p - nrm, p + nrm
        rows.append((bm.verts.new((a[0], a[1], ground_at(a[0], a[1]) + 0.25)), bm.verts.new((b[0], b[1], ground_at(b[0], b[1]) + 0.25))))
    for i in range(len(rows) - 1):
        bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
    me = bpy.data.meshes.new("path"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("path", me); coll.objects.link(o)
    me.materials.append(LC.varied("pathstone", [(0.27, 0.26, 0.23), (0.33, 0.31, 0.28), (0.24, 0.23, 0.20)], scale=0.6, rough=0.9, bump=0.3, bump_scale=0.5))


def citadelle():
    """local frame: the prow toward -y (north-north-east, along the ridge), the levelled summit at z = 0 (raised to FORT_Z when
    placed). After plans and photographs, in its great masses (at 3 km a wall's stones are far under a point): the prow, its
    point sharp, its faces rising about 40 m over the rock with three rows of gun ports; the enclosure behind it along the
    crest, its long walls with two rows; two rounded bastions at the far end; the block of the quarters, roofless, standing a
    little higher in the middle. All in grey-brown rubble stone, weathered dark"""
    m = BP.Mesh("citadelle")
    deep = -26.0                                                                          # the walls go down the summit's sides
    # 18 December, second test: the prow sharper (about 60 degrees at its point, it was 76) and taller than the walls behind
    # it, so that it reads as the ship's bow it is known by, not as the corner of a block
    prow = [(0.0, -72.0), (18.0, -42.0), (31.0, -10.0), (34.0, 6.0), (-34.0, 6.0), (-31.0, -10.0), (-18.0, -42.0)]
    m.add(BP.prism(prow, deep, 44.0, taper=2.2), STONE)
    foot = [(0.0, -84.0), (26.0, -46.0), (41.0, -10.0), (42.0, 8.0), (-42.0, 8.0), (-41.0, -10.0), (-26.0, -46.0)]
    m.add(BP.prism(foot, deep - 8.0, 5.0, taper=9.0), STONE)                             # its sloping foot on the rock
    rim(m, inset(prow, 2.2, 1.0), 44.0, 1.4, 1.1, STONE)
    if CLOSE:
        merlons(m, inset(prow, 2.2, 1.0), 45.4)
    if CLOSE:
        ports(m, prow, deep, 44.0, 2.2, [0, 1, 5, 6], 9.0, 5, 6.6, 4.4, size=(1.3, 1.7))
    else:
        ports(m, prow, deep, 44.0, 2.2, [0, 1, 5, 6], 15.0, 3, 8.5, 6.0)
    body = [(-36.0, 0.0), (-41.0, 34.0), (-39.0, 70.0), (-30.0, 92.0), (28.0, 92.0), (38.0, 70.0), (41.0, 34.0), (36.0, 0.0)]
    m.add(BP.prism(body, deep, 32.0, taper=1.6), STONE)
    rim(m, inset(body, 1.6, 1.0), 32.0, 1.3, 1.0, STONE)
    if CLOSE:
        merlons(m, inset(body, 1.6, 1.0), 33.3)
    ports(m, body, deep, 32.0, 1.6, [0, 1, 5, 6], 15.0 if not CLOSE else 10.0, 2 if not CLOSE else 3, 8.0 if not CLOSE else 6.8, 7.0 if not CLOSE else 5.0)
    for sgn in (-1, 1):                                                                   # the rounded bastions at the far end
        m.add(BP.cylinder(sgn * 28.0, 94.0, deep, 15.0, 30.0 - deep, seg=28, r_top=13.6), STONE)
        m.add(BP.cylinder(sgn * 28.0, 94.0, 30.0, 13.8, 1.3, seg=28), STONE)
    q = [(-21.0, 16.0), (9.0, 16.0), (9.0, 56.0), (-21.0, 56.0)]                         # the quarters, roofless
    m.add(BP.prism(q, 0.0, 38.0, taper=0.0), STONE)
    rim(m, q, 38.0, 1.2, 0.9, STONE)
    ports(m, q, 0.0, 38.0, 0.0, [0, 1, 2, 3], 22.0, 3, 5.0, 5.0, size=(1.5, 2.2))
    m.done(coll, loc=(FORT[0], FORT[1], FORT_Z), rot=FYAW)
    # a lower wall running down the ridge from the prow's left side, its top about 7 m over the ground
    w = BP.Mesh("lowerwall"); c, s_ = math.cos(FYAW), math.sin(FYAW)
    pts = [(-30.0, -14.0), (-52.0, -44.0), (-64.0, -82.0), (-70.0, -122.0)]
    for (ax, ay), (bx_, by) in zip(pts[:-1], pts[1:]):
        L = math.hypot(bx_ - ax, by - ay); k = int(L / 5) + 1
        for j in range(k):
            t = (j + 0.5) / k; lx, ly = ax + (bx_ - ax) * t, ay + (by - ay) * t
            wx, wy = FORT[0] + lx * c - ly * s_, FORT[1] + lx * s_ + ly * c
            w.add(BP.box(wx, wy, ground_at(wx, wy) - 4.0, L / k + 0.6, 1.8, 11.0, yaw=math.atan2(by - ay, bx_ - ax) + FYAW), STONE)
    w.done(coll)


def sans_souci():
    m = BP.Mesh("sanssouci"); z0 = SS_Z
    m.add(BP.box(0.0, -22.0, z0 - 9.0, 96.0, 14.0, 9.0), PLASTER)                     # the terrace's front wall
    for s in (-1, 1):                                                                   # the double stair, rising to the middle
        for i in range(10):
            m.add(BP.box(s * (30.0 - i * 2.4), -30.5, z0 - 9.0, 2.4, 3.2, 0.9 * (i + 1)), PLASTER)
    m.add(BP.box(0.0, -29.4, z0 - 9.0, 7.0, 0.5, 6.0), DARK)                           # the arch under the landing
    segs = 16
    for i in range(segs):                                                               # the front, broken at the top
        x0_, x1_ = -32.0 + 64.0 * i / segs, -32.0 + 64.0 * (i + 1) / segs
        h = 16.5 - (rnd.random() * 6.0 if rnd.random() < 0.55 else rnd.random() * 1.5)
        m.add(BP.box((x0_ + x1_) / 2, 0.0, z0, x1_ - x0_ + 0.05, 1.6, h), PLASTER)
    for (ax, ay), (bx_, by) in [((32.0, 0.0), (32.0, 22.0)), ((32.0, 22.0), (-32.0, 22.0)), ((-32.0, 22.0), (-32.0, 0.0))]:
        L = math.hypot(bx_ - ax, by - ay); n = max(2, int(L / 6))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            px0, py0 = ax + (bx_ - ax) * t0, ay + (by - ay) * t0; px1, py1 = ax + (bx_ - ax) * t1, ay + (by - ay) * t1
            h = 15.0 - rnd.random() * 7.0
            m.add(BP.box((px0 + px1) / 2, (py0 + py1) / 2, z0, L / n + 0.05, 1.6, h, yaw=math.atan2(py1 - py0, px1 - px0)), PLASTER)
    for k in range(-3, 4):                                                              # the arches of the ground floor
        m.add(BP.box(k * 8.0, -0.85, z0 + 0.3, 3.8, 0.2, 6.2), DARK)
    m.add(BP.windows_on((-30.0, -0.8), (30.0, -0.8), z0 + 8.5, z0 + 12.5, 10, 1, 2.0, 3.0, depth=0.1), DARK)
    for s in (-1, 1):                                                                   # the end pavilions, taller, broken
        m.add(BP.box(s * 37.0, 6.0, z0, 11.0, 15.0, 20.0 - rnd.random() * 2.5), PLASTER)
        m.add(BP.windows_on((s * 37.0 - 4.0, -1.55), (s * 37.0 + 4.0, -1.55), z0 + 2.0, z0 + 17.0, 2, 3, 1.6, 2.6, depth=0.1), DARK)
    m.done(coll, loc=(SS[0], SS[1], 0.0), rot=SS_YAW)
    # the royal chapel: nave and domed drum, west of the palace
    cx, cy = SS[0] - 120.0, SS[1] - 20.0; gz = ground_at(cx, cy)
    c = BP.Mesh("chapel")
    c.add(BP.box(0, 6.0, gz - 1.0, 15.0, 24.0, 13.0), WHITE)
    c.add(BP.gable_roof(0, 6.0, gz + 12.0, 24.0, 15.0, 4.5, yaw=math.radians(90)), LEAD)
    c.add(BP.box(0, -7.5, gz - 1.0, 17.0, 3.0, 16.0), WHITE)                          # the front
    c.add(BP.cylinder(0, 6.0, gz + 16.0, 7.0, 4.0, seg=24), WHITE)                      # the drum over the crossing
    c.add(BP.dome(0, 6.0, gz + 20.0, 7.0, rise=1.1), LEAD)
    c.add(BP.cylinder(0, 6.0, gz + 27.6, 1.2, 2.6, seg=10), WHITE)
    c.done(coll, loc=(cx, cy, 0.0), rot=SS_YAW)


# ------------------------------------------------------------------ Milot, the fishing village, boats and fires
WALLS = [LC.principled("w%d" % i, c, rough=0.9) for i, c in enumerate([(0.52, 0.64, 0.66), (0.74, 0.5, 0.48), (0.76, 0.66, 0.4),
                                                                        (0.5, 0.62, 0.44), (0.76, 0.74, 0.68), (0.64, 0.55, 0.44),
                                                                        (0.42, 0.56, 0.68)])]
ROOFS = [LC.varied("tin", [(0.44, 0.44, 0.43), (0.36, 0.36, 0.36)], scale=0.1, rough=0.45, spec=0.6),
         LC.varied("rust", [(0.38, 0.21, 0.12), (0.30, 0.17, 0.11)], scale=0.1, rough=0.7), TILE]
THATCH = LC.varied("thatch", [(0.30, 0.25, 0.16), (0.36, 0.30, 0.2)], scale=0.05, rough=0.95, bump=0.4, bump_scale=0.2)


def house(x, y, lit, yaw, big=1.0, thatch=False):
    z = ground_at(x, y); m = BP.Mesh("house")
    sx, sy, sz = rnd.uniform(5, 8.5) * big, rnd.uniform(4, 6) * big, rnd.uniform(2.8, 3.4)
    m.add(BP.box(0, 0, z - 1.2, sx, sy, sz + 1.2), rnd.choice(WALLS))
    roof = THATCH if thatch else rnd.choice(ROOFS)
    if rnd.random() < 0.5:
        m.add(BP.hip_roof(0, 0, z + sz, sx, sy, 1.7, over=0.5), roof)
    else:
        m.add(BP.gable_roof(0, 0, z + sz, sx, sy, 1.8, over=0.5), roof)
    m.add(BP.box(-sx * 0.15, -sy / 2 - 0.04, z, 0.95, 0.1, 2.1), DARK)                  # the door
    m.add(BP.windows_on((sx * 0.05, -sy / 2 - 0.06), (sx / 2 - 0.4, -sy / 2 - 0.06), z + 0.9, z + 2.3, 1, 1, 0.9, 1.1, depth=0.08),
          WARM if lit else DARK)
    m.add(BP.windows_on((-sx / 2 + 0.4, -sy / 2 - 0.06), (-sx * 0.3, -sy / 2 - 0.06), z + 0.9, z + 2.3, 1, 1, 0.9, 1.1, depth=0.08),
          WARM if (lit and rnd.random() < 0.5) else DARK)
    m.done(coll, loc=(x, y, 0.0), rot=yaw)


taken = [(SS[0], SS[1]), (SS[0] - 120, SS[1] - 20)]


def free(x, y, r):
    return all((x - a) ** 2 + (y - b) ** 2 > r * r for a, b in taken)


def spot(dmin, dmax, xr, yr, tries=6000):
    """a point of the near land between dmin and dmax metres from the water, inside the view"""
    for _ in range(tries):
        x = rnd.uniform(*xr); y = rnd.uniform(*yr)
        d = float(T.shore_dist(np.array([x]), np.array([y]))[0])
        if dmin <= d <= dmax and abs(x) < 0.82 * y:
            return x, y
    return None


n = k = 0
while n < 70 and k < 20000 and not CLOSE:                                                             # Milot, around the palace
    k += 1
    x = rnd.gauss(SS[0] + 150, 480); y = rnd.gauss(SS[1] + 120, 240)
    z, d, pr, sd = [float(v[0]) for v in height(np.array([x]), np.array([y]))]
    if z > 170 or d < 45 or sd < 1.9 or not free(x, y, 18) or abs(x) > 0.82 * y:
        continue
    taken.append((x, y)); house(x, y, rnd.random() < 0.5, rnd.uniform(-0.5, 0.5)); n += 1
VX = (500.0, 1500.0)                                                                    # the fishing village, on the right
VY = (T.BAY - 600.0, T.BAY + 900.0)
n = 0
while n < 26 and not CLOSE:
    p = spot(60, 170, VX, VY)
    if p is None:
        break
    if not free(p[0], p[1], 13):
        continue
    taken.append(p); house(p[0], p[1], rnd.random() < 0.6, rnd.uniform(-0.35, 0.35), big=0.9, thatch=rnd.random() < 0.3); n += 1

BOAT = [LC.principled("b%d" % i, c, rough=0.55) for i, c in enumerate([(0.1, 0.38, 0.45), (0.62, 0.14, 0.1), (0.78, 0.76, 0.7),
                                                                         (0.75, 0.62, 0.12), (0.15, 0.3, 0.6)])]
WOOD = LC.principled("mast", (0.3, 0.25, 0.18), rough=0.8)
SAIL = LC.varied("sail", [(0.68, 0.64, 0.56), (0.58, 0.52, 0.44), (0.5, 0.36, 0.28)], scale=0.08, rough=0.9)


def boat(x, y, z, yaw, mast=False):
    m = BP.Mesh("boat"); L = rnd.uniform(5.0, 7.5); hw = rnd.uniform(0.8, 1.0)
    hull = [(-L / 2, 0), (-L / 2 + 0.9, -hw), (L / 2 - 0.8, -hw), (L / 2, 0), (L / 2 - 0.8, hw), (-L / 2 + 0.9, hw)]
    m.add(BP.prism(hull, 0.0, 0.85, taper=-0.25), rnd.choice(BOAT))
    if mast:
        m.add(BP.cylinder(0.4, 0, 0.8, 0.07, 6.5, seg=6), WOOD)
        sl = bmesh.new(); v = [sl.verts.new(p) for p in ((0.5, 0.0, 1.4), (3.4, 0.0, 1.25), (3.0, 0.0, 5.6), (0.5, 0.0, 4.6))]
        sl.faces.new(v); m.add(sl, SAIL)
    m.done(coll, loc=(x, y, z), rot=yaw)


def facing(x, y):
    """the turn that sets a boat's length along the beach there"""
    e = 6.0; a = float(T.shore_dist(np.array([x + e]), np.array([y]))[0]) - float(T.shore_dist(np.array([x - e]), np.array([y]))[0])
    b = float(T.shore_dist(np.array([x]), np.array([y + e]))[0]) - float(T.shore_dist(np.array([x]), np.array([y - e]))[0])
    return math.atan2(b, a) + math.pi / 2


for i in range(0 if CLOSE else 14):                                                     # drawn up on the sand
    p = spot(5, 16, (VX[0] - 150, VX[1] + 100), VY)
    if p:
        boat(p[0], p[1], ground_at(*p) + 0.05, facing(*p) + rnd.uniform(-0.3, 0.3))
for i in range(0 if CLOSE else 5):                                                      # at anchor
    p = spot(-120, -40, (VX[0] - 100, VX[1]), (VY[0] - 100, VY[1]))
    if p:
        boat(p[0], p[1], -0.25, rnd.uniform(0, math.pi), mast=(i % 2 == 0))

FIRES = []
for i in range(0 if CLOSE else 3):
    x, y = spot(22, 32, VX, VY)
    m = BP.Mesh("fire"); m.add(BP.cone_roof(0, 0, 0, 0.35, 0.9, seg=8), FIRE); m.done(coll, loc=(x, y, ground_at(x, y)))
    ld = bpy.data.lights.new("firelight%d" % i, 'POINT'); ld.energy = 40.0; ld.color = (1.0, 0.5, 0.2); ld.shadow_soft_size = 0.6
    lo = bpy.data.objects.new("firelight%d" % i, ld); coll.objects.link(lo); lo.location = (x, y, ground_at(x, y) + 1.5)
    FIRES.append(lo)

citadelle()
if CLOSE:
    path_up()
else:
    sans_souci()
LC.tick("buildings")

# ------------------------------------------------------------------ light, and the three renders
# the moon (13 December, her words on the first night: "This is really dark and hard to see"): from the left, where the screen
# shows it, a little behind the eye and fairly low, so that the ridges, the crowns and the walls are lit on one side and
# shaded on the other; the sky's blue light fills the shade
MOON_AZ, MOON_EL = float(os.environ.get("MOON_AZ", "255")), float(os.environ.get("MOON_EL", "26"))
MOON_E, AMB = float(os.environ.get("MOON_E", "0.07")), float(os.environ.get("AMB", "1.6"))
MOON = LC.sun_lamp("moon", MOON_AZ, MOON_EL, MOON_E, (0.74, 0.82, 1.0), angle=0.55)
# 18 December: the sun from the left and a little ahead, lower (an afternoon light), so that every ridge, crown and wall has its
# lit side and its shadow; behind the eye at noon (126, 50) the land had no shadows and looked flat
SUN_AZ, SUN_EL = float(os.environ.get("SUN_AZ", "282")), float(os.environ.get("SUN_EL", "30"))
# 18 December, second test: the sun stronger against the sky's light (5.0 to 0.17; it was 4.2 to 0.22), so that a face in
# shade is about a third as bright as one in the sun, as on a clear morning; the walls and ridges stand out in relief
SUN_E, SKY_E = 5.0, 0.17
SUNL = LC.sun_lamp("sun", SUN_AZ, SUN_EL, SUN_E, (1.0, 0.955, 0.88), angle=0.53)


def set_fires(on):
    for lo in FIRES:
        lo.data.energy = 40.0 if on else 0.0
    # the flames themselves only in the lamps' picture (by night their light is laid over the land; by day there is no fire)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith("fire"):
            o.hide_render = not on


def night():
    MOON.data.energy = MOON_E; SUNL.data.energy = 0.0; LC.world_color((0.010, 0.014, 0.028), AMB); LC.lamps(0.0); set_fires(False)


def lamps_on():
    MOON.data.energy = 0.0; SUNL.data.energy = 0.0; LC.world_color((0, 0, 0), 0.0); LC.lamps(1.0); set_fires(True)


def day():
    MOON.data.energy = 0.0; SUNL.data.energy = SUN_E; LC.world_sky(SUN_EL, SUN_AZ, SKY_E); LC.lamps(0.0); set_fires(False)


if os.environ.get("CAMTEST"):
    # a check of the fortress (not for the screen): a perspective view from CAMTEST=x,y,z toward the summit
    from mathutils import Vector
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("test"); cd.lens = float(os.environ.get("CAMLENS", "50")); cd.clip_start = 0.5; cd.clip_end = 60000.0
    co = bpy.data.objects.new("test", cd); coll.objects.link(co); sc.camera = co
    ex, ey, ez = [float(v) for v in os.environ["CAMTEST"].split(",")]
    co.location = (ex, ey, ez)
    co.rotation_euler = Vector((PEAK[0] - ex, PEAK[1] - ey, PEAK_Z + 18 - ez)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 960, 540

if os.environ.get("BORDER"):
    # a check of one part of the band only (not for the screen): BORDER=x0,x1,y0,y1 in the band's pixels, y from the top; the
    # rest of the picture stays empty
    sc = bpy.context.scene; bx0, bx1, by0, by1 = [float(v) for v in os.environ["BORDER"].split(",")]
    sc.render.use_border = True; sc.render.use_crop_to_border = False
    sc.render.border_min_x, sc.render.border_max_x = bx0 / W, bx1 / W
    sc.render.border_min_y, sc.render.border_max_y = 1.0 - by1 / H, 1.0 - by0 / H

if os.environ.get("SAVEBLEND"):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVEBLEND"])
LC.render_all(OUT, "citadelle", night, lamps_on, day, WHICH)
