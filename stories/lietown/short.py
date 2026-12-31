"""The same video cut under a minute, without a new render: weaker lines go, the drop stays whole.
usage: python stories/lietown/short.py -> out/lietown_short.mp4"""
import os
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
import sound  # noqa: E402
from engine.audio import ffmpeg  # noqa: E402

SR, FPS, FAST = sound.SR, 60, 1.14
# pieces of the long version that stay (seconds)
KEEP = [(0, 3.05), (3.23, 6.40), (8.53, 10.30), (10.50, 13.07), (15.16, 17.50), (17.61, 19.30), (19.45, 22.35), (22.46, 25.35), (25.75, 27.00), (28.42, 29.42), (30.53, 31.97), (32.09, 32.95),
        (33.04, 34.10), (34.31, 36.12), (36.25, 37.20), (37.35, 40.10), (40.24, 42.40), (43.75, 45.92), (49.13, 49.85), (50.00, 51.15), (51.47, 52.62), (54.07, 54.85), (56.15, 57.20), (57.31, 59.20),
        (60.29, 63.30), (64.15, 65.45), (66.73, 68.60), (68.75, 71.05), (71.15, 73.02)]


def plan(end):
    """(from, to, speed, starts at) on the new timeline; the last line and the edit keep their speed."""
    out, t = [], 0.0
    for a, b, v in [(a, b, FAST) for a, b in KEEP] + [(73.02, end, 1.0)]:
        out.append((a, b, v, t))
        t += (b - a) / v
    return out, t


def squeeze(x, v):
    if v == 1:
        return x
    p = subprocess.run([ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={v}", "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), stdout=subprocess.PIPE, check=True)
    return np.frombuffer(p.stdout, "<f4").astype(float)


def audio(parts, segs, total):
    dry, voice, marks, drop, end = parts
    n = int(SR * total) + 1
    base, talk = np.zeros(n), np.zeros(n)
    for a, b, v, t in segs:
        for src, dst in ((dry, base), (voice, talk)):
            x = squeeze(src[int(a * SR):int(b * SR)], v).copy()
            i, k = int(t * SR), int(.012 * SR)
            x = x[:min(len(x), int((b - a) / v * SR) + 1, n - i)]
            x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
            dst[i:i + len(x)] += x

    def new(q):
        a, b, v, t = next((s for s in segs if q < s[1]), segs[-1])
        return t + max(0, q - a) / v
    m = {k: (new(v[0]), new(v[1])) for k, v in marks.items() if k not in ("beat",)}
    if not sound.with_songs(base, talk, m, new(drop), total, name="short.wav"):
        raise SystemExit("Put both songs (Numbers, MATADORA) into Downloads and start again")


def main():
    src = next((f for f in (HERE / "out" / "lietown_clean.mp4", HERE / "out" / "lietown.mp4") if f.exists()), None)
    if not src:
        raise SystemExit("First render the video: python stories/lietown/make.py")
    parts = sound.build(parts=True)
    segs, total = plan(parts[4] - .10)
    print("Length: %.1f s" % total)
    audio(parts, segs, total)
    cap = cv.VideoCapture(str(src))
    w, h, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5)
    dst = HERE / "out" / "lietown_short.mp4"
    cmd = [ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-i", str(HERE / "short.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
           "-crf", "18", "-maxrate", "14M", "-bufsize", "28M", "-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(dst)]
    n, at, im, j = int(total * FPS), -1, None, 0
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for f in range(n):
            t = f / FPS
            while j + 1 < len(segs) and t >= segs[j + 1][3] - 1e-6:
                j += 1
            a, b, v, t0 = segs[j]
            want = min(round((a + (t - t0) * v) * fps + .01), int(b * fps) - 1)
            while at < want:
                if want - at > 1:
                    ok = cap.grab()
                else:
                    ok, q = cap.read()
                    im = q if ok else im
                at += 1
                if not ok:
                    break
            pipe.stdin.write(im.tobytes())
            if f % 300 == 0:
                print(f"{f}/{n} frames", flush=True)
        pipe.stdin.close()
        if pipe.wait():
            raise SystemExit("ffmpeg failed")
    print("DONE: %s | %.0f MB" % (dst, dst.stat().st_size / 1e6))
    if os.name == "nt":
        os.startfile(dst)


if __name__ == "__main__":
    main()
