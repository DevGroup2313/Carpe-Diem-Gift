// ---------------------------------------------------------------------------------------------------------------------
// the graphics chip: the context, the programs, the unit blocks, the city's buffers and its pictures

function makeGL(canvas, test) {
  // like the Quiet Screen, refuse the device's slow software drawing (a test may let it through)
  var attrs = { antialias: true, alpha: false, depth: true, stencil: false, premultipliedAlpha: false, preserveDrawingBuffer: !!test,
    powerPreference: 'default', failIfMajorPerformanceCaveat: !test };
  var gl = null;
  try { gl = canvas.getContext('webgl', attrs) || canvas.getContext('experimental-webgl', attrs); } catch (e) { gl = null; }
  if (!gl) return null;
  var inst = gl.getExtension('ANGLE_instanced_arrays');
  var hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT);
  return { gl: gl, inst: inst, high: !!(hp && hp.precision > 0), maxTex: gl.getParameter(gl.MAX_TEXTURE_SIZE),
    maxAttr: gl.getParameter(gl.MAX_VERTEX_ATTRIBS) };
}

function compile(gl, vs, fs, name) {
  function sh(type, src) {
    var s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) {
      var log = gl.getShaderInfoLog(s);
      throw new Error(name + ' (' + (type === gl.VERTEX_SHADER ? 'vertex' : 'fragment') + '): ' + log);
    }
    return s;
  }
  var p = gl.createProgram();
  gl.attachShader(p, sh(gl.VERTEX_SHADER, vs));
  gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(name + ': ' + gl.getProgramInfoLog(p));
  var prog = { p: p, a: {}, u: {}, name: name };
  var na = gl.getProgramParameter(p, gl.ACTIVE_ATTRIBUTES), nu = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS), i;
  for (i = 0; i < na; i++) { var a = gl.getActiveAttrib(p, i); prog.a[a.name] = gl.getAttribLocation(p, a.name); }
  for (i = 0; i < nu; i++) { var u = gl.getActiveUniform(p, i); prog.u[u.name.replace(/\[0\]$/, '')] = gl.getUniformLocation(p, u.name); }
  return prog;
}

// the unit blocks: corners (x, y in -.5..5; height's role; inset) and faces (normal, face's number); triangles
function unitBlock(kind) {
  var C = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]], NRM = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  var c = [], n = [], idx = [];
  function quad(p, face, nx, ny, nz) {
    var o = c.length / 4, k;
    for (k = 0; k < 4; k++) { c.push(p[k][0], p[k][1], p[k][2], p[k][3]); n.push(nx, ny, nz, face); }
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  function tri(p, face, nx, ny, nz) {
    var o = c.length / 4, k;
    for (k = 0; k < 3; k++) { c.push(p[k][0], p[k][1], p[k][2], p[k][3]); n.push(nx, ny, nz, face); }
    idx.push(o, o + 1, o + 2);
  }
  var k, a, b, top = kind === M_FLAT ? 2 : 1;
  for (k = 0; k < 4; k++) {
    a = C[k]; b = C[(k + 1) % 4];
    quad([[a[0], a[1], 0, 0], [b[0], b[1], 0, 0], [b[0], b[1], top, 0], [a[0], a[1], top, 0]], k, NRM[k][0], NRM[k][1], 0);
  }
  if (kind === M_FLAT) {
    quad([[C[0][0], C[0][1], 1, 1], [C[1][0], C[1][1], 1, 1], [C[2][0], C[2][1], 1, 1], [C[3][0], C[3][1], 1, 1]], 4, 0, 0, 1);
    for (k = 0; k < 4; k++) {
      a = C[k]; b = C[(k + 1) % 4];
      // the parapet's face within (towards the roof), and its top
      quad([[b[0], b[1], 1, 1], [a[0], a[1], 1, 1], [a[0], a[1], 2, 1], [b[0], b[1], 2, 1]], 8 + k, -NRM[k][0], -NRM[k][1], 0);
      quad([[a[0], a[1], 2, 0], [b[0], b[1], 2, 0], [b[0], b[1], 2, 1], [a[0], a[1], 2, 1]], 12 + k, 0, 0, 1);
    }
  } else if (kind === M_PLAIN) {
    quad([[C[0][0], C[0][1], 1, 0], [C[1][0], C[1][1], 1, 0], [C[2][0], C[2][1], 1, 0], [C[3][0], C[3][1], 1, 0]], 4, 0, 0, 1);
  } else if (kind === M_GABLE) {
    // the ridge along the block's width; its slopes face front and back; its ends are wall
    tri([[0.5, -0.5, 1, 0], [0.5, 0.5, 1, 0], [0.5, 0, 3, 0]], 5, 1, 0, 0);
    tri([[-0.5, 0.5, 1, 0], [-0.5, -0.5, 1, 0], [-0.5, 0, 3, 0]], 5, -1, 0, 0);
    quad([[-0.5, -0.5, 1, 0], [0.5, -0.5, 1, 0], [0.5, 0, 3, 0], [-0.5, 0, 3, 0]], 6, 0, -1, 0);
    quad([[0.5, 0.5, 1, 0], [-0.5, 0.5, 1, 0], [-0.5, 0, 3, 0], [0.5, 0, 3, 0]], 6, 0, 1, 0);
  } else {
    for (k = 0; k < 4; k++) {
      a = C[k]; b = C[(k + 1) % 4];
      tri([[a[0], a[1], 1, 0], [b[0], b[1], 1, 0], [0, 0, 3, 0]], 6, NRM[k][0], NRM[k][1], 0);
    }
  }
  return { c: new Float32Array(c), n: new Float32Array(n), idx: new Uint16Array(idx), nv: c.length / 4 };
}

