// ---------------------------------------------------------------------------------------------------------------------
// small tools: inflating the packed city, reading its tables, hashes, matrices

// raw deflate (RFC 1951), as Python's zlib writes it with wbits -15; after puff.c by Mark Adler (zlib's own reference
// decoder), written again here in plain JavaScript
var INF = (function () {
  var LBASE = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258];
  var LEXT = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
  var DBASE = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145,
    8193, 12289, 16385, 24577];
  var DEXT = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];
  var ORDER = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
  function huff(lengths, n) {
    var counts = new Uint16Array(16), offs = new Uint16Array(16), syms = new Uint16Array(n), i;
    for (i = 0; i < n; i++) counts[lengths[i]]++;
    counts[0] = 0;
    for (i = 1; i < 16; i++) offs[i] = offs[i - 1] + counts[i - 1];
    for (i = 0; i < n; i++) if (lengths[i]) syms[offs[lengths[i]]++] = i;
    return { counts: counts, syms: syms };
  }
  var fl = new Uint8Array(288), fd = new Uint8Array(30), i;
  for (i = 0; i < 144; i++) fl[i] = 8;
  for (; i < 256; i++) fl[i] = 9;
  for (; i < 280; i++) fl[i] = 7;
  for (; i < 288; i++) fl[i] = 8;
  for (i = 0; i < 30; i++) fd[i] = 5;
  var FL = huff(fl, 288), FD = huff(fd, 30);

  return function inflate(src) {
    var out = new Uint8Array(Math.max(1024, src.length * 5)), op = 0, ip = 0, bitbuf = 0, bitcnt = 0;
    function grow(n) {
      if (op + n <= out.length) return;
      var o = new Uint8Array(Math.max(out.length * 2, op + n));
      o.set(out.subarray(0, op));
      out = o;
    }
    function bits(n) {
      while (bitcnt < n) {
        if (ip >= src.length) throw new Error('inflate: the data ends too soon');
        bitbuf |= src[ip++] << bitcnt;
        bitcnt += 8;
      }
      var v = bitbuf & ((1 << n) - 1);
      bitbuf >>>= n;
      bitcnt -= n;
      return v;
    }
    function decode(h) {
      var code = 0, first = 0, index = 0, len, count;
      for (len = 1; len < 16; len++) {
        code |= bits(1);
        count = h.counts[len];
        if (code - count < first) return h.syms[index + (code - first)];
        index += count;
        first += count;
        first <<= 1;
        code <<= 1;
      }
      throw new Error('inflate: a code that is not there');
    }
    var last, type, k;
    do {
      last = bits(1);
      type = bits(2);
      if (type === 0) {
        bitbuf = 0;
        bitcnt = 0;
        var len = src[ip] | (src[ip + 1] << 8);
        ip += 4;
        grow(len);
        out.set(src.subarray(ip, ip + len), op);
        op += len;
        ip += len;
      } else if (type === 1 || type === 2) {
        var lh = FL, dh = FD;
        if (type === 2) {
          var hlit = bits(5) + 257, hdist = bits(5) + 1, hclen = bits(4) + 4, cl = new Uint8Array(19);
          for (k = 0; k < hclen; k++) cl[ORDER[k]] = bits(3);
          var ch = huff(cl, 19), lens = new Uint8Array(hlit + hdist);
          for (k = 0; k < hlit + hdist;) {
            var sym = decode(ch);
            if (sym < 16) lens[k++] = sym;
            else {
              var rep, val = 0;
              if (sym === 16) {
                if (k === 0) throw new Error('inflate: a repeat with nothing before it');
                val = lens[k - 1];
                rep = 3 + bits(2);
              } else if (sym === 17) rep = 3 + bits(3);
              else rep = 11 + bits(7);
              while (rep--) lens[k++] = val;
            }
          }
          lh = huff(lens.subarray(0, hlit), hlit);
          dh = huff(lens.subarray(hlit), hdist);
        }
        for (;;) {
          var s = decode(lh);
          if (s < 256) {
            grow(1);
            out[op++] = s;
          } else if (s === 256) break;
          else {
            s -= 257;
            var L = LBASE[s] + bits(LEXT[s]), ds = decode(dh), D = DBASE[ds] + bits(DEXT[ds]);
            if (D > op) throw new Error('inflate: too far back');
            grow(L);
            for (k = 0; k < L; k++) { out[op] = out[op - D]; op++; }
          }
        }
      } else throw new Error('inflate: a block of an unknown kind');
    } while (!last);
    return out.subarray(0, op);
  };
})();

function b64bytes(s) {
  var bin = atob(s), n = bin.length, a = new Uint8Array(n), i;
  for (i = 0; i < n; i++) a[i] = bin.charCodeAt(i);
  return a;
}

