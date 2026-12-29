"""1120 · Carpe Diem's introduction door, refined (29 December 2026).

The owner's words (29 December 2026): "I want the top bar for Carpe Diem's Introduction door to be redesigned. I have made this request
many times before and it keeps on getting ignored, it looks weird next to the new page design and I want it fixed. The books 3D lift and
animation is off and looks and feels fake, there are weird gaps and inconsistencies that give it away, please fix that. The day shape
buttons used to be a lighter blue and not just plain white acyrlics, please fix that as well. I want the introduction door to be more
refined and look more elegant and elevated without looking completly different than the rest of the Carpe Diem app."

What changes on the door:
* The top bar leaves the page: on a wide screen it sits on the door's own frame line at the top right, clear of the greeting (in 1119 it
  covered the greeting's first line on a window of 1,000 by 625). Its keys take one of three forms (BAR), each with its own Day and Night
  look: A, a label set into the frame (small capitals, gilt lozenges between the words); B, a running head threaded on the frame line;
  C, small raised keys of the door's own card. On a narrow screen the keys keep their own row above the shelf, in the same form.
* The shapes of the day, and their More shapes key, are cards of the app's own light blue by Day (SHADE: clear, deeper, or
  faint), and a deep blue slate by Night.
* The books (door120/*.webp, rendered in Cycles from door120/scene/fleur_scene3.py): each book is drawn whole, and the book on the left
  lies in front of its neighbour, as it stands, so a lifted book shows no step cut into its side. Each book has a second picture, lifted,
  which fades in as it rises, so the light and the shadows of its neighbours move on it as they should. Under a lifted book the shelf is
  drawn as it looks with the book raised: its footprint lit, its gleam on the gilt moved, and its shadow on the wall raised; no black
  hole. The lift is about 3 per cent of the shelf, risen in 0.42 s and settled in 0.46 s; pressed, the book sinks to half its lift.
* The browser's tooltip over the shelf is gone (TIP); the shelf keeps its spoken label for screen readers.
Nothing moves by itself; with reduced motion asked for, the books stay where they stand."""
import base64, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DOOR = os.path.join(HERE, "door120")
BAR = os.environ.get("CD_BAR", "A")          # the owner's choice of top bar
SHADE = os.environ.get("CD_SHADE", "clear")    # the owner's choice of light blue for the shape cards
TIP = os.environ.get("CD_TIP", "drop")       # the shelf's tooltip
B = 'html body #cd-door.cdx-full.cdx-full.cdx-full:not(#cdx-a):not(#cdx-b):not(#cdx-c):not(#cdx-d)'
N = 'html body[data-theme="night"] #cd-door.cdx-full.cdx-full.cdx-full:not(#cdx-a):not(#cdx-b):not(#cdx-c):not(#cdx-d)'
WIDE = "@media (min-width: 761px) and (orientation: landscape), (min-width: 1101px)"
SANS = '-apple-system,BlinkMacSystemFont,"SF Pro Text","Helvetica Neue",Arial,sans-serif'


def url(name):
    return "url(data:image/webp;base64," + base64.b64encode(open(os.path.join(DOOR, name), "rb").read()).decode() + ")"


def look_css():
    """1119's look (this pass's own copy), less the previews' seal holder, as 1119 took it out."""
    css = open(os.path.join(DOOR, "door_look.css"), encoding="utf-8").read()
    out, n = re.subn(r"[^{}]*\.cdx-own-seal[^{}]*\{[^{}]*\}", "", css)
    if n != 1:
        raise SystemExit("door_look.css: expected one rule of the previews' seal holder, found %d" % n)
    return out


# The light blues of the shape cards by Day (top, foot, edge), all from the app's own blue #1B6B93; one deep blue slate by Night.
SHADES = {"clear": ("#E9F3FA", "#D6E8F4", ".28"), "deeper": ("#DFEEF8", "#C9E0F0", ".32"), "faint": ("#F2F8FC", "#E2EEF6", ".24")}
NIGHT_SHAPE = ("linear-gradient(180deg,#1E2F3E 0%,#172634 100%)", "rgba(91,174,219,.28)")


