"""Pass 1106 of Carpe Diem: the owner's full edition (Les Misérables by Victor Hugo joins the curriculum at the owner's word,
as module nine of Term Four between Zola and Dickens, read whole in English with the French edition beside it; in English
and in French, everywhere the app shows a module; every count of the curriculum now forty-one; the term seminar's module slides now in French when the app is).

usage: cd1106.py IN_1105.html OUT.html
The edition is read from the page's build record (none: the owner's full edition). The public sample's evaluation copy
and the committee demonstration are not made in this pass (their repositories are at builds 1091 and 1090)."""
import os, re, sys, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib, selfsrc

DATE, PASS, STAMP, PREV = "2026-12-24", "1106", "528171106", "1105"
PARTS = ["p_curric106", "p_semfr106", "p_builders"]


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
