  /* ---------- the Guide's and Settings's own instruments (the owner's words, 26 December 2026: "Ingenium's Settings and Guide pages need
     their own instruments and designs as well"): each room of the page is a part to press; each part answers the pointer ---------- */
  function rooms(ctx) { var n = roomNames(ctx.pg); return { n: n, k: Math.max(1, n.length) }; }
  function sayRoom(ctx, i) { var n = roomNames(ctx.pg); ctx.say(t("room") + " " + (i + 1) + " \u00b7 " + (n[i] || "")); }
  /* the Guide: an orrery, each planet a room, round Ingenium's star */
  MAKE.orrery = function (ctx) {
    var root = new THREE.Group(), R = rooms(ctx), K = Math.min(8, R.k), nt = ctx.night;
    var base = lathe([[0, 0], [0.95, 0], [1.0, 0.05], [0.98, 0.13], [0.9, 0.16], [0.3, 0.2], [0.12, 0.24], [0, 0.24]], 128, nt ? deepMetal(0x3e2a7c, 0.3) : M.ivory(), root); base.position.y = -1.18;
    band(0.97, 0.05, 0.05, M.pale(), root).position.y = -1.04;
    var post = cyl(0.035, 1.25, M.pale(), root, 24); post.position.y = -0.4;
    var sun = ball(0.2, new THREE.MeshPhysicalMaterial({ color: 0xf6eeff, emissive: nt ? 0x9c78ff : 0x6a4cc0, emissiveIntensity: nt ? 1.1 : 0.35, roughness: 0.25, clearcoat: 1 }), root, 40); sun.position.y = 0.3;
    var st = star4(0.26, 0.28, 0.02, M.pale(), root); st.position.set(0, 0.3, 0.2);
    var arms = [], planets = [], halo = torus(0.11, 0.008, new THREE.MeshBasicMaterial({ color: nt ? 0xd8c4ff : 0x7a55d6 }), null, 48);
    var mats = [M.gold(0.24), M.pale(), M.bronze(), M.navy(), M.gold(0.4), M.pale(), M.bronze(), M.navy()];
    for (var i = 0; i < K; i++) { var r = 0.42 + i * (0.78 / Math.max(1, K - 1)), arm = new THREE.Group(); arm.position.y = 0.3 - i * 0.025; root.add(arm);
      var path = torus(r, 0.006, M.pale(), arm, 128); path.rotation.x = Math.PI / 2; path.material = path.material.clone(); path.material.transparent = true; path.material.opacity = 0.45; path.userData.noPop = true;
      var rod = cyl(0.008, r, M.pale(), arm, 8); rod.rotation.z = Math.PI / 2; rod.position.x = r / 2;
      var pl = ball(0.055 + (i % 3) * 0.018, mats[i % mats.length], arm, 32); pl.position.x = r; pl.userData.i = i;
      if (i === 2) { var ring = torus(0.12, 0.01, M.pale(), pl, 64); ring.rotation.x = 1.2; }
      arm.rotation.y = i * 2.1; arm.userData.w = 0.32 / Math.pow(r, 1.5); arms.push(arm); planets.push(pl); }
    var cur = -1, spinV = 0, pulse = { x: 0, v: 0 };
    return { root: root, size: 3.0, look: [0.36, 0.3],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; if (planets[i]) { if (halo.parent) halo.parent.remove(halo); planets[i].add(halo); } }
        spinV *= Math.exp(-dt * 1.2); arms.forEach(function (a) { a.rotation.y += ((calm ? 0.15 : 1) * a.userData.w + spinV) * dt; }); halo.rotation.x = Math.PI / 2; halo.rotation.z += dt;
        spring(pulse, 0, dt, 30, 4); sun.scale.setScalar(1 + Math.max(0, pulse.x) * 0.25); return Math.abs(spinV) > 0.01 || Math.abs(pulse.v) > 0.01 || !calm || true; },
      parts: function () { return planets.concat([sun, st, base]); },
      drag: function (dx) { spinV += dx * 10; },
      hover: function (o) { if (o === sun || o === st) pulse.v += 1.2; },
      press: function (o) { snd(); if (o.userData.i != null) { openRoom(ctx.pg, o.userData.i); sayRoom(ctx, o.userData.i); spinV += 1.2; return; } if (o === sun || o === st) { pulse.v += 6; spinV += 4; ctx.say(t("orrery")[0]); return; } spinV += 1.5; } };
  };
  /* the Guide: a sextant, its index arm on the room open, a stud on its arc for each room */
  MAKE.sextant = function (ctx) {
    var root = new THREE.Group(), R = rooms(ctx), K = R.k, nt = ctx.night, frameM = nt ? deepMetal(0x6c50c0, 0.28) : M.gold(0.28);
    var P0 = new THREE.Vector3(0, 1.1, 0), RA = 1.62, A0 = -0.52, A1 = 0.52, pts = [];
    for (var j = 0; j <= 48; j++) { var a = A0 + (A1 - A0) * j / 48; pts.push([Math.sin(a) * RA, 1.1 - Math.cos(a) * RA, 0]); }
    var arc = tube(pts, 0.07, frameM, root, 96);
    var limb = mesh(new THREE.RingGeometry(RA * 0.86, RA * 1.0, 96, 1, -Math.PI / 2 + A0, A1 - A0), M.gold(0.36), root); limb.position.set(0, 1.1, 0.0); limb.userData.noPop = true;
    var lim = tube(pts.map(function (p) { return [p[0] * 0.94, 1.1 - (1.1 - p[1]) * 0.94, 0.04]; }), 0.022, M.pale(), root, 96);
    [A0, A1, 0].forEach(function (a) { tube([[0, 1.1, 0], [Math.sin(a) * RA * 0.98, 1.1 - Math.cos(a) * RA * 0.98, 0]], a === 0 ? 0.04 : 0.065, frameM, root, 12); });
    tube([[Math.sin(A0) * RA * 0.55, 1.1 - Math.cos(A0) * RA * 0.55, 0], [Math.sin(A1) * RA * 0.55, 1.1 - Math.cos(A1) * RA * 0.55, 0]], 0.045, frameM, root, 12);
    var studs = [];
    for (var i = 0; i < K; i++) { var a2 = A0 + 0.06 + (A1 - A0 - 0.12) * (K === 1 ? 0.5 : i / (K - 1)), s = ball(0.05, M.ivory(), root, 20);
      s.position.set(Math.sin(a2) * RA * 0.9, 1.1 - Math.cos(a2) * RA * 0.9, 0.07); s.userData.i = i; s.userData.a = a2; studs.push(s); }
    for (j = 0; j <= 30; j++) { var a3 = A0 + (A1 - A0) * j / 30, tk = box(0.008, j % 5 ? 0.05 : 0.09, 0.01, M.pale(), root); tk.position.set(Math.sin(a3) * RA * 1.0, 1.1 - Math.cos(a3) * RA * 1.0, 0.055); tk.rotation.z = a3; tk.userData.noPop = true; }
    var armG = new THREE.Group(); armG.position.copy(P0); root.add(armG);
    var bar = box(0.07, RA * 1.02, 0.04, M.pale(), armG); bar.position.y = -RA * 0.51; bar.position.z = 0.09;
    var mir = box(0.22, 0.16, 0.02, new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 1, roughness: 0.02 }), armG); mir.position.set(0, 0.02, 0.12);
    var foot = box(0.16, 0.08, 0.05, M.navy(), armG); foot.position.set(0, -RA * 0.95, 0.1);
    var scope = new THREE.Group(); scope.position.set(0.1, 0.42, 0.18); root.add(scope);
    var body = cyl(0.06, 0.62, M.navy(), scope, 32); body.rotation.z = Math.PI / 2;
    [-0.28, 0.28].forEach(function (x) { var rr = torus(0.065, 0.012, M.gold(0.3), scope, 32); rr.position.x = x; rr.rotation.y = Math.PI / 2; });
    var hand = tube([[-0.2, 0.75, -0.12], [-0.3, 0.45, -0.2], [-0.2, 0.15, -0.12]], 0.04, M.navy(), root, 24);
    var cur = -1, ang = { x: 0, v: 0 }, goal = 0, sweep = 0;
    function aim(i) { var s = studs[i]; if (s) goal = s.userData.a; }
    return { root: root, size: 3.2, look: [0.08, 0.32],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aim(i); }
        if (sweep > 0) { sweep -= dt; goal = A0 + (A1 - A0) * (0.5 + 0.5 * Math.sin((1 - sweep / 2.4) * Math.PI * 2)); if (sweep <= 0) aim(cur); }
        spring(ang, goal + (calm ? 0 : 0.012 * Math.sin(tt * 0.7)), dt, 14, 5); armG.rotation.z = ang.x; root.rotation.z = (calm ? 0 : 0.015 * Math.sin(tt * 0.4));
        studs.forEach(function (s, k) { s.scale.setScalar(k === cur ? 1.35 : 1); }); return Math.abs(ang.v) > 0.002 || sweep > 0 || !calm; },
      parts: function () { return studs.concat([bar, mir, foot, body, arc]); },
      drag: function (dx) { goal = Math.max(A0, Math.min(A1, goal + dx * 1.8)); var best = 0, bd = 9; studs.forEach(function (s, k) { var d = Math.abs(s.userData.a - goal); if (d < bd) { bd = d; best = k; } });
        if (best !== cur) { cur = best; openRoom(ctx.pg, best); sayRoom(ctx, best); } },
      hover: function (o) { if (o === mir) ang.v += 0.3; },
      press: function (o) { snd(); if (o.userData.i != null) { openRoom(ctx.pg, o.userData.i); aim(o.userData.i); sayRoom(ctx, o.userData.i); return; } if (o === body) { sweep = 2.4; return; } ang.v += 2.5; } };
  };
  /* the Guide: a guidebook on a lectern; its pages turn to the room open */
  MAKE.book = function (ctx) {
    var root = new THREE.Group(), nt = ctx.night, W0 = 0.92, H0 = 1.3, leather = new THREE.MeshPhysicalMaterial({ color: nt ? 0x3a2478 : 0x6d4cc4, roughness: 0.55, clearcoat: 0.25, sheenColor: undefined });
    var tilt = new THREE.Group(); tilt.rotation.x = 1.08; tilt.position.y = 0.25; root.add(tilt);
    var coverL = box(W0 + 0.06, 0.04, H0 + 0.08, leather, tilt), coverR = box(W0 + 0.06, 0.04, H0 + 0.08, leather, tilt); coverL.position.set(-(W0 + 0.06) / 2 - 0.01, -0.03, 0); coverR.position.set((W0 + 0.06) / 2 + 0.01, -0.03, 0);
    coverL.rotation.z = 0.06; coverR.rotation.z = -0.06;
    var pagesM = M.ivory(), blockL = box(W0, 0.07, H0, pagesM, tilt), blockR = box(W0, 0.07, H0, pagesM, tilt); blockL.position.set(-W0 / 2 - 0.005, 0.02, 0); blockR.position.set(W0 / 2 + 0.005, 0.02, 0); blockL.rotation.z = 0.06; blockR.rotation.z = -0.06;
    var edgeL = box(0.012, 0.075, H0, M.gold(0.3), tilt), edgeR = edgeL.clone(); edgeL.position.set(-W0 - 0.01, 0.02, 0); edgeR.position.set(W0 + 0.01, 0.02, 0); tilt.add(edgeR);
    function face(i) { var n = roomNames(ctx.pg); return canvasTex("ing-book-" + ctx.pg + "-" + i + "-" + lang() + (nt ? "n" : "d") + (n[i] || ""), 512, 720, function (g, w, h) {
        g.fillStyle = "#f8f5fd"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(106,63,181,.35)"; g.lineWidth = 3; g.strokeRect(28, 28, w - 56, h - 56);
        g.fillStyle = "#5a3aa8"; g.font = "600 30px Georgia, 'Cormorant Garamond', serif"; g.textAlign = "center"; g.fillText(t("room") + " " + (i + 1), w / 2, 120);
        g.fillStyle = "#24163f"; g.font = "600 44px Georgia, 'Cormorant Garamond', serif"; var words = String(n[i] || "").split(" "), line = "", y = 210;
        words.forEach(function (wd) { var tst = line ? line + " " + wd : wd; if (g.measureText(tst).width > w - 110 && line) { g.fillText(line, w / 2, y); line = wd; y += 56; } else line = tst; }); if (line) g.fillText(line, w / 2, y);
        g.strokeStyle = "rgba(106,63,181,.18)"; g.lineWidth = 2; for (var k = 0; k < 9; k++) { g.beginPath(); g.moveTo(70, 380 + k * 34); g.lineTo(w - 70, 380 + k * 34); g.stroke(); }
        g.fillStyle = "#7a55d6"; g.beginPath(); var cx = w / 2, cy = h - 110; for (var q = 0; q <= 8; q++) { var a = Math.PI / 2 + q * Math.PI / 4, rr = q % 2 ? 9 : 26; if (!q) g.moveTo(cx + Math.cos(a) * rr, cy - Math.sin(a) * rr); else g.lineTo(cx + Math.cos(a) * rr, cy - Math.sin(a) * rr); } g.fill(); }, true); }
    function pageMat(i) { return new THREE.MeshPhysicalMaterial({ map: face(i), roughness: 0.7, side: THREE.DoubleSide }); }
    var pl = mesh(new THREE.PlaneGeometry(W0 * 0.96, H0 * 0.96), pageMat(0), tilt), pr = mesh(new THREE.PlaneGeometry(W0 * 0.96, H0 * 0.96), pageMat(0), tilt);
    pl.rotation.x = pr.rotation.x = -Math.PI / 2; blockL.add(pl); blockR.add(pr); pl.position.set(0, 0.0365, 0); pr.position.set(0, 0.0365, 0);   /* each page lies on its own block */
    var turnG = new THREE.Group(); tilt.add(turnG); turnG.position.y = 0.062; var leaf = mesh(new THREE.PlaneGeometry(W0 * 0.96, H0 * 0.96, 12, 1), pageMat(0), turnG); leaf.rotation.x = -Math.PI / 2; leaf.position.x = W0 / 2; leaf.visible = false; leaf.userData.noPop = true;
    var jewel = ball(0.05, new THREE.MeshPhysicalMaterial({ color: 0x9a6cff, roughness: 0.04, clearcoat: 1, emissive: 0x3a1490, emissiveIntensity: nt ? 1 : 0.4 }), tilt, 24); jewel.position.set(W0 + 0.05, -0.02, 0);
    var rib = tube([[0.0, 0.08, -H0 / 2 + 0.05], [0.04, 0.0, -H0 / 2 - 0.18], [0.02, -0.12, -H0 / 2 - 0.4]], 0.012, new THREE.MeshPhysicalMaterial({ color: 0xb48cff, roughness: 0.5 }), tilt, 16);
    var lectM = nt ? deepMetal(0x3e2a7c, 0.35) : M.pale(), lect = cyl(0.06, 1.0, lectM, root, 24); lect.position.set(0, -0.62, -0.28); lect.userData.noPop = true;
    var lfoot = lathe([[0, 0], [0.42, 0], [0.45, 0.04], [0.4, 0.08], [0.1, 0.1], [0, 0.1]], 64, lectM, root); lfoot.position.set(0, -1.16, -0.28);
    var shelf = box(W0 * 2.1, 0.05, 0.12, lectM, tilt); shelf.position.set(0, -0.06, H0 / 2 + 0.06); shelf.userData.noPop = true;
    var cur = -1, shown = -1, turn = { x: 0, v: 0 }, dir = 1, rs = { x: 0, v: 0 }, twinkle = { x: 0, v: 0 };
    function showPages(i) { var n = roomNames(ctx.pg).length; pr.material.map = face(Math.max(0, Math.min(n - 1, i))); pl.material.map = face(Math.max(0, i - 1)); pl.visible = i > 0; pr.material.needsUpdate = pl.material.needsUpdate = true; }
    return { root: root, size: 2.7, look: [0.2, 0.1],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { dir = i > cur ? 1 : -1; var first = cur < 0; cur = i; if (first) { showPages(i); shown = i; } else { leaf.material.map = face(dir > 0 ? Math.max(0, i - 1) : i); leaf.material.needsUpdate = true; turn.x = 0; turn.v = 3.2; leaf.visible = true; } }
        if (leaf.visible) { turn.x += turn.v * dt; var p = Math.min(1, turn.x); turnG.rotation.z = dir > 0 ? p * Math.PI : Math.PI - p * Math.PI; var pos = leaf.geometry.attributes.position;
          for (var k = 0; k < pos.count; k++) { var x = pos.getX(k) + W0 / 2; pos.setZ(k, -Math.sin(Math.PI * p) * 0.12 * Math.sin(Math.PI * x / W0)); } pos.needsUpdate = true;
          if (p >= 1) { leaf.visible = false; showPages(cur); shown = cur; turnG.rotation.z = 0; } }
        spring(rs, calm ? 0 : 0.05 * Math.sin(tt * 0.9), dt, 8, 1.2); rib.rotation.z = rs.x; spring(twinkle, 0, dt, 26, 5); jewel.scale.setScalar(1 + Math.max(0, twinkle.x) * 0.4);
        return leaf.visible || Math.abs(rs.v) > 0.002 || Math.abs(twinkle.v) > 0.01 || !calm; },
      parts: function () { return [pr, pl, jewel, rib, coverL, coverR]; },
      drag: function (dx) { var n = roomNames(ctx.pg).length; if (Math.abs(dx) > 0.05 && !leaf.visible) { var to = Math.max(0, Math.min(n - 1, cur + (dx < 0 ? 1 : -1))); if (to !== cur) { openRoom(ctx.pg, to); sayRoom(ctx, to); } } },
      hover: function (o) { if (o === jewel) twinkle.v += 1.5; if (o === rib) rs.v += 0.4; },
      press: function (o) { snd(); var n = roomNames(ctx.pg).length; if (o === pr) { var to = Math.min(n - 1, cur + 1); openRoom(ctx.pg, to); sayRoom(ctx, to); return; } if (o === pl) { var bk = Math.max(0, cur - 1); openRoom(ctx.pg, bk); sayRoom(ctx, bk); return; }
        if (o === jewel) { twinkle.v += 8; ctx.say(t("book")[0]); return; } if (o === rib) { rs.v += 3; return; } twinkle.v += 2; } };
  };
  /* Settings: a gyroscope; its outer ring bears a mark for each room, the rotor spins */
  MAKE.gyro = function (ctx) {
    var root = new THREE.Group(), R = rooms(ctx), K = R.k, nt = ctx.night, ringM = nt ? deepMetal(0x6c50c0, 0.26) : M.gold(0.26);
    var base = lathe([[0, 0], [0.62, 0], [0.66, 0.05], [0.6, 0.11], [0.2, 0.14], [0.1, 0.3], [0.07, 0.3], [0, 0.3]], 96, nt ? deepMetal(0x3e2a7c, 0.3) : M.ivory(), root); base.position.y = -1.3;
    var fork = tube([[-1.02, -0.02, 0], [-1.02, -0.6, 0], [-0.4, -1.02, 0], [0.4, -1.02, 0], [1.02, -0.6, 0], [1.02, -0.02, 0]], 0.035, M.pale(), root, 48);
    var outer = new THREE.Group(); root.add(outer); var oR = torus(0.98, 0.045, ringM, outer, 160);
    var marks = []; for (var i = 0; i < K; i++) { var a = i * Math.PI * 2 / K, m = ball(0.045, M.ivory(), outer, 16); m.position.set(Math.cos(a) * 0.98, Math.sin(a) * 0.98, 0.05); m.userData.i = i; m.userData.a = a; marks.push(m); }
    var pointer = new THREE.Shape(); pointer.moveTo(-0.05, 0); pointer.lineTo(0.05, 0); pointer.lineTo(0, -0.1); pointer.closePath();
    var ptr = mesh(new THREE.ExtrudeGeometry(pointer, { depth: 0.03, bevelEnabled: false }), M.pale(), root); ptr.position.set(0, 1.16, 0.02);
    var mid = new THREE.Group(); outer.add(mid); var mR = torus(0.8, 0.035, M.pale(), mid, 140); mR.rotation.y = Math.PI / 2;
    var rotorG = new THREE.Group(); mid.add(rotorG);
    var rotor = cyl(0.56, 0.14, M.gold(0.18), rotorG, 96); rotor.rotation.x = Math.PI / 2; var rimR = torus(0.56, 0.03, M.pale(), rotorG, 96);
    var axle = cyl(0.03, 1.6, M.pale(), rotorG, 16); axle.rotation.x = Math.PI / 2;
    var st = star4(0.2, 0.3, 0.02, M.pale(), rotorG); st.position.z = 0.08; var st2 = star4(0.2, 0.3, 0.02, M.pale(), rotorG); st2.position.z = -0.1;
    var cur = -1, oa = { x: 0, v: 0 }, goal = 0, w = 2, nut = { x: 0, v: 0 };
    function aim(i) { var m = marks[i]; if (!m) return; var want = Math.PI / 2 - m.userData.a, k = Math.round((oa.x - want) / (Math.PI * 2)); goal = want + k * Math.PI * 2; }
    return { root: root, size: 3.1, look: [0.16, 0.36],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aim(i); }
        w += ((calm ? 0.6 : 2) - w) * Math.min(1, dt * 0.3); rotorG.rotation.z += w * dt * 3; spring(nut, calm ? 0 : 0.05 * Math.sin(tt * 1.3), dt, 9, 1.1); mid.rotation.x = 0.35 + nut.x; mid.rotation.y = 0.2 * Math.sin(tt * 0.5) * (calm ? 0 : 1);
        spring(oa, goal, dt, 12, 4.5); outer.rotation.z = oa.x; marks.forEach(function (m, k) { m.scale.setScalar(k === cur ? 1.4 : 1); }); return true; },
      parts: function () { return marks.concat([rotor, mR, oR, base]); },
      drag: function (dx) { goal += dx * 6; var best = 0, bd = 9; marks.forEach(function (m, k) { var d = Math.abs(((Math.PI / 2 - m.userData.a - goal) % (Math.PI * 2) + Math.PI * 3) % (Math.PI * 2) - Math.PI); if (d < bd) { bd = d; best = k; } });
        if (best !== cur) { cur = best; openRoom(ctx.pg, best); sayRoom(ctx, best); } },
      hover: function (o) { if (o === rotor) w += 0.6; if (o === mR) nut.v += 0.5; },
      press: function (o) { snd(); if (o.userData.i != null) { openRoom(ctx.pg, o.userData.i); aim(o.userData.i); sayRoom(ctx, o.userData.i); return; } if (o === rotor) { w += 10; return; } if (o === mR) { nut.v += 4; return; } nut.v += 2; } };
  };
  /* Settings: a combination dial; each room a sector under the index, the knob clicks round */
  MAKE.dial = function (ctx) {
    var root = new THREE.Group(), R = rooms(ctx), K = R.k, nt = ctx.night;
    var face = new THREE.Group(); face.rotation.x = Math.PI / 2; root.add(face);
    var bez = lathe([[0, -0.18], [1.2, -0.18], [1.27, -0.1], [1.28, 0.06], [1.22, 0.12], [1.14, 0.12], [1.1, 0.06], [0, 0.06]], 160, nt ? deepMetal(0x6c50c0, 0.28) : M.gold(0.28), face);
    var dialG = new THREE.Group(); root.add(dialG); dialG.position.z = 0.07;
    var dialTex = canvasTex("ing-dial-" + K + (nt ? "n" : "d"), 1024, 1024, function (g, w, h) { var cx = w / 2, cy = h / 2; g.fillStyle = nt ? "#1b1040" : "#f4f0fc"; g.beginPath(); g.arc(cx, cy, w / 2, 0, Math.PI * 2); g.fill();
        g.strokeStyle = nt ? "#d9c8ff" : "#3b2a70"; g.fillStyle = g.strokeStyle; for (var k = 0; k < 100; k++) { var a = -Math.PI / 2 + k * Math.PI * 2 / 100, big = k % 10 === 0, r1 = 0.47 * w, r2 = (big ? 0.41 : 0.44) * w; g.lineWidth = big ? 5 : 2; g.beginPath(); g.moveTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); g.lineTo(cx + Math.cos(a) * r2, cy + Math.sin(a) * r2); g.stroke();
          if (big) { g.font = "600 34px Inter, Helvetica, Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(String(k), cx + Math.cos(a) * 0.36 * w, cy + Math.sin(a) * 0.36 * w); } }
        for (k = 0; k < K; k++) { var a2 = -Math.PI / 2 + k * Math.PI * 2 / K; g.fillStyle = nt ? "rgba(185,150,255,.55)" : "rgba(106,63,181,.45)"; g.beginPath(); g.arc(cx + Math.cos(a2) * 0.27 * w, cy + Math.sin(a2) * 0.27 * w, 15, 0, Math.PI * 2); g.fill(); } }, true);
    var dial = mesh(new THREE.CylinderGeometry(1.08, 1.08, 0.08, 160), [new THREE.MeshPhysicalMaterial({ color: nt ? 0x6c50c0 : 0xc4abf6, metalness: 1, roughness: 0.3 }), new THREE.MeshPhysicalMaterial({ map: dialTex, roughness: 0.35, clearcoat: 0.6 }), M.navy()], dialG);
    dial.rotation.x = Math.PI / 2;
    var studs = []; for (var i = 0; i < K; i++) { var a = Math.PI / 2 - i * Math.PI * 2 / K, s = ball(0.05, M.ivory(), dialG, 16); s.position.set(Math.cos(a) * 0.29 * 2.16, Math.sin(a) * 0.29 * 2.16, 0.06); s.userData.i = i; studs.push(s); }
    var knob = lathe([[0, 0], [0.32, 0], [0.34, 0.04], [0.34, 0.16], [0.3, 0.2], [0, 0.22]], 96, M.pale(), new THREE.Group()); var kf = new THREE.Group(); kf.rotation.x = Math.PI / 2; kf.position.z = 0.1; kf.add(knob); dialG.add(kf);
    var kn = new THREE.InstancedMesh(new THREE.BoxGeometry(0.02, 0.14, 0.03), M.pale(), 72), q = new THREE.Object3D(); for (i = 0; i < 72; i++) { var aa = i * Math.PI * 2 / 72; q.position.set(Math.cos(aa) * 0.345, 0.1, Math.sin(aa) * 0.345); q.rotation.set(0, -aa, 0); q.updateMatrix(); kn.setMatrixAt(i, q.matrix); } kf.add(kn);
    var st = star4(0.16, 0.3, 0.02, nt ? M.navy() : M.bronze(), dialG); st.position.z = 0.34;
    var idx = new THREE.Shape(); idx.moveTo(-0.07, 0); idx.lineTo(0.07, 0); idx.lineTo(0, -0.13); idx.closePath(); var ix = mesh(new THREE.ExtrudeGeometry(idx, { depth: 0.03, bevelEnabled: false }), new THREE.MeshBasicMaterial({ color: nt ? 0xd8c4ff : 0x6a3fb5 }), root); ix.position.set(0, 1.25, 0.14);
    var lever = new THREE.Group(); lever.position.set(1.35, -0.2, 0.05); root.add(lever); var lv = box(0.09, 0.5, 0.08, M.pale(), lever); lv.position.y = -0.25; var lb = ball(0.08, M.navy(), lever, 20); lb.position.y = -0.52;
    var cur = -1, ang = { x: 0, v: 0 }, goal = 0, lev = { x: 0, v: 0 }, last = 0;
    function aim(i) { var want = i * Math.PI * 2 / K, k = Math.round((ang.x - want) / (Math.PI * 2)); goal = want + k * Math.PI * 2; }
    return { root: root, size: 3.0, look: [0.1, 0.24],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aim(i); }
        spring(ang, goal, dt, 10, 4.2); dialG.rotation.z = ang.x; var notch = Math.round(ang.x / (Math.PI / 50)); if (notch !== last) { last = notch; }
        spring(lev, 0, dt, 40, 5); lever.rotation.z = lev.x * 0.5; return Math.abs(ang.v) > 0.002 || Math.abs(goal - ang.x) > 0.001 || Math.abs(lev.v) > 0.01 || !calm; },
      parts: function () { return studs.concat([knob, st, dial, lv, lb, bez]); },
      drag: function (dx) { goal += dx * 5; var step = Math.PI * 2 / K, best = ((Math.round(goal / step) % K) + K) % K; if (best !== cur) { cur = best; openRoom(ctx.pg, best); sayRoom(ctx, best); } },
      hover: function (o) { if (o === knob || o === st) ang.v += 0.4; if (o === lv || o === lb) lev.v += 0.6; },
      press: function (o) { snd(); if (o.userData.i != null) { openRoom(ctx.pg, o.userData.i); aim(o.userData.i); sayRoom(ctx, o.userData.i); return; } if (o === lv || o === lb) { lev.v += 7; return; }
        if (o === knob || o === st) { goal += Math.PI * 2; return; } ang.v += 1.2; } };
  };
  /* Settings: an engraved panel of knobs and switches; the great knob's lamps are the rooms */
  MAKE.panel = function (ctx) {
    var root = new THREE.Group(), R = rooms(ctx), K = Math.min(10, R.k), nt = ctx.night;
    var plateG = box(2.5, 1.62, 0.12, nt ? new THREE.MeshPhysicalMaterial({ color: 0x1a0f3a, metalness: 0.3, roughness: 0.3, clearcoat: 0.8 }) : M.ivory(), root);
    var frameB = band(0, 0, 0, M.pale(), null); var fr = [[0, 0.83, 2.56, 0.05], [0, -0.83, 2.56, 0.05], [1.27, 0, 0.05, 1.7], [-1.27, 0, 0.05, 1.7]].map(function (f) { var b = box(f[2], f[3], 0.16, M.pale(), root); b.position.set(f[0], f[1], 0); return b; });
    var big = new THREE.Group(); big.position.set(-0.55, -0.05, 0.08); root.add(big); var bf = new THREE.Group(); bf.rotation.x = Math.PI / 2; big.add(bf);
    var bk = lathe([[0, 0], [0.34, 0], [0.36, 0.05], [0.36, 0.18], [0.31, 0.24], [0, 0.26]], 96, nt ? deepMetal(0x6c50c0, 0.26) : M.gold(0.26), bf);
    var line = box(0.03, 0.22, 0.02, nt ? M.ivory() : M.navy(), big); line.position.set(0, 0.17, 0.27);
    var lamps = [], lampM = function (on) { return new THREE.MeshPhysicalMaterial({ color: on ? 0xf2e8ff : 0x8a7ab0, emissive: on ? 0xa47cff : 0x000000, emissiveIntensity: on ? 1.4 : 0, roughness: 0.2, clearcoat: 1 }); };
    for (var i = 0; i < K; i++) { var a = Math.PI * (1.15 - 1.3 * (K === 1 ? 0.5 : i / (K - 1))), l = ball(0.045, lampM(false), root, 16); l.position.set(-0.55 + Math.cos(a) * 0.52, -0.05 + Math.sin(a) * 0.52, 0.09); l.userData.i = i; l.userData.a = a; lamps.push(l); }
    var smalls = [[0.45, 0.42], [0.95, 0.42]].map(function (p) { var g = new THREE.Group(); g.position.set(p[0], p[1], 0.07); root.add(g); var f = new THREE.Group(); f.rotation.x = Math.PI / 2; g.add(f);
      var k = lathe([[0, 0], [0.16, 0], [0.17, 0.03], [0.16, 0.12], [0, 0.14]], 64, M.pale(), f); var d = box(0.02, 0.1, 0.02, M.navy(), g); d.position.set(0, 0.08, 0.15); k.userData.knob = g; return k; });
    var toggles = [0.3, 0.7, 1.1].map(function (x) { var g = new THREE.Group(); g.position.set(x, -0.42, 0.08); root.add(g); var boss = cyl(0.07, 0.05, M.pale(), g, 32); boss.rotation.x = Math.PI / 2;
      var bat = cyl(0.025, 0.28, M.pale(), g, 16, 0.018); bat.position.y = 0.12; bat.rotation.x = 0; var tip = ball(0.035, M.pale(), bat, 16); tip.position.y = 0.14;
      var pivot = new THREE.Group(); g.add(pivot); pivot.add(bat); bat.userData.tog = { g: pivot, s: { x: 0.45, v: 0 }, on: 1 }; return bat; });
    var meterG = new THREE.Group(); meterG.position.set(0.72, 0.02, 0.07); root.add(meterG);
    var win = mesh(new THREE.CircleGeometry(0.3, 64, 0, Math.PI), new THREE.MeshPhysicalMaterial({ color: nt ? 0x2a1a58 : 0xf9f6ff, roughness: 0.4 }), meterG); win.position.y = -0.12;
    var needle = box(0.012, 0.28, 0.01, nt ? M.ivory() : M.navy(), meterG); var nP = new THREE.Group(); nP.position.y = -0.12; nP.position.z = 0.01; meterG.add(nP); nP.add(needle); needle.position.y = 0.14;
    var cur = -1, sel = { x: 0, v: 0 }, goal = 0, ned = { x: 0, v: 0 };
    function aim(i) { var l = lamps[i]; if (l) goal = l.userData.a - Math.PI / 2; }
    return { root: root, size: 3.1, look: [0.12, 0.2],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { if (lamps[cur]) lamps[cur].material = lampM(false); cur = i; if (lamps[i]) lamps[i].material = lampM(true); aim(i); ned.v += 3; }
        spring(sel, goal, dt, 14, 5); big.rotation.z = sel.x; spring(ned, calm ? 0 : 0.15 * Math.sin(tt * 1.7) + 0.1 * Math.sin(tt * 4.1), dt, 16, 3); nP.rotation.z = -0.6 + ned.x;
        toggles.forEach(function (b) { var tg = b.userData.tog; spring(tg.s, tg.on ? 0.45 : -0.45, dt, 60, 9); tg.g.rotation.x = tg.s.x; }); return true; },
      parts: function () { return lamps.concat([bk], smalls, toggles, [win, plateG]); },
      drag: function (dx) { goal += -dx * 4; var best = 0, bd = 9; lamps.forEach(function (l, k) { var d = Math.abs(l.userData.a - Math.PI / 2 - goal); if (d < bd) { bd = d; best = k; } }); if (best !== cur) { openRoom(ctx.pg, best); sayRoom(ctx, best); } },
      hover: function (o) { if (o === win) ned.v += 1; },
      press: function (o) { snd(); if (o.userData.i != null) { openRoom(ctx.pg, o.userData.i); sayRoom(ctx, o.userData.i); return; }
        if (o === bk) { var n = roomNames(ctx.pg).length, to = (cur + 1) % Math.max(1, n); openRoom(ctx.pg, to); sayRoom(ctx, to); return; }
        if (o.userData.knob) { o.userData.knob.rotation.z -= Math.PI / 6; ned.v += 2; return; } if (o.userData.tog) { o.userData.tog.on = !o.userData.tog.on; ned.v += 4; return; } ned.v += 5; } };
  };
