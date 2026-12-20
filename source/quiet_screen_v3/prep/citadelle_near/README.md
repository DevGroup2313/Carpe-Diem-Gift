# La Citadelle seen near (in preparation, 20 December 2026)

Patched copies of Ingenium's `quiet_v3/haiti` scripts (Blender 4.5 LTS; Blender 5 renamed the sky and Random Value sockets).
The band from 1.5 km due along the prow's bearing, over a lake at 600 m, the summit about 10 degrees up and left of the words:
pale weathered walls with rows of gun ports and battlements, a clearing of bushes about the fortress, the path kept clear.

    DEM_TILE=<N19W073.hgt> CIT_CLOSE=1 CIT_WL=600 CIT_EYE_DIST=1500 CIT_BAY=500 CIT_FOOT=200 CIT_TOP=15 CIT_HOFF=17 CIT_EYE_BRG=15 \
      python -I place_citadelle_real.py -- <out> 1.0 48 night,lamps,day,sway
    python3 -I export_band.py <out> citadelle <lands_dir> citadelle 15 282,30
