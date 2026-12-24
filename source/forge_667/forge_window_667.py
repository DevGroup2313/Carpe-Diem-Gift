"""Ingenium's window recipe, carried into a desktop program of Carpe Diem or The Forge (Carpe Diem 1113, The Forge 667).

usage: window_recipe.py PROGRAM.py BUILD [--seal-shortcuts]
  PROGRAM.py       carpe_diem_app.py or the_forge_app.py (its Mac or its Windows copy)
  BUILD            the build that carries it, named in the program's comment ("build 1113", "667")
  --seal-shortcuts Carpe Diem's Mac copy only: its Desktop shortcuts get the seal too (The Forge's Mac copy has it since 642)

The owner's words (24 December 2026): "I also want the app's windows to remember the last size that it was set at on my devices
and reopen to that same size the same way it is done on Ingenium and Phaistos, please make the fix and apply that same recipe to
the other apps such as Carpe Diem, the Forge, Lakay, Lares and etc,. because their windows always open up small and I have to
constantly resize it and it is really tedious and annoying." And: "the Lakay and Lares logos are shrunken on my 16in Macbook pro's
apps list and on its desktop and dock, it is smaller and encassed in a light greyish square that I hate. I want that removed and I
only want the logo to shown with nothing around it or shrinking, please make the fix for those apps and all of my other apps to
make sure that this does not ever happen again".

What it does, each change at one exact place, found once, or nothing is written:
  1. before _make_window: _window_file, _window_start, _window_keep (Ingenium's recipe, as Lakay Build 39 and Lares 0.16 carry
     it) and _room_size;
  2. _make_window opens the main window at _window_start's size and keeps its size with _window_keep;
  3. a room's own window opens at the size the main window was last left at (it was always 1050 by 760);
  4. with --seal-shortcuts: show_seal_in_dock goes on to _seal_shortcuts at every start, even once the bundle has its seal, and
     _seal_shortcuts (The Forge's of 642, Ingenium 6.1's) also gives the rooms' shortcuts on the Desktop their own icons."""
import re
import sys

