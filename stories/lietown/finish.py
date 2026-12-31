"""Second pass over the rendered picture: camera hits on the big moments and the phonk edit at the end.
usage: python stories/lietown/finish.py in.mp4 out.mp4"""
import json
import subprocess
import sys
from functools import lru_cache
from math import exp, pi, sin
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from engine.audio import ffmpeg  # noqa: E402

M = json.loads((HERE / "marks.json").read_text())
WORDS = json.loads((HERE / "words.json").read_text())
word = lambda k, w: next(q["s"] for q in WORDS if q["w"].lower().startswith(w) and q["s"] >= M[k][0] - .06)
DROP, BEAT, END = M["drop"][0], M["beat"][0], M["end"][0]
one = M["delicious"][1] + .30
# (time, strength) of a punch; (from, to, strength) of a rumble
HITS = [(word("rule", "grows"), .5), (word("small", "floor"), .5), (word("big", "hundred"), .6), (M["hundred"][1] + .95, .8), (M["rid"][0], .5), (M["tv"][0] + .25, .6), (M["notmy"][1], .5), (M["know"][1] + 1.0, .9), (one, 1.0)]
SHAKES = [(word("big", "hundred"), word("big", "hundred") + 1.1, .35), (M["shaking"][0], M["hundred"][1] + 1.0, .55), (word("shot", "shot"), word("shot", "shot") + 1.3, .5), (M["crack"][0] + .7, M["sorry"][0] - .2, .7), (M["know"][1] + .12, M["know"][1] + 1.0, .5), (M["bitch"][0] + 1.0, DROP, .35)]


@lru_cache(None)
def label(text, size, fill, edge="#120810", w=.12):
    f = ImageFont.truetype(str(HERE.parents[1] / "engine/fonts/Fredoka.ttf"), size)
    f.set_variation_by_name("Bold")
    k = int(size * w)
    b = f.getbbox(text, stroke_width=k)
    im = Image.new("RGBA", (b[2] - b[0] + 4, b[3] - b[1] + 4))
    ImageDraw.Draw(im).text((2 - b[0], 2 - b[1]), text, font=f, fill=fill, stroke_width=k, stroke_fill=edge)
    return np.array(im)[:, :, [2, 1, 0, 3]]


def paste(im, tile, cx, cy, s=1.0, rot=0.0, alpha=1.0):
    h, w = tile.shape[:2]
    A = cv.getRotationMatrix2D((w / 2, h / 2), rot, s)
    A[:, 2] += (cx - w / 2, cy - h / 2)
    t = cv.warpAffine(tile, A, (im.shape[1], im.shape[0]), flags=cv.INTER_LINEAR)
    a = cv.merge([t[:, :, 3]] * 3).astype("f4") * (alpha / 255)
    return (im * (1 - a) + t[:, :, :3] * a).astype("u1")


def warp(im, zoom, dx, dy, rot):
    h, w = im.shape[:2]
    A = cv.getRotationMatrix2D((w / 2, h / 2), rot, zoom)
    A[:, 2] += dx, dy
    return cv.warpAffine(im, A, (w, h), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)


@lru_cache(None)
def lines(w, h, seed):
    """Speed lines running to the centre."""
    r = np.random.default_rng(seed)
    m = np.zeros((h, w), "u1")
    for _ in range(80):
        a, l, q = r.uniform(0, 2 * pi), r.uniform(.52, .85), r.uniform(.004, .014)
        c = np.array([w / 2, h * .46])
        f = lambda ang, d: c + np.array([np.cos(ang) * w * 1.1, np.sin(ang) * h * .8]) * d
        cv.fillPoly(m, [np.array([f(a, l), f(a - q, 1.6), f(a + q, 1.6)], "i4")], int(r.uniform(60, 190)), cv.LINE_AA)
    return cv.merge([m] * 3)


@lru_cache(None)
def vig(w, h):
    y, x = np.mgrid[0:h, 0:w]
    d = ((x / w - .5) ** 2 * 3.0 + (y / h - .47) ** 2 * 2.6)
    return cv.merge([np.clip(255 * (1 - .62 * d), 60, 255).astype("u1")] * 3)


CURVE = np.clip((np.arange(256) / 255 - .5) * 1.45 + .56, 0, 1)


def grade(im, mode):
    g = cv.cvtColor(im, cv.COLOR_BGR2GRAY)
    c = (CURVE * 255).astype("u1")[g]
    x = c / 1.0
    if mode == "red":
        duo = np.stack((x * .26 + 16, x * .20 + 2, x * 1.12 + 16), 2)
        return cv.addWeighted(np.clip(duo, 0, 255).astype("u1"), .58, im, .62, -10)
    if mode == "mono":
        return cv.merge([cv.convertScaleAbs(c, alpha=1.22, beta=-18)] * 3)
    if mode == "violet":
        duo = np.stack((x * 1.0 + 26, x * .22 + 2, x * .74 + 16), 2)
        return cv.addWeighted(np.clip(duo, 0, 255).astype("u1"), .56, im, .62, -10)
    return cv.addWeighted(im, 1.3, cv.GaussianBlur(im, (0, 0), 3), -.3, -8)


