"""The window of Carpe Diem's desktop programs (build 1114): it fills the screen at its first start (on a Mac the room the menu bar and
the Dock leave, in the middle of it; on Windows maximised), opens at the size it was last left at after that, takes a size 1113 kept
that was only its own 86 per cent for no choice, and answers the page's display_zoom. pywebview's window and screens, AppKit and
WebKit are stood in for, in a folder of the test's own; the program is loaded from its file and nothing of it is started.
    python3 -I t_screen114.py PROGRAM.py mac|windows"""
import importlib.util, json, os, re, sys, tempfile, threading, time, types
sys.dont_write_bytecode = True
if len(sys.argv) != 3 or sys.argv[2] not in ("mac", "windows"):
    sys.exit(__doc__)
PROG, KIND = os.path.abspath(sys.argv[1]), sys.argv[2]
MAC = KIND == "mac"
passed = failed = 0


def ok(c, msg):
    global passed, failed
    print(("PASS " if c else "FAIL ") + msg)
    passed += bool(c)
    failed += (not c)


tmp = tempfile.mkdtemp(prefix="screen114")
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


class Sys:   # the program thinks it runs on a Mac, or on Windows
    platform = "darwin" if MAC else "win32"

    def __getattr__(self, k):
        return getattr(sys, k)


A.sys = Sys()


class Screen:
    def __init__(self, w, h):
        self.width, self.height = w, h


class Rect:
    def __init__(self, x, y, w, h):
        self.origin, self.size = types.SimpleNamespace(x=x, y=y), types.SimpleNamespace(width=w, height=h)


ROOM = {"frame": None, "visible": None}


def screen(w, h, menu=0, dock=0, left=0):
    """a screen of w by h points, its menu bar and its Dock (below, or at the left); AppKit counts from the bottom left"""
    ROOM["frame"], ROOM["visible"] = Rect(0, 0, w, h), Rect(left, dock, w - left, h - menu - dock)
    return types.SimpleNamespace(screens=[Screen(w, h)])


class NSScreen:
    @staticmethod
    def mainScreen():
        if ROOM["frame"] is None:
            return None
        return types.SimpleNamespace(frame=lambda: ROOM["frame"], visibleFrame=lambda: ROOM["visible"])

    @staticmethod
    def screens():
        raise IndexError("no screen")


if MAC:
    sys.modules["AppKit"] = types.SimpleNamespace(NSScreen=NSScreen)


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


def start(web):
    A._WINDOW_SIZE.clear()
    r = A._window_start(web)
    return r, A._WINDOW_SIZE.get("at"), A._WINDOW_SIZE.get("max")


ok((A.DEFAULT_WIDTH, A.DEFAULT_HEIGHT, A.MIN_WIDTH, A.MIN_HEIGHT) == (1180, 820, 380, 560), "the least size and the size of before are unchanged")

# 1. the first start
if MAC:
    ok(start(screen(1728, 1117, 37, 70)) == ((1728, 1010), (0, 37), False), "16-inch (1728 by 1117, its menu bar and Dock): it fills the room between them, under the menu bar: %r" % (start(screen(1728, 1117, 37, 70)),))
    ok(start(screen(1728, 1117, 37, 0)) == ((1728, 1080), (0, 37), False), "the same with the Dock hidden: 1728 by 1080")
    ok(start(screen(3440, 1440, 25, 80)) == ((3440, 1335), (0, 25), False), "34-inch curved (3440 by 1440): 3440 by 1335")
    ok(start(screen(1728, 1117, 37, 0, 72)) == ((1656, 1080), (72, 37), False), "a Dock at the left: the window stands beside it, not under it")
else:
    ok(start(screen(1920, 1080)) == ((1651, 928), None, True), "1920 by 1080: it opens maximised, over 1651 by 928 to come back to: %r" % (start(screen(1920, 1080)),))
    ok(start(screen(1366, 768)) == ((1180, 768), None, True), "1366 by 768: maximised")
ok(start(NoScreens())[0] == (1180, 820) if not MAC else True, "no screen known: the first size of before")
if MAC:
    ROOM["frame"] = None
    ok(start(NoScreens())[0] == (1180, 820), "no screen known: the first size of before, 1180 by 820")

# 2. a size kept
W = screen(1728, 1117, 37, 70)
put({"w": 1500, "h": 950, "v": 1114})
r = start(W)
ok(r[0] == (1500, 950) and not r[2], "a size kept by this build is the size it opens at")
if MAC:
    ok(r[1] == (114, 67), "in the middle of the room left free: %r" % (r[1],))
