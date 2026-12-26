#!/bin/bash
# mk2.sh QS.html LANDS_DIR OUT.html : the trial page, with the places of places50.py (the four simple scenes among them)
S=${QS_WORK}
cd $S/sky_dev && QS=$1 python3 - "$3" "places=$2" <<'PY'
import os, sys
S=os.environ['QS_WORK']
sys.path.insert(0, S+'/simple')
src=open(S+'/sky_dev/make_preview49.py',encoding='utf-8').read().replace('open(os.path.join(HERE, "qs49.html")','open(os.environ["QS"]').replace('import places47 as PL','import places50 as PL')
sys.argv=['make_preview49.py']+sys.argv[1:]
exec(compile(src, S+'/sky_dev/make_preview49.py','exec'), {'__file__': S+'/sky_dev/make_preview49.py','__name__':'__main__'})
PY
