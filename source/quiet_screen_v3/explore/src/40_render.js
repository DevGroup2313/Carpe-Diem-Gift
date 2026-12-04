// ---------------------------------------------------------------------------------------------------------------------
// the drawing: the city made into buffers once, then each picture drawn in three depths (far, middle, near), each with
// its own range of depth, so that the near stones and the far mountains are both drawn sharp

function Renderer(G, city, opts) {
  var gl = this.gl = G.gl;
  this.G = G;
  this.city = city;
  this.opts = opts || {};
  this.inst = G.inst;
  var t0 = Date.now();
  this.progs = {
    box: compile(gl, VS_BOX, FS_BOX, 'blocks'),
    shape: compile(gl, VS_SHAPE, FS_SHAPE, 'shapes'),
    ground: compile(gl, VS_GROUND, FS_GROUND, 'ground'),
    sky: compile(gl, VS_SKY, FS_SKY, 'sky'),
    water: compile(gl, VS_WATER, FS_WATER, 'water'),
    tree: compile(gl, VS_TREE, FS_TREE, 'trees'),
    flame: compile(gl, VS_FLAME, FS_FLAME, 'flames')
  };
  this.tCompile = Date.now() - t0;
  t0 = Date.now();
  this.lampTex = lampTextures(gl, city, G.maxTex);
  this.sty = styleTexture(gl, city.styles);
  this.treeTex = texture(gl, 1, 1, new Uint8Array(4));
  gl.bindTexture(gl.TEXTURE_2D, this.treeTex);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, treeSheet());
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  this.units = [unitBlock(M_FLAT), unitBlock(M_PLAIN), unitBlock(M_GABLE), unitBlock(M_HIP)];
  this.unitBufs = [];
  for (var u = 0; u < 4; u++) {
    var U = this.units[u];
    this.unitBufs.push({ c: buffer(gl, U.c), n: buffer(gl, U.n), idx: buffer(gl, U.idx, gl.ELEMENT_ARRAY_BUFFER), count: U.idx.length });
  }
  this.buildGround();
  this.buildFar();
  this.buildTiles();
  this.buildFlames();
  this.quad = buffer(gl, new Float32Array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1]));
  this.tBuild = Date.now() - t0;
  this.setLook(opts.look || {});
}

Renderer.prototype.setLook = function (look) {
  var d = this.city.doc, sky = d.sky || [0.010, 0.013, 0.030];
  var m = d.moon || [0.8, -0.3, 0.5];
  var ml = Math.sqrt(m[0] * m[0] + m[1] * m[1] + m[2] * m[2]);
  this.moon = [m[0] / ml, m[1] / ml, m[2] / ml];
  var k = look.moon || 0.030;
  this.moonCol = [0.76 * k, 0.82 * k, 1.0 * k];
  this.amb = [sky[0] * 0.9, sky[1] * 0.9, sky[2] * 0.9];
  this.skyLo = [sky[0] * 1.6 + 0.004, sky[1] * 1.6 + 0.005, sky[2] * 1.3 + 0.006];
  this.skyHi = [sky[0] * 0.35, sky[1] * 0.4, sky[2] * 0.6];
  this.fog = [this.skyLo[0] * 0.9, this.skyLo[1] * 0.9, this.skyLo[2] * 0.95];
  this.fogK = 1 / (Math.max(3, d.haze_km || 9) * 1000 * 0.55);
  this.expo = look.expo || 3.2;
  this.lampGain = look.lamps || 0.0045;
  this.winGain = look.windows || 0.55;
};

// the town's ground in squares of 64 steps
Renderer.prototype.buildGround = function () {
  var gl = this.gl, n = this.city.near, h = n.h, nx = n.nx, ny = n.ny, CH = 64, city = this.city;
  this.ground = [];
  for (var j0 = 0; j0 < ny - 1; j0 += CH) for (var i0 = 0; i0 < nx - 1; i0 += CH) {
    var i1 = Math.min(nx - 1, i0 + CH), j1 = Math.min(ny - 1, j0 + CH), w = i1 - i0 + 1, hh = j1 - j0 + 1;
    var buf = new ArrayBuffer(w * hh * 20), F = new Float32Array(buf), B = new Int8Array(buf), U = new Uint8Array(buf);
    var z0 = 1e9, z1 = -1e9, i, j;
    for (j = j0; j <= j1; j++) for (i = i0; i <= i1; i++) {
      var o = ((j - j0) * w + (i - i0)) * 5, z = h[j * nx + i];
      var x = n.x0 + i * n.step, y = n.y0 + j * n.step;
      F[o] = x; F[o + 1] = y; F[o + 2] = z;
      var zl = h[j * nx + Math.max(0, i - 1)], zr = h[j * nx + Math.min(nx - 1, i + 1)];
      var zd = h[Math.max(0, j - 1) * nx + i], zu = h[Math.min(ny - 1, j + 1) * nx + i];
      var gx = (zl - zr) / (2 * n.step), gy = (zd - zu) / (2 * n.step), gl_ = Math.sqrt(gx * gx + gy * gy + 1);
      B[o * 4 + 12] = Math.round(gx / gl_ * 127); B[o * 4 + 13] = Math.round(gy / gl_ * 127); B[o * 4 + 14] = Math.round(1 / gl_ * 127);
      U[o * 4 + 15] = Math.round(city.sandAt(x, y) * 255);
      z0 = Math.min(z0, z); z1 = Math.max(z1, z);
    }
    var idx = new Uint16Array((w - 1) * (hh - 1) * 6), p = 0;
    for (j = 0; j < hh - 1; j++) for (i = 0; i < w - 1; i++) {
      var a = j * w + i;
      idx[p++] = a; idx[p++] = a + 1; idx[p++] = a + w + 1; idx[p++] = a; idx[p++] = a + w + 1; idx[p++] = a + w;
    }
    this.ground.push({ vb: buffer(gl, buf), ib: buffer(gl, idx, gl.ELEMENT_ARRAY_BUFFER), count: idx.length,
      x0: n.x0 + i0 * n.step, x1: n.x0 + i1 * n.step, y0: n.y0 + j0 * n.step, y1: n.y0 + j1 * n.step, z0: z0, z1: z1 });
  }
};

