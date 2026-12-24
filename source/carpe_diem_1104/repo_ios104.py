"""1104 · the full edition into the iPhone and iPad repository (offline-ios), in place of the committee demonstration.

The owner's words (October 2026), quoted in pass 1060's repo_web_ios.py: "I want the full version of the Carpe Diem for my
iphone and ipad, not the demo version". Pass 1060 wrote this change, but no session from 1060 to 1103 could reach the
repository, which still held the committee demonstration of build 1058 (its build record "Build: 2026-10-19, Pass: 20261019",
written by The Forge). This part makes the change once, with build 1104 (the About panel in the owner's own words again):

* the page: the full edition of build 1104, the very file of the Mac, Windows and Fire tablet projects;
* BUILD_INFO.txt: the record gives the app's version (notes.json's ios_version) and the line "Carpe Diem: build 1104, the full
  edition", the line release.py's ios() writes for every later pass;
* the Xcode project: its version and build number (CURRENT_PROJECT_VERSION, MARKETING_VERSION) are the app's version;
* Info.plist: the app's own version follows the project's ($(MARKETING_VERSION), $(CURRENT_PROJECT_VERSION)), as pass 1060
  meant, so that release.py's ios() keeps it right from now on (it was written in by hand);
* README.txt: the build line in the form release.py's ios() reads, a section NEW IN THIS BUILD, and the version that step 14
  tells you to look for in the release notes.

usage: repo_ios104.py notes.json REPO FULL_PAGE.html
Each change is found exactly once, or it stops."""
import json, os, re, shutil, sys


def rw(path, fn):
    raw = open(path, "rb").read()
    crlf = b"\r\n" in raw
    t = raw.decode("utf-8").replace("\r\n", "\n")
    t2 = fn(t)
    if t2 == t:
        raise SystemExit("%s: nothing changed" % path)
    if crlf:
        t2 = t2.replace("\n", "\r\n")
    open(path, "wb").write(t2.encode("utf-8"))


def sub(t, pat, new, count, what):
    t2, k = re.subn(pat, new, t)
    if k != count:
        raise SystemExit("%s: %d found where %d were expected: %r" % (what, k, count, pat[:80]))
    return t2


def main(notes, repo, page):
    n = json.load(open(notes, encoding="utf-8"))
    PASS, DATE, V = n["pass"], n["date"], n["ios_version"]
    s = open(page, encoding="utf-8").read()
    if 'pass:"%s"' % PASS not in s or re.search(r'window\.CD_BUILD=\{[^}]*edition:', s):
        raise SystemExit("%s is not the full edition of build %s" % (page, PASS))
    app = os.path.join(repo, "iphone-ipad")
    www = os.path.join(app, "CarpeDiem", "www", "carpe_diem.html")
    old = open(www, encoding="utf-8").read()
    if not re.search(r'window\.CD_BUILD=\{date:"2026-10-19",pass:"1058",stamp:"528171058",edition:"Committee demo"', old):
        raise SystemExit("the iPhone and iPad project does not hold the committee demonstration of build 1058")
    shutil.copyfile(page, www)

    rw(os.path.join(app, "BUILD_INFO.txt"), lambda t: sub(t, r"Build: \d{4}-\d\d-\d\d\nPass: \d+\nStamp: \d+\n",
        "Build: %s\nPass: %s\nStamp: %s\nCarpe Diem: build %s, the full edition\n" % (DATE, V, V, PASS), 1, "BUILD_INFO.txt"))
    rw(os.path.join(app, "CarpeDiem.xcodeproj", "project.pbxproj"),
       lambda t: sub(t, r"(CURRENT_PROJECT_VERSION|MARKETING_VERSION) = 20261019;", r"\g<1> = %s;" % V, 4, "project.pbxproj"))
    rw(os.path.join(app, "CarpeDiem", "Info.plist"), lambda t: sub(sub(t,
        r"(<key>CFBundleShortVersionString</key>\s*<string>)20261019(</string>)", r"\g<1>$(MARKETING_VERSION)\2", 1, "Info.plist"),
        r"(<key>CFBundleVersion</key>\s*<string>)20261019(</string>)", r"\g<1>$(CURRENT_PROJECT_VERSION)\2", 1, "Info.plist"))

    body = "\n".join(("  " + x) if x else "" for x in n["ios"].split("\n"))
    new_section = ("NEW IN THIS BUILD\n"
                   "  This is now the full edition of Carpe Diem, build %s, the same app as on the\n"
                   "  Mac, on Windows and on the Fire tablet, in place of the committee\n"
                   "  demonstration of build 1058 that this package held until now. If the\n"
                   "  demonstration on your iPhone or iPad holds anything you want to keep,\n"
                   "  export a backup from it before you put this build on the device.\n\n"
                   "%s\n\n" % (PASS, body))

    def readme(t):
        t = sub(t, r"Build 20261019 \(20261019\), 2026-10-19\. Made by The Forge, 19 October 2026\.\n\nTHIS PACKAGE IS FOR: iPhone and iPad \(one app for both\)\.\n\n",
                "Build %s (%s), %s. Carpe Diem build %s, the full edition.\n\nTHIS PACKAGE IS FOR: iPhone and iPad (one app for both).\n\n\n%s"
                % (V, V, DATE, PASS, new_section), 1, "README.txt")
        return sub(t, r"number: if it is 20261019, it is this version\.", "number: if it is %s, it is this version." % V, 1, "README.txt")
    rw(os.path.join(app, "README.txt"), readme)
    print("offline-ios: the full edition of build %s, version %s" % (PASS, V))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
