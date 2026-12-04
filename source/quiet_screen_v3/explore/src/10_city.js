// ---------------------------------------------------------------------------------------------------------------------
// the city: read from its packed form into what the drawing and the walking need

var K_PLASTER = 0, K_MUD = 1, K_STONE = 2, K_ROOF = 3, K_TILES = 4, K_WOOD = 5, K_REED = 6, K_OPENING = 7, K_GILT = 8,
  K_CLOTH = 9, K_GLAZE = 10;
var TILE = 256;            // the city is drawn in squares of this many metres (each left out when out of view)

function City(doc) {
  this.doc = doc;
  var t0 = Date.now();
  var N = doc.near, F = doc.far;
  this.near = { x0: N.x0, y0: N.y0, step: N.step, nx: N.nx, ny: N.ny,
    h: new Float32Array(readTable(N.spec, N.data, { h: [N.ny, N.nx] }).h) };
  this.near.x1 = N.x0 + (N.nx - 1) * N.step;
  this.near.y1 = N.y0 + (N.ny - 1) * N.step;
  this.far = { th0: F.th0, th1: F.th1, nth: F.nth, nr: F.nr, r_in: F.r_in, k: F.k,
    h: new Float32Array(readTable(F.spec, F.data, { h: [F.nr, F.nth] }).h) };
  this.sand = N.sand ? { nx: N.sand.nx, ny: N.sand.ny, a: INF(b64bytes(N.sand.data)) } : null;
  this.sea = doc.sea || 0;
  this.pal = doc.palette;
  this.styles = doc.styles || [];
  this.decodeHouses();
  this.decodeShapes();
  this.decodeTrees();
  this.decodeLamps();
  this.tDecode = Date.now() - t0;
}

// the land's height: from the town's grid where it reaches, else from the fan to the horizon
City.prototype.ground = function (x, y) {
  var n = this.near;
  var gx = (x - n.x0) / n.step, gy = (y - n.y0) / n.step;
  if (gx >= 0 && gy >= 0 && gx <= n.nx - 1 && gy <= n.ny - 1) {
    var i = Math.min(Math.floor(gx), n.nx - 2), j = Math.min(Math.floor(gy), n.ny - 2), fx = gx - i, fy = gy - j, h = n.h, w = n.nx;
    return (h[j * w + i] * (1 - fx) + h[j * w + i + 1] * fx) * (1 - fy) + (h[(j + 1) * w + i] * (1 - fx) + h[(j + 1) * w + i + 1] * fx) * fy;
  }
  return this.groundFar(x, y);
};
City.prototype.groundFar = function (x, y) {
  var f = this.far, r = Math.sqrt(x * x + y * y), th = Math.atan2(x, y);
  var gi = (th - f.th0) / (f.th1 - f.th0) * (f.nth - 1), gj = Math.log(Math.max(r, 1) / f.r_in) / f.k;
  if (gi < 0 || gi > f.nth - 1 || gj < 0 || gj > f.nr - 1) return -40;
  var i = Math.min(Math.floor(gi), f.nth - 2), j = Math.min(Math.floor(gj), f.nr - 2), fx = gi - i, fy = gj - j, h = f.h, w = f.nth;
  return (h[j * w + i] * (1 - fx) + h[j * w + i + 1] * fx) * (1 - fy) + (h[(j + 1) * w + i] * (1 - fx) + h[(j + 1) * w + i + 1] * fx) * fy;
};
City.prototype.inNear = function (x, y, m) {
  var n = this.near;
  m = m || 0;
  return x >= n.x0 + m && x <= n.x1 - m && y >= n.y0 + m && y <= n.y1 - m;
};
City.prototype.sandAt = function (x, y) {
  var s = this.sand, n = this.near;
  if (!s) return 0;
  var i = Math.round((x - n.x0) / (n.step * 4)), j = Math.round((y - n.y0) / (n.step * 4));
  if (i < 0 || j < 0 || i >= s.nx || j >= s.ny) return 0;
  return s.a[j * s.nx + i] / 255;
};

