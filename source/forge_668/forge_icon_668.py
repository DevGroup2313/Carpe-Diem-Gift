"""The Forge 668: the Mac app gives itself its round seal as its icon whenever the seal is not really in place.

usage: forge_icon_668.py THE_FORGE_APP.py      (the Mac project's the_forge_app.py; run once, it refuses a second run)

The owner's words (25 December 2026): "The Forge and Clavis's apps logos are still shrunken and have the white greyish sqaure
around them on my mac's desktop and dock, please remove it."

Why the seal was missing. macOS 26 shows an app's own icon shrunk inside a grey rounded square unless the icon is Apple's
rounded square; a custom icon (what Finder's Get Info sets) it shows as it is. Since 642 the app gives its own bundle the round
seal as such a custom icon at its first start, but it took the file "Icon\\r" at the top of the bundle as proof that this was
done. GitHub's Mac build opens the app to test it, and GitHub's Mac is now macOS 26 (macos-latest), so the test opening gave the
build's own copy its custom icon there; the download (The-Forge-Mac.zip, built 24 December 2026, 23:57) carried that "Icon\\r"
file without the Finder flag that makes it the icon. On the owner's Mac the app found the file, took the seal as given, and
never gave it, so macOS showed the shrunk icon in its grey square, on the Desktop and in the Dock.

What changes, each found exactly once or nothing is written:
  1. _has_custom_icon(path), new: the folder's Finder information carries the custom-icon flag (kHasCustomIcon, 0x0400) and its
     "Icon\\r" holds a picture (its resource fork); read with getxattr through ctypes, as Python's os has no getxattr on a Mac;
  2. give_bundle_its_seal gives the seal whenever _has_custom_icon is false (not only when "Icon\\r" is missing), says so in the
     app's record as a plain note, and tells Finder and the Dock the icon changed;
  3. _seal_shortcuts: a copy of the app on the Desktop is passed over only when its seal is really in place.
The Mac build (.github/workflows/main.yml) takes the test opening's icon file away before it packs the app (668), so the
download is sealed as built and the app gives itself its seal on the owner's Mac."""
import sys

if len(sys.argv) != 2:
    sys.exit(__doc__)
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
if "def _has_custom_icon(" in s:
    raise SystemExit(path + ": already carries 668's icon check")

HELPER = '''def _has_custom_icon(path):
    """668: True only when Finder really shows a custom icon for the folder at path (the app, or a copy of it): its Finder
    information carries the custom-icon flag (kHasCustomIcon, 0x0400) and its file "Icon\\\\r" holds the picture in its
    resource fork. Before 668 the file "Icon\\\\r" alone was taken for the icon; GitHub's Mac build, which opens the app on
    macOS 26 to test it, left that file in the download without the flag, so the app never gave itself its seal and macOS
    showed the shrunk icon in its grey square. The owner's words (25 December 2026): "The Forge and Clavis's apps logos are
    still shrunken and have the white greyish sqaure around them on my mac's desktop and dock, please remove it"."""
    try:
        import ctypes, ctypes.util
        libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
        libc.getxattr.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32, ctypes.c_int]
        libc.getxattr.restype = ctypes.c_ssize_t
        buf = ctypes.create_string_buffer(32)
        n = libc.getxattr(os.fsencode(path), b"com.apple.FinderInfo", buf, 32, 0, 0)
        if n < 10 or not (((buf.raw[8] << 8) | buf.raw[9]) & 0x0400):
            return False
        icon = os.path.join(path, "Icon\\r")
        if not os.path.isfile(icon):
            return False
        return libc.getxattr(os.fsencode(icon), b"com.apple.ResourceFork", None, 0, 0, 0) > 0
    except Exception:
        return False


def give_bundle_its_seal('''


def rep(a, b):
    global s
    n = s.count(a)
    if n != 1:
        raise SystemExit("%s: expected once, found %d: %r" % (path, n, a[:90]))
    s = s.replace(a, b)


rep("def give_bundle_its_seal(", HELPER)
rep('''        if os.access(bundle, os.W_OK) and not os.path.exists(os.path.join(bundle, "Icon\\r")):
            ok = NSWorkspace.sharedWorkspace().setIcon_forFile_options_(img, bundle, 0)
            log_problem("mac: the seal was %s as this copy's own icon (%s)" % ("given" if ok else "refused", bundle))
''', '''        if os.access(bundle, os.W_OK) and not _has_custom_icon(bundle):   # 668: the seal really in place, not a file left by a test
            ws = NSWorkspace.sharedWorkspace()
            ok = ws.setIcon_forFile_options_(img, bundle, 0)
            log_note("mac: the seal was %s as this copy's own icon (%s)" % ("given" if ok else "refused", bundle))
            if ok:
                try:
                    ws.noteFileSystemChanged_(bundle)
                except Exception:
                    pass
''')
rep('''                if ours and os.path.exists(os.path.join(p, "Icon\\r")):
''', '''                if ours and _has_custom_icon(p):   # 668: its seal really in place
''')
open(path, "w", encoding="utf-8", newline="").write(s)
print(path, "now gives the Mac app its seal whenever the seal is not really in place (668)")
