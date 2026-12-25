"""1114, the desktop programs: the window fills the screen at its first start, and on a Mac it can draw its page larger.

usage: p_screen114.py PROGRAM.py
  PROGRAM.py   Carpe Diem's program, its Mac or its Windows copy, as build 1113 left it

The owner's words (25 December 2026): "Carpe Diem, Inkwell and the Forge's windows still do not fill the screen and remember the last
size that I previously had it at before closing", and "also adjust the display to better fit my 16 inch screen and larger mac mini
curved screen display".

What it does, each change at one exact place, found once, or nothing is written:
  1. _window_start: with no size kept yet the window fills the screen. On a Mac that is all the room the menu bar and the Dock
     leave; on Windows the window opens maximised. (1113 opened it over 86 per cent of the screen.) A size 1113 kept that is only
     that 86 per cent was never chosen, so it is not taken for a choice; every other kept size is used as before;
  2. _window_start also says where the window goes: in the middle of the room left free, never under the Dock;
  3. _window_keep marks the sizes it keeps ("v": 1114), and on Windows keeps whether the window was maximised as it closed;
  4. a room opened in a window of its own is placed in that room too, on a Mac (it was centred on the whole screen, its foot under
     the Dock when the window is as tall as the screen);
  5. display_zoom, in the three classes a page can call: the size at which a window draws its page (WKWebView's pageZoom, macOS 11
     and later; Ingenium's app_zoom_775.py), for the window that asks and no other. The page's side is fit.js."""
import sys

