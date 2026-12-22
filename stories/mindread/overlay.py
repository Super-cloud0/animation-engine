"""Draw thought bubbles / labels over a rendered video, anchored to projected head positions.
usage: python overlay.py in.mp4 out.mp4 start_time  (start_time = scene time of first frame)"""
import sys, math, subprocess, importlib.util
try:
    import imageio_ffmpeg as _iff
    _FF = _iff.get_ffmpeg_exe()
except Exception:
    _FF = "ffmpeg"
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '.')
from engine.camera import project
import engine.camera as _cam

import os as _os
_scn = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'scene.py')
spec = importlib.util.spec_from_file_location('sc', _scn); sc = importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)
scene = sc.scene
FONT = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), 'engine', 'fonts', 'Fredoka.ttf')

def head_world(name, t):
    return getattr(sc, 'head_pos')(name, t)

def to_screen(p, t, Wd, Hd):
    f = round(t * scene.fps); shot = scene.shot(f)
    eye, basis, lens, vp, focus = project(shot.spline(t))
    c = vp @ np.array([*p, 1.0])
    if c[3] <= 0: return None
    x, y = c[0] / c[3], c[1] / c[3]
    return ((x * 0.5 + 0.5) * Wd, (0.5 - y * 0.5) * Hd)

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def bubble(d, cx, cy, r, a, s):
    # cloud: overlapping circles, tail of two small circles toward (cx, cy+r*1.6)
    k = s * ease(a)
    if k <= 0.01: return False
    for dx, dy, rr in [(-0.55, 0.05, .6), (0, -0.25, .7), (0.55, 0.0, .62), (-0.25, 0.3, .55), (0.3, 0.3, .55)]:
        R = r * rr * k
        d.ellipse([cx + dx * r * k - R - 4, cy + dy * r * k - R - 4, cx + dx * r * k + R + 4, cy + dy * r * k + R + 4], fill=(28, 21, 48, 255))
    for dx, dy, rr in [(-0.55, 0.05, .6), (0, -0.25, .7), (0.55, 0.0, .62), (-0.25, 0.3, .55), (0.3, 0.3, .55)]:
        R = r * rr * k
        d.ellipse([cx + dx * r * k - R, cy + dy * r * k - R, cx + dx * r * k + R, cy + dy * r * k + R], fill=(255, 255, 255, 255))
    for j, (oy, rr) in enumerate([(1.0, .14), (1.3, .08)]):
        R = r * rr * k; x0 = cx - r * 0.35 * k - j * r * .12; y0 = cy + r * oy * k
        d.ellipse([x0 - R - 3, y0 - R - 3, x0 + R + 3, y0 + R + 3], fill=(28, 21, 48, 255)); d.ellipse([x0 - R, y0 - R, x0 + R, y0 + R], fill=(255, 255, 255, 255))
    return True

def pizza(d, x, y, s, rot=0):
    pts = [(0, -1), (-.62, .75), (.62, .75)]
    c, sn = math.cos(rot), math.sin(rot)
    P = [(x + s * (px * c - py * sn), y + s * (px * sn + py * c)) for px, py in pts]
    d.polygon(P, fill=(255, 196, 64), outline=(28, 21, 48), width=max(2, int(s * .09)))
    crust = [P[1], P[2]]; d.line(crust, fill=(196, 120, 40), width=max(3, int(s * .22)))
    for px, py in [(0, -.15), (-.22, .35), (.25, .38)]:
        d.ellipse([x + s * (px * c - py * sn) - s * .13, y + s * (px * sn + py * c) - s * .13, x + s * (px * c - py * sn) + s * .13, y + s * (px * sn + py * c) + s * .13], fill=(214, 60, 52))

def heart(d, x, y, s, col=(255, 79, 154)):
    d.ellipse([x - s, y - s * .7, x, y + s * .3], fill=col); d.ellipse([x, y - s * .7, x + s, y + s * .3], fill=col)
    d.polygon([(x - s * .98, y - s * .1), (x + s * .98, y - s * .1), (x, y + s * 1.05)], fill=col)

def text(d, x, y, s, t, col=(28, 21, 48)):
    f = ImageFont.truetype(FONT, int(s)); w = d.textlength(t, font=f); d.text((x - w / 2, y - s * .6), t, font=f, fill=col)

def label(d, x, y, s, t, bg=(255, 79, 154), fg=(255, 255, 255), a=1):
    if a <= 0.01: return
    f = ImageFont.truetype(FONT, int(s)); f.set_variation_by_name("Bold"); w = d.textlength(t, font=f)
    d.rounded_rectangle([x - w / 2 - s * .5, y - s * .75, x + w / 2 + s * .5, y + s * .75], radius=int(s * .5), fill=(*bg, int(255 * a)))
    d.text((x - w / 2, y - s * .62), t, font=f, fill=(*fg, int(255 * a)))