// the land beyond the town, to the horizon, in bands of rows
Renderer.prototype.buildFar = function () {
  var gl = this.gl, f = this.city.far, nth = f.nth, nr = f.nr, h = f.h, k;
  this.farParts = [];
  var rowsPer = Math.floor(65000 / nth) - 1;
  var dth = (f.th1 - f.th0) / (nth - 1);
  for (var r0 = 0; r0 < nr - 1; r0 += rowsPer) {
    var r1 = Math.min(nr - 1, r0 + rowsPer), rows = r1 - r0 + 1;
    var buf = new ArrayBuffer(rows * nth * 20), F = new Float32Array(buf), B = new Int8Array(buf), i, j;
    var z1 = -1e9;
    for (j = r0; j <= r1; j++) {
      var r = f.r_in * Math.exp(j * f.k);
      for (i = 0; i < nth; i++) {
        var th = f.th0 + i * dth, o = ((j - r0) * nth + i) * 5, z = h[j * nth + i];
        F[o] = r * Math.sin(th); F[o + 1] = r * Math.cos(th); F[o + 2] = z;
        // the normal, from the neighbours along the row and across the rows
        var zl = h[j * nth + Math.max(0, i - 1)], zr = h[j * nth + Math.min(nth - 1, i + 1)];
        var zd = h[Math.max(0, j - 1) * nth + i], zu = h[Math.min(nr - 1, j + 1) * nth + i];
        var dt = r * dth * 2, dr = r * (Math.exp(f.k) - Math.exp(-f.k));
        var gt = (zr - zl) / dt, gr = (zu - zd) / dr;
        var tx = Math.cos(th), ty = -Math.sin(th), rx = Math.sin(th), ry = Math.cos(th);
        var nx_ = -(gt * tx + gr * rx), ny_ = -(gt * ty + gr * ry), l = Math.sqrt(nx_ * nx_ + ny_ * ny_ + 1);
        B[o * 4 + 12] = Math.round(nx_ / l * 127); B[o * 4 + 13] = Math.round(ny_ / l * 127); B[o * 4 + 14] = Math.round(1 / l * 127);
        z1 = Math.max(z1, z);
      }
    }
    var idx = [];
    for (j = 0; j < rows - 1; j++) for (i = 0; i < nth - 1; i++) {
      var a = j * nth + i;
      var qa = (r0 + j) * nth + i;
      // leave out the cells under water and those well within the town's own ground
      if (Math.max(h[qa], h[qa + 1], h[qa + nth], h[qa + nth + 1]) < this.city.sea - 1.5) continue;
      idx.push(a, a + nth + 1, a + 1, a, a + nth, a + nth + 1);
    }
    if (!idx.length) continue;
    this.farParts.push({ vb: buffer(gl, buf), ib: buffer(gl, new Uint16Array(idx), gl.ELEMENT_ARRAY_BUFFER), count: idx.length, z1: z1,
      r0: f.r_in * Math.exp(r0 * f.k), r1: f.r_in * Math.exp(r1 * f.k) });
  }
  k = 0;
};

// each square of the town: its blocks (by unit), its shapes' faces, its trees
Renderer.prototype.buildTiles = function () {
  var gl = this.gl, city = this.city, self = this, key;
  this.tiles = [];
  var vx = city.sv ? city.sv[0] : null, vy = city.sv ? city.sv[1] : null, vz = city.sv ? city.sv[2] : null;
  for (key in city.tiles) {
    var t = city.tiles[key], T = { x0: city.near.x0 + t.tx * TILE, y0: city.near.y0 + t.ty * TILE, z0: t.z0, z1: t.z1, blocks: [], shapes: [],
      trees: null };
    T.x1 = T.x0 + TILE; T.y1 = T.y0 + TILE;
    // things outside the town's ground were put in its edge squares: widen those to hold them
    T.x0 -= 60; T.y0 -= 60; T.x1 += 60; T.y1 += 60;
    for (var m = 0; m < 4; m++) {
      var I = t.inst[m];
      if (!I.n) continue;
      var data = I.trim();
      if (this.inst) T.blocks.push({ m: m, buf: buffer(gl, data), n: I.n });
      else T.blocks.push(this.expandBlocks(m, data, I.n));
      for (var q = 0; q < I.n; q++) {
        var x = I.f[q * INST_FLOATS], y = I.f[q * INST_FLOATS + 1];
        T.x0 = Math.min(T.x0, x - 30); T.x1 = Math.max(T.x1, x + 30); T.y0 = Math.min(T.y0, y - 30); T.y1 = Math.max(T.y1, y + 30);
      }
    }
    var faces = city.shapeFaces && city.shapeFaces[key];
    if (faces) T.shapes = this.buildShapes(faces, vx, vy, vz, T);
    if (t.trees) T.trees = this.buildTrees(t.trees, T);
    if (T.z0 > T.z1) { T.z0 = 0; T.z1 = 50; }
    this.tiles.push(T);
  }
  self.nTiles = this.tiles.length;
};

