"""One command: render -> thought clouds -> music. Old versions of THIS video are deleted first.
usage: python stories/mindread/make.py [draft|preview|final]   (preview = 1920x1080)"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
q = sys.argv[1] if len(sys.argv) > 1 else "preview"
OUT.mkdir(exist_ok=True)
for name in ("draft", "preview", "final", "final_music", "mindread", "clouds"):
    (OUT / f"{name}.mp4").unlink(missing_ok=True)
env = dict(os.environ, SHIM_MCCOMPAT="0x800000001")
run = lambda *a: subprocess.run([sys.executable, *map(str, a)], cwd=ROOT, env=env, check=True)
run("-m", "engine", "render", "stories/mindread", "--quality", q, "--wide")
print("Thought clouds...", flush=True)
run(HERE / "overlay.py", OUT / f"{q}.mp4", OUT / "clouds.mp4", 0)
music = next((p for p in (HERE / "music.mp3", *sorted(HERE.glob("*piano*.mp3")), ROOT / "stories/thoughts/music.mp3",
                          *sorted((ROOT / "stories/thoughts").glob("*piano*.mp3"))) if p.exists()), None)
done = OUT / "mindread.mp4"
if music:
    print("Music:", music.name, flush=True)
    run(HERE / "add_music.py", OUT / "clouds.mp4", music, done)
    (OUT / "clouds.mp4").unlink()
else:
    print("No music.mp3 found next to make.py - saved with voice and effects only.")
    (OUT / "clouds.mp4").replace(done)
(OUT / f"{q}.mp4").unlink(missing_ok=True)
print("\nDONE:", done)
if os.name == "nt":
    os.startfile(done)