RECIPE = '''# ---------------------------------------------------------------------------
# %(build)s: the window opens at the size it was left at.
# The owner's words (24 December 2026): "I also want the app's windows to remember
# the last size that it was set at on my devices and reopen to that same size the
# same way it is done on Ingenium and Phaistos, please make the fix and apply that
# same recipe to the other apps such as Carpe Diem, the Forge, Lakay, Lares and etc,.
# because their windows always open up small and I have to constantly resize it".
# Ingenium's recipe (ingenium_app.py: _window_file, _window_start, _window_keep), as
# Lakay Build 39 and Lares 0.16 carry it: window.json, in the app's own folder beside
# the web view's storage; with no size kept yet, most of the screen.
_WINDOW_SIZE = {}   # the main window's size: as asked for at this start, then as last kept


def _window_file():
    """window.json, in the app's own folder, beside the web view's storage (as Ingenium keeps it)."""
    try:
        d = storage_dir()
        return os.path.join(os.path.dirname(d), "window.json") if d else None
    except Exception:
        return None


def _window_start(webview):
    """The main window's first size: as it was last left, cut to the screen if the screen is
    smaller; else most of the screen it opens on (86 per cent of it, never smaller than the
    first size of before, never larger than the screen)."""
    import json
    w = h = 0
    why = "no size kept yet: most of the screen"
    try:
        p = _window_file()
        if p and os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                o = json.load(fh)
            w, h = int(o.get("w", 0)), int(o.get("h", 0))
            if w >= MIN_WIDTH and h >= MIN_HEIGHT:
                why = "the size it was left at"
                try:  # a size left on a larger display still fits this one
                    sc = webview.screens[0]
                    if w > int(sc.width) or h > int(sc.height):
                        w, h = min(w, int(sc.width)), min(h, int(sc.height))
                        why = "the size it was left at, cut to this screen"
                except Exception:
                    pass
            else:
                w = h = 0
    except Exception:
        w = h = 0
        log_note("window: the size it was left at could not be read (%%s)" %% (sys.exc_info()[1],))
    if not w:
        try:
            sc = webview.screens[0]
            w = min(int(sc.width), max(DEFAULT_WIDTH, int(sc.width * 0.86)))
            h = min(int(sc.height), max(DEFAULT_HEIGHT, int(sc.height * 0.86)))
        except Exception:
            w, h, why = DEFAULT_WIDTH, DEFAULT_HEIGHT, "no screen to measure: the first size of before"
    _WINDOW_SIZE.update(w=w, h=h, start=(w, h))
    log_note("window: opens at %%dx%%d (%%s)" %% (w, h, why))
    return w, h


def _window_keep(window, start=None):
    """Keeps the main window's size in window.json, a moment after it last changed.

    The size is kept as it is asked for at the next start. On a Mac the size a window reports
    may take in its title bar, which the size it is opened at does not, so the difference seen
    as it first shows is taken off; else it would grow at every start. pywebview reports and
    takes sizes in the same units (points on a Mac, logical pixels on Windows at any display
    scaling), so a size kept at one start is the size of the next. A window put away in the
    Dock or the taskbar is never kept, and a change made just before closing is kept as it closes."""
    import json, threading, time
    st = {"t": None, "dw": 0, "dh": 0, "last": None, "lock": threading.Lock()}

    def measure():
        try:
            if not start or not window.events.shown.wait(20):
                return
            time.sleep(0.6)
            dw, dh = int(window.width) - int(start[0]), int(window.height) - int(start[1])
            st["dw"], st["dh"] = (dw if 0 <= dw <= 80 else 0), (dh if 0 <= dh <= 80 else 0)
        except Exception:
            pass
    threading.Thread(target=measure, name="window-measure", daemon=True).start()

    def write(w, h):
        p = _window_file()
        w, h = int(w) - st["dw"], int(h) - st["dh"]
        if not p or w < MIN_WIDTH or h < MIN_HEIGHT:   # a minimised window is never kept
            return
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({"w": w, "h": h}, fh)
            os.replace(tmp, p)
            _WINDOW_SIZE.update(w=w, h=h)
        except Exception:
            log_note("window: its size could not be kept in %%r (%%s)" %% (p, sys.exc_info()[1]))

    def save():
        try:
            write(window.width, window.height)
        except Exception:
            pass

    def on_resized(*a, **_k):
        try:
            if len(a) >= 2:
                st["last"] = (int(a[0]), int(a[1]))
        except Exception:
            pass
        with st["lock"]:
            if st["t"]:
                st["t"].cancel()
            st["t"] = threading.Timer(0.8, save)
            st["t"].daemon = True
            st["t"].start()

    def on_closing(*_a, **_k):
        # the size the last resize reported: asking the window for its size here could wait
        # on the thread that is closing it
        with st["lock"]:
            pending = st["t"] is not None and st["t"].is_alive()
            if st["t"]:
                st["t"].cancel()
        if pending and st["last"]:
            try:
                write(*st["last"])
            except Exception:
                pass
    try:
        window.events.resized += on_resized
    except Exception:
        log_note("window: this web view reports no resizing; its size is not remembered")
    try:
        window.events.closing += on_closing
    except Exception:
        pass


def _room_size():
    """A room's own window opens at the size the main window was last left at (%(build)s);
    before, it always opened at 1050 by 760."""
    try:
        return int(_WINDOW_SIZE["w"]), int(_WINDOW_SIZE["h"])
    except Exception:
        return 1050, 760


'''

SEAL_OLD = '''        if os.path.exists(os.path.join(bundle, "Icon\\r")):
            return
        if not os.access(bundle, os.W_OK):
            return
        from AppKit import NSWorkspace
        if not NSWorkspace.sharedWorkspace().setIcon_forFile_options_(img, bundle, 0):
            log_problem("custom icon refused: " + bundle)
'''
SEAL_NEW = '''        if not os.path.exists(os.path.join(bundle, "Icon\\r")) and os.access(bundle, os.W_OK):
            from AppKit import NSWorkspace
            if not NSWorkspace.sharedWorkspace().setIcon_forFile_options_(img, bundle, 0):
                log_problem("custom icon refused: " + bundle)
        _seal_shortcuts(bundle, img)   # %(build)s: at every start, once the bundle has its seal too
'''