// every block as an instance of a unit block: its middle and foot, turn, size, roof, colours, parapets, windows.
// The flat houses of the towns are each made again here whole: the house, its parapets (one side now and then left
// open, each of its own height), on some a roof room, an awning on posts.
var M_FLAT = 0, M_PLAIN = 1, M_GABLE = 2, M_HIP = 3;
var INST_FLOATS = 12;      // 8 floats, then 16 bytes (as 4 floats' room)

function Instances() {
  this.n = 0;
  this.cap = 1024;
  this.buf = new ArrayBuffer(this.cap * INST_FLOATS * 4);
  this.f = new Float32Array(this.buf);
  this.b = new Uint8Array(this.buf);
}
Instances.prototype.push = function (x, y, z, yaw, w, d, h, rh, wc, wk, rc, rk, par, style, seed, sink, flags) {
  if (this.n === this.cap) {
    this.cap *= 2;
    var nb = new ArrayBuffer(this.cap * INST_FLOATS * 4);
    new Uint8Array(nb).set(this.b);
    this.buf = nb;
    this.f = new Float32Array(nb);
    this.b = new Uint8Array(nb);
  }
  var o = this.n * INST_FLOATS, f = this.f, b = this.b, ob = o * 4 + 32;
  f[o] = x; f[o + 1] = y; f[o + 2] = z; f[o + 3] = yaw;
  f[o + 4] = w; f[o + 5] = d; f[o + 6] = h; f[o + 7] = rh;
  b[ob] = wc[0]; b[ob + 1] = wc[1]; b[ob + 2] = wc[2]; b[ob + 3] = wk;
  b[ob + 4] = rc[0]; b[ob + 5] = rc[1]; b[ob + 6] = rc[2]; b[ob + 7] = rk;
  b[ob + 8] = par[0]; b[ob + 9] = par[1]; b[ob + 10] = par[2]; b[ob + 11] = par[3];
  b[ob + 12] = style; b[ob + 13] = seed; b[ob + 14] = Math.min(255, Math.round(sink * 10)); b[ob + 15] = flags;
  this.n++;
};
Instances.prototype.trim = function () {
  return new Uint8Array(this.buf, 0, this.n * INST_FLOATS * 4);
};

