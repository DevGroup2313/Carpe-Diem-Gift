"""make_module.py MODULE_OUT : Ingenium's module for the Guide's and Settings's heads and the instruments the owner approved (27 December 2026).

Writes modules/rNNN.js for Ingenium's build (source/build/build_page.py): the heads' styles and the instruments' styles; the heads' code
(ing_heads.js: the Guide and Settings given heads of their own from the heads kit, IngStudios.kit.hero) and the instruments' engine
(instruments/port_inst_img.py: the approved pictures in layers); and an empty block, ing-scene-instruments, which the build fills with
the pictures in the master edition (instruments/ing_inst_img.json, made by ing_layers.py and instruments/pack_img.py) and carried.py
keeps beside the page. 8.92: Adamas's holders too, beneath its live diamond (modules/r292.js hands them its pointer)."""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; num = os.path.basename(out).split(".")[0].upper()
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, os.path.join(HERE, "instruments", "port_inst_img.py"), tmp], check=True, stdout=subprocess.DEVNULL)
    ijs = open(tmp + "/ing_inst3d.js", encoding="utf-8").read(); icss = open(tmp + "/ing_inst3d.css", encoding="utf-8").read()
hjs = open(os.path.join(HERE, "ing_heads.js"), encoding="utf-8").read(); hcss = open(os.path.join(HERE, "ing_heads.css"), encoding="utf-8").read()
head = """/* ============ %s · THE GUIDE AND SETTINGS IN HEADS OF THEIR OWN, AND THE INSTRUMENTS SHE APPROVED (27 December 2026) ============
   The owner's words: "Ingenium's Settings and Guide pages need their own instruments and designs as well." Of a first live attempt: "These
   are too light on Day mode and too dark on Night mode, They are overly smooth and glossy". She then chose from rendered previews (Blender,
   Cycles): the compass's metal and crystal finish; for the Guide the star chart, the orrery, the guidebook and the celestial globe; for
   Settings the watch movement, the combination dial, the gyroscope and the control panel; for Mentes and Concordia the turret and the
   movement. Of a live redraw of those: "These are not the designs that I approved of. Please stop and put the ones that I chose and not
   this mess." And of the previews: "the light silver metal is too smooth and glossy and [lacks] colour contrast and definition for the
   Settings page instrument and the control panel, basically they all need to be sharpened and look more crisp and sharp, this goes for
   all of the pages and their instruments."
   So each instrument is the very picture she approved, refined as she asked (satin turned silver, darker steel and violet enamel beside
   it, crisper), rendered in layers: what turns is a layer of its own, turned in its own plane as the camera saw it, so that at rest the
   instrument is the picture itself. Its parts answer the pointer and a press (the rooms open, the wheels turn, the knobs click, the
   toggles flip), it leans toward the pointer with its layers a little apart, sways slowly, sinks with a sound when pressed, and follows
   Day and Night at once. With Minimal motion it rests. The pictures are in the block ing-scene-instruments, which Ingenium's build fills
   in the master edition and carried.py keeps beside the page in the repositories (about 12 MB, which would otherwise take the page near
   GitHub's limit for one file), read the first time an instrument is wanted (ingFill), its length and fingerprint checked. */
""" % num
mod = ('<style id="%s-css">\n' % num.lower() + head + hcss + "\n" + icss + "\n</style>\n<script>\n" + hjs + "\n" + ijs + "\n</script>\n"
       + '<script type="text/plain" id="ing-scene-instruments">/*ING_INST_IMG*/</script>\n')
open(out, "w", encoding="utf-8").write(mod); print("make_module.py: %s, %d bytes" % (out, len(mod)))
