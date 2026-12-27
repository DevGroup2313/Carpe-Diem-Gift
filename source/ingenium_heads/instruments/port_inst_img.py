"""port_inst_img.py OUT_DIR : Ingenium's instruments as the owner's approved pictures in layers (27 December 2026).

Made from the engine port_inst_gl.py writes (its words in eight languages, its pages, the picker in the corner's well, the seat on a phone,
the rooms), with the live redraw taken out (the owner's words: "These are not the designs that I approved of. Please stop and put the ones
that I chose and not this mess") and ing_img.js put in its place: the very pictures she approved, cut into layers that turn."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
subprocess.run([sys.executable, os.path.join(HERE, "port_inst_gl.py"), out], check=True, stdout=subprocess.DEVNULL)
p = os.path.join(out, "ing_inst3d.js"); s = open(p, encoding="utf-8").read()
def cut(a, b, new=""):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
def once(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
# the light, the materials, the shapes and the models of the redraw: gone
cut("  /* ---------- the light, by Day and by Night", "  var HEADS = {}, ACTIVE = null, RAF = 0, LAST = 0, INTER = 0;", "  function spring(s, goal, dt, k, c) { s.v += (k * (goal - s.x) - c * s.v) * dt; s.x += s.v * dt; return s.x; }\n")
# its camera, scene and drawing: the layered pictures in their place
cut("  function frame(box, inst) {", "  function loop(ts) {", open(os.path.join(HERE, "ing_img.js"), encoding="utf-8").read() + "\n")
i = s.index("  function hitAt(H, e) { var r = H.stage.getBoundingClientRect(); var v = new THREE.Vector2("); j = s.index("return hs[0] || null; }\n", i) + len("return hs[0] || null; }\n"); s = s[:i] + s[j:]
once("var h = hitAt(H, e), o = h ? partOf(H, h.object) : null;", "var h = hitAt(H, e), o = h ? h.part : null;")
once("if (o && H.inst.press) { if (o.userData.pop) o.userData.pop.v += 7; H.inst.press(o, h); }", "if (o && H.inst && H.inst.press) { pop(H, h); H.inst.press(o, h); }")
once("var ps = H.inst && H.inst.parts ? H.inst.parts() : []; if (ps[0] && H.inst.press) H.inst.press(ps[0], null);", "if (H.inst && H.inst.press) { H.sink.v += 6; H.inst.press(\"_key\", null); }")
once("if (!W.THREE) return false; THREE = W.THREE; if (!GLREADY) { loadModels().then(function () { GLREADY = true; makeAll(); }); return false; }", "if (!imgs()) return false;")
assert "THREE." not in s.replace("var THREE = null;", ""), [l for l in s.split("\n") if "THREE." in l][:3]
open(p, "w", encoding="utf-8").write(s)
c = os.path.join(out, "ing_inst3d.css"); css = open(c, encoding="utf-8").read()
css += """
/* 27 December 2026: the approved pictures, in layers */
html body .ihx-i3-stage .iil-tilt{position:absolute;inset:0;transform-style:preserve-3d;transform-origin:50% 50%;will-change:transform}
html body .ihx-i3-stage .iil-full,html body .ihx-i3-stage .iil-l,html body .ihx-i3-stage .iil-fx{position:absolute;left:0;top:0;transform-origin:0 0;pointer-events:none;user-select:none;-webkit-user-select:none;-webkit-user-drag:none;max-width:none}
html body .ihx-i3-stage .iil-glow{position:absolute;left:0;top:0;border-radius:50%;pointer-events:none;transform-origin:0 0;mix-blend-mode:screen;background:radial-gradient(circle,rgba(214,196,255,.8),rgba(176,148,255,.3) 42%,rgba(150,120,255,0) 70%)}
html body .ihx-i3-stage .iil-mark{background:radial-gradient(circle,rgba(226,210,255,.75),rgba(180,150,255,.32) 40%,rgba(150,120,255,0) 72%)}
html body .ihx-i3-stage .iil-sheen{position:absolute;inset:0;pointer-events:none;background:linear-gradient(112deg,rgba(255,255,255,0) 38%,rgba(255,255,255,.22) 50%,rgba(255,255,255,0) 62%);background-size:260% 260%;mix-blend-mode:soft-light;opacity:.9}
html body[data-theme=night] .ihx-i3-stage .iil-sheen{mix-blend-mode:screen;opacity:.35}
html body .ihx-i3-stage .iil-planet{z-index:3}
"""
open(c, "w", encoding="utf-8").write(css)
print("port_inst_img.py: %s %d bytes, %s %d bytes" % (os.path.basename(p), len(s), os.path.basename(c), len(css)))
