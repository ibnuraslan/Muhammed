"""ASS captions from the client VO word timestamps (lower-middle band) for burning into the preview.
python3 captions.py C24_VO.words.json out.ass [width height]"""
import sys, json, textwrap
src, out = sys.argv[1], sys.argv[2]
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (540, 960)
words = json.load(open(src))   # [[start, end, word], ...]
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
chunks, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) >= 6 or w[2].rstrip('"').endswith(('.', '?', '!', ',')) and len(cur) >= 3:
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
ev = []
for i, c in enumerate(chunks):
    t0 = c[0][0]; t1 = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + 0.3
    t1 = min(t1, c[-1][1] + 0.6)
    line = "\\N".join(textwrap.wrap(" ".join(x[2] for x in c), 24))
    ev.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{line}")
open(out, "w").write(hdr + "\n".join(ev) + "\n")
print("captions", len(ev))
