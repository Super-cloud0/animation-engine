"""Cuts the three recordings into lines, speeds the hero up, adds effects and an original phonk drop.
Writes voice.mp3, words.json and marks.json. usage: python stories/lietown/sound.py"""
import json
import subprocess
import sys
from math import pi
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
import score  # noqa: E402
from engine.audio import ffmpeg  # noqa: E402

SR = 48000
PITCH, TEMPO = 1.11, 1.17                                     # hero: 1.3x faster in total, a little higher = younger
SPEED = PITCH * TEMPO
BPM = 130                                                     # the tempo of MATADORA, so the cuts land on its kicks
BEAT = 60 / BPM
DROP_BEATS = 20
# id, voice, start, end in the recording, pause after it
LINES = [
    ("rule", "ryu", 0.05, 3.66, .42), ("small", "ryu", 3.99, 5.72, .20), ("big", "ryu", 5.82, 7.44, .55), ("hide", "ryu", 7.62, 9.84, .28),
    ("mayor", "ryu", 11.08, 13.07, .40), ("one", "ryu", 13.24, 14.50, .16), ("never", "ryu", 14.76, 16.53, .10), ("laughs", "ryu", 16.75, 19.08, .30),
    ("birthday", "ryu", 19.40, 22.22, .25), ("dadq", "ryu", 22.56, 23.06, .12), ("why", "ryu", 23.50, 24.80, .35),
    ("you", "dad", 0.10, 1.26, .12), ("mother", "dad", 1.60, 3.00, .30),
    ("shaking", "ryu", 25.34, 26.70, .15), ("hundred", "ryu", 26.86, 28.14, 1.15), ("lied", "ryu", 28.34, 29.80, .16), ("ever", "ryu", 30.44, 31.88, .22),
    ("ran", "ryu", 32.16, 33.38, .22), ("room", "ryu", 33.52, 34.52, .12), ("basket", "ryu", 34.62, 35.60, .04), ("note", "ryu", 35.60, 36.40, .22),
    ("rid", "ryu", 36.62, 37.50, .28), ("signed", "ryu", 37.68, 38.88, .35),
    ("walked", "ryu", 39.14, 41.36, .22), ("are", "ryu", 41.60, 42.66, .30), ("boy", "mayor", 0.05, 2.70, .22),
    ("shot", "ryu", 43.00, 45.86, .02), ("tv", "ryu", 45.86, 47.18, .40), ("say", "mayor", 3.28, 5.24, .10), ("give", "mayor", 5.66, 7.50, .30),
    ("mic", "ryu", 47.44, 48.50, .30), ("right", "ryu", 48.74, 49.44, .28), ("notmy", "ryu", 49.54, 50.76, .55),
    ("turned", "ryu", 51.16, 52.52, .06), ("waiting", "ryu", 52.54, 53.80, .50), ("didnt", "ryu", 54.02, 54.86, .22), ("inch", "ryu", 55.00, 56.08, .40),
    ("truth", "ryu", 56.24, 57.42, .22), ("raised", "ryu", 57.66, 59.58, 1.55), ("crack", "ryu", 59.84, 62.16, 2.10),
    ("sorry", "dad", 3.94, 5.08, .12), ("ilied", "dad", 5.68, 6.70, .28), ("know", "ryu", 62.54, 63.44, 1.35),
    ("so", "dad", 7.58, 8.76, .02), ("soup", "dad", 9.08, 9.98, .28), ("delicious", "ryu", 63.74, 64.70, 1.15), ("bitch", "dad", 10.28, 12.42, 0.0),
]
rng = np.random.default_rng(7)
clock = lambda s: np.arange(int(SR * s)) / SR


def load(name, chain="anull"):
    raw = subprocess.check_output([ffmpeg(), "-v", "error", "-i", str(HERE / "voices" / name), "-af", chain, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, "<f4").astype(float)


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], fs=SR, btype="band", output="sos"), x)


def low(x, f):
    return sosfilt(butter(2, f, fs=SR, output="sos"), x)


def high(x, f):
    return sosfilt(butter(2, f, fs=SR, btype="high", output="sos"), x)


noise = lambda t: rng.normal(size=len(t))
osc = lambda t, f: np.sin(2 * pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)


# ---------------- effects ----------------
def pop(v=1.0, f=300):
    t = clock(.22)
    return v * .5 * osc(t, f + 700 * np.exp(-t * 40)) * np.exp(-t * 24) + v * .25 * low(noise(t), 1800) * np.exp(-t * 60)


