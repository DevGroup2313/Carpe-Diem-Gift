"""truth.py OUT : the path-traced sand (half run) in violet and natural, graded as the live one is, beside the live pictures .n_0 and .n_1 (glass cut out, two to one)"""
import sys, json, numpy as np
from PIL import Image
V = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/vreal/'; src = open(V + 'look_temple.py').read(); exec(src[src.index('def grade'):src.index('bgc = ')]); EX = 4.3
def ld(f): a = np.load(V + 'nr/wg/' + f).astype(np.float32); al = np.clip(a[..., 3:], 0, 1); return np.clip(grade(np.maximum(a[..., :3], 0) / np.maximum(al, 2e-3), EX=EX), 0, 1), al
M = json.load(open(V + 'nr/wg/meta_states_purple.json')); G = M['glass']; B = json.load(open(V + 'nr/wg/meta_rest.json'))['box']; X = (G[0] - 14, G[1] - 14, G[2] + 14, G[3] + 14)
land = np.asarray(Image.open(V + '.land_day.png').convert('RGB').resize((2254, 940), Image.LANCZOS)).astype(np.float32)[:, 1200:] / 255
def over(bg, c, al, x, y): r = bg[y:y + c.shape[0], x:x + c.shape[1]]; r[:] = c * al + r * (1 - al)
out = []
for sd, liv in (('purple', '.n_0.png'), ('natural', '.n_1.png')):
    bg = np.ones((940, 1314, 3), np.float32) * .5; bg[:, :land.shape[1]] = land; over(bg, *ld('base.npy'), 0, 0); over(bg, *ld('t00.npy'), B[0], B[1]); over(bg, *ld('s04_%s.npy' % sd), G[0], G[1]); out.append((bg[X[1]:X[3], X[0]:X[2]] * 255).astype(np.uint8)); out.append(np.asarray(Image.open(V + liv).convert('RGB'))[X[1]:X[3], X[0]:X[2]])
im = Image.fromarray(np.concatenate(out, 1)); im = im.resize((int(im.size[0] * 1.5), int(im.size[1] * 1.5)), Image.LANCZOS); im.save(V + sys.argv[1], quality=92); print(im.size)
