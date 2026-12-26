  /* ---------- Ingenium's instruments: the turret of Mentes and the movement of Concordia, made again in true 3D ----------
     The owner's words (26 December 2026): "I want you to further improve and refine Ingenium's live 3D instruments so that they are on the
     same level and standards as Phaistos". Each keeps its own design (the five chambers, the gauge, the star; the three gears) and is now
     drawn with real light: metal that mirrors the sky, enamel, glass and pearl, in Ingenium's violet, lilac, silver and pearl. */
  function star4(r, k, depth, mat, parent) {   /* Ingenium's four-pointed star, raised */
    var s = new THREE.Shape(), n = 8; for (var i = 0; i <= n; i++) { var a = Math.PI / 2 + i * Math.PI * 2 / n, rr = i % 2 ? r * k : r; if (i === 0) s.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); else s.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
    var g = new THREE.ExtrudeGeometry(s, { depth: depth, bevelEnabled: true, bevelThickness: depth * 0.6, bevelSize: r * 0.06, bevelSegments: 3, curveSegments: 4 }); return mesh(g, mat, parent);
  }
  function gearGeo(R, teeth, depth, hub, spokes) {
    var s = new THREE.Shape(), Rr = R - Math.min(0.075, R * 0.16), n = teeth, i;
    for (i = 0; i < n; i++) { var a = i * Math.PI * 2 / n, w = Math.PI * 2 / n;
      var p = [[Rr, a], [R, a + w * 0.18], [R, a + w * 0.48], [Rr, a + w * 0.66]];
      p.forEach(function (q, j) { var x = Math.cos(q[1]) * q[0], y = Math.sin(q[1]) * q[0]; if (i === 0 && j === 0) s.moveTo(x, y); else s.lineTo(x, y); }); }
    s.closePath();
    if (spokes) { for (i = 0; i < spokes; i++) { var c = i * Math.PI * 2 / spokes + Math.PI / spokes, h = new THREE.Path(), rm = (hub + Rr * 0.82) / 2, ra = (Rr * 0.82 - hub) * 0.42;
        h.absarc(Math.cos(c) * rm, Math.sin(c) * rm, ra, 0, Math.PI * 2, true); s.holes.push(h); } }
    var hb = new THREE.Path(); hb.absarc(0, 0, hub * 0.42, 0, Math.PI * 2, true); s.holes.push(hb);
    var g = new THREE.ExtrudeGeometry(s, { depth: depth, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 2, curveSegments: 6 }); g.translate(0, 0, -depth / 2); return g;
  }
  function deepMetal(c, r) { return new THREE.MeshPhysicalMaterial({ color: c, metalness: 1, roughness: r, clearcoat: 0.35, clearcoatRoughness: 0.18 }); }
  function gbNow() { try { var s = W.IngTurret && W.IngTurret.state && W.IngTurret.state(); if (s && s.avail != null && isFinite(+s.avail)) return (+s.avail).toFixed(1); } catch (e) {} return ""; }
  MAKE.turret = function (ctx) {
    var root = new THREE.Group(), nt = ctx.night, R0 = 1.24;
    var body = nt ? deepMetal(0x6c50c0, 0.3) : M.gold(0.3), lip = M.pale(), drumM = nt ? deepMetal(0x3e2a7c, 0.34) : M.bronze(), enamel = M.navy(), silver = M.pale();
    /* the case: a heavy disc, its edge rounded, turned toward the eye */
    var face = new THREE.Group(); face.rotation.x = Math.PI / 2; root.add(face);
    var caseMesh = lathe([[0, -0.2], [R0 - 0.08, -0.2], [R0, -0.13], [R0 + 0.025, -0.02], [R0, 0.09], [R0 - 0.07, 0.13], [R0 - 0.13, 0.13], [R0 - 0.16, 0.10], [0, 0.10]], 180, body, face);
    /* the bezel's knurling: fine ridges all round */
    var kn = new THREE.InstancedMesh(new THREE.BoxGeometry(0.022, 0.17, 0.05), lip, 200), q = new THREE.Object3D();
    for (var i = 0; i < 200; i++) { var a = i * Math.PI * 2 / 200; q.position.set(Math.cos(a) * (R0 + 0.012), -0.04, Math.sin(a) * (R0 + 0.012)); q.rotation.set(0, -a, 0); q.updateMatrix(); kn.setMatrixAt(i, q.matrix); }
    face.add(kn);
    /* the gauge: an engraved scale on a satin ring, and how much a model may weigh */
    var gb = gbNow();
    var scale = new THREE.MeshPhysicalMaterial({ map: canvasTex("ing-scale-" + (nt ? "n" : "d") + gb + lang(), 1024, 1024, function (g, w, h) {
        g.clearRect(0, 0, w, h); var cx = w / 2, cy = h / 2, ink = nt ? "#1d1145" : "#3b2a70";
        g.strokeStyle = ink; g.fillStyle = ink; g.lineCap = "round";
        for (var k = 0; k <= 50; k++) { var an = Math.PI * (1.2 - 1.4 * k / 50) , big = k % 5 === 0, r1 = 0.425 * w, r2 = (big ? 0.385 : 0.405) * w;
          g.lineWidth = big ? 5 : 2.4; g.beginPath(); g.moveTo(cx + Math.cos(an) * r1, cy - Math.sin(an) * r1); g.lineTo(cx + Math.cos(an) * r2, cy - Math.sin(an) * r2); g.stroke();
          if (big) { g.font = "600 30px Inter, Helvetica, Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; var rt = 0.35 * w; g.fillText(String(k / 5), cx + Math.cos(an) * rt, cy - Math.sin(an) * rt); } }
        if (gb) { var txt = t("gb").replace("{n}", gb).toUpperCase(); g.font = "600 26px Inter, Helvetica, Arial, sans-serif"; g.textBaseline = "middle";
          var rr = 0.405 * w, tot = 0, cw = []; for (var c = 0; c < txt.length; c++) { cw.push(g.measureText(txt[c]).width + 4); tot += cw[c]; }
          var a0 = Math.PI * 1.5 - tot / rr / 2; for (c = 0; c < txt.length; c++) { var aa = a0 + (cw[c] / 2) / rr; g.save(); g.translate(cx + Math.cos(aa) * rr, cy - Math.sin(aa) * rr); g.rotate(Math.PI * 1.5 - aa); g.textAlign = "center"; g.fillText(txt[c], 0, 0); g.restore(); a0 += cw[c] / rr; } }
      }, true), transparent: true, metalness: 0, roughness: 0.5, depthWrite: false });
    var plate = mesh(new THREE.RingGeometry(0.9, 1.13, 160, 1), nt ? deepMetal(0xa58ae6, 0.4) : M.gold(0.42), root); plate.position.z = 0.105;
    var ink = mesh(new THREE.PlaneGeometry(2.6, 2.6), scale, root); ink.position.z = 0.112; ink.renderOrder = 2; ink.userData.noPop = true;
    /* the index at the top: a small silver wedge pointing in */
    var tri = new THREE.Shape(); tri.moveTo(-0.06, 0); tri.lineTo(0.06, 0); tri.lineTo(0, -0.11); tri.closePath();
    var idx = mesh(new THREE.ExtrudeGeometry(tri, { depth: 0.03, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.01, bevelSegments: 2 }), silver, root); idx.position.set(0, 1.2, 0.13);
    /* the drum: a raised disc that turns, with five chambers */
    var drum = new THREE.Group(); root.add(drum); drum.position.z = 0.1;
    var dface = new THREE.Group(); dface.rotation.x = Math.PI / 2; drum.add(dface);
    var drumMesh = lathe([[0, 0], [0.84, 0], [0.87, 0.03], [0.87, 0.06], [0, 0.06]], 160, drumM, dface);
    var N = 5, topS = new THREE.Shape(); topS.absarc(0, 0, 0.865, 0, Math.PI * 2, false);
    for (i = 0; i < N; i++) { var ha = Math.PI / 2 + i * Math.PI * 2 / N, hp = new THREE.Path(); hp.absarc(Math.cos(ha) * 0.52, Math.sin(ha) * 0.52, 0.17, 0, Math.PI * 2, true); topS.holes.push(hp); }
    var topG = new THREE.ExtrudeGeometry(topS, { depth: 0.05, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.014, bevelSegments: 3, curveSegments: 48 });
    var topM = mesh(topG, drumM, drum); topM.position.z = 0.062;
    var cups = [];
    for (i = 0; i < N; i++) { var an = Math.PI / 2 + i * Math.PI * 2 / N, g2 = new THREE.Group(); g2.position.set(Math.cos(an) * 0.52, Math.sin(an) * 0.52, 0.124); drum.add(g2);
      var cf = new THREE.Group(); cf.rotation.x = Math.PI / 2; g2.add(cf);
      var rimC = lathe([[0.17, -0.005], [0.205, 0.0], [0.215, 0.03], [0.205, 0.055], [0.18, 0.06], [0.165, 0.035]], 72, lip, cf);
      var bowl = lathe([[0.168, 0.034], [0.16, -0.01], [0.13, -0.045], [0.07, -0.058], [0, -0.06]], 64, enamel, cf);
      var pin = ball(0.02, silver, cf); pin.position.y = -0.052;
      rimC.userData.i = i; bowl.userData.i = i; cups.push(rimC); cups.push(bowl); }
    /* the hub: a well of enamel and Ingenium's star in silver */
    var hubF = new THREE.Group(); hubF.rotation.x = Math.PI / 2; hubF.position.z = 0.125; drum.add(hubF);
    var hub = lathe([[0, 0], [0.2, 0], [0.215, 0.025], [0.2, 0.05], [0.16, 0.055], [0, 0.04]], 96, enamel, hubF);
    var st = star4(0.15, 0.3, 0.025, silver, drum); st.position.z = 0.19;
    var spin = { x: 0, v: 0 }, goal = 0, free = 0, glow = { x: 0, v: 0 };
    function settle() { var step = Math.PI * 2 / N; goal = Math.round(spin.x / step) * step; }
    return { root: root, size: 2.95, look: [0.1, 0.22],
      tick: function (tt, dt, calm) { if (free) { spin.v *= Math.exp(-dt * 1.4); spin.x += spin.v * dt; if (Math.abs(spin.v) < 0.6) { free = 0; settle(); } } else { if (!calm) goal += dt * 0.04; spring(spin, goal, dt, 18, 6.5); }
        drum.rotation.z = spin.x; spring(glow, 0, dt, 20, 5); st.rotation.z = -spin.x * 0.5 + glow.x * 0.6; return free || Math.abs(spin.v) > 0.002 || Math.abs(goal - spin.x) > 0.001 || Math.abs(glow.v) > 0.01 || !calm; },
      parts: function () { return cups.concat([st, hub, topM, caseMesh, plate]); },
      drag: function (dx) { free = 1; spin.v += dx * 22; },
      hover: function (o) { if (o === st) glow.v += 0.6; else if (o.userData.i != null) spin.v += 0.12; },
      press: function (o) { snd(); var step = Math.PI * 2 / N;
        if (o.userData.i != null) { var i = o.userData.i, want = -i * step, k = Math.round((spin.x - want) / (Math.PI * 2)); goal = want + k * Math.PI * 2; free = 0; var ms = models(); ctx.say(ms[i] ? t("model") + ": " + ms[i] : t("none")); return; }
        if (o === st || o === hub) { free = 1; spin.v += 14 * (Math.random() < 0.5 ? -1 : 1); glow.v += 3; return; }
        free = 0; goal += step; } };
  };
  MAKE.movement = function (ctx) {
    var root = new THREE.Group(), nt = ctx.night;
    var face = new THREE.Group(); face.rotation.x = Math.PI / 2; root.add(face);
    var dish = lathe([[0, -0.14], [1.24, -0.14], [1.32, -0.08], [1.35, 0.03], [1.31, 0.1], [1.25, 0.1], [1.21, 0.02], [0, 0.0]], 180, nt ? deepMetal(0x2e1d5e, 0.36) : M.ivory(), face);
    var rimB = band(1.29, 0.06, 0.05, M.pale(), face); rimB.position.y = 0.1;
    var floorM = nt ? new THREE.MeshPhysicalMaterial({ color: 0x120a28, metalness: 0.2, roughness: 0.42, clearcoat: 0.5, clearcoatRoughness: 0.3 }) : M.ivory(); var floor = mesh(new THREE.CircleGeometry(1.21, 96), floorM, root); floor.position.z = 0.004;
    var guil = new THREE.MeshPhysicalMaterial({ map: canvasTex("ing-guilloche-" + (nt ? "n" : "d"), 1024, 1024, function (g, w, h) {
        var cx = w / 2, cy = h / 2; g.fillStyle = nt ? "#1a0f38" : "#f6f2fd"; g.fillRect(0, 0, w, h);
        g.strokeStyle = nt ? "rgba(190,160,255,.16)" : "rgba(110,80,190,.12)"; g.lineWidth = 1.4;
        for (var k = 0; k < 140; k++) { g.beginPath(); for (var j = 0; j <= 360; j += 2) { var a = j * Math.PI / 180, r = 40 + k * 3.3 + 7 * Math.sin(a * 18 + k * 0.35); var x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r; if (!j) g.moveTo(x, y); else g.lineTo(x, y); } g.stroke(); }
        g.strokeStyle = nt ? "rgba(200,175,255,.22)" : "rgba(120,90,200,.16)"; g.lineWidth = 2; g.beginPath(); g.arc(cx, cy, 0.47 * w, 0, Math.PI * 2); g.stroke(); }, true),
      metalness: nt ? 0.35 : 0.1, roughness: 0.38, clearcoat: 0.7, clearcoatRoughness: 0.12 });
    var dial = mesh(new THREE.CircleGeometry(1.2, 128), guil, root); dial.position.z = 0.03;
    var big = mesh(gearGeo(0.58, 30, 0.07, 0.2, 6), M.gold(0.26), root); big.position.z = 0.08;
    var ringE = band(0.33, 0.12, 0.04, M.navy(), null); var ringF = new THREE.Group(); ringF.rotation.x = Math.PI / 2; ringF.add(ringE); ringF.position.z = 0.13; root.add(ringF);
    var st = star4(0.17, 0.3, 0.025, M.pale(), root); st.position.z = 0.16;
    var gl = mesh(gearGeo(0.31, 16, 0.06, 0.12, 0), M.bronze(), root), gr = mesh(gearGeo(0.31, 16, 0.06, 0.12, 0), M.bronze(), root);
    var off = 0.58 + 0.31 - 0.055; gl.position.set(-off, 0, 0.06); gr.position.set(off, 0, 0.06);
    function plus(g) { var b = new THREE.Group(); g.add(b); b.position.z = 0.05; var bo = cyl(0.085, 0.04, M.pale(), b, 40); bo.rotation.x = Math.PI / 2;
      var h = box(0.09, 0.016, 0.02, nt ? M.navy() : M.ivory(), b), v = box(0.016, 0.09, 0.02, nt ? M.navy() : M.ivory(), b); h.position.z = v.position.z = 0.025; return b; }
    var pl = plus(gl), prr = plus(gr);
    var jewelM = new THREE.MeshPhysicalMaterial({ color: 0x8a5cff, metalness: 0, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.02, emissive: 0x2a0d6a, emissiveIntensity: nt ? 1 : 0.35 });
    [[0, 0.2], [-off, 0.13], [off, 0.13]].forEach(function (q) { var j = ball(0.035, jewelM, root, 24); j.position.set(q[0], 0, q[1]); j.userData.noPop = true; });
    var ang = { x: 0, v: 0 }, w = 0, nud = { x: 0, v: 0 };
    return { root: root, size: 2.95, look: [0.12, 0.2],
      tick: function (tt, dt, calm) { var base = calm ? 0 : 0.18; w += (base - w) * Math.min(1, dt * 0.8); ang.v *= Math.exp(-dt * 1.1); ang.x += (w + ang.v) * dt; spring(nud, 0, dt, 40, 5);
        big.rotation.z = ang.x + nud.x * 0.05; var r = 30 / 16; gl.rotation.z = -ang.x * r + Math.PI / 16 - nud.x * 0.05 * r; gr.rotation.z = -ang.x * r + Math.PI / 16 - nud.x * 0.05 * r; st.rotation.z = ang.x; pl.rotation.z = -gl.rotation.z; prr.rotation.z = -gr.rotation.z;
        return Math.abs(ang.v) > 0.01 || Math.abs(nud.v) > 0.01 || !calm; },
      parts: function () { return [big, gl, gr, st, dish, dial]; },
      drag: function (dx) { ang.v += dx * 14; },
      hover: function (o) { if (o === gl || o === gr || o === big) nud.v += 0.8; },
      press: function (o) { snd(); var ps = blendParts();
        if (o === gl || o === gr) { var i = o === gl ? 0 : 1; nud.v += 6; ang.v += 1.6; ctx.say(ps[i] ? t("model") + ": " + ps[i] : t("pick")); return; }
        if (o === st || o === big) { ang.v += 5; ctx.say(ps.length ? ps.join(" \u00b7 ") : t("pick")); return; } nud.v += 3; } };
  };
