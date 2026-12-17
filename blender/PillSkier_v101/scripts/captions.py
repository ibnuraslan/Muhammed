# captions.py IN.mp4 OUT.mp4 VO.mp3 WORDS.json : burn word-timed captions (from the client VO) and mux the VO
import json, subprocess, sys
inp, outp, vo, words = sys.argv[1:5]
W = json.load(open(words))
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 540", "PlayResY: 960", "", "[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Cap,DejaVu Sans,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,3,1,2,30,30,300,1", "", "[Events]",
"Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
chunks, cur = [], []
for w in W:
    cur.append(w)
    if len(cur) >= 4 or w[2][-1] in ".,?!": chunks.append(cur); cur = []
if cur: chunks.append(cur)
for i, c in enumerate(chunks):
    end = chunks[i + 1][0][0] if i + 1 < len(chunks) and chunks[i + 1][0][0] - c[-1][1] < 0.6 else c[-1][1] + 0.25
    ass.append(f"Dialogue: 0,{ts(c[0][0])},{ts(end)},Cap,,0,0,0,,{' '.join(x[2] for x in c)}")
open("/tmp/captions.ass" if False else outp + ".ass", "w").write("\n".join(ass) + "\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-i", vo, "-vf", "ass=" + outp + ".ass", "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "160k", outp], check=True)
print("CAPTIONS_OK", outp)
