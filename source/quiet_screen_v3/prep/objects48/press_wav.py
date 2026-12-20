"""The sound track for a preview film of a press, made as the Quiet Screen makes it: its harp (pluckBuf), its bell (two partials
over the note, the higher fading sooner) and its hall (a stereo reverberation that darkens as it dies away, about four and a half
seconds), at the film's press times, over silence (no noise of any kind under it).
    python3 -I press_wav.py OUT.wav seconds "1.62,4.42" A|B|C"""
import sys, wave
import numpy as np

SR = 44100
CHORD = [659.26, 830.61, 987.77, 1244.51, 1479.98]      # the screen's first chord by day (BELL[0])


def env_exp(n, attack, peak, until):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return peak * a * np.exp(np.log(1e-4) * np.clip(t - attack, 0, None) / max(until - attack, 1e-4))


def pluck(f, T=4.4, pos=0.27, fc=2600.0):
    n = int(SR * T); t = np.arange(n) / SR; y = np.zeros(n); rng = np.random.default_rng(int(f * 10))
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


def bell(f):
    n = int(SR * 4.6); t = np.arange(n) / SR; y = np.zeros(n)
    for (k, a, d) in ((1, 1.0, 4.4), (2.76, 0.11, 1.6), (5.40, 0.03, 0.7)):
        y += np.sin(2 * np.pi * f * k * t) * env_exp(n, 0.014, a, d)
    return y / (np.max(np.abs(y)) + 1e-9)


def bubble():
    n = int(SR * 0.14); t = np.arange(n) / SR
    f = 300 * (520 / 300) ** np.clip(t / 0.07, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.005, 1.0, 0.11)


def hall(sec=4.6, seed=5):
    rng = np.random.default_rng(seed); n = int(SR * sec); out = np.zeros((2, n))
    for c in range(2):
        y = 0.0; d = np.zeros(n); x = rng.random(n) * 2 - 1
        for i in range(n):
            tt = i / SR
            if (i & 127) == 0:
                kk = np.exp(-6.2832 * (7600 * 0.12 ** (tt / sec) + 380) / SR)
            y = (1 - kk) * x[i] + kk * y
            d[i] = y * np.exp(-6.9 * tt / sec) * min(1.0, tt / 0.05)
        out[c] = d / np.sqrt(np.sum(d * d) + 1e-9) * 0.9
    return out


def place(dst, sig, at, gain):
    a = int(at * SR); m = min(len(sig), dst.shape[-1] - a)
    if m > 0:
        dst[..., a:a + m] += gain * sig[:m]


if __name__ == "__main__":
    out, secs, spec, kind = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
    n = int(secs * SR); dry = np.zeros(n)
    for at in (float(x) for x in spec.split(",")):
        if kind == "A":                      # a glissando: four notes of the chord, rising
            for i, f in enumerate((CHORD[0], CHORD[1], CHORD[2], CHORD[4])):
                place(dry, pluck(f / 2), at + i * 0.075, 0.050 * (1 - 0.12 * i))
        elif kind == "B":                    # a glass chime: two notes
            place(dry, bell(CHORD[3] / 2), at, 0.020); place(dry, bell(CHORD[4] / 2), at + 0.11, 0.015)
        else:                                # a little bubble and a soft bell
            place(dry, bubble(), at, 0.018); place(dry, bell(CHORD[1] / 2), at + 0.04, 0.017)
    H = hall()
    L = 1
    while L < n + H.shape[1]:
        L *= 2
    FD = np.fft.rfft(dry, L)
    wet = np.stack([np.fft.irfft(FD * np.fft.rfft(H[c], L), L)[:n] for c in range(2)])
    mix = np.stack([dry * 0.55, dry * 0.55]) + wet * 0.75 * 0.62
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.5
    pcm = (np.clip(mix.T, -1, 1) * 32767).astype("<i2")
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print("wrote", out, kind)
