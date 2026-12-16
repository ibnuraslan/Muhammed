"""Write an ASS caption file from TIMING.md (script text, lower-middle band) for burning into the preview.
python3 captions.py TIMING.md out.ass [width height]"""
import sys, re, textwrap
src, out = sys.argv[1], sys.argv[2]
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (540, 960)
rows = []
for line in open(src):
    m = re.match(r"\| (\d+) \| (.+?) \| \d+ \| ([\d.]+) \| ([\d.]+) \|", line)
    if m: rows.append((m.group(2), float(m.group(3)), float(m.group(4))))
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return "%d:%02d:%05.2f" % (h, m, s)
fs = int(H * 0.034)
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,{max(2, fs // 9)},1,2,30,30,{int(H * 0.30)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
for text, a, b in rows:
    words = text.split(); n = len(words)
    # split long sentences into chunks of <= 7 words, timed by word share
    chunks = []; i = 0
    while i < n:
        j = min(n, i + 7)
        if n - j in (1, 2): j = n
        chunks.append((i, j)); i = j
    for i, j in chunks:
        t0 = a + (b - a) * i / n; t1 = a + (b - a) * j / n
        line = "\\N".join(textwrap.wrap(" ".join(words[i:j]), 24))
        ev.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{line}")
open(out, "w").write(hdr + "\n".join(ev) + "\n")
print("captions", len(ev))
