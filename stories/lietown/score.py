"""Original music: a quiet beat under the story and a hard phonk drop. Everything is synthesised here, nobody can claim it."""
from math import pi

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
rng = np.random.default_rng(21)
clock = lambda s: np.arange(int(SR * s)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
osc = lambda t, f: np.sin(2 * pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)
fil = lambda x, f, kind: sosfilt(butter(2, f, fs=SR, btype=kind, output="sos"), x, axis=0)
noise = lambda t: rng.normal(size=len(t))


def put(out, at, s, v=1.0, pan=0.0):
    i = int(SR * at)
    k = min(len(out) - i, len(s))
    if k > 0 and i >= 0:
        out[i:i + k] += v * s[:k, None] * np.array([1 - max(0, pan), 1 + min(0, pan)])


def room(x, d, v, lo=500, hi=7000):
    """Stereo reverb from two decaying noise tails."""
    t = clock(d)
    ir = np.stack([fil(rng.normal(size=len(t)) * np.exp(-t * 6 / d), [lo, hi], "band") for _ in (0, 1)], 1)
    ir /= np.sqrt((ir ** 2).sum(0))
    return x + v * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)


def balance(x, want):
    """Bring the octave balance of the mix to the wanted curve (dB per band)."""
    edge = np.array([20, 60, 120, 250, 500, 1000, 2000, 4000, 8000, 16000.0])
    F = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    P = (np.abs(F) ** 2).sum(1)
    have = np.array([10 * np.log10(P[(f >= a) & (f < b)].sum() / P.sum() + 1e-12) for a, b in zip(edge, edge[1:])])
    g = np.interp(np.log(np.maximum(f, 1)), np.log(np.sqrt(edge[1:] * edge[:-1])), np.clip(np.array(want) - have, -12, 16))
    g[f < 25] -= 24
    return np.fft.irfft(F * 10 ** (g / 20)[:, None], len(x), axis=0)


# ---------------- the drop ----------------
def bell(f, d, bright=1.0):
    """Tuned cowbell pushed into distortion."""
    t = clock(d)
    v = 1 + .004 * np.sin(2 * pi * 6 * t)
    s = np.sign(osc(t, f * v)) + .8 * np.sign(osc(t, f * 1.4983 * v)) + .35 * np.sign(osc(t, f * 2.003))
    s = np.tanh(2.6 * fil(s, [f * .8, min(12000, f * 9)], "band")) * (.75 * np.exp(-t * 9) + .45 * np.exp(-t * 3.2))
    s += bright * .5 * fil(noise(t), 5000, "high") * np.exp(-t * 160)
    return s * np.clip((d - t) / .012, 0, 1)


def b808(f, d, slide=None):
    t = clock(d)
    g = f * (1 + 2.2 * np.exp(-t * 38))
    if slide:
        g = g * np.where(t > d * .6, 1 + (slide / f - 1) * np.clip((t - d * .6) / (d * .25), 0, 1), 1)
    s = osc(t, g)
    s = .55 * np.tanh(3 * s) + .45 * np.tanh(16 * s + .5)                    # clean weight plus a torn top
    return s * np.exp(-t * 1.6) * np.clip((d - t) / .02, 0, 1)


def kick():
    t = clock(.30)
    return np.tanh(4.5 * osc(t, 47 + 260 * np.exp(-t * 42)) * np.exp(-t * 11)) + .5 * fil(noise(t), 3000, "high") * np.exp(-t * 260)


def clap():
    t = clock(.30)
    e = sum(np.where(t >= q, np.exp(-(t - q) * 95), 0) for q in (0, .011, .022)) + 1.1 * np.where(t >= .03, np.exp(-(t - .03) * 17), 0)
    return np.tanh(1.8 * fil(noise(t), [850, 7500], "band") * e)


def hat(d=.045):
    t = clock(d)
    return fil(noise(t), 7200, "high") * np.exp(-t * 5 / d)