def think(d, sp, Wd, Hd, u, msg, a, side):
    """Cloud with text up and to the side of the head, small puffs leading to it."""
    k = ease(a)
    if k <= 0.02: return
    f = ImageFont.truetype(FONT, int(25 * u)); f.set_variation_by_name('Bold')
    w = d.textlength(msg, font=f) / 2 + 26 * u; h = 30 * u
    cx = min(max(sp[0] + side * 150 * u, w + 26 * u), Wd - w - 26 * u); cy = max(sp[1] - 62 * u, h + 24 * u)
    ink, white = (28, 21, 48, 255), (255, 255, 255, 255)
    n = max(3, int(w / (24 * u)))
    blobs = [(cx + (2 * i / n - 1) * w * .88 * k, cy + s * h * .55 * k, h * (.62 + .12 * ((i * 7 + (s > 0)) % 3)) * k) for i in range(n + 1) for s in (-1, 1)]
    puffs = [(sp[0] + (cx - sp[0]) * q, sp[1] + (cy + h - sp[1]) * q, r * u * k) for q, r in ((.12, 5), (.36, 8))]
    for e, col in ((4 * u, ink), (0, white)):
        for x, y, r in blobs + puffs: d.ellipse([x - r - e, y - r - e, x + r + e, y + r + e], fill=col)
        d.rounded_rectangle([cx - w * k - e, cy - h * .8 * k - e, cx + w * k + e, cy + h * .8 * k + e], radius=int(h * .8), fill=col)
    if k > .8: d.text((cx, cy), msg, font=f, fill=ink, anchor='mm')

EVENTS = getattr(sc, 'BUBBLES', [])

def draw_frame(img, t):
    if not any(ev['span'][0] <= t <= ev['span'][1] for ev in EVENTS): return img
    Hd, Wd = img.shape[:2]; u = min(Wd, Hd) / 540
    pil = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(pil)
    for ev in EVENTS:
        a0, a1 = ev['span']
        if not (a0 <= t <= a1): continue
        vis = min(ease((t - a0) / 0.25), ease((a1 - t) / 0.2))
        if ev.get('screen'):
            label(d, Wd / 2, Hd * ev['screen'], 30 * u, ev['text'], a=vis); continue
        hp = head_world(ev['who'], t); sp = to_screen(hp + np.array([0, 0.95, 0]), t, Wd, Hd)
        if sp is None: continue
        if ev.get('think'):
            think(d, sp, Wd, Hd, u, ev['think'], vis, ev.get('side', -1)); continue
        cx = min(max(sp[0] + ev.get('dx', 0.55) * 120 * u, 110 * u), Wd - 110 * u); cy = max(sp[1] - 150 * u, 110 * u)
        r = 92 * u
        if not bubble(d, cx, cy, r, (t - a0) / 0.25, vis): continue
        for it in ev['items']:
            kind, at = it[0], it[1]
            if t < at: continue
            pop = 1 + 0.35 * max(0, 1 - (t - at) / 0.18)
            ox, oy = (it[2] if len(it) > 2 else (0, 0))
            x, y = cx + ox * r, cy + oy * r - 0.08 * r
            if kind == 'pizza': pizza(d, x, y, 26 * u * pop, ox * 0.8)
            elif kind == 'heart': heart(d, x, y, 22 * u * pop)
            elif kind.startswith('txt:'): text(d, x, y, 26 * u * pop, kind[4:])
            elif kind == 'snow':
                for j in range(6):
                    ang = j * math.pi / 3; d.line([(x, y), (x + 22 * u * pop * math.cos(ang), y + 22 * u * pop * math.sin(ang))], fill=(90, 160, 230), width=int(4 * u))
    out = Image.alpha_composite(Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGBA)), pil)
    return cv2.cvtColor(np.array(out), cv2.COLOR_RGBA2BGR)

if __name__ == '__main__':
    src, dst, t0 = sys.argv[1], sys.argv[2], float(sys.argv[3])
    cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); Wd = int(cap.get(3)); Hd = int(cap.get(4))
    _cam.ASPECT = Hd / Wd
    ff = subprocess.Popen([_FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{Wd}x{Hd}', '-r', str(fps), '-i', '-',
                           '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'copy', dst], stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        ff.stdin.write(draw_frame(fr, t0 + i / fps).tobytes()); i += 1
    ff.stdin.close(); ff.wait(); print('frames', i)