function buffer(gl, data, target) {
  var b = gl.createBuffer();
  gl.bindBuffer(target || gl.ARRAY_BUFFER, b);
  gl.bufferData(target || gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
  return b;
}

function texture(gl, w, h, data, filter, wrap) {
  var t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, data);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter || gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter || gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap || gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap || gl.CLAMP_TO_EDGE);
  return t;
}

// the lamps' grid: for each cell of the town, the lamps that reach it (the eight that light it most); and the lamps
// themselves, four texels each: place, height and strength and reach, colour
function lampTextures(gl, city, maxTex) {
  var L = city.lamps, n = city.nLamps, near = city.near, i;
  var W = near.x1 - near.x0, H = near.y1 - near.y0;
  var cell = Math.max(16, W * 8 / Math.min(4096, maxTex), H / Math.min(4096, maxTex));
  var ncx = Math.ceil(W / cell), ncy = Math.ceil(H / cell);
  var slots = new Int32Array(ncx * ncy * 8).fill(-1), best = new Float32Array(ncx * ncy * 8);
  var per = 256, lw = per * 4, lh = Math.max(1, Math.ceil(n / per));
  var lt = new Uint8Array(lw * lh * 4);
  var unit = Math.max(0.1, Math.max(W, H) / 65000);
  var lit = 0;
  for (i = 0; i < n; i++) {
    var x = L.x[i], y = L.y[i], z = L.z[i], p = L.p[i], R = lampReach(p);
    var col = city.lampPal[L.col[i]] || [255, 168, 93];
    var o = i * 16;
    var qx = clamp(Math.round((x - near.x0) / unit), 0, 65535), qy = clamp(Math.round((y - near.y0) / unit), 0, 65535);
    var qz = clamp(Math.round((z + 200) / 0.05), 0, 65535);
    lt[o] = qx >> 8; lt[o + 1] = qx & 255; lt[o + 2] = qy >> 8; lt[o + 3] = qy & 255;
    lt[o + 4] = qz >> 8; lt[o + 5] = qz & 255;
    lt[o + 6] = p > 0 ? clamp(Math.round(Math.log(p) / Math.LN2 * 16), 0, 255) : 0;
    lt[o + 7] = clamp(Math.round(R / 2), 0, 255);
    lt[o + 8] = col[0]; lt[o + 9] = col[1]; lt[o + 10] = col[2]; lt[o + 11] = 255;
    if (R <= 0) continue;
    lit++;
    var cx0 = Math.max(0, Math.floor((x - R - near.x0) / cell)), cx1 = Math.min(ncx - 1, Math.floor((x + R - near.x0) / cell));
    var cy0 = Math.max(0, Math.floor((y - R - near.y0) / cell)), cy1 = Math.min(ncy - 1, Math.floor((y + R - near.y0) / cell));
    for (var cy = cy0; cy <= cy1; cy++) for (var cx = cx0; cx <= cx1; cx++) {
      // how much it lights the cell (at the cell's nearest point, on the ground)
      var px = clamp(x, near.x0 + cx * cell, near.x0 + (cx + 1) * cell), py = clamp(y, near.y0 + cy * cell, near.y0 + (cy + 1) * cell);
      var d2 = (px - x) * (px - x) + (py - y) * (py - y);
      if (d2 > R * R) continue;
      var f = 1 - d2 / (R * R), e = p * f * f / (d2 + 4 + Math.min(z - city.ground(x, y), 40) * 2), base = (cy * ncx + cx) * 8, k, m = -1;
      for (k = 0; k < 8; k++) {
        if (slots[base + k] < 0) { m = k; break; }
        if (m < 0 || best[base + k] < best[base + m]) m = k;
      }
      if (slots[base + m] < 0 || best[base + m] < e) { slots[base + m] = i; best[base + m] = e; }
    }
  }
  // each cell's lamps, the strongest first, empty slots last
  var ct = new Uint8Array(ncx * 8 * ncy * 4);
  for (var c = 0; c < ncx * ncy; c++) {
    var list = [];
    for (k = 0; k < 8; k++) if (slots[c * 8 + k] >= 0) list.push([best[c * 8 + k], slots[c * 8 + k]]);
    list.sort(function (a, b) { return b[0] - a[0]; });
    var cy_ = Math.floor(c / ncx), cx_ = c - cy_ * ncx;
    for (k = 0; k < list.length; k++) {
      var t = ((cy_ * ncx * 8) + cx_ * 8 + k) * 4, id = list[k][1];
      ct[t] = id >> 8; ct[t + 1] = id & 255; ct[t + 3] = 255;
    }
  }
  return { cells: texture(gl, ncx * 8, ncy, ct), lamps: texture(gl, lw, lh, lt), cg: [near.x0, near.y0, 1 / cell, ncx], ct: [ncx * 8, ncy, lw, lh],
    lb: [near.x0, near.y0, -200, unit], ncy: ncy, lit: lit };
}

