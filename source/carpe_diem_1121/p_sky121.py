"""1121 · the Quiet Screen's real sky, and the Day sky choice. Her words (29 December 2026): "the clouds are ugly and look fake"; and
before (14 December 2026): "All of the clouds looks fake and not cloud-like at all. I want real proper clouds that move about on the
sky". From the preview she chose the app's own sky colours by Day, then: "I want both options built in as choices for me to choose from
at my leisure". sky/patch_qs52_sky.py with sky/sky8192.webp (Carpe Diem's own copy of the picture, its measures and the tools that made
them) on the page; the panel's Day sky words in English and French, beside the weather's."""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKY = os.path.join(HERE, "sky")


def apply(p, full=True):
    if 'id="qsc-sky-data"' in p.s:
        raise SystemExit("%s: 1121's sky is already in this page" % p.label)
    tmp = tempfile.mkdtemp(prefix="cd1121-")
    try:
        f = os.path.join(tmp, "page.html")
        open(f, "w", encoding="utf-8").write(p.s)
        r = subprocess.run([sys.executable, "-I", os.path.join(SKY, "patch_qs52_sky.py"), f, os.path.join(SKY, "sky8192.webp"),
                            os.path.join(SKY, "sky8192.json")], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit("the sky's patch stopped: " + (r.stderr or r.stdout).strip()[-300:])
        p.s = open(f, encoding="utf-8").read()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    p.rep('"showers":"Showers","rain":"Rain"', '"showers":"Showers","rain":"Rain","skyDayL":"Day sky","skyApp":"App colours","skyTrue":"True colours"')
    p.rep('"showers":"Averses","rain":"Pluie"', '"showers":"Averses","rain":"Pluie","skyDayL":"Ciel de jour","skyApp":"Couleurs de l’app","skyTrue":"Couleurs réelles"')
    if p.s.count('id="qsc-sky-data"') != 1 or "segRow(WORDS.skyDayL" not in p.s:
        raise SystemExit("the sky is not whole in the page")
