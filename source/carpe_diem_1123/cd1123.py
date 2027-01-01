"""Pass 1123 of Carpe Diem: the elven valley's waterfalls as the owner approved them, and its houses old and quiet (p_vale1123.py):
the middle fall slanted as first made, with its pair beside it, six falls in all, and by Night the houses moonlit stone with windows
lit low and amber. And the install kits say build 1123 (p_builders.py). Her words (1 January 2027) are in p_vale1123.py.

usage: cd1123.py IN_1122.html OUT.html
Run from this folder inside Carpe Diem's own repository (Carpe-Diem-Gift): the kits are read from the repository itself, the valley
from vale/ beside this file. Nothing of another app is read. The edition is read from the page's build record (none: the owner's
full edition)."""
import os, re, sys, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib, selfsrc

DATE, PASS, STAMP, PREV = "2027-01-01", "1123", "528171123", "1122"
PARTS = ["p_vale1123", "p_builders"]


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
