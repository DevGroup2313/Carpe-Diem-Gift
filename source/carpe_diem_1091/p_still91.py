"""1091 · the needle points of the Library's Thread move again.

The owner's words (14 November 2026): "The needle or thread, should be the visuals on the Thread tab inside of the
library, its the golden thread with the needle points on the left side of the page next to the books' spines."

Pass 1070 holds a decoration still while it cannot be seen (cd-1070-still): every 1.5 s it looks at each endless
animation and marks what lies outside the window, or under another part of the page, with data-cd-hush, which pauses
every animation of that element. It counted an element of no size as unseen. The Thread's knots (.thread-knot) and the
twinkles beside them start at nothing (scale 0) and grow in with an animation of their own; at the first look they have
no size, so they were marked and held at nothing, and the needle points never appeared. An element that has a box of its
own (a knot is 10 by 10 pixels) but is drawn at no size is now judged by the place of the nearest element around it that
has a size: on the Thread, the thread's own node, which is in view. An element with no box at all, such as a room's frame
shut to nothing, is unseen as before, and what is out of view is still held still.

In the owner's edition and the public sample (whose script is made compact, so its names are short and the same edit is
made by its pattern). The committee demonstration is sealed with its access code, which no repository holds."""
import re

OLD = """  function seenIn(t, d, w) {
    var r = t.getBoundingClientRect();
    if (!r.width && !r.height) return false;
"""
NEW = """  function seenIn(t, d, w) {
    var r = t.getBoundingClientRect();
    if (!r.width && !r.height) {
      // 1091: an element with a box of its own drawn at no size (a knot of the Thread scaled to nothing before it grows in,
      // a twinkle at its smallest) is judged by the place of the nearest element around it that has a size: held still at
      // nothing, it could never grow to be seen. An element with no box at all (a room's frame shut to nothing) is unseen.
      if (!(t.offsetWidth || t.offsetHeight)) return false;
      for (var up = t.parentElement; ; up = up.parentElement) {
        if (!up || up === d.body || up === d.documentElement) return false;
        r = up.getBoundingClientRect();
        if (r.width || r.height) { t = up; break; }
      }
    }
"""
# the same function made compact (the public sample): function l(t,e,n){var a=t.getBoundingClientRect();if(!a.width&&!a.height)return false;
# (its names are one letter, and u is among them, so the new name is up, which neither script uses)
SMALL = re.compile(r"(function \w+\((\w+),(\w+),\w+\)\{var (\w+)=\2\.getBoundingClientRect\(\);)if\(!\4\.width&&!\4\.height\)return false;")
SMALL_NEW = ("if(!{r}.width&&!{r}.height){{if(!({t}.offsetWidth||{t}.offsetHeight))return false;for(var up={t}.parentElement;;up=up.parentElement)"
             "{{if(!up||up==={d}.body||up==={d}.documentElement)return false;{r}=up.getBoundingClientRect();if({r}.width||{r}.height){{{t}=up;break}}}}}}")


def _still(p):
    a = p.s.find('<script id="cd-1070-still">')
    if a < 0 or p.s.count('<script id="cd-1070-still">') != 1:
        raise SystemExit("%s: the still script was not found once" % p.label)
    b = p.s.find("</script>", a)
    return a, b


def apply(p, full):
    a, b = _still(p)
    seg = p.s[a:b]
    if seg.count(OLD) == 1:
        seg = seg.replace(OLD, NEW)
    else:
        ms = list(SMALL.finditer(seg))
        if len(ms) != 1:
            raise SystemExit("%s: seenIn was not found once (%d compact)" % (p.label, len(ms)))
        m = ms[0]
        t, d, r = m.group(2), m.group(3), m.group(4)
        seg = seg[:m.start()] + m.group(1) + SMALL_NEW.format(t=t, d=d, r=r) + seg[m.end():]
    p.s = p.s[:a] + seg + p.s[b:]
