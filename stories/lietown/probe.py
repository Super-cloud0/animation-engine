"""A tiny copy of the finished video with the same sound: uploads in seconds, shows what YouTube says about the songs.
usage: python stories/lietown/probe.py -> out/test_songs.mp4"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from engine.audio import ffmpeg  # noqa: E402

src, dst = HERE / "out" / "lietown.mp4", HERE / "out" / "test_songs.mp4"
print("Full video: %.0f MB" % (src.stat().st_size / 1e6))
subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(src), "-vf", "scale=360:640,fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "32", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(dst)], check=True)
print("DONE: %s | %.1f MB" % (dst, dst.stat().st_size / 1e6))
