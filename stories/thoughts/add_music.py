"""Replace a rendered video's audio with voice.mp3 (next to this script) + your own music.
usage: python add_music.py <video_in> <music_file> <video_out> [music_volume]
Music is looped/trimmed to the video length, kept quiet under the voice, and faded out at the end.
The video's original audio (engine music) is dropped entirely."""
import sys, os, subprocess
vid, music, out = sys.argv[1], sys.argv[2], sys.argv[3]
mvol = float(sys.argv[4]) if len(sys.argv) > 4 else 0.16
here = os.path.dirname(os.path.abspath(__file__))
voice = os.path.join(here, "voice.mp3")
D = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0", vid]).strip())
fade = max(0.0, D - 4.0)
fc = (f"[2:a]volume={mvol},afade=t=in:d=1,afade=t=out:st={fade:.2f}:d=4[m];"
      f"[1:a]volume=1.0[v];[v][m]amix=inputs=2:normalize=0:duration=first,"
      f"alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a]")
subprocess.check_call(["ffmpeg","-y","-loglevel","error",
    "-i", vid, "-i", voice, "-stream_loop","-1","-i", music,
    "-filter_complex", fc, "-map","0:v","-map","[a]",
    "-c:v","copy","-c:a","aac","-b:a","192k","-t", f"{D:.3f}", out])
print("done ->", out, f"({D:.1f}s, music vol {mvol})")
