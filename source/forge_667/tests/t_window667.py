"""The window recipe in a desktop program of Carpe Diem (build 1113) or The Forge (667): the main window opens at the size it was left
at (window.json, beside the web view's storage), the first time over most of the screen; its size is kept 0.8 s after its last
change, a minimised window never, and once more as it closes; a room's own window opens at the main window's size; with --seal,
Carpe Diem's Mac copy gives the seal to its Desktop shortcuts on macOS 26 only. pywebview's window and screens are stood in for, in
a folder of the test's own; the program is loaded from its file and nothing of it is started.
    python3 -I t_window_recipe.py PROGRAM.py [--seal]"""
import importlib.util, json, os, re, shutil, sys, tempfile, threading, time, types
sys.dont_write_bytecode = True
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) != 1:
    sys.exit(__doc__)
PROG = os.path.abspath(args[0])
SEAL = "--seal" in sys.argv[1:]
passed = failed = 0


def ok(c, msg):
    global passed, failed
    print(("PASS " if c else "FAIL ") + msg)
    passed += bool(c)
    failed += (not c)


tmp = tempfile.mkdtemp(prefix="winrecipe")
spec = importlib.util.spec_from_file_location("prog_under_test", PROG)
A = importlib.util.module_from_spec(spec)
sys.argv[0] = PROG
spec.loader.exec_module(A)
STORE = os.path.join(tmp, "App", "storage")
os.makedirs(STORE)
A.storage_dir = lambda: STORE
LOG = os.path.join(tmp, "crash.log")
A.crash_log_path = lambda: LOG
WF = os.path.join(tmp, "App", "window.json")


class Screen:
    def __init__(self, w, h):
        self.width, self.height = w, h


def webview_with(*screens):
    return types.SimpleNamespace(screens=list(screens))


class NoScreens:
    @property
    def screens(self):
        raise RuntimeError("no display")