def cards_css(shade):
    if shade not in SHADES:
        raise SystemExit("CD_SHADE must be clear, deeper or faint")
    top, foot, edge = SHADES[shade]
    d = ("linear-gradient(180deg,%s 0%%,%s 100%%)" % (top, foot), "rgba(27,107,147,%s)" % edge)
    keys = B + " .cdx-key.cdx-shape, " + B + " .cdx-more"
    return "\n".join([
        B + "{--dx-shape:%s !important;--dx-shape-edge:%s !important}" % d,
        N + "{--dx-shape:%s !important;--dx-shape-edge:%s !important}" % NIGHT_SHAPE,
        keys + "{background:var(--dx-shape) !important;border:1px solid var(--dx-shape-edge) !important}",
        B + " .cdx-key.cdx-shape{--dx-roundel:#FFFFFF !important;--cdx-roundel:#FFFFFF !important}",
        N + " .cdx-key.cdx-shape{--dx-roundel:rgba(255,255,255,.07) !important;--cdx-roundel:rgba(255,255,255,.07) !important}",
    ])


def bar_css(opt):
    k = B + " .cdx-top .cl-icon"
    s = [k + "{position:relative !important;min-width:0 !important;margin:0 !important;line-height:1 !important;"
             "transition:color .2s ease, transform .22s cubic-bezier(.2,.8,.2,1), box-shadow .22s ease, background-color .2s ease !important}",
         k + ":nth-child(n+4){width:23px !important;padding:0 !important;letter-spacing:0 !important;text-transform:none !important;font-size:12px !important}",
         k + " svg{width:11px !important;height:11px !important;stroke:currentColor !important;color:inherit !important}",
         k + ":focus-visible{outline:2px solid var(--dx-accent) !important;outline-offset:2px !important}"]
    if opt == "A":
        s += [B + "{--dx-tab:#F5F5F7 !important;--dx-tab-ink:#4A4F57 !important;--dx-tab-hi:#1B6B93 !important;--dx-tab-dot:rgb(201,162,78) !important;"
                  "--dx-tab-sh:inset 0 1px 0 rgba(255,255,255,.9), 0 4px 12px rgba(16,42,58,.07) !important}",
              N + "{--dx-tab:#121013 !important;--dx-tab-ink:#AEB3BA !important;--dx-tab-hi:#7FC4E8 !important;--dx-tab-dot:rgb(205,174,97) !important;"
                  "--dx-tab-sh:inset 0 1px 0 rgba(255,255,255,.04), 0 4px 14px rgba(0,0,0,.5) !important}",
              B + " .cd-door-cluster{display:flex !important;align-items:center !important;height:25px !important;box-sizing:border-box !important;padding:0 4px 0 6px !important;margin:0 auto !important;"
                  "background:var(--dx-tab) !important;border:1px solid var(--cdx-frame) !important;border-radius:999px !important;box-shadow:var(--dx-tab-sh) !important}",
              k + "{height:21px !important;padding:0 10px !important;background:transparent !important;border:0 !important;border-radius:999px !important;box-shadow:none !important;"
                  "font-family:" + SANS + " !important;font-size:10px !important;font-weight:600 !important;letter-spacing:.15em !important;text-transform:uppercase !important;color:var(--dx-tab-ink) !important}",
              k + " + .cl-icon::before{content:\"\" !important;position:absolute !important;left:-2px !important;top:50% !important;width:4px !important;height:4px !important;margin-top:-2px !important;transform:rotate(45deg) !important;background:var(--dx-tab-dot) !important}",
              k + ":nth-child(4)::before{width:1px !important;height:12px !important;margin-top:-6px !important;left:-1px !important;transform:none !important;background:var(--cdx-frame) !important}",
              k + ":nth-child(5)::before{content:none !important}",
              k + ":nth-child(4){margin-left:4px !important}",
              k + "::after{content:\"\" !important;position:absolute !important;left:10px !important;right:10px !important;bottom:3px !important;height:1px !important;background:var(--dx-tab-dot) !important;transform:scaleX(0) !important;transition:transform .24s ease !important}",
              k + ":nth-child(n+4)::after{content:none !important}",
              k + ":hover{color:var(--dx-tab-hi) !important;transform:translateY(-1px) !important;background:transparent !important}",
              k + ":hover::after{transform:scaleX(1) !important}",
              k + ":active{transform:translateY(.5px) !important}"]
    elif opt == "B":
        s += [B + "{--dx-tab:#F5F5F7 !important;--dx-tab-ink:#1B6B93 !important;--dx-tab-hi:#0F4E6E !important;--dx-tab-dot:rgb(201,162,78) !important}",
              N + "{--dx-tab:#121013 !important;--dx-tab-ink:#6CB9E2 !important;--dx-tab-hi:#A9DAF2 !important;--dx-tab-dot:rgb(205,174,97) !important}",
              B + " .cd-door-cluster{display:flex !important;align-items:center !important;justify-content:center !important;gap:12px !important;height:25px !important;padding:0 !important;margin:0 auto !important;background:transparent !important;border:0 !important;box-shadow:none !important}",
              k + "{height:19px !important;padding:0 7px !important;background:var(--dx-tab) !important;border:0 !important;border-radius:0 !important;box-shadow:none !important;"
                  "font-family:" + SANS + " !important;font-size:10.5px !important;font-weight:700 !important;letter-spacing:.16em !important;text-transform:uppercase !important;color:var(--dx-tab-ink) !important}",
              k + ":nth-child(n+4){height:23px !important;border-radius:999px !important;border:1px solid var(--cdx-frame) !important}",
              k + "::after{content:\"\" !important;position:absolute !important;left:50% !important;bottom:-4px !important;width:4px !important;height:4px !important;margin-left:-2px !important;background:var(--dx-tab-dot) !important;transform:rotate(45deg) scale(0) !important;transition:transform .22s ease !important}",
              k + ":nth-child(n+4)::after{content:none !important}",
              k + ":hover{color:var(--dx-tab-hi) !important;transform:translateY(-1px) !important;background:var(--dx-tab) !important}",
              k + ":hover::after{transform:rotate(45deg) scale(1) !important}",
              k + ":active{transform:translateY(.5px) !important}"]
    elif opt == "C":
        s += [B + "{--dx-tk:linear-gradient(180deg,#FFFFFF 0%,#F6F8FA 100%) !important;--dx-tk-edge:rgba(27,107,147,.24) !important;--dx-tk-ink:#3D4650 !important;--dx-tk-hi:#1B6B93 !important;"
                  "--dx-tk-sh:inset 0 1px 0 rgba(255,255,255,.95), 0 1px 0 rgba(16,42,58,.16), 0 2px 4px rgba(16,42,58,.10) !important;"
                  "--dx-tk-up:inset 0 1px 0 rgba(255,255,255,.95), 0 2px 0 rgba(16,42,58,.14), 0 5px 10px rgba(16,42,58,.14) !important;--dx-tk-down:inset 0 1px 2px rgba(16,42,58,.12) !important}",
              N + "{--dx-tk:linear-gradient(180deg,#262C34 0%,#1D2229 100%) !important;--dx-tk-edge:rgba(91,174,219,.26) !important;--dx-tk-ink:#C9D2DA !important;--dx-tk-hi:#7FC4E8 !important;"
                  "--dx-tk-sh:inset 0 1px 0 rgba(255,255,255,.06), 0 1px 0 rgba(0,0,0,.7), 0 3px 6px rgba(0,0,0,.45) !important;"
                  "--dx-tk-up:inset 0 1px 0 rgba(255,255,255,.08), 0 2px 0 rgba(0,0,0,.7), 0 7px 12px rgba(0,0,0,.5) !important;--dx-tk-down:inset 0 1px 3px rgba(0,0,0,.6) !important}",
              B + " .cd-door-cluster{display:flex !important;align-items:center !important;justify-content:center !important;gap:6px !important;height:25px !important;padding:0 !important;margin:0 auto !important;background:transparent !important;border:0 !important;box-shadow:none !important}",
              k + "{height:22px !important;padding:0 11px !important;background:var(--dx-tk) !important;border:1px solid var(--dx-tk-edge) !important;border-radius:999px !important;box-shadow:var(--dx-tk-sh) !important;"
                  "font-family:" + SANS + " !important;font-size:11px !important;font-weight:500 !important;letter-spacing:.01em !important;color:var(--dx-tk-ink) !important}",
              k + ":nth-child(n+4){width:24px !important}",
              k + ":hover{color:var(--dx-tk-hi) !important;transform:translateY(-1.5px) !important;box-shadow:var(--dx-tk-up) !important;background:var(--dx-tk) !important}",
              k + ":active{transform:translateY(.5px) !important;box-shadow:var(--dx-tk-down) !important}"]
    else:
        raise SystemExit("CD_BAR must be A, B or C")
    # on a wide screen the bar sits on the door's frame line (12 pixels in), centred on it, clear of the greeting
    wide = [B + " .cdx-top{position:fixed !important;top:0 !important;right:44px !important;left:auto !important;bottom:auto !important;height:25px !important;"
                "padding:0 !important;margin:0 !important;z-index:9 !important;display:flex !important;align-items:center !important}",
            B + " .cd-door-cluster{margin:0 !important}"]
    # on a narrow screen the bar keeps its own row above the shelf, in the same form
    narrow = [B + " .cdx-top{justify-content:center !important}"]
    return "\n".join(s) + "\n" + "\n".join(narrow) + "\n" + WIDE + "{\n" + "\n".join(wide) + "\n}"


