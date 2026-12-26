#!/bin/bash
# build_all.sh POOL.js PAGE_DIR OUT_DIR : the trial page with the four cities.
# POOL.js is the released pool.js of Phaistos 3.85 (Ingenium-Mac-Mini, source/build/phaistos/pool.js); PAGE_DIR the released page with its files.
set -e
H=$(cd "$(dirname "$0")" && pwd); P=$H/../planes; N=$(mktemp -d)
python3 "$H/pool_cities.py" "$1" "$N/pool_new.js"; node --check "$N/pool_new.js"; node --check "$H/city_ui.js"
(cd "$H" && python3 babylon_words.py)
python3 "$H/build_trial.py" "$2" "$3" "$N/pool_new.js" summit="$P/babylon:$H/babylon.json" ridge2="$P/rome:$H/rome.json" sea="$P/pharos:$H/pharos.json" ridge="$P/athens:$H/athens.json"
rm -r "$N"
