"""TIMING.md + captions.ass from the client VO word timings (VO = source of truth).
python3 captions.py OUT_DIR WORDS.json"""
import sys, os, json
out, W = sys.argv[1], json.load(open(sys.argv[2]))
def ts(x):
    return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
sents, cur = [], []
for w in W:
    cur.append(w)
    if w[2].endswith((".", "!", "?")) or w[2] == "drain,":   # 'drain,' = the VO pause before 'or pay'
        sents.append(cur); cur = []
if cur: sents.append(cur)
ev = []
for s in sents:
    for k in range(0, len(s), 4):
        ch = s[k:k + 4]
        ev.append((ch[0][0], (s[k + 4][0] if k + 4 < len(s) else ch[-1][1] + 0.15), " ".join(c[2] for c in ch)))
with open(os.path.join(out, "TIMING.md"), "w") as f:
    f.write("# C22 ConcreteDrain v101: timing (built to the client VO `ConcreteDrain_v101_VO.mp3`, 40.9 s)\n\n"
            "60 fps, frame = 1 + round(t × 60). Film frames **1–2515** (41.9 s: VO + 1 s tail). The film was built on a 51 s script\n"
            "timeline and warped onto the VO with `pipeline/retime_to_vo.py` and `anchors.json` (every sentence start pinned to its VO word).\n\n"
            "| # | Sentence (VO) | Start s | End s | Start f | End f |\n|---|---|---|---|---|---|\n")
    for i, s in enumerate(sents):
        f.write(f"| {i+1} | {' '.join(w[2] for w in s)} | {s[0][0]:.2f} | {s[-1][1]:.2f} | {1+round(s[0][0]*60)} | {1+round(s[-1][1]*60)} |\n")
    f.write("\n## Shots (one camera; hard cuts at 197, 373, 1500; swarm wipe at 2048)\n| Shot | Frames | Content |\n|---|---|---|\n"
            "| S1 | 1–196 | Mia tips the wheelbarrow; wet concrete glugs into the curb drain |\n"
            "| S2 | 197–372 | inside the drain shaft: the concrete chases the camera down and hardens |\n"
            "| S3 | 373–755 | sealed mouth from above → the small sinkhole dip → Mia nods, satisfied |\n"
            "| S4 | 756–1000 | the street front sinks away: clean soil cross-section, her plugged pipe |\n"
            "| S5 | 1001–1310 | pan along the section: inlets → main pipe → pond (cyan flow); her plug glows red |\n"
            "| S6 | 1311–1499 | sun-shower: water stands above her plug and rises to the gutter |\n"
            "| S7 | 1500–2047 | the street becomes a lake, Adam wades; mosquitoes rise from the standing water and rush the lens |\n"
            "| S8 | 2048–2515 | Leo (code officer) holds out the order; whip to the $/DAY counter ticking $300 → $2,100; crane down |\n")
with open(os.path.join(out, "captions.ass"), "w") as f:
    f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 540\nPlayResY: 960\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Cap,DejaVu Sans,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,3,1,2,30,30,330,1\n"
            "Style: Credit,DejaVu Sans,13,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,1,0,2,20,20,250,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    for a, b, t in ev:
        f.write(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{t}\n")
    END = 41.92   # CC-BY credit: 5 s only, from end-10 s to end-5 s, small, under the captions
    f.write(f"Dialogue: 0,{ts(END - 10)},{ts(END - 5)},Credit,,0,0,0,,3D models CC BY 4.0 (Sketchfab): Gerhald, Bogdan Strielecki, rayray, f0li0\n")
print(len(sents), "sentences", len(ev), "captions")
