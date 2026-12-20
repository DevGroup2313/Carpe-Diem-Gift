"""Writes the Quiet Screen 4.6 (the visit) into a copy of quiet_screen.html of version 4.5.
usage: python3 apply_visit.py IN_4.5.html OUT_4.6.html   (visit.css and visit.js beside this script)"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def once(s, old, new, what):
    n = s.count(old)
    if n != 1:
        raise SystemExit("apply_visit: %s: found %d times, not once" % (what, n))
    return s.replace(old, new, 1)


NOTE = """   Version 4.6 (19 December 2026), at her words of 18 December 2026, "The Citadelle is too far away and can barely be seen even
   when I zoom in but I want to actually see it and explore it and navigate and interact with it", and of 19 December, when she
   approved two pictures of La Citadelle, by Day and by Night, and asked for them in every app: a place may be visited (places:
   visit). Beside the place's key, a raised key names the visit (Visit La Citadelle); pressed, the place opens over the whole
   screen (Visit, below): its picture by Day or by Night as the app's look is, following it at once; a drag looks round (and
   drifts on a little when let go); the wheel, a pinch of the trackpad or of two fingers comes closer about the place under
   them (up to four times); a double press comes closer there, or back to the whole view; the keys for further, closer and
   the whole view; About, a card that tells of the place in the app's language (its words scroll, with no bar). The grass and
   the leaves move in the wind and, by Night, the stars twinkle (each picture's motion map); it rests after a while with
   nothing touched, and holds still while motion is held still. Its back key, and Esc (the card first, if it is open), give
   the screen back; once closed, nothing of it is drawn and the graphics chip's memory is given back. While it is open the
   scene under it rests, and the screen's keys behind it are out of reach.
"""

HOOKS = """  /* 4.6: the visit (Visit, above): its key beside the place's, shown when the place shown can be visited; while it is open, the
     screen's own parts behind it are out of reach and its scene rests */
  function paintVisit(){if(!visKey)return;var p=placeNow(),v=p&&p.visit;
    if(!v){if(!visKey.hasAttribute("hidden"))visKey.setAttribute("hidden","");return;}
    if(visKey.hasAttribute("hidden"))visKey.removeAttribute("hidden");
    var t=v.key||p.name||"";if(visKey.textContent!==t)visKey.textContent=t;if(visKey.title!==t)visKey.title=t;}
  function inertOthers(on){if(!root)return;[].forEach.call(root.children,function(n){if(n.classList&&n.classList.contains("qsc-vis"))return;
    if(on){if(!n.hasAttribute("data-qsc-vis-inert")){n.setAttribute("data-qsc-vis-inert",n.getAttribute("aria-hidden")==="true"?"k":"1");n.setAttribute("aria-hidden","true");
        n.setAttribute("inert","");try{n.inert=true;}catch(e){}}}
    else if(n.hasAttribute("data-qsc-vis-inert")){if(n.getAttribute("data-qsc-vis-inert")==="1")n.removeAttribute("aria-hidden");n.removeAttribute("data-qsc-vis-inert");
      n.removeAttribute("inert");try{n.inert=false;}catch(e){}}});}
  function visitOpen(){var p=placeNow();if(!open||!root||!p||!p.visit)return false;
    if(!vis)vis=Visit(root,{words:function(){return WORDS;},night:night,still:still,restAfter:H.restAfter,software:H.software,onClose:visitClosed});
    listShow(false);ctlShow(false);
    if(!vis.open(p))return false;inertOthers(true);try{if(scene&&scene.restNow)scene.restNow();}catch(e){}return true;}
  function visitClosed(){inertOthers(false);if(!open)return;try{if(scene&&scene.wake)scene.wake();}catch(e){}
    try{if(visKey&&!visKey.hasAttribute("hidden"))visKey.focus({preventScroll:true});else home();}catch(e){}}
"""


def apply(s, css, js):
    if "v:3,rev:3" not in s or "breatheNone" not in s or 'id="qsc-ob-data"' not in s:
        raise SystemExit("apply_visit: this is not the Quiet Screen of version 4.5")
    if "function Visit(root,o)" in s:
        raise SystemExit("apply_visit: this Quiet Screen has its visit already")
    s = once(s, "   Light on the device (it must never lag or slow any device): the scene is", NOTE +
             "   Light on the device (it must never lag or slow any device): the scene is", "the place for the note")
    i = s.find("</style>")
    if i < 0 or s.rfind('<style id="qsc-css">', 0, i) != 0:
        raise SystemExit("apply_visit: the screen's styles do not end where expected")
    s = s[:i] + css.rstrip("\n") + "\n" + s[i:]
    s = once(s, "function create(H){H=H||{};", js.rstrip("\n") + "\n\nfunction create(H){H=H||{};", "create()")
    s = once(s, "  var placeBox=null,placeKey=null,placeList=null,listOpen=false,swapT=0;",
             "  var placeBox=null,placeKey=null,placeList=null,listOpen=false,swapT=0,visKey=null,vis=null;", "the places' state")
    s = once(s, "  function paintPlace(){if(!placeBox)return;var P=places(),p=placeNow();",
             "  function paintPlace(){paintVisit();if(!placeBox)return;var P=places(),p=placeNow();", "paintPlace()")
    # the hooks, just before the corner's part (after choose())
    s = once(s, "\n\n  /* ---------- 4.0: the corner key and its panel", "\n" + HOOKS + "\n  /* ---------- 4.0: the corner key and its panel",
             "the place for the visit's hooks")
    s = once(s, "    placeBox.appendChild(placeList);placeBox.appendChild(placeKey);keys.appendChild(placeBox);",
             "    placeBox.appendChild(placeList);placeBox.appendChild(placeKey);keys.appendChild(placeBox);\n"
             "    visKey=el(\"button\",\"qsc-key qsc-visit\",{type:\"button\",id:id+\"-visit\",hidden:\"\"});\n"
             "    visKey.addEventListener(\"click\",function(){visitOpen();});keys.appendChild(visKey);", "build()'s keys")
    s = once(s, '    placeBox=root.querySelector(".qsc-placebox");placeKey=root.querySelector(".qsc-place");placeList=root.querySelector(".qsc-places");',
             '    placeBox=root.querySelector(".qsc-placebox");placeKey=root.querySelector(".qsc-place");placeList=root.querySelector(".qsc-places");'
             'visKey=root.querySelector(".qsc-visit");', "findParts()")
    s = once(s, "\n    paintPlace();\n", "\n    paintPlace();if(vis&&vis.isOpen())vis.dress(placeNow());\n", "dress()")
    s = once(s, "  function home(){try{(back||root).focus({preventScroll:true});}",
             "  function home(){if(vis&&vis.isOpen()){vis.focus();return;}try{(back||root).focus({preventScroll:true});}", "home()")
    s = once(s, "  function onKey(e){if(!open)return;lastIn=Date.now();",
             "  function onKey(e){if(!open)return;lastIn=Date.now();\n"
             "    /* 4.6: the visit, while it is open, has every key (Esc, Tab and the view's own) */\n"
             "    if(vis&&vis.isOpen()){vis.key(e);return;}", "onKey()")
    s = once(s, 'tg.closest("button,a,input,textarea,select,label,.qsc-keys,.qsc-cap,.qsc-placebox,.qsc-corner,.qsc-ctl")',
             'tg.closest("button,a,input,textarea,select,label,.qsc-keys,.qsc-cap,.qsc-placebox,.qsc-corner,.qsc-ctl,.qsc-vis")', "scenePart()")
    s = once(s, "  function close(){if(!open||!root)return;listShow(false);ctlShow(false);",
             "  function close(){if(!open||!root)return;listShow(false);ctlShow(false);if(vis&&vis.isOpen())vis.close(true);inertOthers(false);", "close()")
    s = once(s, "    view:function(){return scene&&scene.nav?scene.nav:null;}};}",
             "    view:function(){return scene&&scene.nav?scene.nav:null;},\n"
             "    /* 4.6: the visit (open it on the place shown, close it, whether open, how it stands, its view; for tests) */\n"
             "    visit:{open:function(){build();return visitOpen();},close:function(){if(vis)vis.close();},isOpen:function(){return !!(vis&&vis.isOpen());},\n"
             "      state:function(){return vis?vis.state():null;},view:function(){return vis?vis.view:null;}}};}", "the screen's own API")
    return s


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src = open(sys.argv[1], encoding="utf-8").read()
    css = open(os.path.join(HERE, "visit.css"), encoding="utf-8").read()
    js = open(os.path.join(HERE, "visit.js"), encoding="utf-8").read()
    out = apply(src, css, js)
    open(sys.argv[2], "w", encoding="utf-8").write(out)
    print("the Quiet Screen 4.6 written: %s (%d bytes, %+d)" % (sys.argv[2], len(out.encode("utf-8")), len(out.encode("utf-8")) - len(src.encode("utf-8"))))
