"""The sound track for a preview film: the Quiet Screen's own harp (its pluckBuf: a string plucked near one end, the higher partials
fading sooner), one soft note at each press of the flower, over silence.   python3 -I harp_wav.py OUT.wav seconds "2.1,5.7" [hz]"""
import sys, wave
import numpy as np

SR = 44100


def pluck(f, T=4.4, pos=0.27, fc=2600.0):
    n = int(SR * T); t = np.arange(n) / SR; y = np.zeros(n); rng = np.random.default_rng(int(f))
    for h in range(1, 13):
        fh = f * h * np.sqrt(1 + 0.00003 * h * h)
        if fh > 7000:
            break
        a = abs(np.sin(h * np.pi * pos)) / h ** 1.3 / np.sqrt(1 + (fh / fc) ** 4)
        if a < 0.003:
            continue
        y += a * np.sin(2 * np.pi * fh * t + rng.random() * 6.2832) * np.exp(-6.9 * (1 + 0.55 * (h - 1)) * t / T)
    at = int(SR * 0.004); y[:at] *= np.arange(at) / at
    return y / (np.max(np.abs(y)) + 1e-9)


if __name__ == "__main__":
    out, secs, spec = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    hz = float(sys.argv[4]) if len(sys.argv) > 4 else 329.63
    n = int(secs * SR); y = np.zeros(n); p = pluck(hz)
    for at in spec.split(","):
        a = int(float(at) * SR); y[a:a + len(p)] += p[:max(0, n - a)]
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.45
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    print("wrote", out)
