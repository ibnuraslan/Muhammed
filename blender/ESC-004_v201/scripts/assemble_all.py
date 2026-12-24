"""Merge the split-render ranges into one 30 fps preview frame set (film frame order), then encode the preview
(540x960, VO + SFX mix + captions) and the 2K (1440x2560 lanczos upscale, same audio/captions).
python3 assemble_all.py FILM_DIR CAPS_DIR MIX.wav OUT_DIR
Sources, later ones override earlier ones: segments/seg_*.mkv (decoded), then segments/frames_*_*/f_*.png.
A frame missing from every source (a 15 fps range) repeats the previous frame (logged)."""
import sys, os, glob, re, subprocess, shutil
D, CAP, MIX, OUT = sys.argv[1:5]
END = 6037
odd = list(range(1, END + 1, 2))
work = os.path.join(OUT, 'merged'); shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
src = {}
for seg in sorted(glob.glob(os.path.join(D, 'segments', 'seg_*.mkv'))):
    a, b = map(int, re.findall(r'seg_(\d+)_(\d+)\.mkv', seg)[0])
    tmp = os.path.join(OUT, 'dec_%d' % a); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    fps = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', seg], capture_output=True, text=True).stdout.strip()
    step = 4 if fps.startswith('15') else 2
    subprocess.run(['ffmpeg', '-v', 'error', '-i', seg, os.path.join(tmp, 'd_%05d.png')], check=True)
    fr = [f for f in range(a, b + 1) if f % step == 1]
    ds = sorted(glob.glob(os.path.join(tmp, 'd_*.png')))
    assert len(ds) == len(fr), (seg, len(ds), len(fr))
    for f, p in zip(fr, ds): src[f] = p
for dd in sorted(glob.glob(os.path.join(D, 'segments', 'frames_*_*'))):
    for p in glob.glob(os.path.join(dd, 'f_*.png')):
        src[int(re.findall(r'f_(\d+)\.png', p)[0])] = p
missing = []; last = None
for i, f in enumerate(odd):
    p = src.get(f) or last
    if f not in src: missing.append(f)
    assert p, 'no frame for %d' % f
    os.symlink(os.path.abspath(p), os.path.join(work, 'f_%04d.png' % f)); last = p
print('frames', len(odd), 'repeated (15 fps ranges or gaps):', len(missing), (missing[:3], missing[-3:]) if missing else '')
def enc(W, out, crf):
    inp = []
    caps = sorted(glob.glob(os.path.join(CAP, str(W), 'c_*.png')))
    for c in caps: inp += ['-i', c]
    flt = open(os.path.join(CAP, 'filter_%d.txt' % W)).read()
    cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-pattern_type', 'glob', '-i', os.path.join(work, 'f_*.png')] + inp + ['-i', MIX,
           '-filter_complex', flt, '-map', '[v%d]' % len(caps), '-map', '%d:a' % (len(caps) + 1), '-c:v', 'libx264', '-crf', str(crf), '-preset', 'medium',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out]
    subprocess.run(cmd, check=True); print('ENC', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
enc(540, os.path.join(OUT, 'ESC-004_v201_preview.mp4'), 18)
enc(1440, os.path.join(OUT, 'ESC-004_v201_2K.mp4'), 20)
