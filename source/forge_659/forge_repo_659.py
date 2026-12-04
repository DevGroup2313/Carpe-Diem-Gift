"""Writes The Forge 659 into its repositories: the page, BUILD_INFO.txt, the README's opening, and the Fire app's version.
usage: forge_repo_659.py THE_FORGE.html FORGE_WINDOWS_REPO FORGE_IOS_REPO FORGE_MAC_REPO FORGE_FIRE_REPO INGENIUM_SOURCE
INGENIUM_SOURCE is Ingenium's source folder (its "source" directory), where the Forge's helpers are kept: the Mac app's quick
page (offline_project/forge_644/forge_quick_split.py) and the fingerprints (security/fingerprint.py).
What is new in 659 is read from notes_659.txt beside this script (plain words, one paragraph), followed by the versions of
the apps the full page carries. As 656 did, the Mac project gets the quick page and its text parts; every other copy is the
full page. The Windows repository's quick_split.py, the licences, the notices and the app shells are 658's, unchanged."""
import json, os, re, shutil, subprocess, sys, textwrap

if len(sys.argv) != 7:
    sys.exit(__doc__)
page, win, ios, mac, fire, ing = sys.argv[1:7]
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(page, encoding="utf-8").read()
if 'pass:"659"' not in t or 'id="forge-bi-meta"' not in t:
    raise SystemExit("give the full 659 page (the_forge.html, carrying its apps)")
meta = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', t, re.S).group(1))
V = {a["key"]: a["version"] for a in meta["apps"]}
notes = " ".join(open(os.path.join(HERE, "notes_659.txt"), encoding="utf-8").read().split())
if not notes or "TODO" in notes:
    raise SystemExit("notes_659.txt: say what is new in 659 first")
NEW = "\n".join(textwrap.wrap(
    "New in 659. " + notes + " The full page carries Ingenium %s, Carpe Diem %s and Inkwell %s." % (V["ingenium"], V["cd"], V["inkwell"]),
    72)) + "\n\nNew in 658, the build before."


def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for a, b in pairs:
        if s.count(a) == 0 and b in s:
            continue  # written by an earlier run of this script (the page given again)
        if s.count(a) != 1:
            raise SystemExit("%s: %r not found once" % (path, a[:60]))
        s = s.replace(a, b)
    open(path, "w", encoding="utf-8", newline="").write(s)


def build_info(path):
    edit(path, [("Pass: 658", "Pass: 659"), ("Stamp: 9s90", "Stamp: 9s91")])
    s = open(path, encoding="utf-8").read()
    s, n = re.subn(r"^Build: \d{4}-\d{2}-\d{2}$", "Build: 2026-12-04", s, count=1, flags=re.M)
    if n != 1:
        raise SystemExit("%s: no Build: line" % path)
    open(path, "w", encoding="utf-8", newline="").write(s)


HEAD = ("Build 658 (9s90), 2026-12-03. Made by The Forge, 3 December 2026.", "Build 659 (9s91), 2026-12-04. Made by The Forge, 4 December 2026.")


def readme(path):
    edit(path, [HEAD, ("New in 657, the build before.", "New in 657."), ("New in 658.", NEW)])


shutil.copyfile(page, os.path.join(win, "the_forge.html"))
build_info(os.path.join(win, "BUILD_INFO.txt"))
readme(os.path.join(win, "README.txt"))
for rel in ("www/the_forge.html", "iphone-ipad/TheForge/www/the_forge.html"):
    shutil.copyfile(page, os.path.join(ios, rel))
build_info(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"))
readme(os.path.join(ios, "iphone-ipad", "README.txt"))
subprocess.check_call([sys.executable, os.path.join(ing, "offline_project", "forge_644", "forge_quick_split.py"), page, os.path.join(mac, "Mac project")])
build_info(os.path.join(mac, "Mac project", "BUILD_INFO.txt"))
readme(os.path.join(mac, "Mac project", "README.txt"))
for rel in ("the_forge.html", "app/src/main/assets/the_forge.html"):
    shutil.copyfile(page, os.path.join(fire, rel))
build_info(os.path.join(fire, "BUILD_INFO.txt"))
edit(os.path.join(fire, "README.txt"), [HEAD])
edit(os.path.join(fire, "app", "build.gradle"), [("versionName '658'", "versionName '659'")])
sys.path.insert(0, os.path.join(ing, "security"))
import fingerprint
fingerprint.write(os.path.join(win, "BUILD_INFO.txt"), ["the_forge.html"])
fingerprint.write(os.path.join(mac, "Mac project", "BUILD_INFO.txt"), ["the_forge.html", "the_forge_parts"])
fingerprint.write(os.path.join(fire, "BUILD_INFO.txt"), ["the_forge.html", "app/src/main/assets/the_forge.html"])
fingerprint.write(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"), ["TheForge/www/the_forge.html"])
print("The Forge 659 written into", win, ios, mac, "and", fire)
