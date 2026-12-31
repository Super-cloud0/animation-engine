"""Puts our own music on the finished picture, no new render. usage: python stories/lietown/music.py -> out/lietown_youtube.mp4"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
import sound  # noqa: E402
from engine.audio import ffmpeg  # noqa: E402

src = next((f for f in (HERE / "out" / "lietown_clean.mp4", HERE / "out" / "lietown.mp4") if f.exists()), None)
if not src:
    raise SystemExit("First render the video: python stories/lietown/make.py")
sound.build(True)
dst = HERE / "out" / "lietown_youtube.mp4"
subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(src), "-i", str(HERE / "own.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(dst)], check=True)
print("DONE:", dst)
if os.name == "nt":
    os.startfile(dst)
