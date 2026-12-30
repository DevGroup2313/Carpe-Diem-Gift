"""Tabula: the page's height is held by the real-pages script at once, so the grey around the page never shrinks for a moment
after a key (the light band that flashed at the foot of the page by Day). Tabula's own layout writes the paper's minimum height
on every key; the real-pages script set it back 50 ms later. A stylesheet rule marked important now holds the real-pages height,
which a plain inline value cannot override. Applied to each app's own copy of Tabula."""
import re

OLD_SET = "paper.style.setProperty('min-height',(lastBottom+BOTTOM_PAD)+'px','important');"
NEW_SET = ("paper.style.setProperty('--cd-real-min',(lastBottom+BOTTOM_PAD)+'px');"
           "paper.style.setProperty('min-height',(lastBottom+BOTTOM_PAD)+'px','important');")
OLD_CSS = "'.cd-realpaper{background:transparent !important;box-shadow:none !important;border-radius:0 !important;}',"
NEW_CSS = OLD_CSS + "\n    '.paper.cd-realpaper{min-height:var(--cd-real-min,0px) !important;}',"
MARK = "--cd-real-min"

def fix(html):
    """Returns (new_html, note). Refuses quietly (returns the page unchanged) when the script is not the expected one."""
    if MARK in html:
        return html, "already fixed"
    a = html.find('<script id="tab-realpages">')
    if a < 0:
        return html, "no tab-realpages script"
    b = html.find("</script>", a)
    seg = html[a:b]
    if seg.count(OLD_SET) != 1 or seg.count(OLD_CSS) != 1:
        return html, "tab-realpages differs (set %d, css %d)" % (seg.count(OLD_SET), seg.count(OLD_CSS))
    seg = seg.replace(OLD_SET, NEW_SET).replace(OLD_CSS, NEW_CSS)
    return html[:a] + seg + html[b:], "fixed"

if __name__ == "__main__":
    import sys
    src, out = sys.argv[1], sys.argv[2]
    h = open(src, encoding="utf-8").read()
    h2, note = fix(h)
    open(out, "w", encoding="utf-8").write(h2)
    print(note, len(h), "->", len(h2))
