"""Pass 1116 of Carpe Diem: the owner's full edition, with the Quiet Screen 5.0 (the filmed waterfalls of the elven valley and of
Velaris, four quiet scenes on one lake, Velaris's starlit sky and a truer mirror), the side bar that folds away with a small key as
the Forge's does, and the programs of build 1116 in its install kits. Pass 1115 is kept for the doors' work in progress
(source/door_v3_1115), which is not in this pass.

usage: cd1116.py IN_1114.html OUT.html
The places are Ingenium's (its thoughts/quiet_v3/lands), given by INGENIUM_LANDS. Since 27 December 2026 (the owner's rule that each
app stands on its own) that is an optional step, to bring in newer places: without INGENIUM_LANDS the pass stops and says so. The edition is read
from the page's build record (none: the owner's full edition). The public sample's evaluation copy and the committee demonstration
are not made in this pass."""
import os, re, sys, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib, selfsrc

DATE, PASS, STAMP, PREV = "2026-12-26", "1116", "528171116", "1114"
PARTS = ["p_quiet116", "p_fold", "p_builders"]
LANDS = os.environ.get("INGENIUM_LANDS", "")   # 27 December 2026: never found by itself in another app's repository


def boot_map(p):
    """Where each of the page's scripts begins, in thousandths of the page, for the loading bar (pass 1060)."""
    mark = "/*CD_BOOT_MAP*/"
    i = p.s.find(mark)
    if i < 0:
        raise SystemExit("no boot map mark")
    j = p.s.index("]", i) + 1
    n = len(p.s)
    vals = sorted(set(min(999, int(m.start() * 1000 / n)) for m in re.finditer(r"<script\b", p.s)))
    p.s = p.s[:i] + mark + "[" + ",".join(str(v) for v in vals) + "]" + p.s[j:]


def main(src, dst):
    p = lib.Page(open(src, encoding="utf-8").read(), os.path.basename(src))
    b = p.build()
    if not b or b[1] != PREV:
        raise SystemExit("%s is not Carpe Diem %s" % (src, PREV))
    if p.edition() != "" or "window.CD_EVAL=" in p.s:
        raise SystemExit("%s: this pass is made on the owner's full edition only" % src)
    print("%s: edition full (the owner's)" % p.label)
    if not LANDS:
        raise SystemExit("this pass brings in the Quiet Screen's places from Ingenium, an optional step: give their folder with "
                         "INGENIUM_LANDS. Carpe Diem itself never needs it; its page carries the places it was given.")
    importlib.import_module("p_quiet116").LAND_DIR = LANDS
    for name in PARTS:
        importlib.import_module(name).apply(p, True)
        print("  applied", name)
    boot_map(p)
    p.set_build(DATE, PASS, STAMP)
    print("  seal", p.reseal(DATE)[:16])
    p.s = selfsrc.rephoto(p.s)
    importlib.import_module("p_minforge").trust(p, selfsrc.current(p.s))
    if re.search(r"<script[^>]+src=[\"']https?://[^\"']*claude(usercontent)?\.(ai|com)", p.s):
        raise SystemExit("a script from outside that does not belong")
    open(dst, "w", encoding="utf-8").write(p.s)
    print("  written", dst, len(p.s.encode("utf-8")))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
