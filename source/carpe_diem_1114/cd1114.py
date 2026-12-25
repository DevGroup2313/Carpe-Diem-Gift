"""Pass 1114 of Carpe Diem: the owner's full edition, with the introduction door the owner approved on 25 December 2026 (it fills the
window, by Day a cream study, by Night deep navy, with a brass hourglass on two navy books), fitted to the screen it is on (the
page in the middle of a wide window and wider in it; on a Mac the whole page drawn larger on a large screen, with a choice in
Display), and carrying the programs of build 1114 in its install kits (the window fills the screen at its first start).

usage: cd1114.py IN_1113.html OUT.html
Run it once p_screen114.py has written the programs into the repository: p_builders.py takes the repository's own files
into the kits. The edition is read from the page's build record (none: the owner's full edition). The public sample's
evaluation copy and the committee demonstration are not made in this pass (their repositories are at builds 1091 and 1090)."""
import os, re, sys, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib, selfsrc

DATE, PASS, STAMP, PREV = "2026-12-25", "1114", "528171114", "1113"
PARTS = ["p_door", "p_fit114", "p_words114", "p_builders"]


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
