"""Mix your music under a rendered video, keeping its voice and sound effects.
usage: python add_music.py video.mp4 music.mp3 out.mp4 [volume=0.16]"""
import re
import subprocess
import sys

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


def add(video, music, out, vol=0.16):
    info = subprocess.run([FF, "-i", str(video)], capture_output=True).stderr.decode("utf-8", "ignore")
    h, m, s = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", info).groups()
    d = int(h) * 3600 + int(m) * 60 + float(s)
    fc = (f"[1:a]volume={vol},afade=t=in:d=1,afade=t=out:st={max(0, d - 4):.2f}:d=4[m];"
          "[0:a][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
    subprocess.check_call([FF, "-y", "-loglevel", "error", "-i", str(video), "-stream_loop", "-1", "-i", str(music),
                           "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{d:.3f}", str(out)])


if __name__ == "__main__":
    add(*sys.argv[1:4], *map(float, sys.argv[4:5]))
