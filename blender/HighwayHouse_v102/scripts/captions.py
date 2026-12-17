"""Captions in the client's approved style (MosquitoPrinter_v101 caption_preview.py): Inter-ExtraBold, UPPERCASE, white,
fontsize h*0.032, black border 4 @0.85, centred, y = h*0.62, one 3-5 word chunk at a time, timed to the VO words.
python3 captions.py WORDS.json OUT_DIR   -> OUT_DIR/captions.json + OUT_DIR/drawtext.txt (ffmpeg filter chain, text files beside)"""
import json, sys, os
from PIL import ImageFont
WJ, OUT = sys.argv[1], sys.argv[2]
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
W, H = 540, 960
font = ImageFont.truetype(FONT, round(H * 0.032))
MAXW = 0.90 * W   # 486 px of 540
def width(ws): return font.getlength(" ".join(w[2] for w in ws).upper()) + 8

words = json.load(open(WJ))
# merge transcript splits like "$200" ",000"
mw = []
for w in words:
    if mw and w[2].startswith(','): mw[-1] = [mw[-1][0], w[1], mw[-1][2] + w[2]]
    else: mw.append(list(w))
words = mw
# hand-phrased chunks (3-5 words, meaning-led breaks), each verified to fit 88% of the frame width
PHRASES = """HIS HOUSE STOOD DIRECTLY|IN THE PATH|OF A NEW ROAD,|SO DEVELOPERS OFFERED HIM|MORE THAN $200,000|TO MOVE. HE REFUSED.|
SO INSTEAD OF DEMOLISHING|THE HOUSE, THEY BUILT|THE HIGHWAY AROUND IT.|THE ROAD SURROUNDED|THE PROPERTY, AND|A CONCRETE TUNNEL|
HAD TO BE INSTALLED|JUST SO HE COULD|STILL ENTER AND LEAVE|HIS OWN HOME.|AT FIRST, HE HAD MANAGED|TO KEEP THE HOUSE.|
BUT THEN THE TRAFFIC|STARTED. CARS PASSED|BESIDE HIM ALL DAY|AND NIGHT, WHILE|HEAVY TRUCKS CREATED|ENOUGH VIBRATION TO|MAKE THE HOUSE SHAKE.|
EVENTUALLY, LIVING THERE|BECAME SO MISERABLE THAT|HE MOVED OUT ANYWAY.|BY THEN, THE ROAD|WAS ALREADY FINISHED|AROUND THE PROPERTY,|
AND HE REGRETTED|NOT ACCEPTING THE MONEY|WHEN HE HAD THE CHANCE."""
chunks, i = [], 0
for ph in [x.strip() for x in PHRASES.replace("\n", "").split("|") if x.strip()]:
    n = len(ph.split()); c = words[i:i + n]; i += n
    assert " ".join(w[2] for w in c).upper() == ph, (ph, [w[2] for w in c])
    assert width(c) <= MAXW, (ph, width(c))
    chunks.append(c)
assert i == len(words), (i, len(words))
caps = []
for k, c in enumerate(chunks):
    a = c[0][0]
    b = chunks[k + 1][0][0] if k + 1 < len(chunks) else c[-1][1] + 0.6
    b = min(b, c[-1][1] + 0.7)       # don't hold a chunk through a long pause
    caps.append([round(a, 3), round(b, 3), " ".join(w[2] for w in c).upper()])
os.makedirs(OUT, exist_ok=True)
json.dump(caps, open(os.path.join(OUT, 'captions.json'), 'w'), indent=0)
filters = []
for n, (a, b, t) in enumerate(caps, 1):
    p = os.path.abspath(os.path.join(OUT, f"c{n}.txt")); open(p, "w").write(t)
    filters.append(f"drawtext=fontfile={FONT}:textfile={p}:fontcolor=white:fontsize=h*0.032:borderw=4:bordercolor=black@0.85:"
                   f"x=(w-text_w)/2:y=h*0.62:enable='between(t,{a:.3f},{b:.3f})'")
open(os.path.join(OUT, 'drawtext.txt'), 'w').write(",".join(filters))
for a, b, t in caps: print(f"{a:6.2f}-{b:6.2f} {len(t.split())}w {int(width([[0, 0, x] for x in t.split()]))}px  {t}")
print('CAPTIONS', len(caps), 'min words', min(len(t.split()) for _, _, t in caps), 'max', max(len(t.split()) for _, _, t in caps))
