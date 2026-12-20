"""The sound track for a preview film: what the Quiet Screen plays when the thing is pressed and let go, made the same way as
the page makes it (apply_ob3.py's thud, the screen's own drop and bell), over a faint stir of water, at the film's press times.
    python3 -I thud_wav.py OUT.wav seconds "2.0:450,5.6:160" [bell_hz]"""
import sys, wave
import numpy as np

SR = 44100


def env(n, attack, decay_to, peak):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    d = np.where(t < attack, 1.0, np.exp(np.log(1e-4 / 1.0) * (t - attack) / max(decay_to - attack, 1e-4)))
    return peak * a * d


def glide(f0, f1, dur, n):
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** np.clip(t / dur, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def bandnoise(n, fc, q, rng):
    x = rng.standard_normal(n)
    # a simple two-pole band-pass
    w0 = 2 * np.pi * fc / SR; alpha = np.sin(w0) / (2 * q)
    b0, b2 = alpha, -alpha; a0, a1, a2 = 1 + alpha, -2 * np.cos(w0), 1 - alpha
    y = np.zeros(n); x1 = x2 = y1 = y2 = 0.0
    for i in range(n):
        yi = (b0 * x[i] + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1 = x1, x[i]; y2, y1 = y1, yi; y[i] = yi
    return y / (np.max(np.abs(y)) + 1e-9)


def thud(rng):
    n = int(0.5 * SR)
    s = glide(76, 54, 0.34, n) * env(n, 0.008, 0.44, 0.20)
    s += glide(120, 94, 0.20, n) * env(n, 0.006, 0.26, 0.07)
    s += bandnoise(n, 620, 0.9, rng) * env(n, 0.004, 0.11, 0.06)
    g = np.zeros(n); k = int(0.03 * SR); m = n - k
    g[k:] = glide(260, 130, 0.10, m) * env(m, 0.01, 0.12, 0.022)
    return s + g


def release(rng, bell_hz):
    n = int(1.4 * SR)
    s = np.zeros(n)
    for (f, r, gpk, d) in ((680 + rng.random() * 160, 2.0, 0.020, 0.09), (300 + rng.random() * 60, 1.25, 0.010, 0.07)):
        m = int(d * SR * 1.6)
        s[:m] += glide(f, f * r, d, m) * env(m, 0.003, d, gpk)
    k = int(0.05 * SR); m = n - k
    tt = np.arange(m) / SR
    bell = (np.sin(2 * np.pi * bell_hz * tt) + 0.3 * np.sin(2 * np.pi * bell_hz * 2.76 * tt) * np.exp(-tt * 3)) * env(m, 0.004, 1.3, 0.014)
    s[k:] += bell
    return s


if __name__ == "__main__":
    out, secs, spec = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    bell_hz = float(sys.argv[4]) if len(sys.argv) > 4 else 196.0
    rng = np.random.default_rng(7)
    n = int(secs * SR)
    y = bandnoise(n, 420, 0.5, rng) * 0.0035 + bandnoise(n, 1500, 0.7, rng) * 0.0012
    for item in spec.split(","):
        at, ms = item.split(":"); at = float(at); ms = float(ms)
        a = int(at * SR); th = thud(rng); y[a:a + len(th)] += th[:max(0, n - a)]
        r = int((at + ms / 1000.0) * SR); rl = release(rng, bell_hz); y[r:r + len(rl)] += rl[:max(0, n - r)]
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.6
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2")
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print("wrote", out, len(pcm) / SR, "s")
