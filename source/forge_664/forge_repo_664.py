"""Writes The Forge 664 into its repositories: the page, BUILD_INFO.txt, the README's opening, the Fire app's version, and the
clouds' credit in THIRD_PARTY_NOTICES.txt.
usage: forge_repo_664.py THE_FORGE.html FORGE_WINDOWS_REPO FORGE_IOS_REPO FORGE_MAC_REPO FORGE_FIRE_REPO INGENIUM_SOURCE
INGENIUM_SOURCE is Ingenium's source folder (its "source" directory), where the Forge's helpers are kept: the Mac app's quick
page (offline_project/forge_644/forge_quick_split.py) and the fingerprints (security/fingerprint.py).
What is new in 664 is read from notes_664.txt beside this script (plain words, one paragraph), followed by the versions of
the apps the full page carries. As 656 did, the Mac project gets the quick page and its text parts; every other copy is the
full page. The four repositories' THIRD_PARTY_NOTICES.txt (the same text in each) gain, in their tenth entry (the Quiet
Screen's pictures), the clouds of its sky (a Poly Haven sky, CC0). The Windows repository's quick_split.py, the licences and the
app shells are 663's, unchanged."""
import json, os, re, shutil, subprocess, sys, textwrap

if len(sys.argv) != 7:
    sys.exit(__doc__)
page, win, ios, mac, fire, ing = sys.argv[1:7]
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(page, encoding="utf-8").read()
if 'pass:"664"' not in t or 'id="forge-bi-meta"' not in t:
    raise SystemExit("give the full 664 page (the_forge.html, carrying its apps)")
meta = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', t, re.S).group(1))
V = {a["key"]: a["version"] for a in meta["apps"]}
notes = " ".join(open(os.path.join(HERE, "notes_664.txt"), encoding="utf-8").read().split())
if not notes or "TODO" in notes:
    raise SystemExit("notes_664.txt: say what is new in 664 first")
NEW = "\n".join(textwrap.wrap(
    "New in 664. " + notes + " The full page carries Ingenium %s, Carpe Diem %s and Inkwell %s." % (V["ingenium"], V["cd"], V["inkwell"]),
    72)) + "\n\nNew in 663, the build before."

CLOUDS = [
    "    - The clouds of the Quiet Screen's sky (from 664): cut from \"Kloofendal",
    "      48d Partly Cloudy (Pure Sky)\" by Greg Zaal, its sky edited by Jarod",
    "      Guest, from Poly Haven, https://polyhaven.com, given to the public",
    "      domain under the Creative Commons CC0 1.0 dedication. Only its",
    "      clouds are carried, as one grey picture. CC0 asks for no credit; it",
    "      is given all the same.",
]
SRTM = "      https://s3.amazonaws.com/elevation-tiles-prod/skadi/N19/N19W073.hgt.gz"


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
    edit(path, [("Pass: 663", "Pass: 664"), ("Stamp: 9s95", "Stamp: 9s96")])
    s = open(path, encoding="utf-8").read()
    s, n = re.subn(r"^Build: \d{4}-\d{2}-\d{2}$", "Build: 2026-12-20", s, count=1, flags=re.M)
    if n != 1:
        raise SystemExit("%s: no Build: line" % path)
    open(path, "w", encoding="utf-8", newline="").write(s)


def notices(path):
    """the clouds, in the tenth entry (the Quiet Screen's pictures) after the mountain's ground, keeping the file's line endings"""
    raw = open(path, "rb").read()
    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    s = raw.decode("utf-8").replace("\r\n", "\n")
    if "Kloofendal" in s:
        return  # written by an earlier run of this script
    L = s.split("\n")
    k = [i for i, l in enumerate(L) if l == SRTM]
    if len(k) != 1 or "Dayvable" not in s:
        raise SystemExit("%s: the Quiet Screen's entry (its mountain's ground) was not found once" % path)
    L[k[0] + 1:k[0] + 1] = CLOUDS
    open(path, "wb").write("\n".join(L).replace("\n", nl.decode()).encode("utf-8"))


HEAD = ("Build 663 (9s95), 2026-12-18. Made by The Forge, 18 December 2026.", "Build 664 (9s96), 2026-12-20. Made by The Forge, 20 December 2026.")


def readme(path):
    edit(path, [HEAD, ("New in 662, the build before.", "New in 662."), ("New in 663.", NEW)])


shutil.copyfile(page, os.path.join(win, "the_forge.html"))
build_info(os.path.join(win, "BUILD_INFO.txt"))
readme(os.path.join(win, "README.txt"))
notices(os.path.join(win, "THIRD_PARTY_NOTICES.txt"))
for rel in ("www/the_forge.html", "iphone-ipad/TheForge/www/the_forge.html"):
    shutil.copyfile(page, os.path.join(ios, rel))
build_info(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"))
readme(os.path.join(ios, "iphone-ipad", "README.txt"))
notices(os.path.join(ios, "iphone-ipad", "THIRD_PARTY_NOTICES.txt"))
subprocess.check_call([sys.executable, os.path.join(ing, "offline_project", "forge_644", "forge_quick_split.py"), page, os.path.join(mac, "Mac project")])
build_info(os.path.join(mac, "Mac project", "BUILD_INFO.txt"))
readme(os.path.join(mac, "Mac project", "README.txt"))
notices(os.path.join(mac, "Mac project", "THIRD_PARTY_NOTICES.txt"))
for rel in ("the_forge.html", "app/src/main/assets/the_forge.html"):
    shutil.copyfile(page, os.path.join(fire, rel))
build_info(os.path.join(fire, "BUILD_INFO.txt"))
edit(os.path.join(fire, "README.txt"), [HEAD])
edit(os.path.join(fire, "app", "build.gradle"), [("versionName '663'", "versionName '664'")])
notices(os.path.join(fire, "THIRD_PARTY_NOTICES.txt"))
sys.path.insert(0, os.path.join(ing, "security"))
import fingerprint
fingerprint.write(os.path.join(win, "BUILD_INFO.txt"), ["the_forge.html"])
fingerprint.write(os.path.join(mac, "Mac project", "BUILD_INFO.txt"), ["the_forge.html", "the_forge_parts"])
fingerprint.write(os.path.join(fire, "BUILD_INFO.txt"), ["the_forge.html", "app/src/main/assets/the_forge.html"])
fingerprint.write(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"), ["TheForge/www/the_forge.html"])
print("The Forge 664 written into", win, ios, mac, "and", fire)
