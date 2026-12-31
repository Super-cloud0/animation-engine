"""One command: render the picture, then the camera hits and the phonk edit.
usage: python stories/lietown/make.py [draft|preview|final]   (preview = 1080x1920)"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
q = sys.argv[1] if len(sys.argv) > 1 else "preview"
OUT.mkdir(exist_ok=True)
env = dict(os.environ, SHIM_MCCOMPAT="0x800000001")            # laptops: use the NVIDIA card, not the built-in one
run = lambda *a: subprocess.run([sys.executable, *map(str, a)], cwd=ROOT, env=env, check=True)
run(HERE / "sound.py", "songs")                                # mixes your two songs if they are found; the rest is already in the repository
run("-m", "engine", "render", "stories/lietown", "--quality", q)
print("Phonk edit...", flush=True)
done = OUT / "lietown.mp4"
run(HERE / "finish.py", OUT / f"{q}.mp4", done)
if (HERE / "songs.wav").exists():                              # same picture, two sounds
    clean = OUT / "lietown_clean.mp4"
    done.replace(clean)
    sys.path.insert(0, str(ROOT))
    from engine.audio import ffmpeg
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(clean), "-i", str(HERE / "songs.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(done)], check=True)
    print("with your songs:", done, "\nwithout them (for YouTube):", clean)
print("\nDONE:", done)
if os.name == "nt":
    os.startfile(done)
