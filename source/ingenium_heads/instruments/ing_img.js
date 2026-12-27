  /* ---------- the approved pictures, in layers (27 December 2026) ----------
     The owner's words, of a live redraw of her approved instruments: "These are not the designs that I approved of. Please stop and put
     the ones that I chose and not this mess." So each instrument here is the very picture she approved (Blender, Cycles; refined at her
     word the same day: "the light silver metal is too smooth and glossy ... they all need to be sharpened and look more crisp and sharp"),
     cut into layers (ing_layers.py): what turns is a layer of its own, turned in its own plane as the camera saw it (the plane's
     homography, H R H^-1), so that at rest the instrument is the picture itself and in motion its wheels, dials and knobs turn as they
     would. Around them: a lean toward the pointer with the layers a little apart (popped-out depth), a slow sway, a sink and a sound on a
     press, a lilac light on what the pointer rests on, a sheen that follows the lean, and the open room lit. */
  var IMG = null;
  var IMGWAIT = null;
  function imgs() {   /* the pictures: given whole (a trial), or in the page's own block, kept beside the page and fetched once (ingFill) */
    if (IMG) return IMG; if (W.ING_INST_IMG) { IMG = W.ING_INST_IMG; return IMG; }
    var el = D.getElementById("ing-scene-instruments"); if (!el) return null;
    var txt = (el.textContent || "").trim(); if (txt.length > 16 && txt.charAt(0) === "{") { try { IMG = JSON.parse(txt); } catch (e) { IMG = null; } return IMG; }
    if (!IMGWAIT && typeof W.ingFill === "function" && el.getAttribute("data-defer")) {
      IMGWAIT = W.ingFill("ing-scene-instruments").then(function () { var s2 = (el.textContent || "").trim(); if (s2.charAt(0) === "{") { try { IMG = JSON.parse(s2); } catch (e) {} } if (IMG) makeAll(); }, function () {}); }
    return null; }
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
  function fit(H) { var A = H.A, bw = H.box.clientWidth || 300, bh = H.box.clientHeight || 300;
    if (A.exact) { var k0 = bh / A.size; H.k = k0; H.F = mul3(T3(bw / 2 - k0 * A.size / 2, 0), S3(k0)); H.Fi = inv3(H.F); H.cst = [bw / 2, bh / 2]; H.fitW = bw; H.fitH = bh; return; }   /* (Adamas's holders: the scene's own frame) */
    var b = A.box, w = b[2] - b[0], h = b[3] - b[1], k = Math.min(bw * 0.985 / w, bh * 0.985 / h);
    H.k = k; H.F = mul3(T3((bw - k * w) / 2 - k * b[0], (bh - k * h) / 2 - k * b[1]), S3(k)); H.Fi = inv3(H.F); H.cst = [bw / 2, bh / 2]; H.fitW = bw; H.fitH = bh; }
  function place(H, el, M, at, depth, extra) {
    /* element (its CSS size the crop's size times k) -> picture -> moved -> stage, with its depth apart and its size made good for the depth */
    var k = H.k, d = (depth || 0) * k, s = (PERSP - d) / PERSP, G = mul3(H.F, mul3(M || I3, mul3(T3(at[0], at[1]), S3(1 / k))));
    if (extra) G = mul3(extra, G);
    G = mul3(T3(H.cst[0], H.cst[1]), mul3(S3(s), mul3(T3(-H.cst[0], -H.cst[1]), G)));
    el.style.transform = (d ? "translateZ(" + d.toFixed(2) + "px) " : "") + css(G); }
  function sprite(cls) { var e = mk("div", "iil-glow " + (cls || "")); e.style.opacity = "0"; return e; }
  function partInfo(H, part) {
    var mm = /^cup(\d)$/.exec(part || "");   /* (the bookwheel: a book carried round the wheel, lit where it is now) */
    if (mm) for (var j = 0; j < H.L.length; j++) { var L2 = H.L[j]; if (!L2.upright || !L2.orbits) continue; var o = L2.orbits[+mm[1]]; if (!o) continue;
      var p = pr(H.A.P, orbPt(o)), p0 = pr(H.A.P, o.centre), b = o.box;
      return { Ly: { depth: L2.depth, M: null }, q: { cx: (b[0] + b[2]) / 2 + p[0] - p0[0], cy: (b[1] + b[3]) / 2 + p[1] - p0[1], r: Math.max(b[2] - b[0], b[3] - b[1]) / 2 } }; }
    for (var i = H.L.length - 1; i >= 0; i--) { var Ly = H.L[i]; if (!Ly.idm) continue; var q = Ly.idm.info[H.A.parts.indexOf(part) + 1]; if (q) return { Ly: Ly, q: q }; } return null; }
  function sayRoom2(ctx, i) { var n = roomNames(ctx.pg); ctx.say(t("room") + " " + (i + 1) + " \u00b7 " + (n[i] || "")); }
  function build(H) {
    var id = chosen(H.pg), nt = night(); if (H.inst && H.id === id && H.nt === nt) return;
    H.id = id; H.nt = nt; var A = lookOf(id, nt); H.A = A; H.ready = false; H.inst = null; var gen = (H.gen = (H.gen || 0) + 1);
    H.lampIm = H.lampEl = H.fxEl = null; H.lampOn = H.lampFlick = null;   /* (nothing of the instrument shown before: its lamps, its paint) */
    H.stage.textContent = ""; H.box.setAttribute("data-instrument", id); paintPicker(H);
    var ctx = { pg: H.pg, night: nt, say: function (s) { H.say.textContent = s || ""; H.box.classList.add("is-saying"); clearTimeout(H.sayT); H.sayT = setTimeout(function () { H.box.classList.remove("is-saying"); }, 4200); } };
    H.ctx = ctx; H.say.textContent = H.base(); if (PAGES[H.pg] && PAGES[H.pg].kind === "holder") holdTell(H, A); if (!A) return;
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
    if (A.fx || A.card || H.id === "forks") { H.fxEl = mk("canvas", "iil-fx iil-paint"); tilt.appendChild(H.fxEl); }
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
      else if (Ly.el) { if (Ly.lift) { Ly.M = T3(0, -Ly.lift); Ly.Mi = T3(0, Ly.lift); } else Ly.M = null; place(H, Ly.el, Ly.M || I3, Ly.box, Ly.depth, ex); }
      if (Ly.els) { spring(Ly.fade, Ly.state, dt, 160, 22); Ly.els.forEach(function (e, j) { place(H, e, I3, Ly.boxes[j], Ly.depth, ex); e.style.opacity = String(Math.max(0, Math.min(1, j ? Ly.fade.x : 1 - Ly.fade.x))); }); if (Math.abs(Ly.fade.v) > 0.01) fidget = true; }
      if (Ly.orbits) orbitDraw(H, Ly);
      if (Ly.kind === "marks") marksDraw(H, Ly);
    });
    if (H.lampEl) { place(H, H.lampEl, I3, A.lamps.box, 0.02, null); var li = H.lampOn == null ? roomOpen(H.pg) : H.lampOn;
      if (A.lamps.boxes) { var bq = A.lamps.boxes[li] || A.lamps.boxes[0], lb = A.lamps.box, k2 = H.k;   /* (a valve: its own box) */
        H.lampEl.style.clipPath = "inset(" + [(bq[1] - lb[1]) * k2, (lb[2] - bq[2]) * k2, (lb[3] - bq[3]) * k2, (bq[0] - lb[0]) * k2].map(function (v) { return Math.max(0, v).toFixed(1) + "px"; }).join(" ") + ")";
        H.lampEl.style.opacity = String(H.lampFlick == null ? 1 : H.lampFlick); }
      else { var lp = A.lamps.at[li] || A.lamps.at[0], lr = A.lamps.r * 1.6;
        H.lampEl.style.clipPath = "circle(" + (lr * H.k).toFixed(1) + "px at " + ((lp[0] - A.lamps.box[0]) * H.k).toFixed(1) + "px " + ((lp[1] - A.lamps.box[1]) * H.k).toFixed(1) + "px)"; } }
    if (H.fxEl && H.inst.paint) { var dpr2 = Math.min(2.5, W.devicePixelRatio || 1), fc = H.fxEl; if (fc.width !== Math.round(H.fitW * dpr2)) { fc.width = Math.round(H.fitW * dpr2); fc.height = Math.round(H.fitH * dpr2); fc.style.width = H.fitW + "px"; fc.style.height = H.fitH + "px"; }
      var gx = fc.getContext("2d"); gx.setTransform(dpr2, 0, 0, dpr2, 0, 0); gx.clearRect(0, 0, H.fitW, H.fitH); if (H.inst.paint(H, gx, t0, calm)) fidget = true; }
    /* the lilac light on what the pointer rests on */
    var hv = H.hov && H.inst.glows && H.inst.glows.test(H.hov) ? partInfo(H, H.hov) : null; H.glowS = H.glowS || { x: 0, v: 0 }; spring(H.glowS, hv ? 1 : 0, dt, 60, 12);
    if (hv) H.glowAt = hv; if (H.glowAt) { var q = H.glowAt.q, P0 = H.glowAt.Ly.M ? ap3(H.glowAt.Ly.M, q.cx, q.cy) : [q.cx, q.cy]; glowAt(H, H.glowEl, P0[0], P0[1], Math.max(14, q.r * 0.75), 0.75 * Math.max(0, H.glowS.x), H.glowAt.Ly.depth + 0.05); }
    if (Math.abs(H.glowS.v) > 0.01) fidget = true;
    /* the open room, lit on its band */
    if (A.band) { var ri = roomOpen(H.pg), bp = bandPoint(H, ri); H.markS = H.markS || { x: 0, v: 0 }; spring(H.markS, 1, dt, 30, 8); glowAt(H, H.markEl, bp[0], bp[1], 34, (H.nt ? 0.85 : 0.6) * H.markS.x * (calm ? 1 : 0.9 + 0.1 * Math.sin(t0 * 2.2)), 0.2); }
    var tilting = Math.abs(T0.vx) + Math.abs(T0.vy) > 0.001 || Math.abs(T0.gx - T0.x) + Math.abs(T0.gy - T0.y) > 0.001;
    return moving || tilting || fidget || !calm;
  }
  function orbPt(o) { var a = o.a0 + o.ang, e1 = o.e1 || [1, 0, 0], e2 = o.e2 || [0, 1, 0], ap = o.axis_point, ca = Math.cos(a) * o.r, sa = Math.sin(a) * o.r;
    return [ap[0] + ca * e1[0] + sa * e2[0], ap[1] + ca * e1[1] + sa * e2[1], ap[2] + ca * e1[2] + sa * e2[2]]; }
  function orbitDraw(H, Ly) {
    var A = H.A, P = A.P, fx = Ly.fx, bw = H.fitW, bh = H.fitH, dpr = Math.min(2.5, W.devicePixelRatio || 1);
    if (fx.width !== Math.round(bw * dpr)) { fx.width = Math.round(bw * dpr); fx.height = Math.round(bh * dpr); fx.style.width = bw + "px"; fx.style.height = bh + "px"; }
    var g = fx.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, bw, bh); var sunW = pr(P, [0, 0, 1.3])[2];
    Ly.orbits.forEach(function (o) { var c = orbPt(o), p = pr(P, c), p0 = pr(P, o.centre), q0 = pr(P, o.axis_point);
      if (Ly.upright) { place(H, o.el, T3(p[0] - p0[0], p[1] - p0[1]), o.box, Ly.depth + 0.4, null); return; }   /* (the bookwheel's books: before the wheel, as rendered) */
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
    for (var i = H.L.length - 1; i >= 0; i--) { var Ly = H.L[i]; if (Ly.orbits) { for (var j = 0; j < Ly.orbits.length; j++) { var o = Ly.orbits[j], c = pr(H.A.P, orbPt(o)), c0 = pr(H.A.P, o.centre), dx = c[0] - c0[0], dy = c[1] - c0[1];
          if (Ly.upright) { var bx = o.box; if (p[0] >= bx[0] + dx && p[0] <= bx[2] + dx && p[1] >= bx[1] + dy && p[1] <= bx[3] + dy) return { part: "cup" + o.i, layer: Ly.name, x: p[0], y: p[1] }; continue; }
          if (Math.hypot(p[0] - c[0], p[1] - c[1]) < Math.max(18, (o.box[2] - o.box[0]) * 0.6)) return { part: "pl" + o.i, layer: Ly.name, x: p[0], y: p[1] }; } continue; }
      if (!Ly.idm) continue; var q = Ly.M ? ap3(Ly.Mi, p[0], p[1]) : p, v = Ly.idm.at(q[0], q[1]); if (v) return { part: H.A.parts[v - 1], layer: Ly.name, x: p[0], y: p[1], rx: q[0], ry: q[1] }; }
    return null;
  }
  function px2st(H, p) { return ap3(H.F, p[0], p[1]); }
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
  /* ---------- Mentes's new options (27 December 2026): five places, one for each model kept ---------- */
  function sayModel(ctx, i) { var ms = models(); ctx.say(ms[i] ? t("model") + ": " + ms[i] : t("none")); }
  BEH.cloches = function (H, ctx) {   /* crystal minds under glass: a press lifts a bell, and the mind beneath it is named */
    var bells = [0, 1, 2, 3, 4].map(function (i) { return H.lay["bell" + i]; }), lift = bells.map(function () { return { x: 0, v: 0 }; }), hold = [0, 0, 0, 0, 0];
    return { glows: /^(cup\d|heart)$/,
      tick: function (t, dt, calm) { var m = false; bells.forEach(function (b, i) { hold[i] = Math.max(0, hold[i] - dt); spring(lift[i], hold[i] > 0 ? 1 : 0, dt, 24, 6.5); if (b) b.lift = Math.max(0, lift[i].x) * 60; if (Math.abs(lift[i].v) > 0.01 || hold[i] > 0) m = true; }); return m; },
      hover: function (o) { var mm = /^cup(\d)$/.exec(o); if (mm) lift[+mm[1]].v += 0.7; },
      press: function (o) { snd(); var mm = /^cup(\d)$/.exec(o); if (mm) { var i = +mm[1]; hold[i] = 1.3; sayModel(ctx, i); return; } if (o === "heart") { hold = [0.5, 0.7, 0.9, 1.1, 1.3]; return; } H.wob.v += 3; } };
  };
  BEH.bookwheel = function (H, ctx) {   /* the bookwheel: it turns a book to the top when pressed; its books stay level as it turns */
    var wh = H.lay.wheel, bk = H.lay.books, r = rot0(), st = 72 * DEG;
    return { glows: /^(cup\d|heart)$/,
      tick: function (t, dt, calm) { if (!calm && !r.free && Math.abs(r.goal - r.x) < 0.001) r.goal += dt * 0.025; var m = turnSpring(r, dt, 10, 5); if (wh) wh.ang = r.x; if (bk) bk.orbits.forEach(function (o) { o.ang = r.x; }); return m || !calm; },
      hover: function (o) { if (/^cup/.test(o)) r.v += 0.12; },
      press: function (o) { snd(); var mm = /^cup(\d)$/.exec(o); if (mm) { var i = +mm[1]; r.free = false; r.goal = nearest(r.x, -i * st, 2 * Math.PI); sayModel(ctx, i); return; }
        if (o === "heart") { r.free = true; r.v += 5; return; } r.free = true; r.v += 1.2; },
      drag: function (dx) { r.free = true; r.v -= dx * 9; } };
  };
  BEH.valves = function (H, ctx) {   /* the valves: the one pressed (or under the pointer) glows; the meter's needle answers */
    var nd = H.lay.needle, ned = { x: 0, v: 0 }; H.lampOn = 0;
    return { glows: /^(cup\d|meter|lamp)$/,
      tick: function (t, dt, calm) { spring(ned, calm ? 0 : 0.07 * Math.sin(t * 1.3), dt, 18, 3); if (nd) nd.ang = ned.x; H.lampFlick = calm ? 1 : 0.9 + 0.1 * Math.sin(t * 6.1 + Math.sin(t * 2.3) * 2); return !calm || Math.abs(ned.v) > 0.01; },
      hover: function (o) { var mm = /^cup(\d)$/.exec(o); if (mm) H.lampOn = +mm[1]; },
      press: function (o) { snd(); var mm = /^cup(\d)$/.exec(o); if (mm) { var i = +mm[1]; H.lampOn = i; ned.v += 4; sayModel(ctx, i); return; } if (o === "meter") { ned.v += 6; return; } H.wob.v += 3; } };
  };
  /* ---------- Concordia's new options: one place for each model joined, and their joining ---------- */
  function sayPart(ctx, i) { var ps = blendParts(); ctx.say(ps[i] ? t("model") + ": " + ps[i] : t("pick")); }
  function sayBlend(ctx) { var ps = blendParts(); ctx.say(ps.length ? ps.join(" \u00b7 ") : t("pick")); }
  BEH.alembic = function (H, ctx) {   /* the alembic: bubbles rise in each flask, and drops fall from the still into the blend */
    var fx = H.A.fx || { bubbles: [] }, bub = [], drops = [], rings = [], boil = [1, 1, 0.5], dripT = 1.2, seed = 7;
    function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
    return { glows: /^(left|right|still|blend)$/,
      tick: function (t, dt, calm) { var s = calm ? 0 : 1; boil = boil.map(function (b, k) { return b + ((k === 2 ? 0.5 : 1) - b) * Math.min(1, dt * 0.5); });
        fx.bubbles.forEach(function (fb, k) { if (rnd() < dt * 3.2 * boil[k] * s) bub.push({ k: k, u: 0.2 + rnd() * 0.6, v: 0.95, r: 1.6 + rnd() * 2.6, w: rnd() * 6.28 }); });
        bub.forEach(function (b) { b.v -= dt * (0.22 + b.r * 0.04); b.w += dt * 5; }); bub = bub.filter(function (b) { return b.v > 0.08; });
        dripT -= dt * s; if (fx.drop && dripT <= 0) { drops.push({ y: 0, v: 0 }); dripT = 2.6 + rnd() * 1.5; }
        drops.forEach(function (d) { d.v += dt * 1.9; d.y += d.v * dt; if (d.y >= 1 && !d.done) { d.done = true; rings.push({ a: 0 }); } }); drops = drops.filter(function (d) { return d.y < 1; });
        rings.forEach(function (r) { r.a += dt * 1.6; }); rings = rings.filter(function (r) { return r.a < 1; }); return !!(s || bub.length || drops.length || rings.length); },
      paint: function (H, g) {
        fx.bubbles.forEach(function (fb, k) { var b0 = fb.box; bub.forEach(function (b) { if (b.k !== k) return; var x = b0[0] + (b0[2] - b0[0]) * (b.u + 0.04 * Math.sin(b.w)), y = b0[1] + (b0[3] - b0[1]) * b.v, q = px2st(H, [x, y]), r = b.r * H.k;
          var gr = g.createRadialGradient(q[0] - r * 0.35, q[1] - r * 0.35, 0, q[0], q[1], r); gr.addColorStop(0, "rgba(255,255,255,.95)"); gr.addColorStop(0.5, H.nt ? "rgba(214,196,255,.55)" : "rgba(236,230,255,.5)"); gr.addColorStop(1, "rgba(200,180,255,0)");
          g.fillStyle = gr; g.beginPath(); g.arc(q[0], q[1], r, 0, 6.2832); g.fill(); }); });
        if (fx.drop) { var a = fx.drop[0], b = fx.drop[1]; drops.forEach(function (d) { var q = px2st(H, [a[0] + (b[0] - a[0]) * d.y, a[1] + (b[1] - a[1]) * d.y]), r = 3.4 * H.k + 1;
            var gr = g.createRadialGradient(q[0] - r * 0.3, q[1] - r * 0.4, 0, q[0], q[1], r); gr.addColorStop(0, "rgba(240,232,255,1)"); gr.addColorStop(0.45, "rgba(150,110,250,.95)"); gr.addColorStop(1, "rgba(110,70,220,.2)");
            g.fillStyle = gr; g.beginPath(); g.ellipse(q[0], q[1], r * 0.8, r * 1.15, 0, 0, 6.2832); g.fill(); });
          rings.forEach(function (rr) { var q = px2st(H, b), R = (4 + 22 * rr.a) * H.k; g.strokeStyle = "rgba(220,206,255," + (0.7 * (1 - rr.a)).toFixed(3) + ")"; g.lineWidth = 1.2; g.beginPath(); g.ellipse(q[0], q[1], R, R * 0.32, 0, 0, 6.2832); g.stroke(); }); }
        return bub.length > 0 || drops.length > 0 || rings.length > 0; },
      press: function (o) { snd(); if (o === "left") { boil[0] = 4; sayPart(ctx, 0); return; } if (o === "right") { boil[1] = 4; sayPart(ctx, 1); return; }
        if (o === "still") { dripT = 0; boil = [3, 3, 1]; return; } if (o === "blend") { boil[2] = 4; sayBlend(ctx); return; } H.wob.v += 3; } };
  };
  BEH.harmonograph = function (H, ctx) {   /* the harmonograph: two pendulums, and the one figure their two motions draw on the card */
    var A = H.lay.penA, B = H.lay.penB, a = { x: 0.05, v: 0 }, b = { x: 0, v: 0.18 }, trail = [], wa = 2 * Math.PI * 0.52, wb = 2 * Math.PI * 0.78, cd = H.A.card;
    return { glows: /^(left|right|card)$/,
      tick: function (t, dt, calm) { var n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n;
        for (var i = 0; i < n; i++) { a.v += (-wa * wa * a.x - 0.06 * a.v) * h; a.x += a.v * h; b.v += (-wb * wb * b.x - 0.06 * b.v) * h; b.x += b.v * h; }
        if (!calm) { if (Math.abs(a.x) + Math.abs(a.v) / wa < 0.03) a.v += 0.04 * (a.v < 0 ? -1 : 1); if (Math.abs(b.x) + Math.abs(b.v) / wb < 0.03) b.v += 0.04 * (b.v < 0 ? -1 : 1); }
        if (A) A.ang = calm ? 0 : a.x; if (B) B.ang = calm ? 0 : b.x; if (!calm) { trail.push([a.x, b.x]); if (trail.length > 1400) trail.shift(); } return !calm; },
      paint: function (H, g, t0, calm) { if (!cd || calm || trail.length < 2) return false; var P = H.A.P, kk = cd.r / 0.16;
        g.lineWidth = 1.3; g.lineCap = "round"; var n = trail.length, prev = null;
        for (var i = 0; i < n; i += 2) { var u = Math.max(-cd.r, Math.min(cd.r, trail[i][0] * kk)), v = Math.max(-cd.r, Math.min(cd.r, trail[i][1] * kk)), q = pr(P, [cd.centre[0] + u, cd.centre[1] + v, cd.centre[2]]), s = px2st(H, q);
          if (prev) { g.strokeStyle = H.nt ? "rgba(214,196,255," + (0.15 + 0.75 * i / n).toFixed(3) + ")" : "rgba(84,52,170," + (0.12 + 0.7 * i / n).toFixed(3) + ")"; g.beginPath(); g.moveTo(prev[0], prev[1]); g.lineTo(s[0], s[1]); g.stroke(); } prev = s; }
        return true; },
      press: function (o) { snd(); if (o === "left") { a.v += 0.9; sayPart(ctx, 0); return; } if (o === "right") { b.v += 0.9; sayPart(ctx, 1); return; } if (o === "card") { trail = []; sayBlend(ctx); return; } H.wob.v += 3; },
      drag: function (dx) { a.v += dx * 3; } };
  };
  BEH.forks = function (H, ctx) {   /* the tuning forks: a press sets a fork's tines ringing, and its sound spreads in faint rings */
    var L = { fa: [H.lay.fa_t0, H.lay.fa_t1], fb: [H.lay.fb_t0, H.lay.fb_t1] }, e = { fa: 0, fb: 0 }, ph = 0, rings = [], P = H.A.P;
    var tips = { fa: pr(P, [-0.36, 0.05, 1.83]), fb: pr(P, [0.36, 0.05, 1.62]) };
    function strike(f) { e[f] = 1; rings.push({ f: f, a: 0 }); }
    return { glows: /^(left|right|mallet)$/,
      tick: function (t, dt, calm) { ph += dt; ["fa", "fb"].forEach(function (f) { e[f] *= Math.exp(-dt * 1.4); var w = f === "fa" ? 9 : 13.5, A = 0.014 * e[f] * Math.sin(ph * 2 * Math.PI * w); if (L[f][0]) L[f][0].ang = A; if (L[f][1]) L[f][1].ang = -A; });
        rings.forEach(function (r) { r.a += dt * 0.7; }); rings = rings.filter(function (r) { return r.a < 1; }); return e.fa > 0.005 || e.fb > 0.005 || rings.length > 0; },
      paint: function (H, g) { rings.forEach(function (r) { var q = px2st(H, tips[r.f]), R = (10 + 120 * r.a) * H.k; g.strokeStyle = (H.nt ? "rgba(214,196,255," : "rgba(120,90,210,") + (0.5 * (1 - r.a)).toFixed(3) + ")"; g.lineWidth = 1.4; g.beginPath(); g.arc(q[0], q[1], R, 0, 6.2832); g.stroke(); }); return rings.length > 0; },
      press: function (o) { snd(); if (o === "left") { strike("fa"); sayPart(ctx, 0); return; } if (o === "right") { strike("fb"); sayPart(ctx, 1); return; } if (o === "mallet") { strike("fa"); strike("fb"); sayBlend(ctx); return; } H.wob.v += 3; } };
  };
  /* ---------- Adamas's holders (8.92): beneath the page's own live diamond (modules/r292.js), which keeps every press of its own ----------
     The owner's words (27 December 2026): "I don't want the diamond to be osbtructed, I want it in full view and with all of its
     clickability and animation preserved"; her choices: the armillary bowl, the low coronet and the halo plinth, her drum kept as a choice.
     The scene is told which holder stands beneath it (it hides its own drum, and raises the stone as far as a taller holder needs); a
     press beneath the stone comes here from the scene; the star engraved in a holder sends the light through the stone. */
  function holdTell(H, A) { H.holdWant = A ? [H.id, A.lift || 0] : ["", 0]; H.holdTries = 0; holdSend(H); }
  function holdSend(H) { var w = H.holdWant; if (!w) return;
    try { if (W.IngDiamond && IngDiamond.hold) { IngDiamond.hold(w[0], w[1]); holdVis(H); return; } } catch (e) {}
    if (++H.holdTries < 90) setTimeout(function () { holdSend(H); }, 400); }
  function holdVis(H) { var still = false; try { still = !!(W.IngDiamond && IngDiamond.still && IngDiamond.still()); } catch (e) {}   /* (the still stone, where the graphics card cannot draw the scene, has no holder) */
    H.box.style.visibility = still ? "hidden" : ""; }
  function holdShine() { try { if (W.IngDiamond && IngDiamond.shine) IngDiamond.shine(); } catch (e) {} }
  function twinkle(H, n) { var u = 0, i = 0, chk = 0;   /* its stones lit one after another, softly; none at rest */
    return function (t, dt, calm) { chk += dt; if (chk > 1.5) { chk = 0; holdVis(H); } if (calm) { H.lampOn = 0; H.lampFlick = 0; return false; }
      u += dt / 1.1; if (u >= 1) { u = 0; i = (i + 1 + Math.floor(n / 3)) % n; } H.lampOn = i; H.lampFlick = Math.pow(Math.sin(Math.PI * u), 2); return true; }; }
  BEH.hcradle = function (H, ctx) { var tw = twinkle(H, 4);
    return { glows: /^(stones|horizon|meridians|star|base)$/, tick: function (t, dt, calm) { return tw(t, dt, calm); },
      press: function (o) { snd(); if (o === "star") { holdShine(); return; } H.wob.v += 2.5; } };
  };
  BEH.hcrown = function (H, ctx) { var tw = twinkle(H, 8);
    return { glows: /^(points|stones|coronet|star|foot)$/, tick: function (t, dt, calm) { return tw(t, dt, calm); },
      press: function (o) { snd(); if (o === "star") { holdShine(); return; } H.wob.v += 2.5; } };
  };
  BEH.hhalo = function (H, ctx) { var ring = H.lay.halo, r = rot0(), st = 2 * Math.PI / 24, chk = 0;
    return { glows: /^(halo|pearls|star|seat|plinth)$/,
      tick: function (t, dt, calm) { chk += dt; if (chk > 1.5) { chk = 0; holdVis(H); } if (!calm && !r.free && Math.abs(r.goal - r.x) < 0.001) r.goal += dt * 0.05; var m = turnSpring(r, dt, 10, 5); if (ring) ring.ang = r.x; return m || !calm; },
      press: function (o) { snd(); if (o === "halo") { r.free = false; r.goal = Math.round((r.x + 3 * st) / st) * st; return; } if (o === "star") { holdShine(); r.free = true; r.v += 3; return; } H.wob.v += 2.5; } };
  };
  BEH.globe = function (H, ctx) {
    var mk2 = H.lay.marks, v = 0;
    return roomsBand(H, ctx, { glows: /^(globe)$/,
      tick: function (t, dt, calm) { v *= Math.exp(-dt * 0.9); if (mk2) mk2.ang += ((calm ? 0 : 0.1) + v) * dt; return Math.abs(v) > 0.01; },
      press: function (p) { if (p === "globe") { v += 4; return true; } return false; } });
  };