def boom(v=1.0, d=1.4, f=42):
    t = clock(d)
    return v * np.tanh(2.2 * osc(t, f + 120 * np.exp(-t * 22)) * np.exp(-t * 3.4)) * .62 + v * .5 * low(noise(t), 500) * np.exp(-t * 9)


def whoosh(d=.6, v=1.0, up=True):
    t = clock(d)
    u = t / d
    n = noise(t)
    a, b = band(n, 250, 900), band(n, 1200, 5200)
    m = u if up else 1 - u
    return v * .55 * (a * (1 - m) + b * m * .8) * np.sin(pi * u) ** 1.6


def rumble(d, v=1.0):
    t = clock(d)
    return v * (low(noise(t), 95) * 1.6 + .4 * band(noise(t), 100, 420) * (.6 + .4 * np.sin(t * 60))) * np.clip(t / .15, 0, 1) * np.clip((d - t) / .3, 0, 1)


def riser(d, v=1.0):
    t = clock(d)
    u = t / d
    return v * (.22 * osc(t, 130 * 2 ** (u * 2.6)) + .16 * osc(t, 196 * 2 ** (u * 2.6)) + .35 * band(noise(t), 500, 6000) * u) * u ** 1.4


def ding(f=1320, v=1.0, d=.9):
    t = clock(d)
    return v * .2 * (osc(t, f) + .5 * osc(t, f * 2.76) + .25 * osc(t, f * 5.4)) * np.exp(-t * 5)


def step(v=1.0):
    t = clock(.09)
    return v * .5 * (low(noise(t), 700) * np.exp(-t * 60) + .4 * osc(t, 110) * np.exp(-t * 50))


def laugh(d, v=1.0):
    """A small cartoon crowd going ha-ha-ha."""
    out = np.zeros(int(SR * d))
    for _ in range(11):
        f0, at, n = rng.uniform(150, 420), rng.uniform(0, .3), int(rng.integers(5, 10))
        for j in range(n):
            t = clock(.12)
            f = f0 * (1.15 - .05 * j) * (1 + .1 * np.exp(-t * 30))
            s = np.sign(osc(t, f)) * .3 + osc(t, f)
            s = band(s, 600, 1500) + .5 * band(s, 250, 700) + .12 * band(noise(t), 1500, 4000)
            i = int(SR * (at + j * rng.uniform(.15, .19)))
            s = s * np.sin(pi * t / .12) ** .7
            k = min(len(out) - i, len(s))
            if k > 0:
                out[i:i + k] += s[:k] * rng.uniform(.4, 1)
    return v * .16 * out


def gasp(v=1.0):
    t = clock(.5)
    n = noise(t)
    return v * .3 * (band(n, 700, 1600) + band(n, 2200, 3600) * .6) * np.sin(pi * np.clip(t / .5, 0, 1)) ** .6 * (t / .5)


def heart(v=1.0):
    t = clock(.5)
    f = lambda t: osc(t, 48 + 30 * np.exp(-t * 30)) * np.exp(-t * 12)
    s = f(t)
    k = int(SR * .19)
    s[k:] += .7 * f(t)[:-k]
    return v * .8 * s


def crash(d, v=1.0):
    t = clock(d)
    s = low(noise(t), 260) * 1.7 * np.exp(-t * 1.0)
    for _ in range(int(26 * d)):
        i = int(rng.uniform(0, d * .85) * SR)
        q = clock(.16)
        h = band(noise(q), rng.uniform(200, 900), rng.uniform(1500, 6000)) * np.exp(-q * rng.uniform(18, 45)) * rng.uniform(.2, .9)
        k = min(len(s) - i, len(h))
        s[i:i + k] += h[:k]
    return v * .55 * s * np.clip((d - t) / .5, 0, 1)


# ---------------- original phonk: distorted bass, cowbell, claps ----------------
def cowbell(f, d=.26):
    t = clock(d)
    s = np.sign(osc(t, f)) + np.sign(osc(t, f * 1.504))
    return band(s, f * .9, min(f * 6, 9000)) * (np.exp(-t * 11) + .35 * np.exp(-t * 3.5)) * .30