// the ways walls are opened, one row each (row 0: none), 16 texels: the measures, the shares, the lamps' colours
function styleTexture(gl, styles) {
  var rows = styles.length + 1, a = new Uint8Array(16 * rows * 4), r;
  function put(row, i, v) { var o = (row * 16 + i) * 4; a[o] = v[0]; a[o + 1] = v[1]; a[o + 2] = v[2]; a[o + 3] = v[3]; }
  function b(x) { return clamp(Math.round(x * 255), 0, 255); }
  for (r = 0; r < styles.length; r++) {
    var s = styles[r], row = r + 1, lamps = (s.lamps && s.lamps.length) ? s.lamps : [[1.0, 0.52, 0.20], [1.0, 0.40, 0.11], [1.0, 0.62, 0.32]];
    put(row, 0, [b(s.storey / 8), b(s.win[0] / 2), b(s.win[1] / 2), b(s.ratio[0] / 3)]);
    put(row, 1, [b(s.ratio[1] / 3), b(s.space[0] / 8), b(s.space[1] / 8), b(s.p_ground)]);
    put(row, 2, [b(s.p_upper), b(s.lit), b(s.shut), b(s.E / 4)]);
    put(row, 3, [b(Math.min(s.door[0], 32) / 32), b(Math.min(s.door[1], 32) / 32), b(s.door_lit), b((s.g_sill || 1.75) / 4)]);
    put(row, 4, [b((s.g_k || 0.65) / 2), s.shopfront ? 255 : 0, b(s.shop_lit || 0.8), b(Math.min(8, lamps.length) / 8)]);
    var sh = s.shutter || [0.20, 0.13, 0.08];
    put(row, 5, [lin2s(sh[0]), lin2s(sh[1]), lin2s(sh[2]), 255]);
    for (var k = 0; k < Math.min(8, lamps.length); k++) put(row, 6 + k, [lin2s(lamps[k][0]), lin2s(lamps[k][1]), lin2s(lamps[k][2]), 255]);
  }
  return { tex: texture(gl, 16, rows, a), rows: rows };
}