var NOPAR = [0, 0, 0, 0];
City.prototype.decodeHouses = function () {
  var doc = this.doc, pal = this.pal, self = this;
  var tiles = this.tiles = {};
  var near = this.near;
  this.ntx = Math.ceil((near.x1 - near.x0) / TILE);
  this.nty = Math.ceil((near.y1 - near.y0) / TILE);
  this.solids = [];          // footprints for walking: [x, y, cos, sin, half w, half d, z bottom, z top]
  function tileOf(x, y) {
    var tx = clamp(Math.floor((x - near.x0) / TILE), 0, self.ntx - 1), ty = clamp(Math.floor((y - near.y0) / TILE), 0, self.nty - 1);
    var key = ty * self.ntx + tx, t = tiles[key];
    if (!t) {
      t = tiles[key] = { tx: tx, ty: ty, key: key, inst: [new Instances(), new Instances(), new Instances(), new Instances()], shapes: null,
        trees: null, z0: 1e9, z1: -1e9 };
    }
    return t;
  }
  this.tileOf = tileOf;
  function put(mesh, x, y, z, yaw, w, d, h, rh, wc, wk, rc, rk, par, style, seed, sink, flags) {
    var t = tileOf(x, y);
    t.inst[mesh].push(x, y, z, yaw, w, d, h, rh, wc, wk, rc, rk, par, style, seed, sink, flags);
    t.z0 = Math.min(t.z0, z - sink);
    t.z1 = Math.max(t.z1, z + h + rh + 3);
    var c = Math.cos(yaw), s = Math.sin(yaw);
    if (w > 0.25 && d > 0.25 && h > 0.3) self.solids.push([x, y, c, s, w / 2, d / 2, z - sink, z + h + (mesh === M_GABLE || mesh === M_HIP ? rh : 0)]);
  }
  this.put = put;
  var nf = doc.flats.n, F = nf ? readTable(doc.flats.spec, doc.flats.data) : null, i, k;
  var R = Rng(9173 + nf);
  for (i = 0; i < nf; i++) {
    var x = F.x[i], y = F.y[i], z = F.z[i], w = F.w[i], d = F.d[i], h = F.h[i], yaw = F.yaw[i], pp = F.parapet[i];
    var wc = pal[F.wc[i]], rc = pal[F.rc[i]], wk = F.wk[i], rk = F.rk[i], st = F.style[i], seed = Math.floor(R() * 256);
    var par = [0, 0, 0, 0];
    for (k = 0; k < 4; k++) par[k] = (pp > 0 && R() >= 0.12) ? Math.round(pp * (0.55 + 0.75 * R()) * 100) : 0;
    put(M_FLAT, x, y, z, yaw, w, d, h, 0, wc, wk, rc, rk, par, st, seed, 4.0, 0);
    var c = Math.cos(yaw), s = Math.sin(yaw), zt = z + h;
    if (R() < F.kiosk[i]) {
      // a roof room, with its door and a window or two, of the house's colours
      var kw = w * (0.28 + 0.14 * R()), kd = d * (0.28 + 0.14 * R());
      var ox = (R() - 0.5) * (w - kw - 0.8), oy = (R() - 0.5) * (d - kd - 0.8);
      put(M_PLAIN, x + ox * c - oy * s, y + ox * s + oy * c, zt, yaw, kw, kd, 2.3 + 0.5 * R(), 0, wc, wk, rc, rk, NOPAR, st, Math.floor(R() * 256), 0, 0);
    }
    if (R() < F.awning[i]) {
      // an awning of cloth (or reed) on four posts
      var aw = 2.5 + 1.5 * R(), ad = 2.0 + R(), ax = (R() - 0.5) * Math.max(0, w - aw - 1.0), ay = (R() - 0.5) * Math.max(0, d - ad - 1.0);
      var cloth = R() < 0.6, cc = cloth ? AWNINGS[Math.floor(R() * AWNINGS.length)] : [0.36, 0.30, 0.20];
      var ccs = [lin2s(cc[0]), lin2s(cc[1]), lin2s(cc[2])], post = [lin2s(0.16), lin2s(0.11), lin2s(0.07)];
      for (k = 0; k < 4; k++) {
        var px = ax + ((k & 1) ? 1 : -1) * (aw / 2 - 0.1), py = ay + ((k & 2) ? 1 : -1) * (ad / 2 - 0.1);
        put(M_PLAIN, x + px * c - py * s, y + px * s + py * c, zt, yaw, 0.14, 0.14, 2.2, 0, post, K_WOOD, post, K_WOOD, NOPAR, 0, 0, 0, 0);
      }
      put(M_PLAIN, x + ax * c - ay * s, y + ax * s + ay * c, zt + 2.2, yaw, aw, ad, 0.08, 0, ccs, cloth ? K_CLOTH : K_REED, ccs,
        cloth ? K_CLOTH : K_REED, NOPAR, 0, 0, 0, 0);
    }
  }
  var nb = doc.boxes.n, B = nb ? readTable(doc.boxes.spec, doc.boxes.data) : null;
  var MESH = [M_PLAIN, M_GABLE, M_HIP, M_HIP];
  for (i = 0; i < nb; i++) {
    var roof = B.roof[i], mesh = MESH[roof] === undefined ? M_PLAIN : MESH[roof];
    put(mesh, B.x[i], B.y[i], B.z[i], B.yaw[i], B.w[i], B.d[i], B.h[i], B.rh[i], pal[B.wc[i]], B.wk[i], pal[B.rc[i]], B.rk[i], NOPAR,
      B.style[i], Math.floor(R() * 256), B.sink[i], B.floor[i] ? 1 : 0);
  }
  this.nFlats = nf;
  this.nBoxes = nb;
};
var AWNINGS = [[0.42, 0.36, 0.28], [0.36, 0.20, 0.14], [0.30, 0.30, 0.34], [0.45, 0.40, 0.30]];
function lin2s(v) { return Math.round(255 * Math.pow(clamp(v, 0, 1), 1 / 2.2)); }