def shelf_css(meta):
    R = float(meta["raysScale"]); o = (R - 1) / 2 * 100
    s = []
    s.append(B + " .cdx-obj{position:relative !important}")
    s.append("@supports not (aspect-ratio: 1){" + B + " .cdx-obj{height:0 !important;padding-bottom:calc(100% / var(--cdx-ar, 1.1028)) !important}}")
    s.append(B + " .cdx-shelf{position:absolute;left:50%;top:50%;width:106%;height:0;padding-bottom:106%;margin:-58.8% 0 0 -53%;z-index:2}")
    s.append(B + " .cdx-shelf-rays3d{position:absolute;left:-%.2f%%;top:-%.2f%%;width:%.2f%%;height:%.2f%%;background-repeat:no-repeat;background-size:100%% 100%%;"
             "pointer-events:none;-webkit-mask-image:linear-gradient(to bottom,#000 0%%,#000 66%%,transparent 80%%);mask-image:linear-gradient(to bottom,#000 0%%,#000 66%%,transparent 80%%)}"
             % (o, o, R * 100, R * 100))
    s.append(B + " .cdx-shelf-base," + B + " .cdx-shelf-bk," + B + " .cdx-shelf-book," + B + " .cdx-shelf-up{position:absolute;top:0;left:0;width:100%;height:100%;"
             "background-repeat:no-repeat;background-size:100% 100%;pointer-events:none}")
    s.append(B + " .cdx-shelf-bk{display:block;transform:translate(0,0);transition:transform .46s cubic-bezier(.45,0,.25,1)}")
    s.append(B + " .cdx-shelf-bk.is-up{transform:translate(var(--lx),var(--ly));transition:transform .42s cubic-bezier(.2,.75,.25,1)}")
    s.append(B + " .cdx-shelf-bk.is-press{transform:translate(calc(var(--lx) * .5),calc(var(--ly) * .5));transition:transform .16s cubic-bezier(.3,.7,.4,1)}")
    s.append(B + " .cdx-shelf-up{opacity:0;transform:translate(calc(var(--lx) * -1),calc(var(--ly) * -1));transition:opacity .2s cubic-bezier(.4,0,1,1) .26s}")
    s.append(B + " .cdx-shelf-bk.is-up .cdx-shelf-up," + B + " .cdx-shelf-bk.is-press .cdx-shelf-up{opacity:1;transition:opacity .2s cubic-bezier(0,0,.2,1) 0s}")
    s.append(B + " .cdx-shelf-patch{position:absolute;background-repeat:no-repeat;background-size:100% 100%;pointer-events:none;opacity:0;transition:opacity .2s cubic-bezier(.4,0,1,1) .26s}")
    s.append(",".join(B + ' .cdx-shelf[data-up="%d"] .cdx-shelf-patch[data-i="%d"]' % (i, i) for i in range(5)) + "{opacity:1;transition:opacity .22s cubic-bezier(0,0,.2,1) 0s}")
    s.append(B + " .cdx-shelf-hit{position:absolute;display:block;cursor:pointer;z-index:3}")
    s.append("@media (prefers-reduced-motion: reduce){" + B + " .cdx-shelf-bk," + B + " .cdx-shelf-up," + B + " .cdx-shelf-patch{transition:none}}")
    pics = [("rays", ".cdx-shelf-rays3d"), ("base", ".cdx-shelf-base")]
    for i in range(5):
        pics += [("b%d" % i, '.cdx-shelf-book[data-i="%d"]' % i), ("u%d" % i, '.cdx-shelf-up[data-i="%d"]' % i), ("p%d" % i, '.cdx-shelf-patch[data-i="%d"]' % i)]
    for k, cls in pics:
        s.append(B + " " + cls + "{background-image:" + url("day_%s.webp" % k) + "}")
        s.append(N + " " + cls + "{background-image:" + url("night_%s.webp" % k) + "}")
    return "\n".join(s)