// without instancing (a rare chip): each block's corners written out whole, with its own measures at every corner
Renderer.prototype.expandBlocks = function (m, data, n) {
  var gl = this.gl, U = this.units[m], nv = U.nv, per = Math.floor(65000 / nv), parts = [];
  for (var s = 0; s < n; s += per) {
    var cnt = Math.min(per, n - s), buf = new ArrayBuffer(cnt * nv * 80), F = new Float32Array(buf), B8 = new Uint8Array(buf);
    var idx = new Uint16Array(cnt * U.idx.length);
    for (var q = 0; q < cnt; q++) {
      for (var v = 0; v < nv; v++) {
        var o = (q * nv + v) * 20;
        F.set(U.c.subarray(v * 4, v * 4 + 4), o);
        F.set(U.n.subarray(v * 4, v * 4 + 4), o + 4);
        B8.set(data.subarray((s + q) * 48, (s + q) * 48 + 48), (o + 8) * 4);
      }
      for (var k = 0; k < U.idx.length; k++) idx[q * U.idx.length + k] = U.idx[k] + q * nv;
    }
    parts.push({ vb: buffer(gl, buf), ib: buffer(gl, idx, gl.ELEMENT_ARRAY_BUFFER), count: idx.length });
  }
  return { m: m, parts: parts, n: n };
};

Renderer.prototype.buildShapes = function (faces, vx, vy, vz, T) {
  var gl = this.gl, out = [], verts = [], idx = [], nv = 0;
  function flush() {
    if (!nv) return;
    var buf = new ArrayBuffer(nv * 32), F = new Float32Array(buf), B = new Int8Array(buf), U = new Uint8Array(buf), k;
    for (k = 0; k < nv; k++) {
      var v = verts[k], o = k * 8;
      F[o] = v[0]; F[o + 1] = v[1]; F[o + 2] = v[2];
      B[o * 4 + 12] = v[3]; B[o * 4 + 13] = v[4]; B[o * 4 + 14] = v[5]; U[o * 4 + 15] = v[6];
      U[o * 4 + 16] = v[7]; U[o * 4 + 17] = v[8]; U[o * 4 + 18] = v[9]; U[o * 4 + 19] = v[10];
      F[o + 5] = v[11]; F[o + 6] = v[12];
    }
    out.push({ vb: buffer(gl, buf), ib: buffer(gl, new Uint16Array(idx), gl.ELEMENT_ARRAY_BUFFER), count: idx.length });
    verts = []; idx = []; nv = 0;
  }
  for (var f = 0; f < faces.length; f++) {
    var F_ = faces[f], ids = F_[0], nx = F_[1], ny = F_[2], nz = F_[3], kind = F_[4], col = F_[5], lit = F_[6], m = ids.length, k;
    if (nv + m > 65000) flush();
    // the face's own frame for its surface: a wall (u along it, v up), else a floor or a slope (x, y)
    var hz = Math.sqrt(nx * nx + ny * ny), steep = Math.abs(nz) < 0.7, tx = hz > 1e-6 ? -ny / hz : 1, ty = hz > 1e-6 ? nx / hz : 0;
    var litB = lit < 0 ? 0 : clamp(Math.round(lit * 100), 0, 255);
    for (k = 0; k < m; k++) {
      var i = ids[k], x = vx[i], y = vy[i], z = vz[i];
      verts.push([x, y, z, Math.round(nx * 127), Math.round(ny * 127), Math.round(nz * 127), litB, col[0], col[1], col[2], kind,
        steep ? x * tx + y * ty : x, steep ? z : y]);
      T.x0 = Math.min(T.x0, x); T.x1 = Math.max(T.x1, x); T.y0 = Math.min(T.y0, y); T.y1 = Math.max(T.y1, y);
    }
    for (k = 1; k < m - 1; k++) idx.push(nv, nv + k, nv + k + 1);
    nv += m;
  }
  flush();
  return out;
};

