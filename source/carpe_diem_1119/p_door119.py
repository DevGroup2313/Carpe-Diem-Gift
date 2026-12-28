"""1119 · Carpe Diem's introduction door in its own colours, type and top bar, with the centre of its logo made real (28 December 2026).

The owner's words of the doors (28 December 2026): "The new introduction doors for Carpe Diem and The Forge while they do look nice do
not match the actual or feature its proper logo and designs. It is an entirely different colour palette and the top bar from the
introduction door looks horrible and out of place". She then chose the 3D design inside the logo, standing alone in 3D ("Logo's centre,
in 3D"), asked that the books look like real 3D books and the fleur-de-lis shelf real as well, with a crisp and well defined design and
animation, and of the rays, after pictures of each: "The rays are too quiet and muted". Shown pictures 40 and 41 she chose "Shelf with rays".

What changes on the door:
* Its colours, type and top bar are Carpe Diem's own (door119/door_look.css): the ground, the cards, the keys and their lift by Day and by
  Night as the app has them; Georgia for the name, the app's system type for the words; the Display, Guide, About, flag and lock keys in
  the app's own top bar style; the corner marks and the frame in the app's blue (the frame placed without the inset shorthand).
* The hourglass and its dial give way to the centre of the logo made real (door119/*.webp, rendered in Blender's Cycles from
  door119/scene/fleur_scene2.py with Blender's own CC0 studio light): the fleur-de-lis, line for line from the logo, as a shelf of gilt
  bronze set with blue enamel by Day and all gold by Night, holding the logo's five books bound in leather, with the logo's rays behind as
  blades of gilt bronze, fading before the name. Each picture has its Day and its Night look and follows the theme at once.
* The books: each is its own layer. The book under the pointer slides up out of the shelf; pressed, it sinks back a little. Nothing moves
  by itself, and with reduced motion asked for the books stay where they stand.
* Chrome 83: the door's object keeps its shape where aspect-ratio is unknown (a padding fallback under @supports)."""
import base64, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DOOR = os.path.join(HERE, "door119")
B = 'html body #cd-door.cdx-full.cdx-full.cdx-full:not(#cdx-a):not(#cdx-b):not(#cdx-c):not(#cdx-d)'
N = 'html body[data-theme="night"] #cd-door.cdx-full.cdx-full.cdx-full:not(#cdx-a):not(#cdx-b):not(#cdx-c):not(#cdx-d)'


def url(name):
    return "url(data:image/webp;base64," + base64.b64encode(open(os.path.join(DOOR, name), "rb").read()).decode() + ")"


def look_css():
    css = open(os.path.join(DOOR, "door_look.css"), encoding="utf-8").read()
    # the previews drew the seal in a holder of their own; the door here holds the shelf instead (only that one rule is taken out)
    out, n = re.subn(r"[^{}]*\.cdx-own-seal[^{}]*\{[^{}]*\}", "", css)
    if n != 1:
        raise SystemExit("door_look.css: expected one rule of the previews' seal holder, found %d" % n)
    return out


def shelf_css(meta):
    R = float(meta["raysScale"]); o = (R - 1) / 2 * 100
    s = []
    s.append(B + " .cdx-obj{position:relative !important}")
    s.append("@supports not (aspect-ratio: 1){" + B + " .cdx-obj{height:0 !important;padding-bottom:calc(100% / var(--cdx-ar, 1.1028)) !important}}")
    s.append(B + " .cdx-shelf{position:absolute;left:50%;top:50%;width:106%;height:0;padding-bottom:106%;margin:-58.8% 0 0 -53%;z-index:2}")
    s.append(B + " .cdx-shelf-rays3d{position:absolute;left:-%.2f%%;top:-%.2f%%;width:%.2f%%;height:%.2f%%;background-repeat:no-repeat;background-size:100%% 100%%;"
             "pointer-events:none;-webkit-mask-image:linear-gradient(to bottom,#000 0%%,#000 66%%,transparent 80%%);mask-image:linear-gradient(to bottom,#000 0%%,#000 66%%,transparent 80%%)}"
             % (o, o, R * 100, R * 100))
    s.append(B + " .cdx-shelf-base," + B + " .cdx-shelf-book{position:absolute;top:0;left:0;width:100%;height:100%;background-repeat:no-repeat;background-size:100% 100%;pointer-events:none}")
    s.append(B + " .cdx-shelf-book{transition:transform .34s cubic-bezier(.2,.8,.2,1);transform:translateY(0)}")
    s.append(B + " .cdx-shelf-book.is-up{transform:translateY(-4.2%)}")
    s.append(B + " .cdx-shelf-book.is-press{transform:translateY(-1.2%);transition-duration:.12s}")
    s.append(B + " .cdx-shelf-hit{position:absolute;display:block;cursor:pointer;z-index:3}")
    s.append("@media (prefers-reduced-motion: reduce){" + B + " .cdx-shelf-book{transition:none}}")
    for k, cls in [("rays", ".cdx-shelf-rays3d"), ("base", ".cdx-shelf-base")] + [("b%d" % i, '.cdx-shelf-book[data-i="%d"]' % i) for i in range(5)]:
        s.append(B + " " + cls + "{background-image:" + url("day_%s.webp" % k) + "}")
        s.append(N + " " + cls + "{background-image:" + url("night_%s.webp" % k) + "}")
    return "\n".join(s)


