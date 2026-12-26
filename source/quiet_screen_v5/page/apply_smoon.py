#!/usr/bin/env python3
"""apply_smoon.py IN.html OUT.html : the starlit city's own moon (SMOON, set by apply_moon.py), whether or not the simple scenes are there."""
import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
s, n = re.subn(r'(moonOf:function\(\)\{var p=placeNow\(\);return )(p&&p\.id==="vale"\?VMOON:)', r'\1p&&p.id==="city"?SMOON:\2', s)
if n != 1: raise SystemExit('the moon\'s line: found %d' % n)
open(sys.argv[2], 'w', encoding='utf-8').write(s)