// a table packed by land_explore.table: columns of whole numbers (zigzagged when signed), seven bits a byte, deflated;
// each column a list of numbers again, in the units it was packed in. shapes: {name: [rows, columns]} for 'd2'
function readTable(spec, data, shapes) {
  var bytes = INF(b64bytes(data)), p = 0, out = {}, c, i;
  for (c = 0; c < spec.length; c++) {
    var name = spec[c][0], step = spec[c][1], how = spec[c][2], n = spec[c][3], signed = how !== 'u';
    var v = new Float64Array(n);
    for (i = 0; i < n; i++) {
      var x = 0, mul = 1, b;
      do { b = bytes[p++]; x += (b & 127) * mul; mul *= 128; } while (b & 128);
      if (signed) x = (x % 2 === 0) ? x / 2 : -(x + 1) / 2;
      v[i] = x;
    }
    if (how === 'd') for (i = 1; i < n; i++) v[i] += v[i - 1];
    else if (how === 'dd') {
      for (i = 2; i < n; i++) v[i] += v[i - 1];
      for (i = 1; i < n; i++) v[i] += v[i - 1];
    } else if (how === 'd2') {
      var sh = shapes[name], rows = sh[0], cols = sh[1], r, q;
      for (r = 1; r < rows; r++) for (q = 0; q < cols; q++) v[r * cols + q] += v[(r - 1) * cols + q];
      for (r = 0; r < rows; r++) for (q = 1; q < cols; q++) v[r * cols + q] += v[r * cols + q - 1];
    }
    if (step !== 1) for (i = 0; i < n; i++) v[i] *= step;
    out[name] = v;
  }
  if (p !== bytes.length) throw new Error('readTable: ' + (bytes.length - p) + ' bytes left over');
  return out;
}

// hashes: the same in JavaScript and in the shaders' own (fract(sin)) is not needed: the CPU's are its own
function hash1(n) {
  n = Math.sin(n * 12.9898 + 78.233) * 43758.5453;
  return n - Math.floor(n);
}
function Rng(seed) {
  var s = (seed >>> 0) || 1;
  return function () {
    s ^= s << 13; s >>>= 0;
    s ^= s >>> 17;
    s ^= s << 5; s >>>= 0;
    return s / 4294967296;
  };
}
function clamp(x, a, b) { return x < a ? a : (x > b ? b : x); }
function lerp(a, b, t) { return a + (b - a) * t; }
function smooth(e0, e1, x) { var t = clamp((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t); }
function srgbToLin(c) { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }

// 4x4 matrices, column-major as WebGL takes them
function perspective(fovy, aspect, near, far) {
  var f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
  return new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) * nf, -1, 0, 0, 2 * far * near * nf, 0]);
}
// the view's turn only (positions are given relative to the eye): x right, y up, -z ahead; the world's z is up
function viewRot(yaw, pitch) {
  var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
  var f = [sy * cp, cy * cp, sp], r = [cy, -sy, 0], u = [-sy * sp, -cy * sp, cp];
  return new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, 0, 0, 0, 1]);
}
function mul4(a, b) {
  var o = new Float32Array(16), i, j, k, s;
  for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) {
    s = 0;
    for (k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k];
    o[i * 4 + j] = s;
  }
  return o;
}
// the six planes of a view (for leaving out what is not in it), from its projection x view: each (a, b, c, d) with
// a x + b y + c z + d >= 0 inside, in coordinates relative to the eye
function frustumPlanes(m) {
  var P = [], i, s;
  var rows = [[m[0], m[4], m[8], m[12]], [m[1], m[5], m[9], m[13]], [m[2], m[6], m[10], m[14]], [m[3], m[7], m[11], m[15]]];
  var w = rows[3];
  var list = [[1, 0], [-1, 0], [1, 1], [-1, 1], [1, 2], [-1, 2]];
  for (i = 0; i < 6; i++) {
    s = list[i][0];
    var r = rows[list[i][1]];
    var p = [w[0] + s * r[0], w[1] + s * r[1], w[2] + s * r[2], w[3] + s * r[3]];
    var l = Math.sqrt(p[0] * p[0] + p[1] * p[1] + p[2] * p[2]) || 1;
    P.push([p[0] / l, p[1] / l, p[2] / l, p[3] / l]);
  }
  return P;
}
// is a box (min and max corners, relative to the eye) at least partly in view?
function boxInView(P, x0, y0, z0, x1, y1, z1) {
  for (var i = 0; i < 6; i++) {
    var p = P[i];
    var x = p[0] >= 0 ? x1 : x0, y = p[1] >= 0 ? y1 : y0, z = p[2] >= 0 ? z1 : z0;
    if (p[0] * x + p[1] * y + p[2] * z + p[3] < 0) return false;
  }
  return true;
}
