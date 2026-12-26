"""Writes The Forge 671 into its four repositories: the page, BUILD_INFO.txt, the README's opening, the Fire app's version and the
notices (the Quiet Screen 5.0's filmed waterfalls, its lands and its moon, in place of the film of 4.4, which is no longer carried).
usage: forge_repo_669.py THE_FORGE.html FORGE_WINDOWS_REPO FORGE_IOS_REPO FORGE_MAC_REPO FORGE_FIRE_REPO INGENIUM_SOURCE
INGENIUM_SOURCE is Ingenium's source folder (its "source" directory), where the Forge's helpers are kept: the Mac app's quick
page (offline_project/forge_644/forge_quick_split.py) and the fingerprints (security/fingerprint.py).
What is new in 671 is read from notes_671.txt beside this script (plain words, one paragraph), followed by the versions of
the apps the full page carries. As 668 did, the Mac project gets the quick page and its text parts; every other copy is the
full page. Every README was at 668; Windows and the Mac had 667 before it, the iPhone and iPad 666: each keeps its own chain.
Each change is found once, or the script stops; it may run again."""
import json, os, re, shutil, subprocess, sys, textwrap

if len(sys.argv) != 7:
    sys.exit(__doc__)
page, win, ios, mac, fire, ing = sys.argv[1:7]
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(page, encoding="utf-8").read()
if ('pass:"671"' not in t or 'id="forge-bi-meta"' not in t or 'id="cd-door-full-css"' not in t or 'id="qsc-moon-data"' not in t
        or 'function biHost(' not in t or 'id="forge-quiet-place-lake"' not in t):
    raise SystemExit("give the full 671 page (the_forge.html, carrying its apps and the Quiet Screen 5.0)")
if len(t.encode("utf-8")) > 100 * 1000 * 1000:
    raise SystemExit("the full page is too near GitHub's limit for one file")
if "def _has_custom_icon(" not in open(os.path.join(mac, "Mac project", "the_forge_app.py"), encoding="utf-8").read():
    raise SystemExit("the Mac project's the_forge_app.py has lost its icon check (forge_668/forge_icon_668.py)")
meta = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', t, re.S).group(1))
V = {a["key"]: a["version"] for a in meta["apps"]}
notes = " ".join(open(os.path.join(HERE, "notes_671.txt"), encoding="utf-8").read().split())
if not notes or "TODO" in notes:
    raise SystemExit("notes_671.txt: say what is new in 671 first")
CARRY = " The full page carries Ingenium %s, Carpe Diem %s and Inkwell %s." % (V["ingenium"], V["cd"], V["inkwell"])


def new_block():
    return "\n".join(textwrap.wrap("New in 671. " + notes + CARRY, 72)) + "\n\nNew in 669, the build before."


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
    s = open(path, encoding="utf-8").read()
    s, n1 = re.subn(r"^Pass: 669$", "Pass: 671", s, count=1, flags=re.M)
    s, n2 = re.subn(r"^Stamp: 9t01$", "Stamp: 9t03", s, count=1, flags=re.M)
    s, n3 = re.subn(r"^Build: \d{4}-\d{2}-\d{2}$", "Build: 2026-12-26", s, count=1, flags=re.M)
    if (n1, n2, n3) != (1, 1, 1) and "Pass: 671" not in s:
        raise SystemExit("%s: its Pass, Stamp or Build line was not found once" % path)
    open(path, "w", encoding="utf-8", newline="").write(s)


HEAD = ("Build 669 (9t01), 2026-12-25. Made by The Forge, 25 December 2026.", "Build 671 (9t03), 2026-12-26. Made by The Forge, 26 December 2026.")


def readme(path, before):
    """before: the build that came before 669 in this README's own chain (668 on every one)."""
    edit(path, [HEAD, ("New in %s, the build before." % before, "New in %s." % before), ("New in 669.", new_block())])


shutil.copyfile(page, os.path.join(win, "the_forge.html"))
build_info(os.path.join(win, "BUILD_INFO.txt"))
readme(os.path.join(win, "README.txt"), "668")
for rel in ("www/the_forge.html", "iphone-ipad/TheForge/www/the_forge.html"):
    shutil.copyfile(page, os.path.join(ios, rel))
build_info(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"))
readme(os.path.join(ios, "iphone-ipad", "README.txt"), "668")
subprocess.check_call([sys.executable, os.path.join(ing, "offline_project", "forge_644", "forge_quick_split.py"), page, os.path.join(mac, "Mac project")])
build_info(os.path.join(mac, "Mac project", "BUILD_INFO.txt"))
readme(os.path.join(mac, "Mac project", "README.txt"), "668")
for rel in ("the_forge.html", "app/src/main/assets/the_forge.html"):
    shutil.copyfile(page, os.path.join(fire, rel))
build_info(os.path.join(fire, "BUILD_INFO.txt"))
edit(os.path.join(fire, "README.txt"), [HEAD])
edit(os.path.join(fire, "app", "build.gradle"), [("versionName '669'", "versionName '671'")])
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "carpe_diem_1116"))
import qs_credit   # (Carpe Diem 1116's: FALLS and falls(), the same credits in the same words)


def notices(path):
    raw = open(path, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    s = raw.replace("\r\n", "\n")
    if qs_credit.NIMROD in s:
        s = qs_credit.falls(s)
    elif "Yosemite_Upper_Falls_high_flow" not in s:
        raise SystemExit("%s: neither the film of 4.4 nor the films of 5.0 are named" % path)
    open(path, "wb").write(s.replace("\n", nl).encode("utf-8"))


for path in (os.path.join(win, "THIRD_PARTY_NOTICES.txt"), os.path.join(mac, "Mac project", "THIRD_PARTY_NOTICES.txt"),
             os.path.join(fire, "THIRD_PARTY_NOTICES.txt"), os.path.join(ios, "iphone-ipad", "THIRD_PARTY_NOTICES.txt")):
    notices(path)
sys.path.insert(0, os.path.join(ing, "security"))
import fingerprint
fingerprint.write(os.path.join(win, "BUILD_INFO.txt"), ["the_forge.html"])
fingerprint.write(os.path.join(mac, "Mac project", "BUILD_INFO.txt"), ["the_forge.html", "the_forge_parts"])
fingerprint.write(os.path.join(fire, "BUILD_INFO.txt"), ["the_forge.html", "app/src/main/assets/the_forge.html"])
fingerprint.write(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"), ["TheForge/www/the_forge.html"])
print("The Forge 671 written into", win, ios, mac, "and", fire)
