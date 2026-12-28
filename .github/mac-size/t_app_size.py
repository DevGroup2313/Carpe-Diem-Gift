# CARPE DIEM  |  Copyright (c) 2026 Yannie D. Forest. All rights reserved.
# NO LICENCE IS GRANTED. See LICENCE.txt.
"""t_app_size.py APP: does Carpe Diem, as she installs it (the Releases page's Carpe-Diem-Mac.zip), open at the size it was left at?

Its window size is set in window.json (as the app keeps it), the app is opened, and its window is measured from outside, by the Mac's
own list of windows (Quartz), which needs no special rights. Then it is asked, through System Events, to take another size; where the Mac
allows that here, it is quit and opened again and measured once more. What the app wrote down is printed. Nothing here is part of the app."""
import json
import os
import subprocess
import sys
import time

APP = sys.argv[1]
HOME = os.path.expanduser("~/Library/Application Support/CarpeDiem")
KEPT = os.path.join(HOME, "window.json")


def say(*a):
    print(*a, flush=True)


def window():
    import Quartz
    rows = Quartz.CGWindowListCopyWindowInfo(Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID) or []
    best = None
    for r in rows:
        if str(r.get("kCGWindowOwnerName", "")) != "Carpe Diem" or int(r.get("kCGWindowLayer", 1)) != 0:
            continue
        b = r.get("kCGWindowBounds", {})
        w, h = int(b.get("Width", 0)), int(b.get("Height", 0))
        if w >= 600 and h >= 400 and (best is None or w * h > best[0] * best[1]):
            best = (w, h, int(b.get("X", 0)), int(b.get("Y", 0)))
    return best


def wait_window(t=90):
    end = time.time() + t
    while time.time() < end:
        got = window()
        if got:
            time.sleep(4)
            return window()
        time.sleep(1)
    return None


def run(*a):
    p = subprocess.run(list(a), capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def quit_app():
    say("quit:", run("osascript", "-e", 'tell application "Carpe Diem" to quit'))
    for _ in range(20):
        if not window():
            break
        time.sleep(1)
    if window():
        say("still open; ended:", run("pkill", "-x", "Carpe Diem"))
        time.sleep(3)


def main():
    bad = 0
    os.makedirs(HOME, exist_ok=True)
    json.dump({"w": 1151, "h": 711, "v": 1114}, open(KEPT, "w"))
    say("window.json set to 1151x711")
    say("open:", run("open", "-n", APP))
    got = wait_window()
    ok = bool(got) and abs(got[0] - 1151) <= 2 and abs(got[1] - 711) <= 2
    bad += not ok
    say(("right" if ok else "WRONG") + ": the app opens at the size kept in window.json (1151x711; it opened at %s)" % (got and "%sx%s at %s,%s" % got,))
    code, out = run("osascript", "-e", 'tell application "System Events" to tell process "Carpe Diem" to set size of front window to {1307, 803}')
    say("asked to take 1307x803 through System Events:", code, out[:200])
    time.sleep(3)
    say("now:", window())
    try:
        say("window.json now:", open(KEPT).read())
    except Exception as e:  # noqa: BLE001
        say("window.json now: none", repr(e))
    quit_app()
    try:
        kept = json.load(open(KEPT))
        say("window.json after quitting:", kept)
    except Exception as e:  # noqa: BLE001
        kept = None
        say("window.json after quitting: none", repr(e))
    if code == 0 and kept:
        say("open again:", run("open", "-n", APP))
        got = wait_window()
        ok = bool(got) and abs(got[0] - int(kept["w"])) <= 2 and abs(got[1] - int(kept["h"])) <= 2
        bad += not ok
        say(("right" if ok else "WRONG") + ": the app opens again at the size it was left at (%sx%s; it opened at %s)" % (kept["w"], kept["h"], got and "%sx%s" % got[:2]))
        quit_app()
    else:
        say("(System Events may not move another program's window here, so the second half was not tried)")
    for f in sorted(os.listdir(HOME)):
        say("in the app's folder:", f)
    for p in [os.path.join(HOME, f) for f in os.listdir(HOME) if f.endswith(".log")] + [os.path.expanduser("~/carpe_diem_crash.log")]:
        if os.path.isfile(p):
            say("----", p)
            say(open(p, encoding="utf-8", errors="replace").read()[-3000:])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