SHORTCUTS = '''def _seal_shortcuts(bundle, img):
    """%(build)s (as Ingenium 6.1 and The Forge 642): the shortcuts on the Desktop (Finder aliases,
    symbolic links) to Carpe Diem and to the rooms' own apps, and copies of Carpe Diem there, get
    their seal as their own icon too, on macOS 26 and later. The owner's words (20 October 2026),
    of Ingenium: "It looks fine on the applications list on the mac and on the Dock but the
    shortcut on the desktop has the grey look"; and (24 December 2026) "I only want the logo to
    shown with nothing around it or shrinking, please make the fix for those apps and all of my
    other apps". A shortcut is a file of its own, which macOS 26 draws with the app's shipped
    icon in its grey square; a custom icon on the shortcut itself is left as it is. Each one is
    given its seal once (seal_shortcuts.json, beside the web view's storage, remembers which)."""
    import json
    if int(os.uname().release.split(".")[0]) < 25:   # Darwin 25 is macOS 26
        return
    from AppKit import NSImage, NSWorkspace
    from Foundation import NSURL, NSBundle
    ws = NSWorkspace.sharedWorkspace()
    real = os.path.realpath(bundle)
    rooms = {}
    for which in ROOM_NAMES:
        try:
            rooms[os.path.realpath(room_app_path(which))] = which
        except Exception:
            pass
    pictures = {}

    def picture_for(target):
        if target == real:
            return img
        which = rooms.get(target)
        if not which:
            return None
        if which not in pictures:
            pic = None
            try:
                icns = resource_path(os.path.join("rooms", which + ".icns"))
                if os.path.isfile(icns):
                    pic = NSImage.alloc().initWithContentsOfFile_(icns)
            except Exception:
                pic = None
            pictures[which] = pic
        return pictures[which]
    try:
        mine = NSBundle.bundleWithPath_(bundle).bundleIdentifier()
    except Exception:
        mine = None
    rec_path = None
    try:
        d = storage_dir()
        rec_path = os.path.join(os.path.dirname(d), "seal_shortcuts.json") if d else None
    except Exception:
        rec_path = None
    rec = {}
    try:
        if rec_path and os.path.isfile(rec_path):
            with open(rec_path, encoding="utf-8") as fh:
                rec = json.load(fh) or {}
    except Exception:
        rec = {}
    desk = os.path.expanduser("~/Desktop")
    if not os.path.isdir(desk):
        return
    changed = False
    for name in sorted(os.listdir(desk)):
        p = os.path.join(desk, name)
        try:
            pic = None
            if os.path.islink(p):
                pic = picture_for(os.path.realpath(p))
            elif name.endswith(".app") and os.path.isdir(p):
                ours = os.path.realpath(p) == real
                if not ours and mine:
                    b = NSBundle.bundleWithPath_(p)
                    ours = bool(b is not None and b.bundleIdentifier() == mine)
                if not ours or os.path.exists(os.path.join(p, "Icon\\r")):
                    continue
                pic = img
            elif os.path.isfile(p):
                url = NSURL.fileURLWithPath_(p)
                res = NSURL.URLByResolvingAliasFileAtURL_options_error_(url, 1 << 8, None)
                to = res[0] if isinstance(res, tuple) else res
                if to is not None and to.path() and os.path.realpath(str(to.path())) != os.path.realpath(p):
                    pic = picture_for(os.path.realpath(str(to.path())))
            if pic is None:
                continue
            st = os.lstat(p)
            if rec.get(p) == [st.st_ino, int(st.st_mtime)]:
                continue
            if ws.setIcon_forFile_options_(pic, p, 0):
                st = os.lstat(p)
                rec[p] = [st.st_ino, int(st.st_mtime)]
                changed = True
                try:
                    ws.noteFileSystemChanged_(p)
                except Exception:
                    pass
                log_note("mac: the seal was given to the shortcut " + p)
        except Exception:
            log_problem("mac: shortcut icon " + p, sys.exc_info())
    if changed and rec_path:
        try:
            with open(rec_path, "w", encoding="utf-8") as fh:
                json.dump(rec, fh)
        except Exception:
            pass


'''


