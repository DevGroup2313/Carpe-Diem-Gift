#!/usr/bin/env python3
"""apply_moon.py IN.html OUT.html (python3 -I): in the hidden valley of the elves, the crescent moon hangs in the free part of the sky
nearest the snowy peak: over the land, inside the picture, and clear of every line of the words and of the key in the corner, whatever the
screen's size. Where no place is free (a very small screen), it hangs where it hung before. Run after apply_vsky.py."""
import sys
s = open(sys.argv[1], encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('expected %d, found %d: %r' % (n, c, old[:120]))
    s = s.replace(old, new)


rep("  function place(){var tz=TANY;", """  /* the lines of the words as they lie on the screen, and the key in the corner (in the page's points): what the moon keeps clear of */
  function lineBoxes(){var L=[],rr=root.getBoundingClientRect(),w=CFG.words?root.querySelector(".qsc-words"):null,c=root.querySelector(".qsc-open"),n,tw,r;
    function add(q){if(q.width>1&&q.height>1)L.push([q.left-rr.left,q.top-rr.top,q.right-rr.left,q.bottom-rr.top]);}
    try{if(w){tw=document.createTreeWalker(w,4,null,false);r=document.createRange();
        while((n=tw.nextNode()))if(/\\S/.test(n.nodeValue)){r.selectNodeContents(n);[].slice.call(r.getClientRects()).forEach(add);}}
      if(c)add(c.getBoundingClientRect());}catch(e){}return L;}
  /* whether the whole moon (its bearing, its height, its half width) can be seen there: over the land, inside the picture, and at least
     `gap` of its half widths from every line's box */
  function moonFits(ma,me,mr,B,L,gap){var p=project(dirOf(ma,me),B,[0,0,0]),x=(p[0]+1)*0.5*W0,y=(1-p[1])*0.5*H0,R=mr/TANY*H0*0.5,j,dx,dy;
    if(!(p[2]>0)||x<R*1.4||x>W0-R*1.4||y<R*1.25)return false;
    for(j=0;j<L.length;j++){dx=Math.max(L[j][0]-x,0,x-L[j][2]);dy=Math.max(L[j][1]-y,0,y-L[j][3]);if(dx*dx+dy*dy<gap*gap*R*R)return false;}
    for(j=-3;j<=3;j++)if(WD.top(ma+j*mr*0.42)>me-mr*1.35)return false;return true;}
  /* the free place nearest the one asked for (o.p: bearing and height; o.r: the moon's half width; all in radians) */
  function moonAt(o,B){var L=lineBoxes(),best=null,a,e,d,da,de,g;
    for(g=1.9;g>1&&!best;g-=0.4)for(a=-0.44;a<=0.4401;a+=0.0125)for(e=0.05;e<=0.33;e+=0.0075){da=a-o.p[0];de=e-o.p[1];d=da*da+1.6*de*de;
      if((!best||d<best[2])&&moonFits(a,e,o.r,B,L,g))best=[a,e,d];}
    return best;}
  function place(){var tz=TANY;""")
rep("moon=dirOf(best.a,best.e);}TANY=tz;}", """moon=dirOf(best.a,best.e);var MO=H.moonOf&&H.moonOf(),mb=MO?moonAt(MO,B):null;if(mb)moon=dirOf(mb[0],mb[1]);}TANY=tz;}""")
rep("  var VPEAK=[0.166,0.061,1.08],", """  /* the hidden valley: its moon hangs as near the snowy peak as the words allow */
  var VMOON={p:[0.060,0.130],r:0.0165};
  /* the starlit city: its moon on the left, over the domed house, clear of the river of stars */
  var SMOON={p:[-0.330,0.330],r:0.0165,min:0.70};
  var VPEAK=[0.166,0.061,1.08],""")
rep("  skyOf:function(){var p=placeNow();return p&&p.id===\"city\"?(innerWidth>innerHeight*1.15?VPEAK:VPEAKN):null;},", "  skyOf:function(){var p=placeNow();return p&&p.id===\"city\"?(innerWidth>innerHeight*1.15?VPEAK:VPEAKN):null;},\n    moonOf:function(){var p=placeNow();return p&&p.id===\"vale\"?VMOON:null;},")
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('moon ok', len(s))
