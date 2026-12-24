"""Put different music under the finished video. No re-render: the picture is copied as is.
usage: python stories/mindread/swap_music.py [music.mp3] [volume=0.16]"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
from add_music import FF, add  # noqa: E402
from engine.audio import mix  # noqa: E402
from scene import scene  # noqa: E402

src, dst = HERE / "out" / "mindread.mp4", HERE / "out" / "mindread_new.mp4"
if not src.exists():
    raise SystemExit(f"Finished video not found: {src}")
raw = sys.argv[1] if len(sys.argv) > 1 else input("Drag the new music file into this window and press Enter: ")
music = Path(raw.strip().lstrip("&").strip().strip("\"'"))
if not music.is_file():
    raise SystemExit(f"Music file not found: {music}")
vol = float(sys.argv[2]) if len(sys.argv) > 2 else 0.16
print("Music:", music.name, "\nRebuilding voice and sound effects...", flush=True)
with tempfile.TemporaryDirectory() as tmp:
    wav, clean = Path(tmp) / "voice_fx.wav", Path(tmp) / "clean.mp4"
    mix(scene, HERE / "voice.mp3", range(round(scene.length * scene.fps)), wav)
    subprocess.check_call([FF, "-y", "-loglevel", "error", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", str(clean)])
    add(clean, music, dst, vol)
print("\nDONE:", dst)
if os.name == "nt":
    os.startfile(dst)