put({"w": 1500, "h": 950})
ok(start(W)[0] == (1500, 950), "a size kept by build 1113 and chosen by hand is used too")
put({"w": 1486, "h": 960})
r = start(W)
ok((r[0] == (1728, 1010)) if MAC else (r[2] is True), "a size kept by build 1113 that is only its own 86 per cent (1486 by 960 here) is not taken for a choice: %r" % (r,))
put({"w": 1486, "h": 932})
r = start(W)
ok((r[0] == (1728, 1010)) if MAC else (r[2] is True), "nor the same with a title bar taken off")
put({"w": 1486, "h": 960, "v": 1114})
ok(start(W)[0] == (1486, 960), "the same size kept by this build is a choice")
put({"w": 3440, "h": 1335, "v": 1114})
r = start(W)
ok(r[0] == ((1728, 1010) if MAC else (1728, 1117)), "a size left on the curved screen is cut to the smaller one: %r" % (r[0],))
put({"w": 200, "h": 950, "v": 1114})
r = start(W)
ok((r[0] == (1728, 1010)) if MAC else r[2], "a size under the least one is not used")
put("{not json")
r = start(W)
ok((r[0] == (1728, 1010)) if MAC else r[2], "a size that cannot be read is not used")
if not MAC:
    put({"w": 1500, "h": 900, "v": 1114, "max": True})
    ok(start(W) == ((1500, 900), None, True), "Windows: a window closed maximised opens maximised, over the size it had before")
else:
    put({"w": 1500, "h": 900, "v": 1114, "max": True})
    ok(start(W)[2] is False, "a Mac never opens maximised by that word")
os.remove(WF)
log = open(LOG, encoding="utf-8").read() if os.path.exists(LOG) else ""
ok("Traceback" not in log and "no size kept yet: the whole screen" in log and "the size it was left at, cut to this screen" in log, "each start writes down the size it opens at, and why")


# 3. keeping it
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


class Win:
    def __init__(self, w, h):
        self.width, self.height, self.uid = w, h, "master"
        self.events = types.SimpleNamespace(resized=Ev(), closing=Ev(), shown=Ev(), loaded=Ev(), closed=Ev(), maximized=Ev(), restored=Ev())


A._WINDOW_SIZE.clear()
if MAC:
    start(W)
    win = Win(1728, 1010 + 28)     # a Mac whose web view counts the title bar in (28 points)
    A._window_keep(win, (1728, 1010))
    win.events.shown.set()
    time.sleep(1.2)
    win.width, win.height = 1600, 928
    win.events.resized.fire(1600, 928)
    ok(kept() is None, "nothing is written while the window is still changing")
    time.sleep(2.0)
    ok(kept() == {"w": 1600, "h": 900, "v": 1114}, "0.8 s after the last change the size is kept, the title bar taken off: %r" % (kept(),))
    ok(start(W)[0] == (1600, 900), "and the next start opens at it")
    A._WINDOW_SIZE.update(w=1600, h=900)
    win.width, win.height = 160, 28
    win.events.resized.fire(160, 28)
    time.sleep(2.0)
    ok(kept() == {"w": 1600, "h": 900, "v": 1114}, "a minimised window is never kept")
    win.width, win.height = 1700, 978
    win.events.resized.fire(1700, 978)
    win.events.closing.fire()
    ok(kept() == {"w": 1700, "h": 950, "v": 1114}, "a change just before it closes is kept as it closes: %r" % (kept(),))
else:
    start(W)
    win = Win(1728, 1080)          # maximised at its first start
    A._window_keep(win, (1486, 960))
    win.events.shown.set()
    win.events.maximized.fire()
    win.events.resized.fire(1728, 1080)
    time.sleep(2.0)
    k = kept()
    ok(k and k.get("max") is True and (k["w"], k["h"]) == (1486, 960), "Windows, maximised: that is kept, with the size to come back to: %r" % (k,))
    r = start(W)
    ok(r[2] is True and r[0] == (1486, 960), "and the next start is maximised again: %r" % (r,))
    win.width, win.height = 1400, 880
    win.events.restored.fire()
    win.events.resized.fire(1400, 880)
    time.sleep(2.0)
    ok(kept() == {"w": 1400, "h": 880, "v": 1114}, "made smaller by hand: that size is kept, not maximised: %r" % (kept(),))
    ok(start(W) == ((1400, 880), None, False), "and the next start opens at it")
    A._WINDOW_SIZE.update(w=1400, h=880)
    win.events.maximized.fire()
    win.width, win.height = 1728, 1080
    win.events.resized.fire(1728, 1080)
    win.events.closing.fire()
    k = kept()
    ok(k == {"w": 1400, "h": 880, "v": 1114, "max": True}, "maximised just before it closes: kept as it closes: %r" % (k,))
ok(not os.path.exists(WF + ".tmp"), "the size is written whole")

# 4. the window as it is made
made = {}


class FakeWebview:
    screens = [Screen(1728, 1117)]

    @staticmethod
    def create_window(title, **kw):
        made.clear()
        made.update(kw, title=title)
        return Win(kw["width"], kw["height"])


