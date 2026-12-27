  /* ---------- the approved pictures, in layers (27 December 2026) ----------
     The owner's words, of a live redraw of her approved instruments: "These are not the designs that I approved of. Please stop and put
     the ones that I chose and not this mess." So each instrument here is the very picture she approved (Blender, Cycles; refined at her
     word the same day: "the light silver metal is too smooth and glossy ... they all need to be sharpened and look more crisp and sharp"),
     cut into layers (ing_layers.py): what turns is a layer of its own, turned in its own plane as the camera saw it (the plane's
     homography, H R H^-1), so that at rest the instrument is the picture itself and in motion its wheels, dials and knobs turn as they
     would. Around them: a lean toward the pointer with the layers a little apart (popped-out depth), a slow sway, a sink and a sound on a
     press, a lilac light on what the pointer rests on, a sheen that follows the lean, and the open room lit. */
  var IMG = null;
  function imgs() {   /* the pictures: in the page's own block (Ingenium's build), or given whole (a trial) */
    if (!IMG) { if (W.ING_INST_IMG) IMG = W.ING_INST_IMG; else { var el = D.getElementById("ing-inst-img"); if (el && el.textContent.length > 16) { try { IMG = JSON.parse(el.textContent); } catch (e) { IMG = null; } } } }
    return IMG; }
  function lookOf(id, nt) { var a = imgs() && imgs()[id]; return a ? (a[nt ? "night" : "day"] || a.day || null) : null; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function pr(P, p) { var w = P[2][0] * p[0] + P[2][1] * p[1] + P[2][2] * p[2] + P[2][3];
    return [(P[0][0] * p[0] + P[0][1] * p[1] + P[0][2] * p[2] + P[0][3]) / w, (P[1][0] * p[0] + P[1][1] * p[1] + P[1][2] * p[2] + P[1][3]) / w, w]; }
  function planeH(P, c, u, v) { var H = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], i;
    for (i = 0; i < 3; i++) { H[i][0] = P[i][0] * u[0] + P[i][1] * u[1] + P[i][2] * u[2]; H[i][1] = P[i][0] * v[0] + P[i][1] * v[1] + P[i][2] * v[2]; H[i][2] = P[i][0] * c[0] + P[i][1] * c[1] + P[i][2] * c[2] + P[i][3]; } return H; }
  function mul3(a, b) { var r = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], i, j; for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) r[i][j] = a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]; return r; }
  function inv3(m) { var a = m[0][0], b = m[0][1], c = m[0][2], d = m[1][0], e = m[1][1], f = m[1][2], g = m[2][0], h = m[2][1], k = m[2][2];
    var A = e * k - f * h, B = -(d * k - f * g), Cc = d * h - e * g, det = a * A + b * B + c * Cc || 1e-12;
    return [[A / det, -(b * k - c * h) / det, (b * f - c * e) / det], [B / det, (a * k - c * g) / det, -(a * f - c * d) / det], [Cc / det, -(a * h - b * g) / det, (a * e - b * d) / det]]; }
  function ap3(m, x, y) { var w = m[2][0] * x + m[2][1] * y + m[2][2]; return [(m[0][0] * x + m[0][1] * y + m[0][2]) / w, (m[1][0] * x + m[1][1] * y + m[1][2]) / w]; }
  function T3(x, y) { return [[1, 0, x], [0, 1, y], [0, 0, 1]]; }
  function S3(k) { return [[k, 0, 0], [0, k, 0], [0, 0, 1]]; }
  var I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
  function css(m) { var v = [m[0][0], m[1][0], 0, m[2][0], m[0][1], m[1][1], 0, m[2][1], 0, 0, 1, 0, m[0][2], m[1][2], 0, m[2][2]]; return "matrix3d(" + v.map(function (x) { return +x.toFixed(7); }).join(",") + ")"; }
  function basis(axis) { var a = norm(axis), t = Math.abs(a[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0], u = norm(cross(t, a)); return [u, cross(a, u)]; }
  /* the picture's own motion for a turn of a layer about its axis (anticlockwise seen from the axis's tip) */
  function spinM(Ly, P, ang) { if (!Ly.H) { var b = basis(Ly.axis); Ly.H = planeH(P, Ly.pivot, b[0], b[1]); Ly.Hi = inv3(Ly.H); }
    var c = Math.cos(ang), s = Math.sin(ang); return mul3(Ly.H, mul3([[c, -s, 0], [s, c, 0], [0, 0, 1]], Ly.Hi)); }
  function loadImg(src) { return new Promise(function (res) { var im = new Image(); im.decoding = "async"; im.onload = function () { res(im); }; im.onerror = function () { res(null); }; im.src = src; }); }
  /* a press map: every part of a layer in its own flat colour (its index in red), at half the picture's size */
  function idMap(im) { var c = D.createElement("canvas"); c.width = im.naturalWidth; c.height = im.naturalHeight; var g = c.getContext("2d"); g.imageSmoothingEnabled = false; g.drawImage(im, 0, 0);
    var d = g.getImageData(0, 0, c.width, c.height).data, w = c.width, h = c.height, out = new Uint8Array(w * h), i;
    for (i = 0; i < w * h; i++) out[i] = d[i * 4 + 3] > 127 ? d[i * 4] : 0;
    var info = {}; for (var y = 0; y < h; y += 2) for (var x = 0; x < w; x += 2) { var v = out[y * w + x]; if (!v) continue; var q = info[v] || (info[v] = { n: 0, sx: 0, sy: 0, x0: 1e9, y0: 1e9, x1: -1, y1: -1 });
      q.n++; q.sx += x; q.sy += y; if (x < q.x0) q.x0 = x; if (y < q.y0) q.y0 = y; if (x > q.x1) q.x1 = x; if (y > q.y1) q.y1 = y; }
    Object.keys(info).forEach(function (k) { var q = info[k]; q.cx = q.sx / q.n * 2; q.cy = q.sy / q.n * 2; q.r = Math.max(q.x1 - q.x0, q.y1 - q.y0); });   /* (in picture pixels) */
    return { w: w, h: h, at: function (x, y) { var X = Math.round(x / 2), Y = Math.round(y / 2); return X < 0 || Y < 0 || X >= w || Y >= h ? 0 : out[Y * w + X]; }, info: info }; }
  /* a layer drawn once at the size it is shown (with the browser's best smoothing), so that it stays sharp as it turns */
  function prep(im, k) { var dpr = Math.min(2.5, W.devicePixelRatio || 1), c = D.createElement("canvas"); c.width = Math.max(1, Math.ceil(im.naturalWidth * k * dpr)); c.height = Math.max(1, Math.ceil(im.naturalHeight * k * dpr));
    var g = c.getContext("2d"); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high"; g.drawImage(im, 0, 0, c.width, c.height); c.style.width = (im.naturalWidth * k) + "px"; c.style.height = (im.naturalHeight * k) + "px"; return c; }
  var PERSP = 1400;
  function fit(H) { var A = H.A, bw = H.box.clientWidth || 300, bh = H.box.clientHeight || 300, b = A.box, w = b[2] - b[0], h = b[3] - b[1], k = Math.min(bw * 0.985 / w, bh * 0.985 / h);
    H.k = k; H.F = mul3(T3((bw - k * w) / 2 - k * b[0], (bh - k * h) / 2 - k * b[1]), S3(k)); H.Fi = inv3(H.F); H.cst = [bw / 2, bh / 2]; H.fitW = bw; H.fitH = bh; }
  function place(H, el, M, at, depth, extra) {
    /* element (its CSS size the crop's size times k) -> picture -> moved -> stage, with its depth apart and its size made good for the depth */
    var k = H.k, d = (depth || 0) * k, s = (PERSP - d) / PERSP, G = mul3(H.F, mul3(M || I3, mul3(T3(at[0], at[1]), S3(1 / k))));
    if (extra) G = mul3(extra, G);
    G = mul3(T3(H.cst[0], H.cst[1]), mul3(S3(s), mul3(T3(-H.cst[0], -H.cst[1]), G)));
    el.style.transform = (d ? "translateZ(" + d.toFixed(2) + "px) " : "") + css(G); }
  function sprite(cls) { var e = mk("div", "iil-glow " + (cls || "")); e.style.opacity = "0"; return e; }
  function partInfo(H, part) { for (var i = H.L.length - 1; i >= 0; i--) { var Ly = H.L[i]; if (!Ly.idm) continue; var q = Ly.idm.info[H.A.parts.indexOf(part) + 1]; if (q) return { Ly: Ly, q: q }; } return null; }
  function sayRoom2(ctx, i) { var n = roomNames(ctx.pg); ctx.say(t("room") + " " + (i + 1) + " \u00b7 " + (n[i] || "")); }
  function build(H) {
    var id = chosen(H.pg), nt = night(); if (H.inst && H.id === id && H.nt === nt) return;
    H.id = id; H.nt = nt; var A = lookOf(id, nt); H.A = A; H.ready = false; H.inst = null; var gen = (H.gen = (H.gen || 0) + 1);
    H.stage.textContent = ""; H.box.setAttribute("data-instrument", id); paintPicker(H);
    var ctx = { pg: H.pg, night: nt, say: function (s) { H.say.textContent = s || ""; H.box.classList.add("is-saying"); clearTimeout(H.sayT); H.sayT = setTimeout(function () { H.box.classList.remove("is-saying"); }, 4200); } };
    H.ctx = ctx; H.say.textContent = H.base(); if (!A) return;
    var tilt = mk("div", "iil-tilt"); H.stage.appendChild(tilt); H.tiltEl = tilt; H.stage.style.perspective = PERSP + "px";
    var full = mk("img", "iil-full"); full.alt = ""; full.draggable = false; full.src = A.full; tilt.appendChild(full); H.fullEl = full;
    fit(H); full.style.width = (A.size * H.k) + "px"; full.style.height = (A.size * H.k) + "px"; full.style.transform = css(H.F) + " scale(" + (1 / H.k) + ")";
    full.style.transform = css(mul3(H.F, S3(1 / H.k)));
    var jobs = [];
    H.L = A.layers.map(function (Ly0) { var Ly = {}; for (var kk in Ly0) Ly[kk] = Ly0[kk]; Ly.ang = 0; Ly.pop = { x: 0, v: 0 }; Ly.depth = Ly.depth || 0;
      if (Ly.src) jobs.push(loadImg(Ly.src).then(function (im) { Ly.im = im; }));
      if (Ly.ids) jobs.push(loadImg(Ly.ids).then(function (im) { if (im) Ly.idm = idMap(im); }));
      if (Ly.srcs) jobs.push(Promise.all(Ly.srcs.map(loadImg)).then(function (ims) { Ly.ims = ims; }));
      if (Ly.orbits) Ly.orbits.forEach(function (o) { jobs.push(loadImg(o.src).then(function (im) { o.im = im; })); });
      return Ly; });
    if (A.lamps) jobs.push(loadImg(A.lamps.src).then(function (im) { H.lampIm = im; }));
    H.lay = {}; H.L.forEach(function (Ly) { H.lay[Ly.name] = Ly; });
    H.wob = { x: 0, v: 0 }; H.sink = { x: 0, v: 0 }; H.hov = null; H.tilt = { x: 0, y: 0, vx: 0, vy: 0, gx: 0, gy: 0 };
    Promise.all(jobs).then(function () { if (gen !== H.gen) return; mount(H); H.inst = (BEH[id] || BEH._)(H, ctx); H.ready = true; H.dirty = 3; wake(H); });
  }
  function mount(H) {
    var A = H.A, tilt = H.tiltEl, k = H.k; tilt.querySelectorAll(".iil-l,.iil-glow,.iil-fx,.iil-sheen").forEach(function (e) { e.remove(); });
    H.L.forEach(function (Ly) {
      if (Ly.im) { Ly.el = prep(Ly.im, k); Ly.el.className = "iil-l iil-" + Ly.name; tilt.appendChild(Ly.el); }
      if (Ly.ims) { Ly.els = Ly.ims.map(function (im, j) { var c = prep(im, k); c.className = "iil-l iil-" + Ly.name + " iil-sw" + j; tilt.appendChild(c); return c; }); Ly.state = Ly.on ? 0 : 0; Ly.fade = { x: 0, v: 0 }; }
      if (Ly.orbits) { Ly.fx = mk("canvas", "iil-fx"); tilt.appendChild(Ly.fx); Ly.orbits.forEach(function (o) { o.el = prep(o.im, k); o.el.className = "iil-l iil-planet"; tilt.appendChild(o.el); o.ang = 0; }); }
      if (Ly.kind === "marks") { var sp = H.lay.sphere; Ly.fx = mk("canvas", "iil-fx iil-marks"); tilt.appendChild(Ly.fx); Ly.ang = 0;
        if (sp && sp.src) { Ly.fx.style.webkitMaskImage = Ly.fx.style.maskImage = "url(" + sp.src + ")"; Ly.fx.style.webkitMaskSize = Ly.fx.style.maskSize = "100% 100%"; } }
    });
    if (H.lampIm) { H.lampEl = prep(H.lampIm, k); H.lampEl.className = "iil-l iil-lamp"; tilt.appendChild(H.lampEl); }
    H.glowEl = sprite("iil-hover"); tilt.appendChild(H.glowEl); H.markEl = sprite("iil-mark"); tilt.appendChild(H.markEl);
    var sh = mk("div", "iil-sheen"); sh.style.webkitMaskImage = sh.style.maskImage = "url(" + A.full + ")"; sh.style.webkitMaskRepeat = sh.style.maskRepeat = "no-repeat";
    sh.style.webkitMaskSize = sh.style.maskSize = (A.size * k) + "px " + (A.size * k) + "px"; sh.style.webkitMaskPosition = sh.style.maskPosition = H.F[0][2] + "px " + H.F[1][2] + "px"; tilt.appendChild(sh); H.sheenEl = sh;
    H.fullEl.style.opacity = "0";
  }
  function size(H) { var r = H.box.getBoundingClientRect(), w = Math.max(1, Math.round(r.width)), h = Math.max(1, Math.round(r.height));
    if (H.w !== w || H.h !== h) { H.w = w; H.h = h; H.dirty = 2; if (H.A && H.fitW && (Math.abs(H.fitW - w) > 2 || Math.abs(H.fitH - h) > 2)) { fit(H); if (H.ready) mount(H); } } }
  /* the open room's light on the band: a soft lilac glow where its name is engraved */
  function bandH(H) { var b = H.A.band; if (!b) return null; if (!H.bH) { H.bH = planeH(H.A.P, b.centre, b.e1, b.e2); H.bHi = inv3(H.bH); } return H.bH; }
  function bandAngle(H, x, y) { if (!bandH(H)) return null; var q = ap3(H.bHi, x, y); return Math.atan2(q[1], q[0]) * 180 / Math.PI; }
  function bandRoom(H, x, y) { var b = H.A.band, a = bandAngle(H, x, y); if (a == null) return -1; var i = Math.round((a - b.first) / b.step); return ((i % b.n) + b.n) % b.n; }
  function bandPoint(H, i, r) { var b = H.A.band, a = (b.first + i * b.step) * Math.PI / 180; return ap3(bandH(H), (r || b.r) * Math.cos(a), (r || b.r) * Math.sin(a)); }
  function glowAt(H, el, x, y, r, op, depth) { var p = ap3(H.F, x, y), d = (depth || 0) * H.k, s = (PERSP - d) / PERSP, R = r * H.k;
    p = [H.cst[0] + (p[0] - H.cst[0]) * s, H.cst[1] + (p[1] - H.cst[1]) * s];
    el.style.width = el.style.height = (2 * R).toFixed(1) + "px"; el.style.transform = (d ? "translateZ(" + d.toFixed(2) + "px) " : "") + "translate(" + (p[0] - R).toFixed(1) + "px," + (p[1] - R).toFixed(1) + "px)"; el.style.opacity = op.toFixed(3); }
  function draw(H, t0, dt) {
    if (!H.A) return false; if (!H.ready || !H.inst) return true;
    var calm = still() || resting(), A = H.A, moving = H.inst.tick(t0, dt, calm) || false;
    var T0 = H.tilt; T0.vx += (40 * (T0.gx - T0.x) - 9 * T0.vx) * dt; T0.x += T0.vx * dt; T0.vy += (40 * (T0.gy - T0.y) - 9 * T0.vy) * dt; T0.y += T0.vy * dt;
    spring(H.wob, 0, dt, 32, 3.2); spring(H.sink, 0, dt, 90, 11);
    var ry = T0.x * 7 + (calm ? 0 : 1.6 * Math.sin(t0 * 0.35)) + H.wob.x * 2.2, rx = -T0.y * 5 + (calm ? 0 : 0.8 * Math.sin(t0 * 0.27 + 1)), sc = 1 - 0.018 * Math.max(0, H.sink.x);
    H.tiltEl.style.transform = "rotateX(" + rx.toFixed(3) + "deg) rotateY(" + ry.toFixed(3) + "deg) scale(" + sc.toFixed(4) + ")";
    if (H.sheenEl) H.sheenEl.style.backgroundPosition = (50 + ry * 6).toFixed(1) + "% " + (50 - rx * 6).toFixed(1) + "%";
    if (H.ptr && H.ptr.dirty) { H.ptr.dirty = false; var hh = hitAt(H, H.ptr), o = hh ? hh.part : null; if (o !== H.hov) { H.hov = o; H.stage.style.cursor = o ? "pointer" : "grab"; if (o && H.inst.hover) H.inst.hover(o, hh); } }
    var fidget = Math.abs(H.wob.v) > 0.01 || Math.abs(H.sink.v) > 0.01;
    H.L.forEach(function (Ly, i) {
      spring(Ly.pop, 0, dt, 120, 10); if (Math.abs(Ly.pop.v) > 0.01) fidget = true;
      var ex = null; if (Math.abs(Ly.pop.x) > 0.0005 && Ly.popAt) { var c = ap3(H.F, Ly.popAt[0], Ly.popAt[1]); ex = mul3(T3(c[0], c[1]), mul3(S3(1 + 0.05 * Ly.pop.x), T3(-c[0], -c[1]))); }
      if (Ly.kind === "spin") { Ly.M = spinM(Ly, A.P, Ly.ang); Ly.Mi = inv3(Ly.M); if (Ly.el) place(H, Ly.el, Ly.M, Ly.box, Ly.depth, ex); }
      else if (Ly.el) { Ly.M = null; place(H, Ly.el, I3, Ly.box, Ly.depth, ex); }
      if (Ly.els) { spring(Ly.fade, Ly.state, dt, 160, 22); Ly.els.forEach(function (e, j) { place(H, e, I3, Ly.boxes[j], Ly.depth, ex); e.style.opacity = String(Math.max(0, Math.min(1, j ? Ly.fade.x : 1 - Ly.fade.x))); }); if (Math.abs(Ly.fade.v) > 0.01) fidget = true; }
      if (Ly.orbits) orbitDraw(H, Ly);
      if (Ly.kind === "marks") marksDraw(H, Ly);
    });
    if (H.lampEl) { place(H, H.lampEl, I3, A.lamps.box, 0.02, null); var li = H.lampOn == null ? roomOpen(H.pg) : H.lampOn, lp = A.lamps.at[li] || A.lamps.at[0], lr = A.lamps.r * 1.6;
      H.lampEl.style.clipPath = "circle(" + (lr * H.k).toFixed(1) + "px at " + ((lp[0] - A.lamps.box[0]) * H.k).toFixed(1) + "px " + ((lp[1] - A.lamps.box[1]) * H.k).toFixed(1) + "px)"; }
    /* the lilac light on what the pointer rests on */
    var hv = H.hov && H.inst.glows && H.inst.glows.test(H.hov) ? partInfo(H, H.hov) : null; H.glowS = H.glowS || { x: 0, v: 0 }; spring(H.glowS, hv ? 1 : 0, dt, 60, 12);
    if (hv) H.glowAt = hv; if (H.glowAt) { var q = H.glowAt.q, P0 = H.glowAt.Ly.M ? ap3(H.glowAt.Ly.M, q.cx, q.cy) : [q.cx, q.cy]; glowAt(H, H.glowEl, P0[0], P0[1], Math.max(14, q.r * 0.75), 0.75 * Math.max(0, H.glowS.x), H.glowAt.Ly.depth + 0.05); }
    if (Math.abs(H.glowS.v) > 0.01) fidget = true;
    /* the open room, lit on its band */
    if (A.band) { var ri = roomOpen(H.pg), bp = bandPoint(H, ri); H.markS = H.markS || { x: 0, v: 0 }; spring(H.markS, 1, dt, 30, 8); glowAt(H, H.markEl, bp[0], bp[1], 34, (H.nt ? 0.85 : 0.6) * H.markS.x * (calm ? 1 : 0.9 + 0.1 * Math.sin(t0 * 2.2)), 0.2); }
    var tilting = Math.abs(T0.vx) + Math.abs(T0.vy) > 0.001 || Math.abs(T0.gx - T0.x) + Math.abs(T0.gy - T0.y) > 0.001;
    return moving || tilting || fidget || !calm;
  }
  function orbitDraw(H, Ly) {
    var A = H.A, P = A.P, fx = Ly.fx, bw = H.fitW, bh = H.fitH, dpr = Math.min(2.5, W.devicePixelRatio || 1);
    if (fx.width !== Math.round(bw * dpr)) { fx.width = Math.round(bw * dpr); fx.height = Math.round(bh * dpr); fx.style.width = bw + "px"; fx.style.height = bh + "px"; }
    var g = fx.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, bw, bh); var sunW = pr(P, [0, 0, 1.3])[2];
    Ly.orbits.forEach(function (o) { var a = o.a0 + o.ang, c = [o.axis_point[0] + o.r * Math.cos(a), o.axis_point[1] + o.r * Math.sin(a), o.axis_point[2]], p = pr(P, c), p0 = pr(P, o.centre), q0 = pr(P, o.axis_point);
      var s0 = ap3(H.F, q0[0], q0[1]), s1 = ap3(H.F, p[0], p[1]), gr = g.createLinearGradient(s0[0], s0[1], s1[0], s1[1]);
      gr.addColorStop(0, H.nt ? "rgba(150,146,170,.9)" : "rgba(236,234,244,.95)"); gr.addColorStop(1, H.nt ? "rgba(96,92,114,.9)" : "rgba(176,172,190,.95)");
      g.strokeStyle = gr; g.lineWidth = Math.max(1, 0.014 * 380 * H.k * 1.0); g.lineCap = "round"; g.beginPath(); g.moveTo(s0[0], s0[1]); g.lineTo(s1[0], s1[1]); g.stroke();
      place(H, o.el, T3(p[0] - p0[0], p[1] - p0[1]), o.box, 0.3, null); o.el.style.zIndex = p[2] < sunW ? "6" : "3"; });
  }
  function marksDraw(H, Ly) {
    var A = H.A, P = A.P, sp = H.lay.sphere, fx = Ly.fx, k = H.k, b = sp.box, w = (b[2] - b[0]), h = (b[3] - b[1]), dpr = Math.min(2.5, W.devicePixelRatio || 1);
    if (fx.width !== Math.round(w * k * dpr)) { fx.width = Math.round(w * k * dpr); fx.height = Math.round(h * k * dpr); fx.style.width = (w * k) + "px"; fx.style.height = (h * k) + "px"; }
    place(H, fx, I3, b, sp.depth, null);
    var g = fx.getContext("2d"); g.setTransform(dpr * k, 0, 0, dpr * k, -b[0] * dpr * k, -b[1] * dpr * k); g.clearRect(b[0], b[1], w, h);
    var ce = Ly.centre, a = Ly.ang, ca = Math.cos(a), sa = Math.sin(a), cw = pr(P, ce)[2];
    function rot(p) { var x = p[0] - ce[0], y = p[1] - ce[1]; return [ce[0] + x * ca - y * sa, ce[1] + x * sa + y * ca, p[2]]; }
    function face(p) { var R = Math.hypot(p[0] - ce[0], p[1] - ce[1], p[2] - ce[2]) || 1, f = pr(P, p)[2]; return (cw - f) / R; }   /* >0: on the near side */
    g.lineCap = "round"; g.lineJoin = "round";
    Ly.lines.forEach(function (L0) { var pts = L0.map(rot); for (var i = 0; i + 1 < pts.length; i++) { var f = Math.min(face(pts[i]), face(pts[i + 1])); if (f <= 0.02) continue; var p1 = pr(P, pts[i]), p2 = pr(P, pts[i + 1]);
      g.globalAlpha = Math.min(1, f / 0.25); g.strokeStyle = H.nt ? "rgba(178,172,200,1)" : "rgba(244,243,250,1)"; g.lineWidth = 2.2; g.beginPath(); g.moveTo(p1[0], p1[1]); g.lineTo(p2[0], p2[1]); g.stroke(); } });
    Ly.stars.forEach(function (s) { var p = rot(s), f = face(p); if (f <= 0.02) return; var q = pr(P, p), r = Math.max(1.4, s[3] * 380 * 1.1); g.globalAlpha = Math.min(1, f / 0.25);
      var gr = g.createRadialGradient(q[0] - r * 0.3, q[1] - r * 0.3, 0, q[0], q[1], r * (H.nt && s[4] ? 2.4 : 1));
      if (H.nt && s[4]) { gr.addColorStop(0, "rgba(246,240,255,1)"); gr.addColorStop(0.35, "rgba(200,176,255,.9)"); gr.addColorStop(1, "rgba(150,110,255,0)"); }
      else { gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.6, H.nt ? "rgba(150,146,170,1)" : "rgba(214,211,226,1)"); gr.addColorStop(1, H.nt ? "rgba(70,66,86,.9)" : "rgba(128,124,146,.95)"); }
      g.fillStyle = gr; g.beginPath(); g.arc(q[0], q[1], r * (H.nt && s[4] ? 2.4 : 1), 0, 6.2832); g.fill(); });
    g.globalAlpha = 1;
  }
  function hitAt(H, e) {
    if (!H.A || !H.ready) return null; var r = H.stage.getBoundingClientRect(), p = ap3(H.Fi, e.clientX - r.left, e.clientY - r.top);
    for (var i = H.L.length - 1; i >= 0; i--) { var Ly = H.L[i]; if (Ly.orbits) { for (var j = 0; j < Ly.orbits.length; j++) { var o = Ly.orbits[j], a = o.a0 + o.ang, c = pr(H.A.P, [o.axis_point[0] + o.r * Math.cos(a), o.axis_point[1] + o.r * Math.sin(a), o.axis_point[2]]);
          if (Math.hypot(p[0] - c[0], p[1] - c[1]) < Math.max(18, (o.box[2] - o.box[0]) * 0.6)) return { part: "pl" + o.i, layer: Ly.name, x: p[0], y: p[1] }; } continue; }
      if (!Ly.idm) continue; var q = Ly.M ? ap3(Ly.Mi, p[0], p[1]) : p, v = Ly.idm.at(q[0], q[1]); if (v) return { part: H.A.parts[v - 1], layer: Ly.name, x: p[0], y: p[1], rx: q[0], ry: q[1] }; }
    return null;
  }
  function pop(H, h) { var Ly = h && H.lay[h.layer]; if (Ly) { Ly.popAt = [h.x, h.y]; Ly.pop.v += 9; } H.sink.v += 6; }

  /* ---------- what each instrument does ---------- */
  function rot0() { return { x: 0, v: 0, goal: 0, free: false }; }
  function turnSpring(r, dt, k, c) { if (r.free) { r.v *= Math.exp(-dt * 1.3); r.x += r.v * dt; if (Math.abs(r.v) < 0.08) { r.free = false; r.goal = r.x; } return true; } spring(r, r.goal, dt, k || 16, c || 6); return Math.abs(r.v) > 0.002 || Math.abs(r.goal - r.x) > 0.0008; }
  function nearest(cur, want, period) { return want + Math.round((cur - want) / period) * period; }
  var DEG = Math.PI / 180, BEH = {};
  BEH._ = function () { return { tick: function () { return false; }, glows: /^$/ }; };
  BEH.turret = function (H, ctx) {
    var dr = H.lay.drum, r = rot0(), st = 72 * DEG;
    return { glows: /^(cup\d|heart)$/,
      tick: function (t, dt, calm) { var m = turnSpring(r, dt, 18, 6.5); dr.ang = r.x + (calm ? 0 : 0.012 * Math.sin(t * 0.6)); return m; },
      hover: function (o) { if (/^cup/.test(o)) r.v += 0.25; },
      press: function (o) { snd(); if (/^cup/.test(o)) { var i = +o.slice(3); r.free = false; r.goal = nearest(r.x, -i * st, 2 * Math.PI); var ms = models(); ctx.say(ms[i] ? t("model") + ": " + ms[i] : t("none")); return; }
        if (o === "heart") { r.free = true; r.v += (Math.random() < 0.5 ? -1 : 1) * 9; return; } r.free = false; r.goal = nearest(r.x, r.x - st, st); },
      drag: function (dx) { r.free = true; r.v -= dx * 26; } };
  };
  BEH.movement = function (H, ctx) {
    var big = H.lay.big, L = H.lay.left, R = H.lay.right, a = 0, w = 0, kick = 0, nud = { x: 0, v: 0 }, ratio = 30 / 16;
    return { glows: /^(left|right|big)$/,
      tick: function (t, dt, calm) { w += ((calm ? 0 : 0.16) - w) * Math.min(1, dt * 0.8); kick *= Math.exp(-dt * 1.1); a += (w + kick) * dt; spring(nud, 0, dt, 40, 5);
        big.ang = a + nud.x * 0.05; L.ang = -(a + nud.x * 0.05) * ratio; R.ang = -(a + nud.x * 0.05) * ratio; return Math.abs(kick) > 0.01 || Math.abs(nud.v) > 0.01 || !calm; },
      hover: function () { nud.v += 0.8; },
      press: function (o) { snd(); var ps = blendParts(); if (o === "left" || o === "right") { var i = o === "left" ? 0 : 1; nud.v += 6; kick += 1.6; ctx.say(ps[i] ? t("model") + ": " + ps[i] : t("pick")); return; }
        if (o === "big") { kick += 5; ctx.say(ps.length ? ps.join(" \u00b7 ") : t("pick")); return; } nud.v += 3; },
      drag: function (dx) { kick += dx * 14; } };
  };
  function roomsBand(H, ctx, o) {   /* the rooms named round a band: a press on a name opens its room; the turning part turns to it */
    var r = rot0(), cur = -1, layer = o.layer ? H.lay[o.layer] : null, b = H.A.band;
    var api = { glows: o.glows || /^$/,
      tick: function (t, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; if (layer && o.turnTo) { r.free = false; r.goal = nearest(r.x, -i * b.step * DEG * o.turnTo, 2 * Math.PI); } }
        var m = turnSpring(r, dt, 12, 5); if (layer) layer.ang = r.x + (calm ? 0 : (o.idle || 0) * t); var m2 = o.tick ? o.tick(t, dt, calm) : false; return m || m2 || !calm; },
      hover: function (p) { if (o.hover) o.hover(p); },
      press: function (p, h) { snd(); if (p === "band" && h) { var i = bandRoom(H, h.x, h.y); if (i >= 0) { openRoom(ctx.pg, i); sayRoom2(ctx, i); } return; } if (o.press && o.press(p, h)) return; if (layer) { r.free = true; r.v += 1.5; } },
      drag: function (dx) { if (layer) { r.free = true; r.v -= dx * 8; } } };
    return api;
  }
  BEH.starchart = function (H, ctx) { return roomsBand(H, ctx, { layer: "wheel", turnTo: 1, idle: 0.004, glows: /^(pole)$/, press: function (p) { if (p === "pole") { H.wob.v += 4; return true; } return false; } }); };
  BEH.watch = function (H, ctx) {
    var g1 = H.lay.g1, g2 = H.lay.g2, g3 = H.lay.g3, bal = H.lay.bal, a = 0, kick = 0, amp = { x: 0.5, v: 0 }, ph = 0;
    return roomsBand(H, ctx, { glows: /^(g1|g2|g3|bal)$/,
      tick: function (t, dt, calm) { var s = calm ? 0 : 1; kick *= Math.exp(-dt * 1.2); a += (0.22 * s + kick) * dt; g1.ang = a; g2.ang = -a * 1.6; g3.ang = a * 2.1;
        ph += dt * 2 * Math.PI / 1.1 * (s || (Math.abs(amp.x - 0.5) > 0.02 ? 1 : 0)); spring(amp, 0.5, dt, 1.4, 1.1); bal.ang = s ? amp.x * Math.sin(ph) : 0; return Math.abs(kick) > 0.01; },
      press: function (p) { if (p === "bal") { amp.v += 3; return true; } if (/^g\d$/.test(p)) { kick += 3.5; return true; } if (p === "bridge") { H.wob.v += 3; return true; } return false; } });
  };
  BEH.dial = function (H, ctx) {
    var lev = { x: 0, v: 0 }, lv = H.lay.lever, face = H.lay.face, clicks = 0;
    var api = roomsBand(H, ctx, { layer: "face", turnTo: 1, glows: /^(knob|lever)$/,
      tick: function (t, dt) { spring(lev, 0, dt, 40, 5); lv.ang = lev.x * 0.35; return Math.abs(lev.v) > 0.01; },
      press: function (p) { if (p === "lever") { lev.v += 7; return true; } if (p === "knob") { clicks++; face.ang += 3.6 * DEG; return false; } return false; } });
    return api;
  };
  BEH.gyro = function (H, ctx) {
    var outer = H.lay.outer, rotor = H.lay.rotor, r = rot0(), w = 1.2, ra = 0, cur = -1;   /* (her star turns on the rotor's face: a calm spin at rest) */
    function aim(i) { r.free = false; r.goal = nearest(r.x, i * 45 * DEG, 2 * Math.PI); }
    return { glows: /^(s\d|rotor)$/,
      tick: function (t, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aim(i); } w += ((calm ? 0 : 1.2) - w) * Math.min(1, dt * 0.3); ra += w * dt; rotor.ang = ra; var m = turnSpring(r, dt, 12, 4.5); outer.ang = r.x; return m || w > 0.01; },
      hover: function (o) { if (o === "rotor") w += 0.8; },
      press: function (o) { snd(); if (/^s\d$/.test(o)) { var i = +o.slice(1); openRoom(ctx.pg, i); aim(i); sayRoom2(ctx, i); return; } if (o === "rotor") { w += 10; return; } if (o === "outer") { r.free = true; r.v += 3; return; } H.wob.v += 3; },
      drag: function (dx) { r.free = true; r.v += dx * 8; } };
  };
  BEH.panel = function (H, ctx) {
    var sel = H.lay.sel, k0 = H.lay.kb0, k1 = H.lay.kb1, nd = H.lay.needle, tg = [H.lay.tg0, H.lay.tg1, H.lay.tg2], r = rot0(), ned = { x: 0, v: 0 }, cur = -1;
    function selAng(i) { return ((200 - i * (220 / 7)) - 90) * DEG; }
    return { glows: /^(lamp\d|sel|kb0|kb1|tg\d|meter)$/,
      tick: function (t, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { if (cur >= 0) ned.v += 3; cur = i; r.free = false; r.goal = nearest(r.x, selAng(i), 2 * Math.PI); }
        var m = turnSpring(r, dt, 14, 5); sel.ang = r.x; spring(ned, calm ? 0 : 0.12 * Math.sin(t * 1.7), dt, 16, 3); nd.ang = ned.x; return m || Math.abs(ned.v) > 0.01 || !calm; },
      hover: function (o) { if (o === "meter") ned.v += 1; },
      press: function (o) { snd(); var m = /^lamp(\d)$/.exec(o); if (m) { var i = +m[1]; openRoom(ctx.pg, i); sayRoom2(ctx, i); return; }
        if (o === "sel") { var n = roomNames(ctx.pg).length || 8, to = (cur + 1) % n; openRoom(ctx.pg, to); sayRoom2(ctx, to); return; }
        if (o === "kb0") { k0.ang -= 30 * DEG; ned.v += 2; return; } if (o === "kb1") { k1.ang -= 30 * DEG; ned.v += 2; return; }
        var q = /^tg(\d)$/.exec(o); if (q) { var L0 = tg[+q[1]]; L0.state = L0.state ? 0 : 1; ned.v += 4; return; } ned.v += 5; },
      drag: function (dx) { r.free = true; r.v -= dx * 6; } };
  };
  BEH.orrery = function (H, ctx) {
    var Ly = H.lay.planets, burst = 0, cur = -1;
    return { glows: /^(pl\d|sun)$/,
      tick: function (t, dt, calm) { burst *= Math.exp(-dt * 1.2); Ly.orbits.forEach(function (o) { o.ang += ((calm ? 0 : 0.32 / Math.pow(0.38 + o.i * 0.15, 1.5)) + burst) * dt * 0.5; }); return Math.abs(burst) > 0.01 || !calm; },
      press: function (o) { snd(); var m = /^pl(\d)$/.exec(o); if (m) { var i = +m[1]; openRoom(ctx.pg, i); sayRoom2(ctx, i); burst += 0.6; return; } if (o === "sun") { burst += 3; return; } H.wob.v += 3; },
      drag: function (dx) { burst += dx * 10; } };
  };
  BEH.book = function (H, ctx) {
    var words = H.lay.words;
    return { glows: /^(right|left|clasp|ribbon)$/,
      tick: function () { return false; },
      press: function (o, h) { snd(); var n = roomNames(ctx.pg).length || 6, cur = roomOpen(ctx.pg);
        if (o === "right") { var to = Math.min(n - 1, cur + 1); openRoom(ctx.pg, to); sayRoom2(ctx, to); if (words) { words.popAt = [h.x, h.y]; words.pop.v += 6; } return; }
        if (o === "left") { var bk = Math.max(0, cur - 1); openRoom(ctx.pg, bk); sayRoom2(ctx, bk); return; } H.wob.v += 3; },
      drag: function (dx) { var n = roomNames(ctx.pg).length || 6, cur = roomOpen(ctx.pg); if (Math.abs(dx) > 0.05) { var to = Math.max(0, Math.min(n - 1, cur + (dx < 0 ? 1 : -1))); if (to !== cur) { openRoom(ctx.pg, to); sayRoom2(ctx, to); } } } };
  };
  BEH.globe = function (H, ctx) {
    var mk2 = H.lay.marks, v = 0;
    return roomsBand(H, ctx, { glows: /^(globe)$/,
      tick: function (t, dt, calm) { v *= Math.exp(-dt * 0.9); if (mk2) mk2.ang += ((calm ? 0 : 0.1) + v) * dt; return Math.abs(v) > 0.01; },
      press: function (p) { if (p === "globe") { v += 4; return true; } return false; } });
  };
