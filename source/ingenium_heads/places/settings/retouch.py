"""the garden without its modern things (a shelter and its shed, a house with its masts, markers, a far pylon): each covered by this same
garden's own shrubs, hedges and trees; an evergreen grove stands where the shelter stood, for the marble to be seen against. Card points."""
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal')
import numpy as np
from clonekit import Cloner
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/settings/'; K = Cloner(np.load(S + 'plate63.npy').astype(np.float32)); q = 2818 / 1127
def c(src, dst, **k): K.clone(tuple(int(v * q) for v in src), tuple(int(v * q) for v in dst), **k)
c((376, 410, 174, 216), (433, 174), rough=10, edge=3)                                                     # the pylon: a poplar of the same row
c((628, 784, 226, 308), (470, 230), rough=22, flip=True); c((636, 780, 228, 306), (372, 234), rough=22); c((628, 772, 228, 306), (276, 238), rough=24, flip=True)      # the grove behind the colonnade
c((632, 740, 228, 308), (536, 230), rough=18); c((690, 786, 236, 304), (590, 234), rough=18, flip=True); c((150, 176, 352, 402), (128, 352), rough=6, edge=3); c((804, 832, 388, 470), (779, 388), rough=8, edge=3, bottom=False)                # the heap's side; the markers
K.keep(); c((626, 784, 226, 306), (860, 250), rough=24); c((640, 784, 226, 300), (958, 238), rough=24, flip=True); c((626, 770, 230, 306), (1030, 222), rough=22); c((470, 620, 236, 304), (1000, 272), rough=20); c((470, 600, 244, 304), (900, 290), rough=20, flip=True)   # the house and its masts
K.keep(); c((700, 860, 306, 372), (938, 318), rough=22); c((680, 800, 306, 360), (1040, 312), rough=20, flip=True)                          # its path and pool: the tall flowers before them
o = K.out(); np.save(S + 'plate_r.npy', o.astype(np.float16)); print('retouched', o.shape)
