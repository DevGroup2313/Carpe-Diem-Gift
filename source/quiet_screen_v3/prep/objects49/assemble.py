"""Gathers a flower's pictures from several render folders into one, with one record (python3 -I assemble.py OUT id SRC:keys ...).
keys: day (the flower and its reflection by day), pday (its leaves by day), night, pnight."""
import json, os, shutil, sys

out, oid = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
rec = {}
for spec in sys.argv[3:]:
    src, keys = spec.split(":")
    m = json.load(open(os.path.join(src, oid + ".json")))
    for k in keys.split(","):
        names = {"day": ["day", "day_r"], "night": ["night", "night_r"], "pday": ["pday"], "pnight": ["pnight"]}[k]
        for n in names:
            shutil.copy(os.path.join(src, "%s_%s.png" % (oid, n)), os.path.join(out, "%s_%s.png" % (oid, n)))
            rec[n] = m[n]
        if k in ("night", "day") and "anch" in m:
            rec["anch"] = m["anch"]
        rec["slab"] = m.get("slab", 0.008)
json.dump(rec, open(os.path.join(out, oid + ".json"), "w"), indent=1)
print(oid, sorted(rec))