def once(s, a, b, what):
    n = s.count(a)
    if n != 1:
        raise SystemExit("%s: found %d times, not once: %r" % (what, n, a[:90]))
    return s.replace(a, b)


def apply(path, build, seal_shortcuts=False):
    raw = open(path, "rb").read()
    crlf = b"\r\n" in raw
    s = raw.decode("utf-8").replace("\r\n", "\n")
    if "_window_keep" in s or "_WINDOW_SIZE" in s:
        raise SystemExit("%s already keeps its window's size" % path)
    for name in ("storage_dir", "log_note", "log_problem", "resource_path"):
        if not re.search(r"^def %s\(" % name, s, re.M):
            raise SystemExit("%s has no %s()" % (path, name))
    for name in ("DEFAULT_WIDTH", "DEFAULT_HEIGHT", "MIN_WIDTH", "MIN_HEIGHT"):
        if not re.search(r"^%s = \d+" % name, s, re.M):
            raise SystemExit("%s has no %s" % (path, name))
    v = {"build": build}
    # 1. the recipe, before _make_window
    ms = list(re.finditer(r"^def _make_window\(webview, api, [^)]*\):\n", s, re.M))
    if len(ms) != 1:
        raise SystemExit("%s: _make_window found %d times" % (path, len(ms)))
    a = ms[0].start()
    e = re.compile(r"^(def |class |# -{20,})", re.M).search(s, ms[0].end())
    if not e:
        raise SystemExit("%s: the end of _make_window was not found" % path)
    fn = s[a:e.start()]
    # 2. the main window: its size as kept, and kept from now on
    fn = once(fn, "    _guard_local_server()\n    return webview.create_window(\n",
              "    _guard_local_server()\n    w, h = _window_start(webview)\n    window = webview.create_window(\n", "_make_window: the call")
    fn = once(fn, "        width=DEFAULT_WIDTH,\n        height=DEFAULT_HEIGHT,\n", "        width=w,\n        height=h,\n", "_make_window: the size")
    fn = once(fn, "        js_api=api,\n    )\n", "        js_api=api,\n    )\n    _window_keep(window, (w, h))\n    return window\n", "_make_window: the end")
    s = s[:a] + (RECIPE % v) + fn + s[e.start():]
    # 3. a room's own window
    s = once(s, "                width=1050,\n                height=760,\n",
             "                width=_room_size()[0],\n                height=_room_size()[1],\n", "a room's window")
    # 4. Carpe Diem's Mac copy: the Desktop shortcuts get the seal
    if seal_shortcuts:
        if "def _seal_shortcuts(" in s:
            raise SystemExit("%s already gives its shortcuts the seal" % path)
        for name in ("ROOM_NAMES = ", "def room_app_path(", "def show_seal_in_dock(picture):"):
            if s.count(name) != 1:
                raise SystemExit("%s: %r not found once" % (path, name))
        b0 = s.index("def show_seal_in_dock(picture):")
        b1 = re.compile(r"^def ", re.M).search(s, b0 + 10).start()
        body = once(s[b0:b1], SEAL_OLD, SEAL_NEW % v, "show_seal_in_dock: the bundle's seal")
        s = s[:b0] + body + (SHORTCUTS % v) + s[b1:]
    out = s.replace("\n", "\r\n") if crlf else s
    compile(out, path, "exec")
    open(path, "wb").write(out.encode("utf-8"))
    print("%s: the window's size kept%s (%d bytes)" % (path, ", the Desktop shortcuts sealed" if seal_shortcuts else "", len(out.encode("utf-8"))))


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    apply(args[0], args[1], "--seal-shortcuts" in sys.argv[1:])
