"""python3 splice.py SEG_DIR OUT_FRAMES_DIR [FIRST_FRAME=1 LAST_FRAME=2070]
Decode every segments/seg_S_E.mkv (odd film frames S..E at 30 fps) to OUT/f_NNNN.png keyed by FILM frame. Segments are applied
largest range first, so a smaller replacement segment (re-render of a changed span) overrides the base one. Then checks that every
odd film frame in FIRST..LAST is present exactly once."""
import sys, os, glob, subprocess, shutil, tempfile
SEG, OUT = sys.argv[1], sys.argv[2]; F0 = int(sys.argv[3]) if len(sys.argv) > 3 else 1; F1 = int(sys.argv[4]) if len(sys.argv) > 4 else 2070
os.makedirs(OUT, exist_ok=True)
segs = []
for p in glob.glob(os.path.join(SEG, 'seg_*.mkv')):
    s, e = map(int, os.path.basename(p)[4:-4].split('_')); segs.append((e - s, s, e, p))
segs.sort(reverse=True)
src = {}
for _, s, e, p in segs:
    t = tempfile.mkdtemp()
    subprocess.run(['ffmpeg', '-v', 'error', '-i', p, os.path.join(t, 'x_%05d.png')], check=True)
    fs = sorted(os.listdir(t)); first = s if s % 2 else s + 1
    want = len(range(first, e + 1, 2))
    assert len(fs) == want, (p, len(fs), want)
    for i, f in enumerate(fs):
        fr = first + 2 * i; shutil.move(os.path.join(t, f), os.path.join(OUT, f'f_{fr:04d}.png')); src[fr] = os.path.basename(p)
    shutil.rmtree(t); print('applied', os.path.basename(p), want, 'frames')
missing = [f for f in range(F0 if F0 % 2 else F0 + 1, F1 + 1, 2) if f not in src]
print('frames', len(src), 'missing', missing[:20], len(missing))
from collections import Counter
print('sources', dict(Counter(src.values())))