// the shapes: each face a fan of triangles, flat-shaded, each corner with its place on the surface in metres (along a
// wall and up it, or across a floor), as the render's builder made them
City.prototype.decodeShapes = function () {
  var S = this.doc.shapes;
  this.shapeTris = 0;
  if (!S.n) return;
  var T = readTable(S.spec, S.data), vx = T.vx, vy = T.vy, vz = T.vz, nfc = T.nfc, idx = T.idx, kind = T.kind, col = T.col, lit = T.lit;
  var pal = this.pal, self = this, f, k, p = 0, prev = 0, byTile = {};
  this.upFaces = [];         // the faces one can stand on, and the faces under which there is room (for walking)
  for (f = 0; f < S.n; f++) {
    var m = nfc[f], first = prev + idx[p], ids = [first];
    prev = first;
    for (k = 1; k < m; k++) ids.push(first + idx[p + k]);
    p += m;
    // the face's normal (Newell's), its middle
    var nx = 0, ny = 0, nz = 0, cx = 0, cy = 0, cz = 0;
    for (k = 0; k < m; k++) {
      var a = ids[k], b = ids[(k + 1) % m];
      nx += (vy[a] - vy[b]) * (vz[a] + vz[b]);
      ny += (vz[a] - vz[b]) * (vx[a] + vx[b]);
      nz += (vx[a] - vx[b]) * (vy[a] + vy[b]);
      cx += vx[a]; cy += vy[a]; cz += vz[a];
    }
    var nl = Math.sqrt(nx * nx + ny * ny + nz * nz);
    if (nl < 1e-9) continue;
    nx /= nl; ny /= nl; nz /= nl;
    cx /= m; cy /= m; cz /= m;
    var t = self.tileOf(cx, cy), list = byTile[t.key] || (byTile[t.key] = []);
    list.push([ids, nx, ny, nz, kind[f], pal[col[f]], lit[f]]);
    if (Math.abs(nz) > 0.35 && m >= 3) this.upFaces.push([ids, nz]);
    for (k = 0; k < m; k++) {
      t.z0 = Math.min(t.z0, vz[ids[k]]);
      t.z1 = Math.max(t.z1, vz[ids[k]]);
    }
  }
  this.sv = [vx, vy, vz];
  this.shapeFaces = byTile;
};

// trees, shrubs, cypresses, rocks and palms
City.prototype.decodeTrees = function () {
  var T = this.doc.trees;
  this.trees = [];
  if (!T.n) return;
  var R = readTable(T.spec, T.data), i;
  for (i = 0; i < T.n; i++) {
    var x = R.x[i], y = R.y[i], z = R.z[i], t = this.tileOf(x, y);
    (t.trees || (t.trees = [])).push(i);
    t.z0 = Math.min(t.z0, z);
    t.z1 = Math.max(t.z1, z + R.h[i]);
  }
  this.treeT = R;
  this.treeKinds = T.kinds;
};

// the lamps: each lights what is round it (as far as its strength reaches), and its flame is seen
City.prototype.decodeLamps = function () {
  var L = this.doc.lamps;
  this.lamps = L.n ? readTable(L.spec, L.data) : { x: [], y: [], z: [], p: [], col: [], r: [] };
  this.nLamps = L.n;
  this.lampPal = this.doc.lamp_palette || [[255, 168, 93]];
};
// how far a lamp's light is worth reckoning with (m), by its strength (Blender's watts)
function lampReach(p) { return p > 0 ? Math.min(420, 2.6 * Math.sqrt(p)) : 0; }
