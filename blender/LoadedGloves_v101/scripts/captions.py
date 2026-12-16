"""Burn the script text as captions into the preview MP4 (no VO yet). Timings from TIMING.md.
python3 captions.py in.mp4 out.mp4"""
import sys, subprocess, re, os, tempfile, textwrap
here = os.path.dirname(os.path.abspath(__file__))
rows = []
for line in open(os.path.join(here, '..', 'TIMING.md')):
    m = re.match(r'\| (\d+[ab]?) \| (.+?) \| ([\d.]+) \| ([\d.]+) \|', line)
    if m: rows.append((float(m.group(3)), float(m.group(4)), m.group(2)))
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 540", "PlayResY: 960", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Cap,DejaVu Sans,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,3,1,2,30,30,300,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for a, b, t in rows:
    # split long sentences into ~2-line chunks shown in sequence
    words = t.split(); chunks = []; cur = []
    for w in words:
        cur.append(w)
        if len(' '.join(cur)) > 34: chunks.append(' '.join(cur)); cur = []
    if cur: chunks.append(' '.join(cur))
    groups = [chunks[i:i + 2] for i in range(0, len(chunks), 2)]
    total = sum(len(' '.join(g).split()) for g in groups); t0 = a
    for g in groups:
        n = len(' '.join(g).split()); t1 = t0 + (b - a) * n / total
        ass.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{'\\N'.join(g)}")
        t0 = t1
fd, p = tempfile.mkstemp(suffix='.ass'); open(p, 'w').write('\n'.join(ass) + '\n')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-vf', f"ass={p}", '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', sys.argv[2]], check=True)
print('CAPTIONED', sys.argv[2])