def shelf_js(meta):
    pct = lambda v: round(v * 100, 3)
    boxes = json.dumps([[pct(v) for v in b] for b in meta["boxes"]])
    patch = json.dumps([[pct(v) for v in b] for b in meta["patch"]])
    lift = json.dumps([[pct(v) for v in l] for l in meta["lift"]])
    return r"""(function () {
  /* Carpe Diem's door (1120): the shelf of the logo; each book lifted whole under the pointer, the shelf beneath it drawn as it then looks. */
  var W = window, C = W.__cdxStage; if (!C) return;
  C.kind = 'shelf'; C.plate = '';
  C.label = { en: 'Carpe Diem\u2019s fleur-de-lis shelf and its five books. Point at a book to lift it.', fr: 'L\u2019\u00e9tag\u00e8re fleur de lys de Carpe Diem et ses cinq livres. Pointez un livre pour le soulever.' };
  C.cap = { en: 'Carpe Diem\u2019s shelf: point at a book to lift it', fr: 'L\u2019\u00e9tag\u00e8re de Carpe Diem\u00a0: pointez un livre pour le soulever' };
  var BOX = """ + boxes + r""", PATCH = """ + patch + r""", LIFT = """ + lift + r""", TIP = """ + ("true" if TIP == "keep" else "false") + r""";
  function at(b) { return 'left:' + b[0] + '%;top:' + b[1] + '%;width:' + (b[2] - b[0]).toFixed(3) + '%;height:' + (b[3] - b[1]).toFixed(3) + '%'; }
  W.__cdxShelf = function () {
    var h = '<div class="cdx-shelf"><i class="cdx-shelf-rays3d"></i><i class="cdx-shelf-base"></i>', i;
    for (i = 0; i < 5; i++) h += '<i class="cdx-shelf-patch" data-i="' + i + '" style="' + at(PATCH[i]) + '"></i>';
    /* the book on the left stands in front of its neighbour: drawn last */
    for (i = 4; i >= 0; i--) h += '<span class="cdx-shelf-bk" data-i="' + i + '" style="--lx:' + LIFT[i][0] + '%;--ly:' + LIFT[i][1] + '%"><i class="cdx-shelf-book" data-i="' + i + '"></i><i class="cdx-shelf-up" data-i="' + i + '"></i></span>';
    for (i = 0; i < 5; i++) h += '<b class="cdx-shelf-hit" data-i="' + i + '" style="' + at(BOX[i]) + '"></b>';
    return h + '</div>';
  };
  W.__shelfMotion = function (root) {
    if (!root || root.__shelf) return; root.__shelf = true;
    var st = root.parentNode && root.parentNode.parentNode;
    if (!TIP && st && st.removeAttribute) st.removeAttribute('title');   /* no tooltip over the books; the spoken label stays */
    var still = function () { try { return W.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (x) { return false; } };
    var bks = root.querySelectorAll('.cdx-shelf-bk'), hits = root.querySelectorAll('.cdx-shelf-hit');
    function bk(i) { return root.querySelector('.cdx-shelf-bk[data-i="' + i + '"]'); }
    function set(i, cls) {
      for (var k = 0; k < bks.length; k++) { bks[k].classList.remove('is-up'); bks[k].classList.remove('is-press'); }
      if (i >= 0 && cls && !still()) { bk(i).classList.add(cls); root.setAttribute('data-up', String(i)); } else root.removeAttribute('data-up');
    }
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


def apply(p, full=True):
    if 'id="cd-door-1120-css"' in p.s:
        raise SystemExit("%s: 1120's door is already in this page" % p.label)
    meta = json.load(open(os.path.join(DOOR, "shelf.json")))
    a, b = p.block("cd-door-1119-css")
    p.s = (p.s[:a] + '<style id="cd-door-1120-css">\n/* Carpe Diem\'s door in its own colours, type and top bar, and the shelf of its logo (1119, refined in 1120: p_door120.py) */\n'
           + look_css() + "\n" + bar_css(BAR) + "\n" + cards_css(SHADE) + "\n" + shelf_css(meta) + "\n</style>" + p.s[b:])
    a, b = p.block("cd-door-1119-js")
    p.s = p.s[:a] + '<script id="cd-door-1120-js">\n' + shelf_js(meta) + "\n</script>" + p.s[b:]
    if "W.__cdxShelf()" not in p.s or "W.__shelfMotion(st.querySelector('.cdx-shelf'))" not in p.s:
        raise SystemExit("%s: the door's stage does not call the shelf as 1119 left it" % p.label)
    print("    the door refined: top bar %s on the frame, shape cards in %s, the books lifted whole over a shelf drawn as it then looks" % (BAR, SHADE))