def kept():
    try:
        with open(WF, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return None


def put(o):
    with open(WF, "w", encoding="utf-8") as fh:
        fh.write(o if isinstance(o, str) else json.dumps(o))


ok(A._window_file() == WF, "window.json is in the app's own folder, beside the web view's storage: %s" % A._window_file())
ok((A.DEFAULT_WIDTH, A.DEFAULT_HEIGHT, A.MIN_WIDTH, A.MIN_HEIGHT) == (1180, 820, 380, 560),
   "the first size and the least size of before are unchanged (1180 by 820; 380 by 560)")

# 1. The first size, with no size kept yet
ok(A._window_start(webview_with(Screen(1728, 1117))) == (1486, 960),
   "no size kept: on a 16-inch MacBook Pro's screen (1728 by 1117 points) it opens at 1486 by 960, 86 per cent of it")
ok(A._window_start(webview_with(Screen(1920, 1080))) == (1651, 928), "no size kept: on a 1920 by 1080 screen, 1651 by 928")
ok(A._window_start(webview_with(Screen(1280, 800))) == (1180, 800),
   "no size kept: on a 1280 by 800 screen, 1180 by 800 (the first size of before across, the screen's height, never more)")
ok(A._window_start(webview_with(Screen(1366, 768))) == (1180, 768),
   "no size kept: on a 1366 by 768 screen, the first size of before (1180) across and the screen's height")
ok(A._window_start(NoScreens()) == (1180, 820), "no size kept and no screen known: the first size of before, 1180 by 820")

# 2. A size kept
put({"w": 1500, "h": 950})
ok(A._window_start(webview_with(Screen(1728, 1117))) == (1500, 950), "a kept size of 1500 by 950 is the size it opens at")
ok(A._window_start(webview_with(Screen(1440, 900))) == (1440, 900), "a kept size larger than the screen (1500 by 950 on 1440 by 900) is cut to it")
put({"w": 200, "h": 950})
ok(A._window_start(webview_with(Screen(1728, 1117))) == (1486, 960), "a kept size under the least size is not used")
put("{not json")
ok(A._window_start(webview_with(Screen(1728, 1117))) == (1486, 960), "a kept size that cannot be read is not used")
os.remove(WF)
log = open(LOG, encoding="utf-8").read() if os.path.exists(LOG) else ""
ok("window: the size it was left at could not be read" in log and "Traceback" not in log
   and "window: opens at 1486x960 (no size kept yet: most of the screen)" in log and "window: opens at 1500x950 (the size it was left at)" in log
   and "window: opens at 1440x900 (the size it was left at, cut to this screen)" in log,
   "each start writes down the size it opens at, and why")


# 3. Keeping the size
class Ev:
    def __init__(self):
        self.handlers, self._set = [], threading.Event()

    def __iadd__(self, fn):
        self.handlers.append(fn)
        return self

    def fire(self, *a):
        for fn in list(self.handlers):
            fn(*a)

    def set(self):
        self._set.set()

    def wait(self, t=None):
        return self._set.wait(t)

    def is_set(self):
        return self._set.is_set()


class Win:
    def __init__(self, w, h):
        self.width, self.height = w, h
        self.events = types.SimpleNamespace(resized=Ev(), closing=Ev(), shown=Ev(), loaded=Ev(), closed=Ev())


def settle(s=1.5):
    time.sleep(s)


win = Win(1486, 960 + 28)      # as on a Mac whose web view reports the title bar too (28 points)
A._window_keep(win, (1486, 960))
ok(len(win.events.resized.handlers) == 1 and len(win.events.closing.handlers) == 1, "the window's resizing and closing are each heard once")
win.events.shown.set()
settle(1.2)                    # the title bar is measured 0.6 s after the window shows
win.width, win.height = 1600, 1028
win.events.resized.fire(1600, 1028)
ok(kept() is None, "nothing is written while the window is still changing")
settle(2.0)
ok(kept() == {"w": 1600, "h": 1000}, "0.8 s after the last change the size is kept, the title bar taken off: %r" % (kept(),))
ok(A._window_start(webview_with(Screen(1728, 1117))) == (1600, 1000), "and the next start opens at it: no growth from start to start")
ok(A._room_size() == (1600, 1000), "a room's own window then opens at the main window's size: %r" % (A._room_size(),))
win.width, win.height = 160, 28
win.events.resized.fire(160, 28)
settle(2.0)
ok(kept() == {"w": 1600, "h": 1000}, "a minimised window (160 by 28) is never kept")
for w in (1610, 1620, 1630, 1640):
    win.width, win.height = w, 1048
    win.events.resized.fire(w, 1048)
    time.sleep(0.1)
settle(2.0)
ok(kept() == {"w": 1640, "h": 1020}, "a drag of many changes keeps only its last size: %r" % (kept(),))
win.width, win.height = 1700, 1078
win.events.resized.fire(1700, 1078)
win.events.closing.fire()      # closed at once, before the 0.8 s are over
ok(kept() == {"w": 1700, "h": 1050}, "a size changed just before the window closes is kept as it closes: %r" % (kept(),))
settle(2.0)
ok(kept() == {"w": 1700, "h": 1050}, "and nothing changes it after the window has closed")
ok(not os.path.exists(WF + ".tmp"), "the size is written whole: no half-written file is left beside it")

win2 = Win(1300, 900)           # Windows, and pywebview 6 on a Mac, report the size they were asked for
os.remove(WF)
A._window_keep(win2, (1300, 900))
win2.events.shown.set()
settle(1.2)
win2.width, win2.height = 1350, 910
win2.events.resized.fire(1350, 910)
settle(2.0)
ok(kept() == {"w": 1350, "h": 910}, "where the window reports the size it was opened at, the size is kept as it is: %r" % (kept(),))
win3 = Win(1300, 1000)          # a difference over 80 points at the first showing is no title bar
os.remove(WF)
A._window_keep(win3, (1300, 900))
win3.events.shown.set()
settle(1.2)
win3.events.resized.fire(1300, 1000)
settle(2.0)
ok(kept() == {"w": 1300, "h": 1000}, "a difference over 80 points at the first showing is not taken for a title bar: %r" % (kept(),))

# 4. The main window is made at that size and kept; a room's window takes the main window's size
made = {}


class FakeWebview:
    screens = [Screen(1728, 1117)]

    @staticmethod
    def create_window(title, **kw):
        made.update(kw, title=title)
        return Win(kw["width"], kw["height"])


os.remove(WF)
A._guard_local_server = lambda: None
argn = len(re.search(r"^def _make_window\(([^)]*)\)", open(PROG, encoding="utf-8").read(), re.M).group(1).split(","))
w0 = A._make_window(FakeWebview, object(), "http://127.0.0.1:1/x.html", *(["#000000"] if argn == 4 else []))
ok((made.get("width"), made.get("height")) == (1486, 960), "the main window is made at the size _window_start gives: %r" % ((made.get("width"), made.get("height")),))
ok(made.get("min_size") == (380, 560), "its least size is as before")
ok(len(w0.events.resized.handlers) == 1 and len(w0.events.closing.handlers) == 1, "and its size is kept from then on")
src = open(PROG, encoding="utf-8").read()
ok("width=1050," not in src and src.count("width=_room_size()[0],") == 1 and src.count("height=_room_size()[1],") == 1,
   "a room's own window opens at _room_size(), no longer at 1050 by 760")
A._WINDOW_SIZE.clear()
ok(A._room_size() == (1050, 760), "with no main window's size known, a room's window opens at 1050 by 760, as before")

# 5. The seal (Carpe Diem's Mac copy)
if SEAL:
    ok(callable(getattr(A, "_seal_shortcuts", None)), "the Mac copy gives its Desktop shortcuts the seal (_seal_shortcuts)")
    body = src[src.index("def show_seal_in_dock(picture):"):src.index("def _seal_shortcuts(")]
    ok(body.count("_seal_shortcuts(bundle, img)") == 1 and "        if os.path.exists(os.path.join(bundle, \"Icon\\r\")):\n            return" not in body,
       "show_seal_in_dock goes on to the shortcuts at every start, even once the bundle has its seal")
    sh = src[src.index("def _seal_shortcuts("):]
    sh = sh[:sh.index("\ndef ", 10)]
    ok("< 25:" in sh and "Darwin 25 is macOS 26" in sh, "the shortcuts step runs on macOS 26 and later only")
    ok("seal_shortcuts.json" in sh and "rooms\", which + \".icns\"" in sh, "each shortcut is sealed once, a room's with the room's own icon")
    real_uname = os.uname
    try:
        os.uname = lambda: types.SimpleNamespace(release="24.6.0")
        ok(A._seal_shortcuts("/Applications/Carpe Diem.app", None) is None, "on macOS 15 (Darwin 24) the shortcuts step does nothing")
    finally:
        os.uname = real_uname
    ok(A.show_seal_in_dock("carpe_diem.png") is None, "away from a Mac show_seal_in_dock does nothing")
    log2 = open(LOG, encoding="utf-8").read() if os.path.exists(LOG) else ""
    ok("Traceback" not in log2, "nothing the test did wrote a fault into the record")
elif "def give_bundle_its_seal(" in src:
    ok(src.count("def _seal_shortcuts(") == 1 and len(re.findall(r"^\s+_seal_shortcuts\(bundle, img\)$", src, re.M)) == 1,
       "this Mac copy's seal steps (since 642) are there, the shortcuts' included")

shutil.rmtree(tmp, ignore_errors=True)
print("%d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)
