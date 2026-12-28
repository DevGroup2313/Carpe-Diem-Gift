# CARPE DIEM  |  Copyright (c) 2026 Yannie D. Forest. All rights reserved.
# NO LICENCE IS GRANTED. See LICENCE.txt.
"""t_mac_size.py PROJECT_DIR set|check [W H]: does Carpe Diem's window open at the size it was left at? (28 December 2026)

The owner's words: Carpe Diem, the Forge and Lakay do "not open to the same window size of the last closed window like the rest of my
apps". The Mac program itself is run from its source on this Mac, started as check-mac-newest's check starts it.
  set W H  : the window opens; it is then given the size W by H (its frame, as a person dragging its corner would leave it), and closed
             after three seconds; what window.json holds then is printed.
  check W H: the window opens again; its frame is measured and compared with W by H; the program's own notes on the size it chose
             are printed. Ends by itself. Nothing here is part of the app."""
import json
import os
import pathlib
import sys
import tempfile
import threading
import time

PROJ = os.path.abspath(sys.argv[1])
MODE = sys.argv[2]
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1151, 711)
sys.argv = [os.path.abspath(sys.argv[0])]   # pywebview reads the program's folder from it as it is imported
sys.path.insert(0, PROJ)
import carpe_diem_app as A  # noqa: E402
import webview  # noqa: E402


def say(*a):
    print(*a, flush=True)


def frame():
    def go():
        import AppKit
        for w in list(AppKit.NSApp.windows() or []):
            if w.isVisible() and str(w.title() or "").strip():
                f, c = w.frame(), w.contentRectForFrameRect_(w.frame())
                return {"title": str(w.title()), "frame": [round(f.size.width), round(f.size.height)],
                        "content": [round(c.size.width), round(c.size.height)], "at": [round(f.origin.x), round(f.origin.y)]}
        return None
    return A._on_main_thread(go)


def resize(w, h):
    def go():
        import AppKit
        for win in list(AppKit.NSApp.windows() or []):
            if win.isVisible() and str(win.title() or "").strip():
                f = win.frame()
                top = f.origin.y + f.size.height   # keep the top left corner where it is, as a drag of the lower right corner does
                win.setFrame_display_(AppKit.NSMakeRect(f.origin.x, top - h, w, h), True)
                return True
        return False
    return A._on_main_thread(go)


def kept():
    p = A._window_file()
    try:
        return p, json.load(open(p, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return p, repr(e)


def run(win):
    code = 1
    try:
        say("loaded:", win.events.loaded.wait(120))
        time.sleep(4)
        say("opened at:", json.dumps(frame()), "| asked for:", A._WINDOW_SIZE.get("start"))
        if MODE == "set":
            say("given the size", W, "by", H, ":", resize(W, H))
            time.sleep(3)
            say("now:", json.dumps(frame()))
            say("window.json:", kept())
            code = 0
        else:
            got = frame()
            ok = bool(got) and abs(got["frame"][0] - W) <= 2 and abs(got["frame"][1] - H) <= 2
            say(("right" if ok else "WRONG") + ": the window opens at the size it was left at (%sx%s; it opened at %s)"
                % (W, H, got and "%sx%s" % tuple(got["frame"])))
            code = 0 if ok else 1
    except Exception as e:  # noqa: BLE001
        say("the check failed:", repr(e))
    finally:
        time.sleep(1)
        try:
            win.destroy()
        except Exception:  # noqa: BLE001
            pass
        time.sleep(3)
        say("window.json at the end:", kept())
        os._exit(code)


def main():
    if MODE == "set":
        p = A._window_file()
        if p and os.path.exists(p):
            os.remove(p)
    A.skip_server_name_lookup()
    html = A.find_app_html()
    say("page:", html, "| build", A._page_build(html), "| window.json:", A._window_file())
    api = A.CarpeApi(pathlib.Path(html).as_uri())
    win = A._make_window(webview, api, html)
    api.main_window = win
    A._hear_pywebview()
    try:
        A._load_carry()
        A.start_carry_server()
    except Exception as e:  # noqa: BLE001
        say("carry helper:", repr(e))
    threading.Thread(target=run, args=(win,), daemon=True).start()
    store = tempfile.mkdtemp(prefix="carpe-size-")
    webview.start(gui=None, debug=False, private_mode=False, storage_path=store, http_port=A.CARPE_PORT)


if __name__ == "__main__":
    main()
