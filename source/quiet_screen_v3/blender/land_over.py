"""land_over.py NEAR.npz FAR.npz OUT.npz : two renders of the same view laid one over the other, the far one seen wherever the near one leaves the
air open (at an edge, by the share it leaves open). Used for the city of starlight: the town (land_starlight.py) before its peak (land_peak.py).
A far render of another size is brought to the near one's (for trials)."""
import sys
import numpy as np
from scipy.ndimage import distance_transform_edt, zoom


def over(near, far):
    a = {k: v.astype(np.float32) for k, v in near.items()}
    b = {k: v.astype(np.float32) for k, v in far.items() if v.ndim == 2}
    H, W = a['A'].shape
    if b['A'].shape != (H, W):
        q = (H / b['A'].shape[0], W / b['A'].shape[1])
        b = {k: zoom(v, q, order=0 if k == 'D' else 1)[:H, :W] for k, v in b.items()}
    A, B = np.clip(a['A'], 0.0, 1.0), np.clip(b['A'], 0.0, 1.0)
    Da, Db = a['D'].copy(), b['D'].copy()
    for D, C in ((Da, A), (Db, B)):                            # an edge the render of the distances just missed takes its neighbour's
        lost = (D > 59.0) & (C > 0.0)
        if lost.any() and not lost.all():
            i, j = distance_transform_edt(D > 59.0, return_distances=False, return_indices=True)
            D[lost] = D[i, j][lost]
    o = dict(a)
    for k in ('S', 'Mr', 'Mg', 'Mb'):
        o[k] = a[k] + (1.0 - A) * b[k]
    o['A'] = A + (1.0 - A) * B
    o['D'] = np.where((A > 0.5) | (B <= 0.02), Da, Db)
    return o


if __name__ == '__main__':
    o = over(dict(np.load(sys.argv[1])), dict(np.load(sys.argv[2])))
    np.savez(sys.argv[3], **o)
    print('laid over', o['A'].shape, 'covered %.3f' % float((o['A'] > 0.5).mean()))