def phonk(beats, beat):
    n = int(SR * (beats * beat + 1.2))
    drums, bass, lead, side = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros((n, 2)), np.ones(n)
    # our own hook in F sharp minor, two bars of sixteenths; the second pass answers higher
    hook = [(0, 78), (.5, 78), (.75, 81), (1.5, 80), (2, 78), (2.75, 73), (3.25, 76), (3.5, 78), (4, 78), (4.5, 78), (4.75, 83), (5.5, 81), (6, 80), (6.5, 76), (7, 73), (7.5, 75)]
    answer = [(0, 85), (.5, 85), (.75, 88), (1.5, 87), (2, 85), (2.75, 81), (3.25, 83), (3.5, 85), (4, 81), (4.75, 80), (5.5, 78), (6, 76), (6.5, 78), (7, 80), (7.5, 81)]
    root = [30, 30, 26, 28]                                                 # F# F# D E, one per two beats
    for bar8 in range(0, beats, 8):
        for i, (at, m) in enumerate(answer if bar8 == 8 else hook):
            if bar8 + at < beats - .3:
                a = (bar8 + at) * beat
                put(lead, a, bell(hz(m), .42), .9, .12 * (-1) ** i); put(lead, a, bell(hz(m - 12), .42, 0), .38, -.12 * (-1) ** i)
    for b in range(0, beats, 2):
        r = root[(b // 2) % 4]
        nxt = root[(b // 2 + 1) % 4]
        put(bass, b * beat, b808(hz(r), 1.20 * beat)); put(bass, (b + 1.25) * beat, b808(hz(r), .72 * beat, hz(nxt if nxt != r else r + 3)), .95)
    for b in range(beats):
        for at in ((0, .75) if b % 4 == 3 else (0,) if b % 2 == 0 else (0, .5) if b % 8 == 5 else (0,)):
            put(drums, (b + at) * beat, kick(), 1.0)
            i = int(SR * (b + at) * beat); k = min(n - i, int(SR * .19))
            side[i:i + k] = np.minimum(side[i:i + k], np.linspace(.08, 1, k) ** 1.2)
        if b % 2:
            put(drums, b * beat, clap(), .85)
        for q in range(8 if b % 4 == 3 else 4):
            put(drums, (b + q / (8 if b % 4 == 3 else 4)) * beat, hat(), .30 if q % 2 == 0 else .20, .25 * (-1) ** q)
        put(drums, (b + .5) * beat, hat(.16), .26, .1)
    t = clock(2.2)
    put(drums, 0, fil(noise(t), 2500, "high") * np.exp(-t * 2.2), .55); put(drums, 0, np.tanh(3 * osc(t, 34 + 90 * np.exp(-t * 9))) * np.exp(-t * 2.4), .55)
    lead = room(lead, 1.1, .30)
    x = np.tanh(.95 * drums + (.80 * bass + .62 * lead) * side[:, None])
    x = balance(x, (-8, -4.6, -9.5, -10, -9.5, -9, -12, -15, -19))
    x = np.tanh(1.9 * x / np.percentile(np.abs(x), 99))
    end = int(SR * beats * beat)
    x[end:] *= np.exp(-np.arange(n - end) / SR * 12)[:, None]
    return x


# ---------------- under the story ----------------
def keys(f, d):
    t = clock(d)
    s = osc(t, f) + .30 * osc(t, f * 2) * np.exp(-t * 5) + .16 * osc(t, f * 4.01) * np.exp(-t * 16) + .5 * osc(t, f * .5) * .25
    return s * np.exp(-t * 2.3) * np.clip(t / .006, 0, 1) * np.clip((d - t) / .08, 0, 1)


def story(length, bpm=92):
    beat = 60 / bpm
    n = int(SR * length)
    k, b, d = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros((n, 2))
    chords = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 55, 60, 64), (55, 59, 62, 67)]                   # Am7 Fmaj7 C G
    tune = [(0, 76), (.75, 79), (1.5, 81), (2.5, 79), (3, 76), (3.5, 74)], [(0, 72), (.75, 74), (1.5, 76), (3, 72)], [(0, 76), (.75, 79), (1.5, 84), (2.5, 83), (3, 79)], [(0, 74), (1, 71), (1.5, 74), (2.5, 79)]
    bars = int(length / (4 * beat)) + 1
    swing = lambda q: q + (.055 if (q * 4) % 2 else 0)
    for i in range(bars):
        c, at = chords[i % 4], i * 4
        for q in (0, 1.5, 2.5):
            for j, m in enumerate(c):
                put(k, (at + swing(q)) * beat + .008 * j, keys(hz(m), 1.5 * beat), .24, .25 * (j - 1.5) / 1.5)
        if (i // 4) % 2 or i % 4 == 3:
            for q, m in tune[i % 4]:
                put(k, (at + swing(q)) * beat, keys(hz(m), .9 * beat), .30, .2)
        for q in (0, 1.75, 2.5):
            t = clock(.62 * beat)
            put(b, (at + q) * beat, np.tanh(1.6 * osc(t, hz(c[0] - 24 if c[0] > 52 else c[0] - 12))) * np.exp(-t * 2) * np.clip((t[-1] - t) / .03, 0, 1), .42)
        if i:
            for q in (0, 1.75, 2.5):
                put(d, (at + q) * beat, kick(), .50)
            for q in (1, 3):
                put(d, (at + q) * beat, clap(), .20)
            for q in range(8):
                put(d, (at + swing(q / 2)) * beat, hat(), .08 if q % 2 else .12, .2)
    return balance(room(k, .9, .22) + b + d, (-14, -8, -7, -6.5, -8, -11, -15, -20, -25))