Renderer.prototype.buildTrees = function (list, T) {
  var gl = this.gl, R = this.city.treeT, n = list.length, S = TREE_SHEET;
  var data = new Float32Array(n * 8), k;
  var CELL = [S.cw / (S.cols * S.cw), S.ch / (S.rows * S.ch)];
  var kinds = this.city.treeKinds;
  for (k = 0; k < n; k++) {
    var i = list[k], kind = R.kind[i], name = kinds[kind] || 'tree1', o = k * 8;
    var sq = R.sq[i] || 1, wide = name === 'palm' ? 0.55 : (name === 'fir' ? (sq < 0.5 ? 0.20 : 0.42) : (name === 'boulder' ? 1.2 : 0.85));
    var col = kind % S.cols, row = Math.floor(kind / S.cols);
    data[o] = R.x[i]; data[o + 1] = R.y[i]; data[o + 2] = R.z[i];
    data[o + 3] = name === 'boulder' ? R.h[i] * 1.0 : R.h[i];
    data[o + 4] = wide * (name === 'fir' ? 1 : Math.min(1.5, sq));
    data[o + 5] = hash1(i * 3.7) * Math.PI;
    data[o + 6] = col * CELL[0]; data[o + 7] = row * CELL[1];
    T.x0 = Math.min(T.x0, R.x[i] - 10); T.x1 = Math.max(T.x1, R.x[i] + 10);
    T.y0 = Math.min(T.y0, R.y[i] - 10); T.y1 = Math.max(T.y1, R.y[i] + 10);
  }
  if (!this.cardBuf) {
    // two cards crossed: corners (across, up, which card)
    this.cardBuf = buffer(gl, new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0,
      -0.5, 0, 1, 0.5, 0, 1, 0.5, 1, 1, -0.5, 0, 1, 0.5, 1, 1, -0.5, 1, 1]));
    this.cell = CELL;
  }
  if (this.inst) return { buf: buffer(gl, data), n: n };
  // without instancing: each card's corners written out
  var ex = new Float32Array(n * 12 * 11), c = [-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0, -0.5, 0, 1, 0.5, 0, 1, 0.5, 1, 1, -0.5, 0, 1, 0.5, 1, 1, -0.5, 1, 1];
  for (k = 0; k < n; k++) for (var v = 0; v < 12; v++) {
    var o2 = (k * 12 + v) * 11;
    ex[o2] = c[v * 3]; ex[o2 + 1] = c[v * 3 + 1]; ex[o2 + 2] = c[v * 3 + 2];
    for (var q = 0; q < 8; q++) ex[o2 + 3 + q] = data[k * 8 + q];
  }
  return { ex: buffer(gl, ex), n: n };
};

Renderer.prototype.buildFlames = function () {
  var gl = this.gl, L = this.city.lamps, n = this.city.nLamps, pal = this.city.lampPal, i;
  var buf = new ArrayBuffer(Math.max(1, n) * 20), F = new Float32Array(buf), U = new Uint8Array(buf);
  for (i = 0; i < n; i++) {
    var o = i * 5, c = pal[L.col[i]] || [255, 168, 93], r = L.r[i];
    F[o] = L.x[i]; F[o + 1] = L.y[i]; F[o + 2] = L.z[i];
    F[o + 3] = r > 0 ? Math.max(0.35, r * 2.4) : 0;
    U[o * 4 + 16] = c[0]; U[o * 4 + 17] = c[1]; U[o * 4 + 18] = c[2]; U[o * 4 + 19] = Math.floor(hash1(i) * 255);
  }
  this.nFlames = n;
  if (this.inst) {
    this.flameBuf = buffer(gl, buf);
    this.flameQuad = buffer(gl, new Float32Array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1]));
  } else {
    var ex = new ArrayBuffer(Math.max(1, n) * 6 * 28), EF = new Float32Array(ex), EU = new Uint8Array(ex), q = [-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1];
    for (i = 0; i < n; i++) for (var v = 0; v < 6; v++) {
      var o2 = (i * 6 + v) * 7;
      EF[o2] = q[v * 2]; EF[o2 + 1] = q[v * 2 + 1];
      EF[o2 + 2] = F[i * 5]; EF[o2 + 3] = F[i * 5 + 1]; EF[o2 + 4] = F[i * 5 + 2]; EF[o2 + 5] = F[i * 5 + 3];
      EU.set(U.subarray(i * 20 + 16, i * 20 + 20), o2 * 4 + 24);
    }
    this.flameEx = buffer(gl, ex);
  }
};

// ----- a picture -----
Renderer.prototype.common = function (P) {
  var gl = this.gl, c = this.cam, LT = this.lampTex;
  gl.uniform3f(P.u.u_cam, c.x, c.y, c.z);
  if (P.u.u_moon) gl.uniform3fv(P.u.u_moon, this.moon);
  if (P.u.u_moonCol) gl.uniform3fv(P.u.u_moonCol, this.moonCol);
  if (P.u.u_amb) gl.uniform3fv(P.u.u_amb, this.amb);
  if (P.u.u_fog) gl.uniform3fv(P.u.u_fog, this.fog);
  if (P.u.u_fogK) gl.uniform3f(P.u.u_fogK, this.fogK, 0.92, this.city.sea);
  if (P.u.u_expo) gl.uniform1f(P.u.u_expo, this.expo);
  if (P.u.u_cells) {
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, LT.cells); gl.uniform1i(P.u.u_cells, 0);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, LT.lamps); gl.uniform1i(P.u.u_lamps, 1);
    gl.uniform4fv(P.u.u_cg, LT.cg);
    gl.uniform4fv(P.u.u_ct, LT.ct);
    gl.uniform4fv(P.u.u_lb, LT.lb);
    gl.uniform4f(P.u.u_cn, LT.ncy, this.lampGain, this.winGain, 0);
  }
  if (P.u.u_skyLo) { gl.uniform3fv(P.u.u_skyLo, this.skyLo); gl.uniform3fv(P.u.u_skyHi, this.skyHi); }
};