// the trees' pictures, drawn once on a canvas: each kind a tree seen from the side, by night (dark leaves, lighter
// where the moon falls on the top of the crown), on a clear ground
var TREE_SHEET = { cols: 4, rows: 3, cw: 128, ch: 256 };
function treeSheet() {
  var S = TREE_SHEET, cv = document.createElement('canvas');
  cv.width = S.cols * S.cw;
  cv.height = S.rows * S.ch;
  var g = cv.getContext('2d'), R = Rng(4242);
  function blobs(ox, oy, cx, cy, rx, ry, n, col, lit, size) {
    for (var i = 0; i < n; i++) {
      var a = R() * Math.PI * 2, r = Math.sqrt(R());
      var x = ox + cx + Math.cos(a) * r * rx, y = oy + cy + Math.sin(a) * r * ry, s = size * (0.5 + R() * 0.8);
      var up = (cy - (y - oy)) / ry;
      var k = 0.65 + 0.35 * R() + lit * Math.max(0, up);
      g.fillStyle = 'rgb(' + Math.round(col[0] * k) + ',' + Math.round(col[1] * k) + ',' + Math.round(col[2] * k) + ')';
      g.beginPath();
      g.arc(x, y, s, 0, Math.PI * 2);
      g.fill();
    }
  }
  function trunk(ox, oy, x0, y0, x1, y1, w, col) {
    g.strokeStyle = col;
    g.lineWidth = w;
    g.lineCap = 'round';
    g.beginPath();
    g.moveTo(ox + x0, oy + y0);
    g.lineTo(ox + x1, oy + y1);
    g.stroke();
  }
  var kinds = ['tree1', 'tree2', 'tree3', 'bush1', 'bush2', 'bush3', 'shrub1', 'shrub2', 'boulder', 'fir', 'palm'], i;
  for (i = 0; i < kinds.length; i++) {
    var ox = (i % S.cols) * S.cw, oy = Math.floor(i / S.cols) * S.ch, k = kinds[i], W = S.cw, Hh = S.ch;
    g.save();
    g.beginPath();
    g.rect(ox + 2, oy + 2, W - 4, Hh - 4);
    g.clip();
    if (k.indexOf('tree') === 0) {
      trunk(ox, oy, W / 2, Hh, W / 2 + (R() - 0.5) * 10, Hh * 0.45, 7, '#2a1f17');
      trunk(ox, oy, W / 2, Hh * 0.6, W / 2 - 22, Hh * 0.38, 3, '#2a1f17');
      trunk(ox, oy, W / 2, Hh * 0.55, W / 2 + 24, Hh * 0.36, 3, '#2a1f17');
      blobs(ox, oy, W / 2, Hh * 0.36, W * 0.42, Hh * 0.26, 260, [44, 60, 34], 0.5, 9);
    } else if (k.indexOf('bush') === 0 || k.indexOf('shrub') === 0) {
      blobs(ox, oy, W / 2, Hh * 0.72, W * 0.44, Hh * 0.22, 240, [48, 62, 38], 0.45, 8);
    } else if (k === 'boulder') {
      g.fillStyle = '#6d6a63';
      g.beginPath();
      g.moveTo(ox + 8, oy + Hh);
      g.bezierCurveTo(ox + 4, oy + Hh * 0.62, ox + 40, oy + Hh * 0.52, ox + W / 2, oy + Hh * 0.55);
      g.bezierCurveTo(ox + W - 20, oy + Hh * 0.56, ox + W - 4, oy + Hh * 0.7, ox + W - 6, oy + Hh);
      g.closePath();
      g.fill();
      blobs(ox, oy, W / 2, Hh * 0.8, W * 0.36, Hh * 0.12, 60, [96, 92, 86], 0.3, 6);
    } else if (k === 'fir') {
      for (var y = 0; y < 40; y++) {
        var t = y / 40, yy = Hh * (0.06 + 0.9 * t), half = W * 0.46 * Math.pow(t, 0.9);
        blobs(ox, oy, W / 2, yy, half, 5, 14, [34, 50, 34], 0.25, 5);
      }
      trunk(ox, oy, W / 2, Hh, W / 2, Hh * 0.9, 6, '#2a1f17');
    } else if (k === 'palm') {
      var tx = W / 2 + 10, ty = Hh * 0.16;
      g.strokeStyle = '#3a2d22';
      g.lineWidth = 6;
      g.beginPath();
      g.moveTo(ox + W / 2 - 4, oy + Hh);
      g.quadraticCurveTo(ox + W / 2 - 6, oy + Hh * 0.5, ox + tx, oy + ty);
      g.stroke();
      for (var f = 0; f < 15; f++) {
        var a = -Math.PI / 2 + (f / 14 - 0.5) * Math.PI * 1.7, len = 44 + R() * 18, droop = 0.6 + R() * 0.5;
        var ex = tx + Math.cos(a) * len, ey = ty + Math.sin(a) * len * 0.5 + len * droop * 0.5;
        g.strokeStyle = 'rgb(' + Math.round(40 + 25 * R()) + ',' + Math.round(56 + 25 * R()) + ',' + Math.round(26 + 14 * R()) + ')';
        g.lineWidth = 3;
        g.beginPath();
        g.moveTo(ox + tx, oy + ty);
        g.quadraticCurveTo(ox + tx + Math.cos(a) * len * 0.6, oy + ty + Math.sin(a) * len * 0.35 - 6, ox + ex, oy + ey);
        g.stroke();
        for (var q = 0; q < 12; q++) {
          var s = q / 12, px = tx + (ex - tx) * s, py = ty + (ey - ty) * s - 6 * Math.sin(s * Math.PI);
          g.lineWidth = 1.4;
          g.beginPath();
          g.moveTo(ox + px, oy + py);
          g.lineTo(ox + px + Math.cos(a + 1.2) * 9 * (1 - s * 0.6), oy + py + 7 * (1 - s * 0.5));
          g.moveTo(ox + px, oy + py);
          g.lineTo(ox + px + Math.cos(a - 1.2) * 9 * (1 - s * 0.6), oy + py + 7 * (1 - s * 0.5));
          g.stroke();
        }
      }
    }
    g.restore();
  }
  return cv;
}
