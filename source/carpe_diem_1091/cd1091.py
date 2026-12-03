"""Pass 1091 of Carpe Diem: the owner's full edition, and the public sample's evaluation copy.

usage: cd1091.py IN_1090.html OUT.html
The edition is read from the page's build record (none: the owner's full edition). The public sample is kept in its
repository only as its evaluation copy (made compact, without the Forge and the page's photograph of itself; see
source/evaluation), so the pass is made on that copy: the one edit, the build record in the page and in the copy's mark,
and the integrity seal (the core is not changed, so its fingerprint stays). The committee demonstration is sealed with its
access code and is not made here."""
import os, re, sys, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib, selfsrc

DATE, PASS, STAMP, PREV = "2026-11-14", "1091", "528171091", "1090"
PARTS = ["p_still91", "p_builders"]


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
    ed = p.edition()
    full = ed == ""
    # an evaluation copy: its mark is there and its photograph of itself is not (the page's own code still names the block)
    evaluation = "window.CD_EVAL=" in p.s and not re.search(r'id="cd-self-src-data">\s*H4sI', p.s)
    if not full and not evaluation:
        raise SystemExit("%s: a demonstration as built; this pass is made on the owner's edition or an evaluation copy" % src)
    if evaluation and ed != "Public sample":
        raise SystemExit("%s: an evaluation copy of %r; only the public sample's is made here" % (src, ed))
    print("%s: edition %s%s" % (p.label, ed or "full (the owner's)", ", its evaluation copy" if evaluation else ""))
    for name in PARTS:
        importlib.import_module(name).apply(p, full)
        print("  applied", name)
    if evaluation:
        p.resub(r'(until:"[^"]*",build:")%s("\};window\.CD_EVAL=)' % PREV, r"\g<1>%s\2" % PASS)
    else:
        boot_map(p)
    p.set_build(DATE, PASS, STAMP)
    print("  seal", p.reseal(DATE)[:16])
    if not evaluation:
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
