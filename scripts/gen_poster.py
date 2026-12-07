"""16:9 JPG poster for a lesson, taken from the rendered video."""
import os
import subprocess
import sys

src, out = sys.argv[1], sys.argv[2]
at = sys.argv[3] if len(sys.argv) > 3 else "12"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", at, "-i", src,
                "-frames:v", "1", "-vf", "scale=1280:720", "-q:v", "3", out], check=True)
print(out, os.path.getsize(out), "bytes")