MODES = ["hot", "red", "red", "mono", "violet", "red", "mono", "violet", "red", "red"]
AURA = [100, 250, 500, 900, 1500, 2400, 3800, 6000, 9000, 14000, 22000, 35000, 55000, 88000, 140000, 220000, 350000, 500000, 750000, 999999]


def edit(im, t, k):
    h, w = im.shape[:2]
    b = (t - DROP) / BEAT
    i, u = int(b), b - int(b)
    hit = exp(-u * 5.2)
    strong = 1.0 if i % 2 == 0 else .55
    r = np.random.default_rng(k)
    z = 1.04 + .17 * hit * strong + .015 * sin(b * pi)
    sx, sy = r.uniform(-1, 1, 2) * w * .024 * hit * strong
    im = warp(im, z, sx, sy, (3.0 if i % 4 < 2 else -3.0) * hit * strong)
    im = grade(im, MODES[min(i // 2, 9)])
    d = int(w * .020 * hit * strong)
    if d:                                                      # colour channels fly apart on the kick
        im = cv.merge([np.roll(im[:, :, 0], -d, 1), im[:, :, 1], np.roll(im[:, :, 2], d, 1)])
    glow = cv.resize(cv.GaussianBlur(cv.resize(cv.subtract(im, (150, 150, 150, 0)), (w // 4, h // 4), interpolation=cv.INTER_AREA), (0, 0), w / 90), (w, h))
    im = cv.addWeighted(im, 1, glow, 1.1, 0)
    if hit * strong > .12:
        im = cv.addWeighted(im, 1, lines(w, h, i % 5), .55 * hit * strong, 0)
    im = cv.multiply(im, vig(w, h), scale=1 / 255)
    if t - DROP < .12:
        im = cv.addWeighted(im, 1, np.full_like(im, 255), .75 * (1 - (t - DROP) / .12), 0)
    if i >= 2:                                                  # aura counter
        a, c = AURA[min(i - 1, 19)], AURA[min(i, 19)]
        v = int(a + (c - a) * min(1, u * 2.2))
        im = paste(im, label("+%s" % format(v, ","), int(w * .135), "#ffffff" if i % 2 else "#ffe14d"), w / 2, h * .165, 1 + .28 * hit, 2.5 * sin(b * 1.7))
        im = paste(im, label("AURA", int(w * .075), "#ff3b30"), w / 2, h * .165 + w * .125, 1 + .15 * hit, -2)
    left = END - t
    if left < .5:
        im = cv.convertScaleAbs(im, alpha=max(0, left / .5))
    return im


def accents(im, t, k):
    h, w = im.shape[:2]
    p = max([s * exp(-(t - a) * 7) for a, s in HITS if 0 <= t - a < .8] or [0])
    q = max([s for a, b, s in SHAKES if a <= t < b] or [0])
    if p > .02 or q:
        r = np.random.default_rng(k // 1)
        amp = w * (.010 * p + .0045 * q)
        im = warp(im, 1.0 + .05 * p + .012 * min(1, q * 3), *(r.uniform(-1, 1, 2) * amp), r.uniform(-.5, .5) * (p + q * .5))
    u = t - one
    if 0 <= u < .95:
        pop = min(1, u / .10) * (1 + .35 * exp(-u * 9) * sin(u * 30))
        im = paste(im, label("+1 FLOOR", int(w * .15), "#ffe14d"), w / 2, h * .20 - h * .03 * u, max(.05, pop), -4, min(1, (0.95 - u) / .2))
    return im


def main(src, dst):
    cap = cv.VideoCapture(str(src))
    w, h, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5)
    cmd = [ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-i", str(src), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
           "-preset", "medium", "-crf", "16", "-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", "-movflags", "+faststart", str(dst)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        k = 0
        while True:
            ok, im = cap.read()
            if not ok:
                break
            t = k / fps
            q = int(t * 30 + .01)                                 # shakes change 30 times a second at any frame rate
            im = edit(im, t, q) if t >= DROP else accents(im, t, q)
            pipe.stdin.write(im.tobytes())
            k += 1
        pipe.stdin.close()
        if pipe.wait():
            raise SystemExit("ffmpeg failed")
    print(dst, k, "frames")


if __name__ == "__main__":
    main(*sys.argv[1:3])
