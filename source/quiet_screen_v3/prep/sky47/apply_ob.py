"""Quiet Screen 4.7, part three: each place's own thing on the water. Patches the output of apply_wx.py.

python3 -I apply_ob.py IN.html OUT.html

Her words (20 December 2026): "I also don't like the fact every city landscape has the same lantern in the middle of the water,
please switch it up and give each city landscape its own unique object that better fits the theme and visuals of the page".
Each place now has its own thing (PLACEOB), and the panel's Water part begins with "The place's own", chosen unless she chooses
otherwise; the lantern, the lily, the float, the paper boat and nothing stay to choose. The choice is kept under a new name
(obp), so that the place's own thing is what everyone first sees. Every change replaces text that occurs exactly once."""
import sys

src, dst = sys.argv[1:3]
s = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit("apply_ob: %d (not %d) of: %s" % (n, count, old[:120]))
    s = s.replace(old, new)


rep('var OBS={},OBIDS=["lily","float","boat"];',
    '''var OBS={},OBIDS=["lily","float","boat","quffa","glasslamp","bluelotus","marigolds","minoan","lotusfloat","kannot","starorb","leafboat","ship"];
/* 4.7: each place's own thing (and each night's, where no place is chosen): Babylon a round reed boat with a clay lamp;
   Alexandria a bowl of its blue-green glass, lit; Thebes the blue lotus; Tenochtitlan a raft of marigolds; the Minoan town a
   clay bowl painted with an octopus, lit; Angkor a float of banana leaf with a lotus bud and a candle; La Citadelle a painted
   boat with a lantern; Velaris an orb of starlight; the elven valley a willow-leaf boat with a white light; Numenor a little
   white-sailed ship. The panel keeps the lantern, the lily, the float, the paper boat and nothing to choose instead */
var PLACEOB={babylon:"quffa",alexandria:"glasslamp",thebes:"bluelotus",tenochtitlan:"marigolds",minoan:"minoan",angkor:"lotusfloat",
  citadelle:"kannot",city:"starorb",vale:"leafboat",isle:"ship",starlit:"starorb",elven:"leafboat"},OBPICK=["lily","float","boat"];''')

# her choice, kept under its new name; what floats now, from it and the place
rep('''ob:o.ob==="none"||(OBIDS.indexOf(o.ob)>=0&&obHas(o.ob))?o.ob:"lantern"};}''',
    '''ob:o.ob==="none"||(OBIDS.indexOf(o.ob)>=0&&obHas(o.ob))?o.ob:"lantern",
      obp:o.obp==="lantern"||o.obp==="none"||(OBPICK.indexOf(o.obp)>=0&&obHas(o.obp))?o.obp:"place"};}
  /* 4.7: what floats in the middle now: her choice, or the place's own thing (the lantern if its pictures cannot be had) */
  function obNow(){var c=CF.obp||"place";if(c!=="place")return c;var p=placeNow(),w=root?root.getAttribute("data-qsc-world"):"";
    var id=(p&&PLACEOB[p.id])||PLACEOB[w||"starlit"]||"lantern";return id!=="lantern"&&obHas(id)?id:"lantern";}''')
rep('''  function cfgScene(){return {birds:CF.bd,stars:CF.fs,words:CF.wd,clouds:CF.cl,ob:CF.ob,wx:CF.wx};}''',
    '''  function cfgScene(){return {birds:CF.bd,stars:CF.fs,words:CF.wd,clouds:CF.cl,ob:obNow(),wx:CF.wx};}''')
rep('''  function hintFor(){var o=CF.ob,k=o==="lantern"?"hint":o==="none"?"hintNone":"hint"+o.charAt(0).toUpperCase()+o.slice(1);return WORDS[k]||WORDS.hintNone||WORDS.hint;}''',
    '''  function hintFor(){var o=obNow(),k=o==="lantern"?"hint":o==="none"?"hintNone":OBPICK.indexOf(o)>=0?"hint"+o.charAt(0).toUpperCase()+o.slice(1):"hintThing";
    return WORDS[k]||WORDS.hintNone||WORDS.hint;}''')
rep('''(s?WORDS.stay:CF.ob!=="lantern"&&WORDS.breatheNone?WORDS.breatheNone:WORDS.breathe)''',
    '''(s?WORDS.stay:obNow()!=="lantern"&&WORDS.breatheNone?WORDS.breatheNone:WORDS.breathe)''')
rep('''root.setAttribute("data-qsc-ob",CF.ob);''', '''root.setAttribute("data-qsc-ob",obNow());''')
# the panel: the place's own first
rep('''    [["lantern",WORDS.lantern]].concat(OBIDS.filter(obHas).map(function(k){return [k,WORDS[k]||k];})).concat([["none",WORDS.nothing]]).forEach(function(o){
      var b=el("button","qsc-key",{type:"button","data-qsc-ob":o[0],"aria-pressed":CF.ob===o[0]?"true":"false"});
      b.appendChild(el("span","qsc-dot",{"aria-hidden":"true"}));b.appendChild(document.createTextNode(o[1]));
      b.addEventListener("click",function(){cfgSet("ob",o[0]);});og.appendChild(b);});''',
    '''    [["place",WORDS.placeOwn||"The place's own"],["lantern",WORDS.lantern]].concat(OBPICK.filter(obHas).map(function(k){return [k,WORDS[k]||k];})).concat([["none",WORDS.nothing]]).forEach(function(o){
      var b=el("button","qsc-key",{type:"button","data-qsc-ob":o[0],"aria-pressed":(CF.obp||"place")===o[0]?"true":"false"});
      b.appendChild(el("span","qsc-dot",{"aria-hidden":"true"}));b.appendChild(document.createTextNode(o[1]));
      b.addEventListener("click",function(){cfgSet("obp",o[0]);});og.appendChild(b);});''')
rep('''b.setAttribute("aria-pressed",b.getAttribute("data-qsc-ob")===CF.ob?"true":"false");''',
    '''b.setAttribute("aria-pressed",b.getAttribute("data-qsc-ob")===(CF.obp||"place")?"true":"false");''')
# Ingenium's own words (the other apps' come from places.py)
rep('''waterL:"Water",middle:"In the middle",lantern:"Lantern",nothing:"Nothing",''',
    '''waterL:"Water",middle:"In the middle",lantern:"Lantern",nothing:"Nothing",placeOwn:"The place's own",
  hintThing:"Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or what floats on it.",''')
open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst, len(s))