if os.path.exists(WF):
    os.remove(WF)
A._WINDOW_SIZE.clear()
A._guard_local_server = lambda: None
screen(1728, 1117, 37, 70)
src = open(PROG, encoding="utf-8").read()
argn = len(re.search(r"^def _make_window\(([^)]*)\)", src, re.M).group(1).split(","))
w0 = A._make_window(FakeWebview, object(), "http://127.0.0.1:1/x.html", *(["#000000"] if argn == 4 else []))
if MAC:
    ok((made["width"], made["height"], made.get("x"), made.get("y")) == (1728, 1010, 0, 37) and "maximized" not in made, "the main window is made to fill the screen: %r" % ({k: made.get(k) for k in ("width", "height", "x", "y")},))
else:
    ok(made.get("maximized") is True and "x" not in made, "the main window is made maximised: %r" % ({k: made.get(k) for k in ("width", "height", "maximized", "x")},))
ok(made.get("min_size") == (380, 560) and len(w0.events.resized.handlers) == 1 and len(w0.events.closing.handlers) == 1, "its least size as before, and its size kept from then on")
ok(A._room_size() == ((1728, 1010) if MAC else (1486, 960)), "a room's own window opens at the main window's size: %r" % (A._room_size(),))

sys.modules["webview"] = types.ModuleType("webview")
sys.modules["webview"].screens = [Screen(1728, 1117)]
ok(A._room_place() == ({"x": 0, "y": 37} if MAC else {}), "and stands %s: %r" % ("in the same place, clear of the Dock" if MAC else "where Windows puts it, as before", A._room_place()))
ok(src.count("**_room_place()") == 1, "the room's window is made there")

# 5. display_zoom, for the window that asks
for cls in ("TabulaWindowApi", "CarpeApi", "CarpeApiSingle"):
    ok(callable(getattr(getattr(A, cls), "display_zoom", None)), "%s answers display_zoom" % cls)
if MAC:
    class View:
        def __init__(self):
            self.z, self.asked = 1.0, []

        def setPageZoom_(self, f):
            self.z = f
            self.asked.append((f, threading.current_thread() is threading.main_thread()))

        def pageZoom(self):
            return self.z
    main, room = View(), View()
    BV = types.SimpleNamespace(instances={"master": types.SimpleNamespace(webview=main), "child_1": types.SimpleNamespace(webview=room)})
    pk, pf, co = types.ModuleType("webview"), types.ModuleType("webview.platforms"), types.ModuleType("webview.platforms.cocoa")
    co.BrowserView = BV
    pk.platforms, pf.cocoa = pf, co
    sys.modules.update({"webview": pk, "webview.platforms": pf, "webview.platforms.cocoa": co})
    later = []
    helper = types.SimpleNamespace(callAfter=lambda fn, *a: later.append((fn, a)))
    sys.modules["PyObjCTools"] = types.SimpleNamespace(AppHelper=helper)
    sys.modules["Foundation"] = types.SimpleNamespace(NSThread=types.SimpleNamespace(isMainThread=lambda: threading.current_thread() is threading.main_thread()))
    a, b = Win(1, 1), Win(1, 1)
    b.uid = "child_1"
    ok(A._display_zoom(a) == {"ok": True, "zoom": 1.0}, "asked with no size, it says the size now")
    ok(A._display_zoom(a, 1.5) == {"ok": True, "zoom": 1.5} and room.z == 1.0, "asked for 150 per cent, the main window is drawn at it, and no other")
    ok(A._display_zoom(b, 9)["zoom"] == 2.0 and A._display_zoom(b, 0.1)["zoom"] == 0.8 and main.z == 1.5, "a room's window has its own, never past 200 or under 80 per cent")
    main.asked.clear()
    out = {}
    t = threading.Thread(target=lambda: out.update(r=A._display_zoom(a, 1.1)))   # as the page's requests come: on another thread
    t.start()
    for _ in range(40):
        time.sleep(0.05)
        while later:
            fn, args = later.pop(0)
            fn(*args)
        if not t.is_alive():
            break
    t.join(5)
    ok(out.get("r") == {"ok": True, "zoom": 1.1} and main.asked == [(1.1, True)], "asked from another thread, WebKit is still asked on the main one: %r" % (out.get("r"),))
    c = Win(1, 1)
    c.uid = "gone"
    ok(A._display_zoom(c, 1.5)["ok"] is False and A._display_zoom(None)["ok"] is False, "a window that is gone: no size, no fault")
else:
    ok(A._display_zoom(Win(1, 1), 1.5)["ok"] is False, "Windows: it says it cannot (the page then shows no choice)")
print("%d of %d" % (passed, passed + failed))
sys.stdout.flush()
os._exit(1 if failed else 0)
