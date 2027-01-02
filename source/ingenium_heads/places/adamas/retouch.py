"""the frozen lake without its dam, its road, its marker pole and a hut: each covered by this same shore; a snowy point brought forward for the
treasury to stand on. Card points."""
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal')
import numpy as np
from clonekit import Cloner
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/adamas/'; K = Cloner(np.load(S + 'plate.npy').astype(np.float32)); q = 2818 / 1127
def c(src, dst, **k): K.clone(tuple(int(v * q) for v in src), tuple(int(v * q) for v in dst), **k)
c((392, 408, 232, 304), (367, 232), rough=4, edge=2, tone=0.9)                                                        # the pole
c((676, 860, 266, 322), (496, 266), rough=8, edge=4); c((690, 880, 266, 324), (338, 265), rough=8, edge=4, flip=True); c((800, 920, 268, 320), (430, 267), rough=8, edge=4)      # the dam: the far shore's snow bank and the feet of its firs
c((118, 216, 236, 288), (-10, 238), rough=12, edge=4); c((120, 230, 240, 290), (62, 240), rough=12, edge=4, flip=True); c((244, 292, 262, 290), (286, 261), rough=8, edge=3)         # the road and the hut
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
K.keep(); s1, d1 = (60, 352, 308, 372), (464, 296); pts = [(464, 322), (486, 310), (530, 305), (590, 303), (650, 306), (694, 312), (722, 320), (738, 328), (722, 337), (700, 345), (660, 353), (610, 360), (560, 364), (500, 362), (464, 352)]
m = Image.new('L', (int((s1[1] - s1[0]) * q), int((s1[3] - s1[2]) * q))); ImageDraw.Draw(m).polygon([((a - d1[0]) * q, (b - d1[1]) * q) for a, b in pts], fill=255); rs = np.random.RandomState(4); w_ = ndi.gaussian_filter(rs.randn(m.size[1], m.size[0]).astype(np.float32), 5); m = np.clip(ndi.gaussian_filter(np.asarray(m, np.float32) / 255, 4) + 0.9 * w_ / w_.std() * 0.16, 0, 1); m = np.clip((m - 0.5) * 3.2 + 0.5, 0, 1)
c(s1, d1, edge=0, rough=0, tone=0.5, mask=m, flip=False, levels=4)                                                     # the snowy point, its edge broken as the shore's own is
o = K.out(); np.save(S + 'plate_r.npy', o.astype(np.float16)); print('retouched', o.shape)