START_OLD = '''def _window_start(webview):
    """The main window's first size: as it was last left, cut to the screen if the screen is
    smaller; else most of the screen it opens on (86 per cent of it, never smaller than the
    first size of before, never larger than the screen)."""
    import json
    w = h = 0
    why = "no size kept yet: most of the screen"
'''
START_NEW = '''def _screen_room(webview):
    """Build 1114: the room a window can fill, (width, height, left, top): on a Mac what the menu bar and the Dock leave of
    the screen; elsewhere, or where that cannot be asked, the whole screen. None if no screen is known."""
    if sys.platform == "darwin":
        try:
            from AppKit import NSScreen
            sc = NSScreen.mainScreen() or NSScreen.screens()[0]
            f, v = sc.frame(), sc.visibleFrame()
            w, h = int(v.size.width), int(v.size.height)
            if w >= MIN_WIDTH and h >= MIN_HEIGHT:
                return (w, h, int(v.origin.x - f.origin.x),
                        int((f.origin.y + f.size.height) - (v.origin.y + v.size.height)))
        except Exception:
            log_note("window: the room left by the menu bar and the Dock could not be asked (%s)" % (sys.exc_info()[1],))
    try:
        sc = webview.screens[0]
        return int(sc.width), int(sc.height), 0, 0
    except Exception:
        return None


def _window_start(webview):
    """The main window's first size: as it was last left, cut to the screen if the screen is
    smaller; else (build 1114) the whole of the screen's room. _WINDOW_SIZE also says where it
    goes: in the middle of that room on a Mac; and, on Windows, whether it opens maximised."""
    import json
    w = h = 0
    room = _screen_room(webview)
    grand = False
    why = "no size kept yet: the whole screen"
'''
KEPT_OLD = '''            w, h = int(o.get("w", 0)), int(o.get("h", 0))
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
'''
KEPT_NEW = '''            w, h = int(o.get("w", 0)), int(o.get("h", 0))
            grand = bool(o.get("max"))
            own = False
            if w and not o.get("v"):   # kept by build 1113, which opened over 86 per cent of the screen by itself: not a choice
                try:
                    sc = webview.screens[0]
                    own = (abs(w - max(DEFAULT_WIDTH, int(sc.width * 0.86))) <= 6
                           and abs(h - max(DEFAULT_HEIGHT, int(sc.height * 0.86))) <= 40)
                except Exception:
                    own = False
            if w >= MIN_WIDTH and h >= MIN_HEIGHT and not own:
                why = "the size it was left at"
                if room and (w > room[0] or h > room[1]):   # a size left on a larger display still fits this one
                    w, h = min(w, room[0]), min(h, room[1])
                    why = "the size it was left at, cut to this screen"
            else:
                w = h = 0
'''
FIRST_OLD = '''    if not w:
        try:
            sc = webview.screens[0]
            w = min(int(sc.width), max(DEFAULT_WIDTH, int(sc.width * 0.86)))
            h = min(int(sc.height), max(DEFAULT_HEIGHT, int(sc.height * 0.86)))
        except Exception:
            w, h, why = DEFAULT_WIDTH, DEFAULT_HEIGHT, "no screen to measure: the first size of before"
    _WINDOW_SIZE.update(w=w, h=h, start=(w, h))
    log_note("window: opens at %dx%d (%s)" % (w, h, why))
    return w, h
'''
FIRST_NEW = '''    if not w:
        if room and sys.platform.startswith("win"):   # maximised, over a size to come back to when it is not
            w, h, grand = min(room[0], max(DEFAULT_WIDTH, int(room[0] * 0.86))), min(room[1], max(DEFAULT_HEIGHT, int(room[1] * 0.86))), True
        elif room:
            w, h = room[0], room[1]
        else:
            w, h, why = DEFAULT_WIDTH, DEFAULT_HEIGHT, "no screen to measure: the first size of before"
    at = None
    if room and sys.platform == "darwin":
        at = (room[2] + max(0, (room[0] - w) // 2), room[3] + max(0, (room[1] - h) // 2))
    grand = grand and sys.platform.startswith("win")
    _WINDOW_SIZE.update(w=w, h=h, start=(w, h), at=at, max=grand)
    log_note("window: opens at %dx%d%s (%s)" % (w, h, ", maximised" if grand else "", why))
    return w, h
'''
KEEP_OLD = '''                json.dump({"w": w, "h": h}, fh)
            os.replace(tmp, p)
            _WINDOW_SIZE.update(w=w, h=h)
        except Exception:
            log_note("window: its size could not be kept in %r (%s)" % (p, sys.exc_info()[1]))

    def save():
        try:
            write(window.width, window.height)
        except Exception:
            pass
'''
KEEP_NEW = '''                json.dump(dict({"w": w, "h": h, "v": 1114}, **({"max": True} if st["max"] else {})), fh)
            os.replace(tmp, p)
            _WINDOW_SIZE.update(w=w, h=h, max=st["max"])
        except Exception:
            log_note("window: its size could not be kept in %r (%s)" % (p, sys.exc_info()[1]))

    def save():
        if st["max"]:   # Windows, maximised: the size to come back to is kept, and that it was maximised
            write(_WINDOW_SIZE.get("w", 0) + st["dw"], _WINDOW_SIZE.get("h", 0) + st["dh"])
            return
        try:
            write(window.width, window.height)
        except Exception:
            pass

    def grand(on):
        def told(*_a, **_k):
            if sys.platform.startswith("win"):
                st["max"] = on
                on_resized()
        return told
'''
ST_OLD = '''    st = {"t": None, "dw": 0, "dh": 0, "last": None, "lock": threading.Lock()}
'''
ST_NEW = '''    st = {"t": None, "dw": 0, "dh": 0, "last": None, "lock": threading.Lock(), "max": bool(_WINDOW_SIZE.get("max"))}
'''
MEASURE_OLD = '''            if not start or not window.events.shown.wait(20):
                return
            time.sleep(0.6)
'''
MEASURE_NEW = '''            if not start or not window.events.shown.wait(20) or st["max"]:
                return
            time.sleep(0.6)
'''
CLOSE_OLD = '''        if pending and st["last"]:
            try:
                write(*st["last"])
            except Exception:
                pass
    try:
        window.events.resized += on_resized
    except Exception:
        log_note("window: this web view reports no resizing; its size is not remembered")
'''
CLOSE_NEW = '''        if pending and st["max"]:
            save()
        elif pending and st["last"]:
            try:
                write(*st["last"])
            except Exception:
                pass
    try:
        window.events.resized += on_resized
    except Exception:
        log_note("window: this web view reports no resizing; its size is not remembered")
    try:
        window.events.maximized += grand(True)
        window.events.restored += grand(False)
    except Exception:
        pass
'''
MAKE_OLD = '''    w, h = _window_start(webview)
    window = webview.create_window(
        WINDOW_TITLE,
        url=%s,
        width=w,
        height=h,
        min_size=(MIN_WIDTH, MIN_HEIGHT),
        background_color=ACCENT_BLUE,
        confirm_close=False,
        text_select=True,
        js_api=api,
    )
'''
MAKE_NEW = '''    w, h = _window_start(webview)
    more = {}                      # Build 1114: where it goes on the screen, and whether it opens maximised
    if _WINDOW_SIZE.get("at"):
        more["x"], more["y"] = _WINDOW_SIZE["at"]
    if _WINDOW_SIZE.get("max"):
        more["maximized"] = True
    window = webview.create_window(
        WINDOW_TITLE,
        url=%s,
        width=w,
        height=h,
        min_size=(MIN_WIDTH, MIN_HEIGHT),
        background_color=ACCENT_BLUE,
        confirm_close=False,
        text_select=True,
        js_api=api,
        **more
    )
'''
ROOM_ANCHOR = '''def _room_size():
'''
PLACE = '''def _room_place():
    """Build 1114: where a room's own window goes on a Mac: in the middle of what the menu bar and the Dock leave of the
    screen. Elsewhere it is not said, as before."""
    if sys.platform != "darwin":
        return {}
    import webview
    room, (w, h) = _screen_room(webview), _room_size()
    if not room or w > room[0] or h > room[1]:
        return {}
    return {"x": room[2] + (room[0] - w) // 2, "y": room[3] + (room[1] - h) // 2}


'''
OWN_OLD = '''                js_api=win_api,
            )
            win_api.win = win
'''
OWN_NEW = '''                js_api=win_api,
                **_room_place()
            )
            win_api.win = win
'''
ZOOM = '''def _display_zoom(win, f=None):
    """Build 1114: the size at which a window draws its page (WKWebView's pageZoom), so Carpe Diem fills a large screen as it
    fills a small one: the page is laid out for a narrower window and drawn larger (Ingenium's recipe, app_zoom_775.py). With no
    size, the size it has now. Only the window that asks changes. On Windows and elsewhere: {"ok": False}."""
    if sys.platform != "darwin":
        return {"ok": False, "why": "This app zooms with the keyboard here: Control and plus, Control and minus."}
    try:
        from webview.platforms.cocoa import BrowserView
        from PyObjCTools import AppHelper
        view = getattr(BrowserView.instances.get(getattr(win, "uid", None)), "webview", None)
    except Exception as e:
        return {"ok": False, "why": "The window cannot zoom here (%s)." % e}
    if view is None:
        return {"ok": False, "why": "No window yet."}

    def ask():
        if f is not None:
            view.setPageZoom_(max(0.8, min(2.0, float(f))))
        return float(view.pageZoom())
    import threading
    try:
        from Foundation import NSThread
        if NSThread.isMainThread():
            return {"ok": True, "zoom": ask()}
    except Exception as e:
        return {"ok": False, "why": "This version of macOS cannot zoom the window (%s)." % e}
    box, done = {}, threading.Event()

    def run():   # WebKit is asked on the app's main thread; the page's request comes in on another, and waits here
        try:
            box["zoom"] = ask()
        except Exception as e:
            box["why"] = str(e)
        finally:
            done.set()
    AppHelper.callAfter(run)
    if not done.wait(3.0) or "zoom" not in box:
        return {"ok": False, "why": "This version of macOS cannot zoom the window (%s)." % box.get("why", "no answer")}
    return {"ok": True, "zoom": box["zoom"]}


'''
API = '''    def display_zoom(self, f=None):
        """Build 1114: the size at which this window draws its page, or a new one (_display_zoom)."""
        return _display_zoom(%s, f)

'''
API_AT = (("class TabulaWindowApi:", 'getattr(self, "win", None)'), ("class CarpeApi:", 'getattr(self, "main_window", None)'),
          ("class CarpeApiSingle:", 'getattr(self, "main_window", None)'))