def shelf_js(meta):
    boxes = json.dumps(meta["boxes"])
    return r"""(function () {
  /* Carpe Diem's door (1119): the shelf of the logo, and its books, each lifted under the pointer. */
  var W = window, C = W.__cdxStage; if (!C) return;
  C.kind = 'shelf'; C.plate = '';
  C.label = { en: 'Carpe Diem\u2019s fleur-de-lis shelf and its five books. Point at a book to lift it.', fr: 'L\u2019\u00e9tag\u00e8re fleur de lys de Carpe Diem et ses cinq livres. Pointez un livre pour le soulever.' };
  C.cap = { en: 'Carpe Diem\u2019s shelf: point at a book to lift it', fr: 'L\u2019\u00e9tag\u00e8re de Carpe Diem\u00a0: pointez un livre pour le soulever' };
  var BOX = """ + boxes + r""";
  W.__cdxShelf = function () {
    var h = '<div class="cdx-shelf"><i class="cdx-shelf-rays3d"></i><i class="cdx-shelf-base"></i>', i;
    for (i = 0; i < 5; i++) h += '<i class="cdx-shelf-book" data-i="' + i + '"></i>';
    for (i = 0; i < 5; i++) {
      var b = BOX[i];
      h += '<b class="cdx-shelf-hit" data-i="' + i + '" style="left:' + (b[0] * 100).toFixed(2) + '%;top:' + (b[1] * 100).toFixed(2) + '%;width:' + ((b[2] - b[0]) * 100).toFixed(2) + '%;height:' + ((b[3] - b[1]) * 100).toFixed(2) + '%"></b>';
    }
    return h + '</div>';
  };
  W.__shelfMotion = function (root) {
    if (!root || root.__shelf) return; root.__shelf = true;
    var still = function () { try { return W.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (x) { return false; } };
    var books = root.querySelectorAll('.cdx-shelf-book'), hits = root.querySelectorAll('.cdx-shelf-hit');
    function set(i, cls) { for (var k = 0; k < books.length; k++) { books[k].classList.remove('is-up'); books[k].classList.remove('is-press'); } if (i >= 0 && cls && !still()) books[i].classList.add(cls); }
    for (var k = 0; k < hits.length; k++) (function (h) {
      var i = +h.getAttribute('data-i');
      h.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') set(i, 'is-up'); });
      h.addEventListener('pointerleave', function () { set(-1); });
      h.addEventListener('pointerdown', function () { set(i, 'is-press'); });
      h.addEventListener('pointerup', function (e) { set(i, e.pointerType === 'mouse' ? 'is-up' : null); });
      h.addEventListener('pointercancel', function () { set(-1); });
    })(hits[k]);
  };
})();"""


OLD_INNER = ("st.innerHTML = '<div class=\"cdx-cap\">' + (f ? C.cap.fr : C.cap.en) + '</div>' +\n"
             "      '<div class=\"cdx-obj\" aria-hidden=\"true\"><div class=\"cdx-plate\">' + C.plate + '</div><i class=\"cdx-o cdx-o1\"></i><i class=\"cdx-o cdx-o2\"></i><i class=\"cdx-o cdx-o3\"></i>' +\n"
             "      (C.kind === 'sparks' ? '<i class=\"cdx-flare\"></i>' : '') + '</div>';")
NEW_INNER = ("st.innerHTML = '<div class=\"cdx-cap\">' + (f ? C.cap.fr : C.cap.en) + '</div>' +\n"
             "      (C.kind === 'shelf' && W.__cdxShelf ? '<div class=\"cdx-obj\" aria-hidden=\"true\">' + W.__cdxShelf() + '</div>' :\n"
             "      '<div class=\"cdx-obj\" aria-hidden=\"true\"><div class=\"cdx-plate\">' + C.plate + '</div><i class=\"cdx-o cdx-o1\"></i><i class=\"cdx-o cdx-o2\"></i><i class=\"cdx-o cdx-o3\"></i>' +\n"
             "      (C.kind === 'sparks' ? '<i class=\"cdx-flare\"></i>' : '') + '</div>');\n"
             "    /* 1119: the shelf is a picture with books to lift, not a key to press */\n"
             "    if (C.kind === 'shelf') { st.setAttribute('role', 'img'); st.removeAttribute('tabindex'); }")
OLD_APPEND = "left.appendChild(st);\n    return st;\n  }"
NEW_APPEND = "left.appendChild(st);\n    if (C.kind === 'shelf' && W.__shelfMotion) W.__shelfMotion(st.querySelector('.cdx-shelf'));\n    return st;\n  }"


def apply(p, full=True):
    if 'id="cd-door-1119-css"' in p.s:
        raise SystemExit("%s: 1119's door is already in this page" % p.label)
    meta = json.load(open(os.path.join(DOOR, "shelf.json")))
    i = p.s.find('<script id="cd-door-stage">')
    if i < 0 or p.s.count('<script id="cd-door-stage">') != 1:
        raise SystemExit("%s: the door's stage settings not found once" % p.label)
    j = p.s.index("</script>", i) + len("</script>")
    add = ('\n<style id="cd-door-1119-css">\n/* Carpe Diem\'s door in its own colours, type and top bar, and the shelf of its logo (1119, p_door119.py) */\n'
           + look_css() + "\n" + shelf_css(meta) + "\n</style>\n<script id=\"cd-door-1119-js\">\n" + shelf_js(meta) + "\n</script>\n")
    p.s = p.s[:j] + add + p.s[j:]
    p.rep(OLD_INNER, NEW_INNER)
    p.rep(OLD_APPEND, NEW_APPEND)
    print("    the door in Carpe Diem's own colours, type and top bar; the logo's shelf and its books in 3D, by Day and by Night")
