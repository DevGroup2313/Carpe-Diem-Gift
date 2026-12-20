"""The sound track for a preview film: Vesta's stone meeting the water (Ingenium's r295, Carpe Diem's Vesta), voice for voice, in
its small room (1.2 s), at the film's presses, over silence.    python3 -I stone_wav.py OUT.wav seconds "1.53:hop,4.33:glint,7.13:bloom" """
import sys, wave, math
import numpy as np

SR = 44100
rng = np.random.default_rng(295)
R = rng.random


def biquad(x, kind, fc, q):
    w0 = 2 * math.pi * fc / SR; al = math.sin(w0) / (2 * q); cw = math.cos(w0)
    if kind == "bandpass":
        b = [al, 0.0, -al]; a = [1 + al, -2 * cw, 1 - al]
    else:  # highpass
        b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]; a = [1 + al, -2 * cw, 1 - al]
    b = [v / a[0] for v in b]; a = [1.0, a[1] / a[0], a[2] / a[0]]
    y = np.zeros_like(x); x1 = x2 = y1 = y2 = 0.0
    for i in range(len(x)):
        yi = b[0] * x[i] + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        x2, x1 = x1, x[i]; y2, y1 = y1, yi; y[i] = yi
    return y


def expenv(n, t_peak, peak, t_end):
    t = np.arange(n) / SR
    up = 0.0001 * (peak / 0.0001) ** np.clip(t / max(t_peak, 1e-5), 0, 1)
    down = peak * (0.0001 / peak) ** np.clip((t - t_peak) / max(t_end - t_peak, 1e-5), 0, 1)
    return np.where(t < t_peak, up, down)


class Mix:
    def __init__(self, secs):
        self.y = np.zeros(int(secs * SR))

    def add(self, t0, sig):
        a = int(t0 * SR); m = min(len(sig), len(self.y) - a)
        if a >= 0 and m > 0:
            self.y[a:a + m] += sig[:m]

    def slap(self, t0, amp, fc, dur):
        n = int((dur + 0.02) * SR); x = rng.random(n) * 2 - 1
        self.add(t0, biquad(biquad(x, "bandpass", fc, 0.9), "highpass", 700, 0.707) * expenv(n, 0.002, amp, dur))

    def bub(self, t0, f0, rise, tau, amp):
        n = int((tau * 5.0 + 0.03) * SR); t = np.arange(n) / SR
        f = f0 * rise ** np.clip(t / (tau * 3.2), 0, 1)
        self.add(t0, np.sin(2 * math.pi * np.cumsum(f) / SR) * expenv(n, 0.003, amp, tau * 5.0))

    def drops(self, t0, n, amp):
        for k in range(n):
            tk = t0 + 0.06 + R() * 0.32; f = 900 + R() * 1300
            self.bub(tk, f, 1.35 + R() * 0.3, 0.010 + R() * 0.008, amp * (0.5 + R() * 0.6))
            if R() < 0.5:
                self.slap(tk, amp * 0.25, 3200, 0.012)

    def set_down(self, t0, k):
        self.slap(t0, 0.020 * k, 2400, 0.022); self.bub(t0 + 0.004, 520 + R() * 160, 1.7, 0.020, 0.045 * k)

    def plunk(self, t0, k):
        self.slap(t0, 0.030 * k, 1900, 0.035); self.bub(t0 + 0.006, 240 + R() * 60, 1.9, 0.034, 0.070 * k)
        self.bub(t0 + 0.012, 610 + R() * 120, 1.5, 0.012, 0.020 * k); self.drops(t0, 3, 0.018 * k)

    def skip(self, t0, n):
        dt, a, tk = 0.20, 1.0, t0
        for k in range(n):
            self.slap(tk, 0.022 * a, 2700, 0.016); self.bub(tk + 0.003, 700 + k * 60, 1.5, 0.010, 0.022 * a); tk += dt; dt *= 0.78; a *= 0.78
        self.plunk(tk, 0.55)

    def voice(self, t, name):
        if name == "double":
            self.set_down(t, 1.0); self.set_down(t + 0.30, 0.8)
        elif name == "hop":
            self.set_down(t, 0.45); self.plunk(t + 0.43, 1.0)
        elif name == "swirl":
            for k in range(5):
                self.bub(t + k * 0.16 + R() * 0.04, 380 + k * 45, 1.6, 0.024, 0.024 * (1 - k * 0.12))
        elif name == "glint":
            self.skip(t, 5)
        elif name == "chain":
            for k in range(5):
                self.set_down(t + k * 0.32, 0.9 - k * 0.08)
        elif name == "bloom":
            self.plunk(t, 1.15)
        else:
            self.plunk(t, 0.85)


if __name__ == "__main__":
    out, secs, spec = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    m = Mix(secs)
    for item in spec.split(","):
        at, name = item.split(":"); m.voice(float(at) + 0.01, name)
    dry = m.y; n = len(dry); ni = int(SR * 1.2)
    ir = np.stack([(rng.random(ni) * 2 - 1) * (1 - np.arange(ni) / ni) ** 3.6 * 0.5 for _ in range(2)])
    L = 1
    while L < n + ni:
        L *= 2
    FD = np.fft.rfft(dry, L)
    wet = np.stack([np.fft.irfft(FD * np.fft.rfft(ir[c], L), L)[:n] for c in range(2)])
    mix = np.stack([dry, dry]) + 0.20 * wet
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.55
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix.T, -1, 1) * 32767).astype("<i2").tobytes())
    print("wrote", out)