def phonk(beats):
    n = int(SR * (beats * BEAT + 1.0))
    out, side = np.zeros(n), np.ones(n)

    def put(at, s, v=1.0):
        i = int(SR * at * BEAT)
        k = min(n - i, len(s))
        if k > 0:
            out[i:i + k] += v * s[:k]

    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    root = [40, 40, 43, 38, 40, 40, 36, 38]                    # E G D C under an E minor riff of our own
    riff = [(0, 76), (.75, 76), (1.5, 79), (2, 74), (2.75, 76), (3.5, 71), (4, 76), (4.75, 79), (5.5, 81), (6, 79), (6.5, 74), (7, 71), (7.5, 74)]
    for bar in range(0, beats, 8):
        for at, m in riff:
            if bar + at < beats:
                put(bar + at, cowbell(hz(m)), .85)
                put(bar + at, cowbell(hz(m - 12)), .4)
    bass = np.zeros(n)
    for b in range(0, beats, 2):
        f = hz(root[(b // 2) % 8] - 7)
        for at, d in ((0, 1.1), (1.25, .7)):
            t = clock(d * BEAT * 1.02)
            s = np.tanh(5.5 * osc(t, f * (1 + 1.3 * np.exp(-t * 32)))) * np.clip((t[-1] - t) / .03, 0, 1)
            i = int(SR * (b + at) * BEAT)
            k = min(n - i, len(s))
            if k > 0:
                bass[i:i + k] += s[:k]
    for b in range(beats):
        t = clock(.32)
        kick = np.tanh(3.5 * osc(t, 46 + 190 * np.exp(-t * 34)) * np.exp(-t * 9))
        for at in ((0,) if b % 4 else (0, .75)):
            put(b + at, kick, .95)
            i = int(SR * (b + at) * BEAT)
            k = min(n - i, int(SR * .16))
            if k > 0:
                side[i:i + k] *= np.linspace(.15, 1, k)
        if b % 2:
            t = clock(.24)
            c = band(noise(t), 900, 5200) * (np.exp(-t * 20) + .8 * (np.abs((t * 1000) % 11 - 3) < 2) * np.exp(-t * 70))
            put(b, c, .5)
        for h in ((0, .25, .5, .75) if b % 4 != 3 else (0, .125, .25, .375, .5, .625, .75, .875)):
            t = clock(.05)
            put(b + h, high(noise(t), 7500) * np.exp(-t * 85), .17)
    out += low(bass, 1500) * .62
    out = np.tanh(1.5 * out * (.35 + .65 * side)) * .85
    end = int(SR * beats * BEAT)
    out[end:] *= np.exp(-np.arange(n - end) / SR * 14)
    return out


def find(word):
    """The two songs are not in the repository: put them in stories/lietown/music or leave them in Downloads."""
    home = Path.home()
    for d in (HERE / "music", home / "Downloads", home / "Загрузки", home / "Desktop", home / "Music", home / "OneDrive" / "Desktop"):
        if d.is_dir():
            for f in sorted(d.glob("*.mp3")):
                if word in f.name.lower():
                    return f


def song(path, start, length):
    raw = subprocess.check_output([ffmpeg(), "-v", "error", "-ss", str(start), "-i", str(path), "-t", str(length), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, "<f4").astype(float).reshape(-1, 2)


def with_songs(base, voice, marks, drop, end, own=False, name=None):
    """Numbers under the story, MATADORA from its loudest point on dad's last word. Writes songs.wav; False if a song is missing."""
    story, edit = (None, None) if own else (find("numbers"), find("matadora"))
    dst = HERE / (name or ("own.wav" if own else "songs.wav"))
    dst.unlink(missing_ok=True)
    if not own and not (story and edit):
        return False
    n = len(base)
    T = np.arange(n) / SR
    out = np.repeat(base[:, None], 2, 1)
    k = int(.30 * SR)
    talk = np.clip(fftconvolve((np.abs(voice) > .012).astype(float), np.ones(k) / k, "same") * 1.4, 0, 1)
    x = score.story(end) if own else song(story, 22.0, end)[:n]
    x = x / np.sqrt((x ** 2).mean()) * .080
    g = np.interp(T, *zip((0, .75), (marks["notmy"][0] - .1, .9), (marks["notmy"][1] + .1, .0), (marks["truth"][0], .0), (marks["truth"][1] + .6, 1.0), (marks["raised"][1], 1.1), (marks["crack"][0] + 1.0, .6),
                          (marks["sorry"][0], .8), (marks["delicious"][1], .9), (marks["delicious"][1] + .25, 0), (end, 0)))
    out[:len(x)] += x * (g * (1 - .45 * talk))[:len(x), None]
    pre, hit = 1.92, 44.36                                                # the song goes silent for two seconds, then everything lands at 44.36 s
    if own:
        y = score.phonk(DROP_BEATS, BEAT)[:int(SR * (end - drop))]
        y = np.concatenate((np.zeros((int(SR * pre), 2)), y))
    else:
        y = song(edit, hit - pre, pre + end - drop)
    y = y / np.sqrt((y[int(SR * pre):] ** 2).mean()) * .30
    a = int(SR * (drop - pre))
    y = y[:n - a]
    u = np.arange(len(y)) / SR - pre
    y *= (np.where(u < 0, .9, 1.0) * np.clip((end - drop - u) / .45, 0, 1))[:, None]
    out[a:a + len(y)] += y
    out = np.tanh(out * 1.25) * .82
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-13:TP=-1.5:LRA=11", "-ar", str(SR), str(dst)], input=out.astype("<f4").tobytes(), check=True)
    print("our own music is ready" if own else "songs: %s + %s" % (ascii(story.name), ascii(edit.name)))
    return True


def build(songs_only=False, parts=False):
    print("Mixing the sound, up to a minute...", flush=True)
    raw = json.loads((HERE / "voices" / "words_raw.json").read_text())
    fix = {"eighteenth": "18th", "i": "I", "i'm": "I'm", "i'll": "I'll"}
    src = {"ryu": load("ryu.mp3", f"aresample={SR},asetrate={round(SR * PITCH)},aresample={SR},atempo={TEMPO}"),
           "dad": load("dad.mp3", "bass=g=3:f=140"), "mayor": load("mayor.mp3")}
    for k in src:
        e = np.sqrt(fftconvolve(src[k] ** 2, np.ones(4800) / 4800, "same"))
        src[k] = src[k] * .115 / np.percentile(e[e > .01], 75)
    t, marks, words, clips = .10, {}, [], []
    for ident, who, a, b, pause in LINES:
        sp = SPEED if who == "ryu" else 1.0
        x = src[who][int(a / sp * SR):int(b / sp * SR)].copy()
        k = int(.012 * SR)
        x[:k] *= np.linspace(0, 1, k)
        x[-k:] *= np.linspace(1, 0, k)
        e = np.sqrt(fftconvolve(x ** 2, np.ones(2400) / 2400, "same"))
        loud = np.sqrt((e[e > .25 * e.max()] ** 2).mean())
        x *= {"bitch": .155, "rid": .145, "notmy": .15}.get(ident, .135) / loud          # every line equally loud
        x = np.tanh(x * 1.5) / 1.5 * 1.12                                       # tame the peaks
        clips.append((t, x))
        marks[ident] = (round(t, 3), round(t + len(x) / SR, 3))
        for w, s, e in raw[who]:
            w = w.split("(")[0]
            if a - .12 <= s < b - .05:
                at = lambda q: round(t + max(0, q - a) / sp, 3)
                words.append(dict(w=fix.get(w, w), s=at(s), e=min(at(e), round(t + len(x) / SR, 3)), spk=who))
        t += len(x) / SR + pause
    words.sort(key=lambda w: w["s"])
    for a, b in zip(words, words[1:]):
        a["e"] = max(a["s"], min(a["e"], b["s"]))
    drop = marks["bitch"][1] + .04
    end = drop + DROP_BEATS * BEAT + .55
    marks["drop"], marks["end"], marks["beat"] = (round(drop, 3),) * 2, (round(end, 3),) * 2, (BEAT,) * 2
    out = np.zeros(int(SR * end) + 1)

    def put(at, s, v=1.0):
        i = int(SR * at)
        s = s[max(0, -i):]
        i = max(i, 0)
        k = min(len(out) - i, len(s))
        if k > 0:
            out[i:i + k] += v * s[:k]

    M = lambda k, e=0: marks[k][e]
    W = lambda k, word: next(w["s"] for w in words if w["w"].lower().startswith(word) and w["s"] >= M(k) - .05)
    # effects, tied to the words
    put(W("rule", "grows"), pop(1.2, 260)); put(W("rule", "grows"), boom(.5, .7))
    put(W("small", "floor"), pop(1.2, 340)); put(W("small", "floor"), boom(.45, .6))
    g = W("big", "hundred"); put(g - .1, riser(1.1, .8)); put(g, rumble(1.25, .55))
    for i in range(16):
        put(g + .06 * i, pop(.42, 240 + 30 * i))
    put(M("hide") + .9, ding(1568, .7)); put(M("mayor") - .15, whoosh(.7, .7)); put(M("mayor") + .9, boom(.7))
    put(M("one") - .05, ding(988, .5)); put(M("laughs") + .35, laugh(1.6, 1.3)); put(M("birthday") - .1, ding(1318, .55)); put(M("birthday") + .1, ding(1760, .35))
    put(M("mother", 1) + .02, heart(.9))
    put(M("shaking") - .05, rumble(M("hundred", 1) - M("shaking") + 1.3, .9)); put(M("hundred") + .25, riser(1.1, .8))
    for i in range(24):
        put(M("hundred") + .30 + .062 * i, pop(.5, 220 + 24 * i))
    put(M("hundred", 1) + .95, boom(1.0)); put(M("lied") - .05, heart(.8)); put(M("ever", 1) - .45, heart(.8))
    for i in range(6):
        put(M("ran") + .02 + .17 * i, step(.8))
    put(M("room") - .12, whoosh(.35, .5)); put(M("room"), boom(.4, .8, 60)); put(M("rid") - .02, boom(1.1, 1.6)); put(M("signed") + .55, boom(.8, 1.2, 50))
    for i in range(7):
        put(M("walked") + .04 + .27 * i, step(.7))
    put(M("are") - .1, whoosh(.4, .6)); put(M("are", 1), gasp(1.1)); put(M("boy", 1) - .12, riser(.5, .5))
    g = W("shot", "shot"); put(g - .1, rumble(1.9, .9))
    for i in range(20):
        put(g + .055 * i, pop(.45, 230 + 26 * i))
    put(M("tv") + .25, boom(.9)); put(M("tv", 1) - .2, gasp(1.0)); put(M("say") - .12, whoosh(.35, .4, False)); put(M("mic") - .02, pop(.6, 180))
    put(M("notmy", 1) + .02, boom(1.0, 1.8)); put(M("turned") + .1, whoosh(.5, .5)); put(M("waiting") + .3, heart(.9)); put(M("waiting", 1), heart(1.0)); put(M("inch", 1), heart(1.0))
    put(M("truth") + .42, ding(784, .7, 1.6)); put(M("raised") + .5, ding(1175, .6, 1.8)); put(M("raised", 1) + .05, boom(.9, 2.0, 38))
    put(M("crack") + .75, crash(.7, .6)); put(M("crack", 1) - .1, crash(2.6, 1.3)); put(M("crack", 1) + .1, rumble(2.2, 1.0)); put(M("crack", 1) + .9, boom(1.2, 2.0, 36))
    g = M("know", 1) + .12; put(g, whoosh(.95, .8, False))
    for i in range(18):
        put(g + .045 * i, pop(.4, 700 - 26 * i))
    put(g + .88, boom(1.0)); put(M("soup") - .1, ding(1046, .4)); put(M("delicious", 1) + .30, pop(1.4, 250)); put(M("delicious", 1) + .30, boom(1.1, 1.0)); put(M("bitch") - .02, riser(M("bitch", 1) - M("bitch"), .55))
    voice = np.zeros_like(out)
    for at, x in clips:
        i = int(SR * at)
        voice[i:i + len(x)] += x
    k = int(.12 * SR)
    duck = fftconvolve((np.abs(voice) > .012).astype(float), np.ones(k) / k, "same")
    out = np.tanh(out * .52 * 1.4) / 1.4 * (1 - .50 * np.clip(duck * 1.5, 0, 1)) + voice
    ph = phonk(DROP_BEATS)
    for i in (2, 4, 6, 8, 10, 12, 14, 16):
        put(drop + i * BEAT - .16, whoosh(.24, .5), .5)
    dry = out.copy()
    if parts:
        return dry, voice, marks, drop, end
    put(drop, boom(1.2, 1.6, 40), .5); put(drop, ph, .36)
    if not with_songs(dry, voice, marks, drop, end):
        print("songs not found (numbers / matadora mp3): only the clean version will be made")
    with_songs(dry, voice, marks, drop, end, own=True)
    if songs_only:
        return marks
    out = np.tanh(out * 1.6) * .82
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "256k", str(HERE / "voice.mp3")], input=out.astype("<f4").tobytes(), check=True)
    (HERE / "words.json").write_text(json.dumps(words, indent=0))
    (HERE / "marks.json").write_text(json.dumps(marks, indent=0))
    print("length %.2f s, drop at %.2f s" % (end, drop))
    return marks


if __name__ == "__main__":
    q = "songs" in sys.argv
    for k, v in build(q).items():
        q or print(k, *v)
