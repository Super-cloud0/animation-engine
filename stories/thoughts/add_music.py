"""Replace a rendered video's audio with voice.mp3 (next to this script) + your own music,
and auto-include sfx_track.mp3 if it exists next to this script.
usage: python add_music.py <video_in> <music_file> <video_out> [music_volume]
Uses the ffmpeg bundled with imageio-ffmpeg, so no system ffmpeg/ffprobe needed."""
import sys, os, re, subprocess
try:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = "ffmpeg"

def duration(path):
    r = subprocess.run([FF, "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    txt = r.stderr.decode("utf-8", "ignore")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", txt)
    if not m:
        raise SystemExit(f"Could not read duration of {path}. Does the file exist?")
    h, mm, ss = m.groups()
    return int(h) * 3600 + int(mm) * 60 + float(ss)

vid, music, out = sys.argv[1], sys.argv[2], sys.argv[3]
mvol = float(sys.argv[4]) if len(sys.argv) > 4 else 0.16
here = os.path.dirname(os.path.abspath(__file__))
voice = os.path.join(here, "voice.mp3")
sfx = os.path.join(here, "sfx_track.mp3")
has_sfx = os.path.exists(sfx)
for f in (vid, music, voice):
    if not os.path.exists(f):
        raise SystemExit(f"File not found: {f}")
D = duration(vid)
fade = max(0.0, D - 4.0)
inputs = ["-i", vid, "-i", voice, "-stream_loop", "-1", "-i", music]
parts = [f"[2:a]volume={mvol},afade=t=in:d=1,afade=t=out:st={fade:.2f}:d=4[m]", "[1:a]volume=1.0[v]"]
mix = "[v][m]"
if has_sfx:
    inputs += ["-i", sfx]
    parts.append("[3:a]volume=1.0[s]")
    mix = "[v][m][s]"
n_mix = 3 if has_sfx else 2
parts.append(f"{mix}amix=inputs={n_mix}:normalize=0:duration=first,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a]")
fc = ";".join(parts)
subprocess.check_call([FF, "-y", "-loglevel", "error", *inputs, "-filter_complex", fc,
    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{D:.3f}", out])
print("done ->", out, f"({D:.1f}s, music vol {mvol}, sfx={'yes' if has_sfx else 'no'})")