Renderer.prototype.attrib = function (P, name, buf, size, type, norm, stride, off, div) {
  var gl = this.gl, loc = P.a[name];
  if (loc === undefined || loc < 0) return;
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, size, type, norm, stride, off);
  if (this.inst) this.inst.vertexAttribDivisorANGLE(loc, div || 0);
  this.used.push(loc);
};
Renderer.prototype.release = function () {
  var gl = this.gl;
  for (var i = 0; i < this.used.length; i++) {
    gl.disableVertexAttribArray(this.used[i]);
    if (this.inst) this.inst.vertexAttribDivisorANGLE(this.used[i], 0);
  }
  this.used = [];
};

Renderer.prototype.frame = function (cam, W, H) {
  var gl = this.gl;
  this.cam = cam;
  this.used = [];
  this.stats = { tiles: 0, blocks: 0, draws: 0 };
  gl.viewport(0, 0, W, H);
  gl.clearColor(this.fog[0], this.fog[1], this.fog[2], 1);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  var aspect = W / H, fov = cam.fov || 1.0;
  var rot = viewRot(cam.yaw, cam.pitch);
  var high = Math.max(0, cam.z - this.city.ground(cam.x, cam.y));
  // the sky
  var pSky = perspective(fov, aspect, 1, 10);
  var vpSky = mul4(pSky, rot);
  this.drawSky(invert4(vpSky));
  // far, middle, near
  var nearNear = cam.glide ? 0.5 : 0.12;
  var passes = [[40, 240000, 'far'], [150, 18000 + high * 4, 'mid'], [nearNear, 160, 'near']];
  for (var p = 0; p < passes.length; p++) {
    var pr = perspective(fov, aspect, passes[p][0], passes[p][1]), vp = mul4(pr, rot);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    gl.enable(gl.CULL_FACE);
    gl.cullFace(gl.BACK);
    var planes = frustumPlanes(vp);
    if (passes[p][2] === 'far') {
      this.drawWater(vp, passes[p][1] * 0.9);
      this.drawFar(vp, planes);
    } else {
      this.drawWater(vp, passes[p][1] * 1.2);
      this.drawGround(vp, planes, passes[p][0], passes[p][1]);
      this.drawTiles(vp, planes, passes[p][0], passes[p][1]);
      this.drawFlames(vp, false);
    }
  }
  // the flames' likenesses in the water: drawn over everything near, faint, and only below the horizon
  gl.clear(gl.DEPTH_BUFFER_BIT);
  this.drawFlames(mul4(perspective(fov, aspect, 0.1, 1e6), rot), true);
  gl.disable(gl.BLEND);
  gl.depthMask(true);
};

function invert4(m) {
  var inv = new Float32Array(16), i;
  inv[0] = m[5] * m[10] * m[15] - m[5] * m[11] * m[14] - m[9] * m[6] * m[15] + m[9] * m[7] * m[14] + m[13] * m[6] * m[11] - m[13] * m[7] * m[10];
  inv[4] = -m[4] * m[10] * m[15] + m[4] * m[11] * m[14] + m[8] * m[6] * m[15] - m[8] * m[7] * m[14] - m[12] * m[6] * m[11] + m[12] * m[7] * m[10];
  inv[8] = m[4] * m[9] * m[15] - m[4] * m[11] * m[13] - m[8] * m[5] * m[15] + m[8] * m[7] * m[13] + m[12] * m[5] * m[11] - m[12] * m[7] * m[9];
  inv[12] = -m[4] * m[9] * m[14] + m[4] * m[10] * m[13] + m[8] * m[5] * m[14] - m[8] * m[6] * m[13] - m[12] * m[5] * m[10] + m[12] * m[6] * m[9];
  inv[1] = -m[1] * m[10] * m[15] + m[1] * m[11] * m[14] + m[9] * m[2] * m[15] - m[9] * m[3] * m[14] - m[13] * m[2] * m[11] + m[13] * m[3] * m[10];
  inv[5] = m[0] * m[10] * m[15] - m[0] * m[11] * m[14] - m[8] * m[2] * m[15] + m[8] * m[3] * m[14] + m[12] * m[2] * m[11] - m[12] * m[3] * m[10];
  inv[9] = -m[0] * m[9] * m[15] + m[0] * m[11] * m[13] + m[8] * m[1] * m[15] - m[8] * m[3] * m[13] - m[12] * m[1] * m[11] + m[12] * m[3] * m[9];
  inv[13] = m[0] * m[9] * m[14] - m[0] * m[10] * m[13] - m[8] * m[1] * m[14] + m[8] * m[2] * m[13] + m[12] * m[1] * m[10] - m[12] * m[2] * m[9];
  inv[2] = m[1] * m[6] * m[15] - m[1] * m[7] * m[14] - m[5] * m[2] * m[15] + m[5] * m[3] * m[14] + m[13] * m[2] * m[7] - m[13] * m[3] * m[6];
  inv[6] = -m[0] * m[6] * m[15] + m[0] * m[7] * m[14] + m[4] * m[2] * m[15] - m[4] * m[3] * m[14] - m[12] * m[2] * m[7] + m[12] * m[3] * m[6];
  inv[10] = m[0] * m[5] * m[15] - m[0] * m[7] * m[13] - m[4] * m[1] * m[15] + m[4] * m[3] * m[13] + m[12] * m[1] * m[7] - m[12] * m[3] * m[5];
  inv[14] = -m[0] * m[5] * m[14] + m[0] * m[6] * m[13] + m[4] * m[1] * m[14] - m[4] * m[2] * m[13] - m[12] * m[1] * m[6] + m[12] * m[2] * m[5];
  inv[3] = -m[1] * m[6] * m[11] + m[1] * m[7] * m[10] + m[5] * m[2] * m[11] - m[5] * m[3] * m[10] - m[9] * m[2] * m[7] + m[9] * m[3] * m[6];
  inv[7] = m[0] * m[6] * m[11] - m[0] * m[7] * m[10] - m[4] * m[2] * m[11] + m[4] * m[3] * m[10] + m[8] * m[2] * m[7] - m[8] * m[3] * m[6];
  inv[11] = -m[0] * m[5] * m[11] + m[0] * m[7] * m[9] + m[4] * m[1] * m[11] - m[4] * m[3] * m[9] - m[8] * m[1] * m[7] + m[8] * m[3] * m[5];
  inv[15] = m[0] * m[5] * m[10] - m[0] * m[6] * m[9] - m[4] * m[1] * m[10] + m[4] * m[2] * m[9] + m[8] * m[1] * m[6] - m[8] * m[2] * m[5];
  var det = m[0] * inv[0] + m[1] * inv[4] + m[2] * inv[8] + m[3] * inv[12];
  det = det ? 1 / det : 0;
  for (i = 0; i < 16; i++) inv[i] *= det;
  return inv;
}

