  /* ---------- the approved models, live (27 December 2026) ----------
     The owner approved the rendered previews ("I approve of the previews, please build them all into the app") and chose finish 1, metal
     and crystal. So the app draws the very models rendered for her (Blender, exported to glTF by ing_export.py, compressed with meshopt):
     each material given by its role, by Day and by Night, as in the renders: satin silver turning to gunmetal by Night, deep violet
     enamel, the pearl face turning deep violet, faceted violet crystal, faint engraved lines, lilac light by Night. */
  var GL = {}, GLWAIT = null;
  function b64buf(s) { var bin = W.atob(s), n = bin.length, u = new Uint8Array(n); for (var i = 0; i < n; i++) u[i] = bin.charCodeAt(i); return u.buffer; }
  function loadModels() {
    if (GLWAIT) return GLWAIT;
    GLWAIT = new Promise(function (res) {
      var src = W.ING_INST_GLB || {}, ids = Object.keys(src), left = ids.length; if (!left || !THREE.GLTFLoader) { res(false); return; }
      var L = new THREE.GLTFLoader(); if (W.MeshoptDecoder && L.setMeshoptDecoder) L.setMeshoptDecoder(W.MeshoptDecoder);
      var go = function () { ids.forEach(function (id) { try { L.parse(b64buf(src[id]), "", function (g) { GL[id] = g.scene; if (--left === 0) res(true); }, function () { if (--left === 0) res(true); }); } catch (e) { if (--left === 0) res(true); } }); };
      if (W.MeshoptDecoder && W.MeshoptDecoder.ready) W.MeshoptDecoder.ready.then(go); else go();
    });
    return GLWAIT;
  }
  var RM = {};
  function lin(c) { return new THREE.Color().setRGB(c[0], c[1], c[2]); }
  function role(r, nt) {
    var k = r + (nt ? "_n" : "_d"); if (RM[k]) return RM[k]; var m;
    var P = function (o) { var x = new THREE.MeshPhysicalMaterial(o); return x; };
    switch (r) {
      case "silver": m = P({ color: lin(nt ? [0.30, 0.29, 0.34] : [0.86, 0.86, 0.90]), metalness: 1, roughness: nt ? 0.30 : 0.28 }); break;
      case "silverp": m = P({ color: lin(nt ? [0.42, 0.41, 0.47] : [0.95, 0.95, 0.97]), metalness: 1, roughness: nt ? 0.18 : 0.16 }); break;
      case "striped": m = P({ color: lin(nt ? [0.33, 0.32, 0.38] : [0.84, 0.84, 0.88]), metalness: 1, roughness: 0.32 }); break;
      case "vmetal": m = P({ color: lin(nt ? [0.46, 0.29, 0.86] : [0.50, 0.33, 0.90]), metalness: 1, roughness: 0.26 }); break;
      case "enamel": m = P({ color: lin(nt ? [0.038, 0.011, 0.13] : [0.052, 0.016, 0.175]), metalness: 0, roughness: 0.24, clearcoat: 0.55, clearcoatRoughness: 0.12 }); break;
      case "senamel": m = P({ color: lin(nt ? [0.038, 0.011, 0.13] : [0.052, 0.016, 0.175]), metalness: 0, roughness: 0.42, clearcoat: 0.2, clearcoatRoughness: 0.3 }); break;
      case "face": m = P({ color: lin(nt ? [0.075, 0.04, 0.17] : [0.93, 0.92, 0.97]), metalness: 0, roughness: nt ? 0.4 : 0.42, clearcoat: nt ? 0.2 : 0.15 }); break;
      case "crystal": m = P({ color: lin([0.62, 0.48, 1.0]), metalness: 0.1, roughness: 0.02, transparent: true, opacity: 0.62, clearcoat: 1, clearcoatRoughness: 0.02, envMapIntensity: 2.6, flatShading: true }); break;
      case "crystal_d": m = P({ color: lin([0.16, 0.09, 0.30]), metalness: 0.2, roughness: 0.02, transparent: true, opacity: 0.86, clearcoat: 1, envMapIntensity: 2.2, flatShading: true }); break;
      case "glow": m = P({ color: lin([0.78, 0.66, 1.0]), emissive: lin([0.72, 0.58, 1.0]), emissiveIntensity: nt ? 2.4 : 0.25, roughness: 0.3 }); break;
      case "ink": m = P({ color: lin(nt ? [0.78, 0.70, 0.98] : [0.16, 0.10, 0.34]), roughness: 0.5, emissive: lin(nt ? [0.70, 0.58, 1.0] : [0, 0, 0]), emissiveIntensity: nt ? 0.6 : 0 }); break;
      case "faint": m = P({ color: lin(nt ? [0.30, 0.24, 0.46] : [0.55, 0.54, 0.60]), metalness: 0.6, roughness: 0.4 }); break;
      default: m = P({ color: lin(nt ? [0.30, 0.29, 0.34] : [0.86, 0.86, 0.90]), metalness: 1, roughness: 0.3 });
    }
    m.name = r; RM[k] = m; return m;
  }
  /* each model's own day colours where the night's differ (the star wheel, the meter's window, the stars) and the parts drawn only by Night */
  var DAYSWAP = { starchart: [[/^wheel/, "face"], [/^st\d/, "vmetal"]], panel: [[/^meter/, "face"]], globe: [[/^cs\d/, "silverp"]] };
  var NIGHTONLY = { movement: /^star\d/ };
  function dress(id, root, nt) {
    var sw = DAYSWAP[id] || [], no = NIGHTONLY[id];
    root.traverse(function (o) { if (!o.isMesh) return; var r = (o.material && o.material.name) || "silver", nm = o.name || "";
      if (!nt) sw.forEach(function (p) { if (p[0].test(nm)) r = p[1]; });
      o.material = role(r, nt); o.castShadow = o.receiveShadow = true; if (no && no.test(nm)) o.visible = !!nt; });
  }
  function by(root, re) { var out = []; root.traverse(function (o) { if (o.name && re.test(o.name)) out.push(o); }); return out; }
  function one(root, name) { return root.getObjectByName(name); }
  function spinner(node) { var q0 = node ? node.quaternion.clone() : null, ax = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion();
    return function (a) { if (!node) return; q.setFromAxisAngle(ax, a); node.quaternion.copy(q0).multiply(q); }; }
  /* where on a dial a point lies: its angle in degrees, in the plane the dial was drawn in (anticlockwise from the right) */
  function dialAngle(model, p) { var v = model.worldToLocal(p.clone()); return Math.atan2(-v.z, v.x) * 180 / Math.PI; }
  function roomAt(deg, n, first, step) { var i = Math.round((first - deg) / step); return ((i % n) + n) % n; }
  function model(id, ctx, face) {
    var src = GL[id]; if (!src) return null; var m = src.clone(true); dress(id, m, ctx.night);
    var wrap = new THREE.Group(), tilt = new THREE.Group(); tilt.add(m); wrap.add(tilt); if (face) tilt.rotation.x = Math.PI / 2;
    tilt.updateMatrixWorld(true); var bb = new THREE.Box3().setFromObject(tilt), c = bb.getCenter(new THREE.Vector3()), sz = bb.getSize(new THREE.Vector3());
    tilt.position.sub(c); var size = Math.max(sz.x, sz.y) * 1.06;
    return { wrap: wrap, m: m, size: size };
  }
  function sayRoom2(ctx, i) { var n = roomNames(ctx.pg); ctx.say(t("room") + " " + (i + 1) + " \u00b7 " + (n[i] || "")); }
  function marker(nt) { var g = new THREE.Mesh(new THREE.SphereGeometry(0.035, 16, 12), role("glow", true)); g.material = role("glow", true); return g; }
  MAKE.turret = function (ctx) {
    var M0 = model("turret", ctx, true); if (!M0) return null; var m = M0.m, drum = one(m, "rot_drum"), turn = spinner(drum), N = 5;
    var cups = by(m, /^(lip|bowl|jewel)\d$/), studs = by(m, /^stud\d/), heart = by(m, /^heart/), cas = by(m, /^(case|band|rope)/);
    var sp = { x: 0, v: 0 }, goal = 0, free = 0, glowS = { x: 0, v: 0 };
    function idx(o) { var mm = /(\d)/.exec(o.name || ""); return mm ? +mm[1] : -1; }
    return { root: M0.wrap, size: M0.size, look: [0.12, 0.22],
      tick: function (tt, dt, calm) { if (free) { sp.v *= Math.exp(-dt * 1.4); sp.x += sp.v * dt; if (Math.abs(sp.v) < 0.6) { free = 0; var st = Math.PI * 2 / N; goal = Math.round(sp.x / st) * st; } }
        else { if (!calm) goal += dt * 0.04; spring(sp, goal, dt, 18, 6.5); } turn(sp.x); spring(glowS, 0, dt, 20, 5); return free || Math.abs(sp.v) > 0.002 || Math.abs(goal - sp.x) > 0.001 || !calm; },
      parts: function () { return cups.concat(studs, heart, cas); },
      drag: function (dx) { free = 1; sp.v += dx * 22; },
      hover: function (o) { if (heart.indexOf(o) >= 0) glowS.v += 0.6; else if (cups.indexOf(o) >= 0) sp.v += 0.12; },
      press: function (o) { snd(); var st = Math.PI * 2 / N;
        if (cups.indexOf(o) >= 0 || studs.indexOf(o) >= 0) { var i = idx(o), want = -i * st, k = Math.round((sp.x - want) / (Math.PI * 2)); goal = want + k * Math.PI * 2; free = 0; var ms = models(); ctx.say(ms[i] ? t("model") + ": " + ms[i] : t("none")); return; }
        if (heart.indexOf(o) >= 0) { free = 1; sp.v += 14 * (Math.random() < 0.5 ? -1 : 1); return; } free = 0; goal += st; } };
  };
  MAKE.movement = function (ctx) {
    var M0 = model("movement", ctx, true); if (!M0) return null; var m = M0.m, big = spinner(one(m, "rot_big")), L = spinner(one(m, "rot_left")), R = spinner(one(m, "rot_right"));
    var gB = by(m, /^(big|ring|heart)/), gL = by(m, /^(side0|boss0|ph0|pv0)$/), gR = by(m, /^(side1|boss1|ph1|pv1)$/), cas = by(m, /^(case|band|floor|rope)/);
    var ang = { x: 0, v: 0 }, w = 0, nud = { x: 0, v: 0 };
    return { root: M0.wrap, size: M0.size, look: [0.12, 0.2],
      tick: function (tt, dt, calm) { w += ((calm ? 0 : 0.18) - w) * Math.min(1, dt * 0.8); ang.v *= Math.exp(-dt * 1.1); ang.x += (w + ang.v) * dt; spring(nud, 0, dt, 40, 5);
        var r = 30 / 16; big(ang.x + nud.x * 0.05); L(-ang.x * r - nud.x * 0.05 * r); R(-ang.x * r - nud.x * 0.05 * r); return Math.abs(ang.v) > 0.01 || Math.abs(nud.v) > 0.01 || !calm; },
      parts: function () { return gB.concat(gL, gR, cas); },
      drag: function (dx) { ang.v += dx * 14; },
      hover: function (o) { if (gL.indexOf(o) >= 0 || gR.indexOf(o) >= 0 || gB.indexOf(o) >= 0) nud.v += 0.8; },
      press: function (o) { snd(); var ps = blendParts();
        if (gL.indexOf(o) >= 0 || gR.indexOf(o) >= 0) { var i = gL.indexOf(o) >= 0 ? 0 : 1; nud.v += 6; ang.v += 1.6; ctx.say(ps[i] ? t("model") + ": " + ps[i] : t("pick")); return; }
        if (gB.indexOf(o) >= 0) { ang.v += 5; ctx.say(ps.length ? ps.join(" \u00b7 ") : t("pick")); return; } nud.v += 3; } };
  };
  function bandRooms(id, ctx, opts) {
    /* a dial whose rooms are named round its band (the star chart, the watch, the combination dial): a press on the band opens the room
       under it; a lilac light stands at the room open; the turning part (if any) turns to it */
    var M0 = model(id, ctx, true); if (!M0) return null; var m = M0.m, n = opts.n, first = opts.first, step = opts.step;
    var band = by(m, /^(band|room|r)\d*/).filter(function (o) { return /^(band|room\d|r\d)/.test(o.name); }), rot = opts.pivot ? spinner(one(m, opts.pivot)) : null;
    var mk = marker(ctx.night); m.add(mk); var cur = -1, sp = { x: 0, v: 0 }, goal = 0, kick = { x: 0, v: 0 };
    function place(i) { var a = (first - i * step) * Math.PI / 180, r = opts.r; mk.position.set(r * Math.cos(a), opts.h, -r * Math.sin(a)); if (opts.turnTo) goal = -i * step * Math.PI / 180 * opts.turnTo; }
    var api = { root: M0.wrap, size: M0.size, look: [0.12, 0.22], m: m,
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; place(i); } spring(sp, goal + (calm ? 0 : (opts.idle || 0) * tt), dt, 12, 5); if (rot) rot(sp.x);
        spring(kick, 0, dt, 30, 4); mk.scale.setScalar(1 + Math.max(0, kick.x) * 0.6 + (calm ? 0 : 0.12 * Math.sin(tt * 2.4))); if (opts.tick) opts.tick(tt, dt, calm);
        return true; },
      parts: function () { return band.concat(opts.parts ? opts.parts(m) : []); },
      drag: function (dx) { goal += dx * 3; },
      hover: function (o) { kick.v += 0.4; if (opts.hover) opts.hover(o); },
      press: function (o, hit) { snd(); if (band.indexOf(o) >= 0 && hit && hit.point) { var i = roomAt(dialAngle(m, hit.point), n, first, step); openRoom(ctx.pg, i); sayRoom2(ctx, i); kick.v += 4; return; }
        if (opts.press && opts.press(o, hit)) return; kick.v += 2; sp.v += 1.5; } };
    return api;
  }
  MAKE.starchart = function (ctx) { var parts = []; return bandRooms("starchart", ctx, { n: 6, first: 90, step: 60, r: 1.11, h: 0.16, pivot: "rot_wheel", turnTo: 1, idle: 0.01,
    parts: function (m) { parts = by(m, /^(wheel|plate|pole|heart|horizon)/); return parts; } }); };
  MAKE.watch = function (ctx) {
    var gs, bal, amp = { x: 0.6, v: 0 }, sw = 0, kickG = 0;
    var api = bandRooms("watch", ctx, { n: 8, first: 90, step: 45, r: 1.12, h: 0.16,
      parts: function (m) { gs = [one(m, "rot_g1"), one(m, "rot_g2"), one(m, "rot_g3")].map(spinner); bal = spinner(one(m, "rot_bal")); return by(m, /^(g[123]|bal|arm\d|ts\d|br\d|sc\d)/); },
      tick: function (tt, dt, calm) { var s = calm ? 0 : 1; kickG *= Math.exp(-dt * 1.2); var a = (tt * 0.25 + kickG) * s; if (gs) { gs[0](a); gs[1](-a * 1.6); gs[2](a * 2.1); }
        sw += dt * 2 * Math.PI / 0.9 * s; spring(amp, 0.6, dt, 1.5, 1.2); if (bal) bal(amp.x * Math.sin(sw) * s); },
      press: function (o) { if (/^(bal|arm|ts)/.test(o.name)) { amp.v += 3; return true; } if (/^g[123]/.test(o.name)) { kickG += 4; return true; } return false; } });
    return api;
  };
  MAKE.dial = function (ctx) {
    var lev = { x: 0, v: 0 }, lv;
    var api = bandRooms("dial", ctx, { n: 8, first: 90, step: 45, r: 1.11, h: 0.18, pivot: "rot_dial", turnTo: 1,
      parts: function (m) { lv = spinner(one(m, "rot_lever")); return by(m, /^(knob|kn\d|cap|heart|face|lever|lb)/); },
      tick: function (tt, dt) { spring(lev, 0, dt, 40, 5); if (lv) lv(lev.x * 0.5); },
      press: function (o) { if (/^(lever|lb)/.test(o.name)) { lev.v += 7; return true; } if (/^(knob|kn|cap|heart)/.test(o.name)) { api.__spin = (api.__spin || 0) + 1; return false; } return false; } });
    return api;
  };
  MAKE.orrery = function (ctx) {
    var M0 = model("orrery", ctx, false); if (!M0) return null; var m = M0.m, P = [], pl = [], cur = -1, spinV = 0, pulse = { x: 0, v: 0 };
    for (var i = 0; i < 6; i++) { P.push({ s: spinner(one(m, "rot_p" + i)), a: i * 1.7, w: 0.32 / Math.pow(0.38 + i * 0.15, 1.5) }); pl.push(one(m, "pl" + i)); }
    var sun = by(m, /^(sun|heart)/), base = by(m, /^(base|band)/), mk = marker(ctx.night);
    return { root: M0.wrap, size: M0.size, look: [0.36, 0.3],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; if (pl[i]) { if (mk.parent) mk.parent.remove(mk); pl[i].add(mk); mk.position.set(0, 0.12, 0); } }
        spinV *= Math.exp(-dt * 1.2); P.forEach(function (p) { p.a += ((calm ? 0.12 : 1) * p.w + spinV) * dt; p.s(p.a - 1.7 * P.indexOf(p)); }); spring(pulse, 0, dt, 30, 4); return true; },
      parts: function () { return pl.filter(Boolean).concat(sun, base); },
      drag: function (dx) { spinV += dx * 10; },
      hover: function (o) { if (sun.indexOf(o) >= 0) pulse.v += 1.2; },
      press: function (o) { snd(); var k = pl.indexOf(o); if (k >= 0) { openRoom(ctx.pg, k); sayRoom2(ctx, k); spinV += 1.2; return; } if (sun.indexOf(o) >= 0) { spinV += 4; return; } spinV += 1.5; } };
  };
  MAKE.book = function (ctx) {
    var M0 = model("book", ctx, false); if (!M0) return null; var m = M0.m, right = by(m, /^pg1$/), left = by(m, /^pg-1$/), cj = by(m, /^(cj|clasp)/), rib = by(m, /^ribbon/);
    var cur = -1, sway = { x: 0, v: 0 }, flip = { x: 0, v: 0 }, tw = { x: 0, v: 0 };
    return { root: M0.wrap, size: M0.size, look: [0.2, 0.1],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { if (cur >= 0) flip.v += 6; cur = i; } spring(flip, 0, dt, 26, 5); spring(sway, calm ? 0 : 0.02 * Math.sin(tt * 0.7), dt, 10, 2);
        M0.wrap.rotation.y = sway.x + flip.x * 0.04; spring(tw, 0, dt, 26, 5); cj.forEach(function (o) { o.scale.setScalar(1 + Math.max(0, tw.x) * 0.3); }); return true; },
      parts: function () { return right.concat(left, cj, rib); },
      drag: function (dx) { var n = roomNames(ctx.pg).length; if (Math.abs(dx) > 0.05) { var to = Math.max(0, Math.min(n - 1, cur + (dx < 0 ? 1 : -1))); if (to !== cur) { openRoom(ctx.pg, to); sayRoom2(ctx, to); } } },
      hover: function (o) { if (cj.indexOf(o) >= 0) tw.v += 1.5; },
      press: function (o) { snd(); var n = roomNames(ctx.pg).length; if (right.indexOf(o) >= 0) { var to = Math.min(n - 1, cur + 1); openRoom(ctx.pg, to); sayRoom2(ctx, to); return; }
        if (left.indexOf(o) >= 0) { var bk = Math.max(0, cur - 1); openRoom(ctx.pg, bk); sayRoom2(ctx, bk); return; } tw.v += 6; } };
  };
  MAKE.globe = function (ctx) {
    var M0 = model("globe", ctx, false); if (!M0) return null; var m = M0.m, g = spinner(one(m, "rot_globe")), hz = by(m, /^(horizon|hz_|r\d)/), gl = by(m, /^(globe|cl\d|cs\d|st\d)/);
    var sp = { x: 0, v: 0 }, a = 0, cur = -1, mk = marker(ctx.night); m.add(mk);
    return { root: M0.wrap, size: M0.size, look: [0.16, 0.3],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; var an = (90 - i * 60) * Math.PI / 180; mk.position.set(1.0 * Math.cos(an), 1.2 + 0.03, -1.0 * Math.sin(an)); }
        sp.v *= Math.exp(-dt * 0.9); a += ((calm ? 0 : 0.12) + sp.v) * dt; g(a); return true; },
      parts: function () { return hz.concat(gl); },
      drag: function (dx) { sp.v += dx * 12; },
      press: function (o, hit) { snd(); if (hz.indexOf(o) >= 0 && hit && hit.point) { var v = m.worldToLocal(hit.point.clone()), deg = Math.atan2(-v.z, v.x) * 180 / Math.PI, i = roomAt(deg, 6, 90, 60); openRoom(ctx.pg, i); sayRoom2(ctx, i); return; } sp.v += 5; } };
  };
  MAKE.gyro = function (ctx) {
    var M0 = model("gyro", ctx, false); if (!M0) return null; var m = M0.m, outer = spinner(one(m, "rot_outer")), rotor = spinner(one(m, "rot_rotor"));
    var studs = by(m, /^s\d$/), ring = by(m, /^(outer|outer_e)$/), rot = by(m, /^(rotor|rrim|axle|j1)$/), base = by(m, /^(foot|fork|post)/);
    var oa = { x: 0, v: 0 }, goal = 0, w = 2, ra = 0, cur = -1;
    function aim(i) { var want = (i * 45) * Math.PI / 180, k = Math.round((oa.x - want) / (Math.PI * 2)); goal = want + k * Math.PI * 2; }
    return { root: M0.wrap, size: M0.size, look: [0.14, 0.34],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aim(i); } w += ((calm ? 0.6 : 2) - w) * Math.min(1, dt * 0.3); ra += w * dt * 3; rotor(ra);
        spring(oa, goal, dt, 12, 4.5); outer(oa.x); studs.forEach(function (s) { var k = +/(\d)/.exec(s.name)[1]; s.scale.setScalar(k === cur ? 1.35 : 1); }); return true; },
      parts: function () { return studs.concat(ring, rot, base); },
      drag: function (dx) { goal += dx * 6; },
      hover: function (o) { if (rot.indexOf(o) >= 0) w += 0.6; },
      press: function (o) { snd(); var k = studs.indexOf(o); if (k >= 0) { var i = +/(\d)/.exec(o.name)[1]; openRoom(ctx.pg, i); aim(i); sayRoom2(ctx, i); return; } if (rot.indexOf(o) >= 0) { w += 10; return; } oa.v += 2; } };
  };
  MAKE.panel = function (ctx) {
    var M0 = model("panel", ctx, true); if (!M0) return null; var m = M0.m, sel = spinner(one(m, "rot_sel")), nd = spinner(one(m, "rot_needle"));
    var kb = [spinner(one(m, "rot_kb0")), spinner(one(m, "rot_kb1"))], tg = [0, 1, 2].map(function (k) { return { s: spinner(one(m, "rot_tg" + k)), x: { x: 0, v: 0 }, on: k !== 1 }; });
    var lamps = by(m, /^lamp\d$/), knobs = by(m, /^(sel|sk\d|pointer)/), kbs = [by(m, /^(kb0|kd0)$/), by(m, /^(kb1|kd1)$/)], tgs = [0, 1, 2].map(function (k) { return by(m, new RegExp("^(tg" + k + "|tt" + k + ")$")); });
    var plate = by(m, /^(plate|meter|mrim|fr)/), cur = -1, s = { x: 0, v: 0 }, goal = 0, ned = { x: 0, v: 0 }, ka = [0, 0];
    return { root: M0.wrap, size: M0.size, look: [0.12, 0.2],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; goal = -(i * (220 / 7)) * Math.PI / 180; ned.v += 3;
          lamps.forEach(function (l) { var k = +/(\d)/.exec(l.name)[1]; l.material = role(k === i ? "glow" : "crystal", ctx.night || k === i); }); }
        spring(s, goal, dt, 14, 5); sel(s.x); spring(ned, calm ? 0 : 0.15 * Math.sin(tt * 1.7), dt, 16, 3); nd(ned.x); kb[0](ka[0]); kb[1](ka[1]);
        tg.forEach(function (g) { spring(g.x, g.on ? 0.45 : -0.45, dt, 60, 9); g.s(g.x.x); }); return true; },
      parts: function () { var p = lamps.concat(knobs, plate); kbs.forEach(function (a) { p = p.concat(a); }); tgs.forEach(function (a) { p = p.concat(a); }); return p; },
      drag: function (dx) { goal += -dx * 4; },
      hover: function (o) { if (plate.indexOf(o) >= 0) ned.v += 1; },
      press: function (o) { snd(); var k = lamps.indexOf(o); if (k >= 0) { var i = +/(\d)/.exec(o.name)[1]; openRoom(ctx.pg, i); sayRoom2(ctx, i); return; }
        if (knobs.indexOf(o) >= 0) { var n = roomNames(ctx.pg).length, to = (cur + 1) % Math.max(1, n); openRoom(ctx.pg, to); sayRoom2(ctx, to); return; }
        for (var j = 0; j < 2; j++) if (kbs[j].indexOf(o) >= 0) { ka[j] -= Math.PI / 6; ned.v += 2; return; }
        for (j = 0; j < 3; j++) if (tgs[j].indexOf(o) >= 0) { tg[j].on = !tg[j].on; ned.v += 4; return; } ned.v += 5; } };
  };
