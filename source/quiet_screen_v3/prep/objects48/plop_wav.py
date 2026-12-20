"""The sound track for a preview film: only what the Quiet Screen plays when the thing is pressed (apply_ob3.py's plop: two small
bubbles and the water's low give), at the film's press times, over silence (her words, 20 December 2026: "I hate the white
noise in the background").    python3 -I plop_wav.py OUT.wav seconds "2.0,5.6" """
import sys, wave
import numpy as np

SR = 44100


def env(n, attack, decay_to, peak):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    d = np.where(t < attack, 1.0, np.exp(np.log(1e-4) * (t - attack) / max(decay_to - attack, 1e-4)))
    return peak * a * d


def glide(f0, f1, dur, n):
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** np.clip(t / dur, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def plop(rng):
    n = int(0.3 * SR); y = np.zeros(n)
    for (f, r, g, d, dl) in ((330 + rng.random() * 40, 2.0, 0.045, 0.075, 0.0), (520 + rng.random() * 60, 1.7, 0.018, 0.05, 0.04),
                             (240 + rng.random() * 20, 1.5, 0.016, 0.06, 0.075)):
        k = int(dl * SR); m = n - k
        y[k:] += glide(f, f * r, d, m) * env(m, 0.004, d * 1.6, g)
    y += glide(118, 82, 0.08, n) * env(n, 0.006, 0.10, 0.024)
    return y


if __name__ == "__main__":
    out, secs, spec = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    rng = np.random.default_rng(3)
    n = int(secs * SR); y = np.zeros(n)
    for at in spec.split(","):
        a = int(float(at) * SR); p = plop(rng); y[a:a + len(p)] += p[:max(0, n - a)]
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.5
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    print("wrote", out)
