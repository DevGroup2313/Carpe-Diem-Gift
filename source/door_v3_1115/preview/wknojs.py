"""/usr/bin/python3.12 wknojs.py OUT.png WxH FILE [--js] : a picture of a page in Safari's engine (WebKitGTK), page scripts OFF unless --js"""
import sys, gi
gi.require_version('Gtk', '3.0')
for v in ('4.1', '4.0'):
    try: gi.require_version('WebKit2', v); break
    except ValueError: pass
from gi.repository import Gtk, WebKit2, GLib
out, wh, f = sys.argv[1:4]; W, H = map(int, wh.split('x'))
win = Gtk.OffscreenWindow(); win.set_default_size(W, H); wv = WebKit2.WebView(); wv.set_size_request(W, H)
st = wv.get_settings(); st.set_property('enable-javascript-markup', '--js' in sys.argv)
win.add(wv); win.show_all()
def snap():
    pb = win.get_pixbuf(); pb.savev(out, 'png', [], []); print(out.split('/')[-1], pb.get_width(), pb.get_height(), flush=True); Gtk.main_quit(); return False
wv.connect('load-changed', lambda w, ev: GLib.timeout_add(2500, snap) if ev == WebKit2.LoadEvent.FINISHED else None)
wv.load_uri('file://' + f); GLib.timeout_add_seconds(40, Gtk.main_quit); Gtk.main()