Renderer.prototype.drawSky = function (ivp) {
  var gl = this.gl, P = this.progs.sky;
  gl.disable(gl.DEPTH_TEST);
  gl.disable(gl.CULL_FACE);
  gl.useProgram(P.p);
  this.common(P);
  gl.uniformMatrix4fv(P.u.u_ivp, false, ivp);
  this.attrib(P, 'a_p', this.quad, 2, gl.FLOAT, false, 0, 0);
  gl.drawArrays(gl.TRIANGLES, 0, 6);
  this.release();
};

Renderer.prototype.drawWater = function (vp, size) {
  var gl = this.gl, P = this.progs.water;
  gl.disable(gl.CULL_FACE);
  gl.useProgram(P.p);
  this.common(P);
  gl.uniformMatrix4fv(P.u.u_vp, false, vp);
  gl.uniform1f(P.u.u_sea, this.city.sea);
  gl.uniform1f(P.u.u_size, size);
  this.attrib(P, 'a_p', this.quad, 2, gl.FLOAT, false, 0, 0);
  gl.drawArrays(gl.TRIANGLES, 0, 6);
  this.release();
  gl.enable(gl.CULL_FACE);
};

Renderer.prototype.groundUniforms = function (P) {
  var gl = this.gl, g = this.city.doc.grounds || {}, names = Object.keys(g), land = g.land || g[names[0]] || {}, far = null, i;
  for (i = 0; i < names.length; i++) if (names[i] !== 'land') { far = g[names[i]]; break; }
  far = far || land;
  function col(c, d) { return c || d; }
  gl.uniform3fv(P.u.u_soil, col(land.soil, [0.12, 0.10, 0.08]));
  gl.uniform3fv(P.u.u_sand, col(land.sand, [0.30, 0.27, 0.21]));
  gl.uniform3fv(P.u.u_grass, col(land.grass, land.soil || [0.08, 0.09, 0.05]));
  gl.uniform3fv(P.u.u_rock, col(land.rock || far.rock, [0.30, 0.26, 0.21]));
  gl.uniform4f(P.u.u_gp, land.grass ? (land.grass_share || 0.35) : 0, far.snow || land.snow || 0, 2.5, 6500);
  gl.uniform3fv(P.u.u_farSoil, col(far.soil, land.soil || [0.12, 0.10, 0.08]));
};

Renderer.prototype.drawGround = function (vp, planes, zn, zf) {
  var gl = this.gl, P = this.progs.ground, c = this.cam, i;
  gl.useProgram(P.p);
  this.common(P);
  this.groundUniforms(P);
  gl.uniformMatrix4fv(P.u.u_vp, false, vp);
  gl.uniform1f(P.u.u_drop, 0);
  for (i = 0; i < this.ground.length; i++) {
    var g = this.ground[i];
    if (!this.visible(planes, g.x0, g.y0, g.z0, g.x1, g.y1, g.z1, zn, zf)) continue;
    this.attrib(P, 'a_p', g.vb, 3, gl.FLOAT, false, 20, 0);
    this.attrib(P, 'a_ns', g.vb, 4, gl.BYTE, true, 20, 12);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.ib);
    gl.drawElements(gl.TRIANGLES, g.count, gl.UNSIGNED_SHORT, 0);
    this.stats.draws++;
    this.release();
  }
  void c;
};