API_BEFORE = "    def open_export(self, name, data_b64):\n"


def patch(s, name):
    def rep(old, new):
        nonlocal s
        n = s.count(old)
        if n != 1:
            raise SystemExit("%s: expected once, found %d: %r" % (name, n, old[:100]))
        s = s.replace(old, new)
    if "_display_zoom" in s:
        raise SystemExit("%s: already carries this pass" % name)
    page = "app_html" if "url=app_html," in s else "app_url"   # the Mac's copy opens the page by its path, the Windows copy by its address
    for old, new in ((START_OLD, START_NEW), (KEPT_OLD, KEPT_NEW), (FIRST_OLD, FIRST_NEW), (ST_OLD, ST_NEW), (MEASURE_OLD, MEASURE_NEW),
                     (KEEP_OLD, KEEP_NEW), (CLOSE_OLD, CLOSE_NEW), (MAKE_OLD % page, MAKE_NEW % page), (ROOM_ANCHOR, ZOOM + PLACE + ROOM_ANCHOR), (OWN_OLD, OWN_NEW)):
        rep(old, new)
    for cls, win in API_AT:
        i = s.find("\n" + cls)
        if i < 0 or s.count("\n" + cls) != 1:
            raise SystemExit("%s: %s not found once" % (name, cls))
        j = s.find(API_BEFORE, i)
        k = s.find("\nclass ", i + 5)
        if j < 0 or (k >= 0 and j > k):
            raise SystemExit("%s: %s: no place for display_zoom" % (name, cls))
        s = s[:j] + API % win + s[j:]
    compile(s, name, "exec")
    return s


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    raw = open(sys.argv[1], "rb").read()
    crlf = b"\r\n" in raw
    text = raw.decode("utf-8").replace("\r\n", "\n")
    out = patch(text, sys.argv[1])
    open(sys.argv[1], "wb").write((out.replace("\n", "\r\n") if crlf else out).encode("utf-8"))
    print("patched", sys.argv[1])
