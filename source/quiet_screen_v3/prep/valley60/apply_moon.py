#!/usr/bin/env python3
"""apply_moon.py IN.html OUT.html (python3 -I): in the hidden valley of the elves, the crescent moon hangs in the gorge's notch beside the
snowy peak, when it fits there under the words; else over the walls beside the words; else where it hung before. Run after apply_vsky.py."""
import sys
s = open(sys.argv[1], encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('expected %d, found %d: %r' % (n, c, old[:120]))
    s = s.replace(old, new)


rep("  function place(){var tz=TANY;", """  /* whether the whole moon can be seen there: over the land, inside the picture, clear of the words */
  function moonFits(ma,me,B){var p=project(dirOf(ma,me),B,[0,0,0]),ry=0.0165*1.2/TANY,rx=ry/ASP,w=wordsN,j;
    if(p[0]-rx<-0.98||p[0]+rx>0.98||p[1]+ry>0.985)return false;
    if(CFG.words&&p[0]+rx>w[0]&&p[0]-rx<w[2]&&p[1]+ry>w[1]&&p[1]-ry<w[3])return false;
    for(j=-3;j<=3;j++)if(WD.top(ma+j*0.0165*0.4)>me-0.0165*1.25)return false;return true;}
  function place(){var tz=TANY;""")
rep("moon=dirOf(best.a,best.e);}TANY=tz;}", """moon=dirOf(best.a,best.e);var MO=H.moonOf&&H.moonOf();
      if(MO)for(var mi=0;mi<MO.length;mi++)if(moonFits(MO[mi][0],MO[mi][1],B)){moon=dirOf(MO[mi][0],MO[mi][1]);break;}}TANY=tz;}""")
rep("  var VPEAK=[0.305,0.160];", """  /* the hidden valley: the places its moon may hang (bearing and height, radians), the best first */
  var VMOON=[[0.050,0.130],[0.046,0.122],[0.058,0.138],[-0.062,0.132],[0.246,0.243],[-0.252,0.246],[0.262,0.252],[0.030,0.165],[0.0,0.180],[0.0,0.21]];
  var VPEAK=[0.305,0.160];""")
rep("  skyOf:function(){var p=placeNow();return p&&p.id===\"city\"?VPEAK:null;},", "  skyOf:function(){var p=placeNow();return p&&p.id===\"city\"?VPEAK:null;},\n    moonOf:function(){var p=placeNow();return p&&p.id===\"vale\"?VMOON:null;},")
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('moon ok', len(s))
