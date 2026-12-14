"""Assemble rendered frames + soundtrack + captions into the final full-frame reel.

python3 assemble.py [--frames render] [-o the_last_crossing.mp4]
"""
import argparse, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import make_short as ms  # caption engine (same style as the reference)

ap = argparse.ArgumentParser()
ap.add_argument("--frames", default=os.path.join(HERE, "render"))
ap.add_argument("-o", "--out", default=os.path.join(HERE, "the_last_crossing.mp4"))
ap.add_argument("--captions", action="store_true", help="burn in captions (off by default)")
a = ap.parse_args()

ass = ms.build_ass(ms.parse_script(os.path.join(HERE, "captions.txt")))
tmp = tempfile.mkdtemp()
ass_path = os.path.join(tmp, "caps.ass")
open(ass_path, "w", encoding="utf-8").write(ass)
fonts = os.path.join(os.path.dirname(HERE), "assets")
vf = (
    "fps=24,scale=1080:1920:flags=lanczos,"
    # filmic grade: lift shadows toward teal, warm highlights, a touch more contrast
    "curves=r='0/0.02 0.5/0.52 1/1':g='0/0.04 0.5/0.49 1/0.96':b='0/0.07 0.5/0.47 1/0.88',"
    "eq=contrast=1.06:saturation=1.08,"
    "vignette=angle=0.55,"
    "noise=alls=4:allf=t,"
    + (f"ass='{ass_path}':fontsdir='{fonts}'," if a.captions else "")
    +     "fade=t=in:st=0:d=1.0,fade=t=out:st=33.4:d=1.6,format=yuv420p"
)
cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", "12", "-i", os.path.join(a.frames, "f_%04d.png"),
       "-i", os.path.join(HERE, "soundtrack.wav"), "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-maxrate", "8M", "-bufsize", "16M",
       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out]
subprocess.run(cmd, check=True)
print("wrote", a.out)