Renderer.prototype.drawFar = function (vp, planes) {
  var gl = this.gl, P = this.progs.ground, n = this.city.near, i;
  gl.useProgram(P.p);
  this.common(P);
  this.groundUniforms(P);
  gl.uniformMatrix4fv(P.u.u_vp, false, vp);
  // where the town's ground is drawn, the far land is lowered out of its way
  gl.uniform1f(P.u.u_drop, 6);
  gl.uniform4f(P.u.u_box, n.x0 + n.step, n.y0 + n.step, n.x1 - n.step, n.y1 - n.step);
  gl.disable(gl.CULL_FACE);
  for (i = 0; i < this.farParts.length; i++) {
    var f = this.farParts[i];
    this.attrib(P, 'a_p', f.vb, 3, gl.FLOAT, false, 20, 0);
    this.attrib(P, 'a_ns', f.vb, 4, gl.BYTE, true, 20, 12);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, f.ib);
    gl.drawElements(gl.TRIANGLES, f.count, gl.UNSIGNED_SHORT, 0);
    this.stats.draws++;
    this.release();
  }
  gl.enable(gl.CULL_FACE);
  void planes;
};

// is a box of the world, as far as it lies within [zn, zf] of the eye, in view?
Renderer.prototype.visible = function (planes, x0, y0, z0, x1, y1, z1, zn, zf) {
  var c = this.cam;
  var dx = Math.max(x0 - c.x, 0, c.x - x1), dy = Math.max(y0 - c.y, 0, c.y - y1), dz = Math.max(z0 - c.z, 0, c.z - z1);
  var dmin = Math.sqrt(dx * dx + dy * dy + dz * dz);
  if (dmin > zf) return false;
  var fx = Math.max(Math.abs(x0 - c.x), Math.abs(x1 - c.x)), fy = Math.max(Math.abs(y0 - c.y), Math.abs(y1 - c.y)), fz = Math.max(Math.abs(z0 - c.z), Math.abs(z1 - c.z));
  if (Math.sqrt(fx * fx + fy * fy + fz * fz) < zn) return false;
  return boxInView(planes, x0 - c.x, y0 - c.y, z0 - c.z, x1 - c.x, y1 - c.y, z1 - c.z);
};

Renderer.prototype.drawTiles = function (vp, planes, zn, zf) {
  var gl = this.gl, i, b, k, list = [];
  for (i = 0; i < this.tiles.length; i++) {
    var T = this.tiles[i];
    if (this.visible(planes, T.x0, T.y0, T.z0 - 5, T.x1, T.y1, T.z1 + 5, zn, zf)) list.push(T);
  }
  this.stats.tiles += list.length;
  // the blocks
  var P = this.progs.box;
  gl.useProgram(P.p);
  this.common(P);
  gl.uniformMatrix4fv(P.u.u_vp, false, vp);
  gl.activeTexture(gl.TEXTURE2);
  gl.bindTexture(gl.TEXTURE_2D, this.sty.tex);
  gl.uniform1i(P.u.u_sty, 2);
  gl.uniform2f(P.u.u_styN, this.sty.rows, 0);
  for (var m = 0; m < 4; m++) {
    var U = this.unitBufs[m];
    for (i = 0; i < list.length; i++) {
      for (b = 0; b < list[i].blocks.length; b++) {
        var B = list[i].blocks[b];
        if (B.m !== m) continue;
        if (this.inst) {
          this.attrib(P, 'a_c', U.c, 4, gl.FLOAT, false, 0, 0, 0);
          this.attrib(P, 'a_n', U.n, 4, gl.FLOAT, false, 0, 0, 0);
          this.blockAttribs(P, B.buf, 1);
          gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, U.idx);
          this.inst.drawElementsInstancedANGLE(gl.TRIANGLES, U.count, gl.UNSIGNED_SHORT, 0, B.n);
          this.stats.draws++;
          this.stats.blocks += B.n;
          this.release();
        } else {
          for (k = 0; k < B.parts.length; k++) {
            var pt = B.parts[k];
            this.attrib(P, 'a_c', pt.vb, 4, gl.FLOAT, false, 80, 0);
            this.attrib(P, 'a_n', pt.vb, 4, gl.FLOAT, false, 80, 16);
            this.blockAttribs(P, pt.vb, 0, 32, 80);
            gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, pt.ib);
            gl.drawElements(gl.TRIANGLES, pt.count, gl.UNSIGNED_SHORT, 0);
            this.stats.draws++;
            this.release();
          }
          this.stats.blocks += B.n;
        }
      }
    }
  }
  // the shapes
  P = this.progs.shape;
  gl.useProgram(P.p);
  this.common(P);
  gl.uniformMatrix4fv(P.u.u_vp, false, vp);
  gl.disable(gl.CULL_FACE);
  for (i = 0; i < list.length; i++) for (b = 0; b < list[i].shapes.length; b++) {
    var S = list[i].shapes[b];
    this.attrib(P, 'a_p', S.vb, 3, gl.FLOAT, false, 32, 0);
    this.attrib(P, 'a_nl', S.vb, 4, gl.BYTE, true, 32, 12);
    this.attrib(P, 'a_ck', S.vb, 4, gl.UNSIGNED_BYTE, true, 32, 16);
    this.attrib(P, 'a_uv', S.vb, 2, gl.FLOAT, false, 32, 20);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, S.ib);
    gl.drawElements(gl.TRIANGLES, S.count, gl.UNSIGNED_SHORT, 0);
    this.stats.draws++;
    this.release();
  }
  // the trees
  P = this.progs.tree;
  gl.useProgram(P.p);
  this.common(P);
  gl.uniformMatrix4fv(P.u.u_vp, false, vp);
  gl.uniform2fv(P.u.u_cell, this.cell || [0.25, 0.333]);
  gl.activeTexture(gl.TEXTURE2);
  gl.bindTexture(gl.TEXTURE_2D, this.treeTex);
  gl.uniform1i(P.u.u_tex, 2);
  for (i = 0; i < list.length; i++) {
    var Tr = list[i].trees;
    if (!Tr) continue;
    if (this.inst) {
      this.attrib(P, 'a_q', this.cardBuf, 3, gl.FLOAT, false, 0, 0, 0);
      this.attrib(P, 'a_t0', Tr.buf, 4, gl.FLOAT, false, 32, 0, 1);
      this.attrib(P, 'a_t1', Tr.buf, 4, gl.FLOAT, false, 32, 16, 1);
      this.inst.drawArraysInstancedANGLE(gl.TRIANGLES, 0, 12, Tr.n);
    } else {
      this.attrib(P, 'a_q', Tr.ex, 3, gl.FLOAT, false, 44, 0);
      this.attrib(P, 'a_t0', Tr.ex, 4, gl.FLOAT, false, 44, 12);
      this.attrib(P, 'a_t1', Tr.ex, 4, gl.FLOAT, false, 44, 28);
      gl.drawArrays(gl.TRIANGLES, 0, Tr.n * 12);
    }
    this.stats.draws++;
    this.release();
  }
  gl.enable(gl.CULL_FACE);
};

