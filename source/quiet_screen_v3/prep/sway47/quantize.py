"""quantize.py IN.png OUT.png: a sway map in 32 grey steps (at most 4 of 255 off: unseen in how far a tree bends), smaller"""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("L")).astype(np.int32)
q = (np.round(a / 8.0) * 8).clip(0, 255).astype(np.uint8)
Image.fromarray(q, "L").save(sys.argv[2], optimize=True)
