import numpy as np, sys
S = '/tmp/claude-0/-home-user-Carpe-Diem-Gift/f64f15f9-a17b-5c43-ba45-c59f8db15518/scratchpad/dl_hdri/'
def read_hdr(f):
    b = open(f, 'rb').read(); p = b.index(b'\n\n') + 2; q = b.index(b'\n', p); _, h, _, w = b[p:q].split(); h, w = int(h), int(w); p = q + 1; out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0
            while x < w:
                n = b[p]; p += 1
                if n > 128: out[y, x:x + n - 128, c] = b[p]; p += 1; x += n - 128
                else: out[y, x:x + n, c] = np.frombuffer(b, np.uint8, n, p); p += n; x += n
    return out
for nm, fw in (('radkow', 324.6), ('frans', 200), ('garden', 63), ('golden', 312)):
    a = read_hdr(S + nm + '_4k.hdr'); v = a[..., 1].astype(float) * np.exp2(a[..., 3].astype(float) - 136); i = np.unravel_index(np.argmax(v), v.shape); az = i[1] / a.shape[1] * 360; el = 90 - i[0] / a.shape[0] * 180; r = (az - fw + 180) % 360 - 180
    L = v; el_ = 90 - (np.arange(L.shape[0]) + .5) / L.shape[0] * 180; wgt = np.cos(np.radians(el_))[:, None]; s = L * wgt; sky = s[el_ > 0]; sun = (L > v.max() * 0.02) & (el_[:, None] > 0); print('%s: sun az %.0f el %.0f, %.0f degrees to the %s of the view; sun share of the sky light %.2f (peak %.0f)' % (nm, az, el, abs(r), 'right' if r > 0 else 'left', (s * sun).sum() / sky.sum(), v.max()))