Renderer.prototype.blockAttribs = function (P, buf, div, base, stride) {
  var gl = this.gl;
  base = base || 0;
  stride = stride || 48;
  this.attrib(P, 'a_i0', buf, 4, gl.FLOAT, false, stride, base, div);
  this.attrib(P, 'a_i1', buf, 4, gl.FLOAT, false, stride, base + 16, div);
  this.attrib(P, 'a_i2', buf, 4, gl.UNSIGNED_BYTE, true, stride, base + 32, div);
  this.attrib(P, 'a_i3', buf, 4, gl.UNSIGNED_BYTE, true, stride, base + 36, div);
  this.attrib(P, 'a_i4', buf, 4, gl.UNSIGNED_BYTE, false, stride, base + 40, div);
  this.attrib(P, 'a_i5', buf, 4, gl.UNSIGNED_BYTE, false, stride, base + 44, div);
};

Renderer.prototype.drawFlames = function (vp, mirror) {
  var gl = this.gl, P = this.progs.flame, c = this.cam;
  if (!this.nFlames) return;
  gl.useProgram(P.p);
  gl.uniformMatrix4fv(P.u.u_vp, false, vp);
  gl.uniform3f(P.u.u_cam, c.x, c.y, c.z);
  gl.uniform2f(P.u.u_ax, Math.cos(c.yaw), -Math.sin(c.yaw));
  gl.uniform1f(P.u.u_mirror, mirror ? 1 : 0);
  gl.uniform1f(P.u.u_sea, this.city.sea);
  gl.uniform3fv(P.u.u_fog, this.fog);
  gl.uniform3f(P.u.u_fogK, this.fogK, 0.92, this.city.sea);
  gl.uniform1f(P.u.u_gain, mirror ? 0.55 : 1.0);
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.ONE, gl.ONE);
  gl.depthMask(false);
  gl.disable(gl.CULL_FACE);
  if (mirror) gl.disable(gl.DEPTH_TEST);
  if (this.inst) {
    this.attrib(P, 'a_q', this.flameQuad, 2, gl.FLOAT, false, 0, 0, 0);
    this.attrib(P, 'a_f0', this.flameBuf, 4, gl.FLOAT, false, 20, 0, 1);
    this.attrib(P, 'a_f1', this.flameBuf, 4, gl.UNSIGNED_BYTE, true, 20, 16, 1);
    this.inst.drawArraysInstancedANGLE(gl.TRIANGLES, 0, 6, this.nFlames);
  } else {
    this.attrib(P, 'a_q', this.flameEx, 2, gl.FLOAT, false, 28, 0);
    this.attrib(P, 'a_f0', this.flameEx, 4, gl.FLOAT, false, 28, 8);
    this.attrib(P, 'a_f1', this.flameEx, 4, gl.UNSIGNED_BYTE, true, 28, 24);
    gl.drawArrays(gl.TRIANGLES, 0, this.nFlames * 6);
  }
  this.stats.draws++;
  this.release();
  gl.depthMask(true);
  gl.enable(gl.DEPTH_TEST);
  gl.disable(gl.BLEND);
  gl.enable(gl.CULL_FACE);
};

Renderer.prototype.destroy = function () {
  var gl = this.gl, ext = gl.getExtension('WEBGL_lose_context');
  if (ext) ext.loseContext();
};
