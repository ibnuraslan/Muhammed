"""VO word timestamps -> beat starts for 02_animate.py.
python3 vo_beats.py vo.words.json out_vo_beats.json
Aligns the script words (beats.py) to the transcribed words in order (tolerant to small transcription differences)
and writes {"starts": {beat: seconds of its first word}, "end": seconds of the last word}."""
import sys, json, re, os, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beats
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
words = json.load(open(sys.argv[1]))
vo = [norm(w[2]) for w in words]
script = []; owner = []
for b, txt in beats.SCRIPT:
    for w in txt.split():
        script.append(norm(w)); owner.append(b)
sm = difflib.SequenceMatcher(a=script, b=vo, autojunk=False)
map_ = {}
for blk in sm.get_matching_blocks():
    for k in range(blk.size): map_[blk.a + k] = blk.b + k
starts = {}
for i, b in enumerate(owner):
    if b in starts: continue
    # first script word of the beat with a match; back off by the words before it at 2.6 words/s
    j = next((k for k in range(i, len(owner)) if owner[k] == b and k in map_), None)
    if j is None: raise SystemExit("no match for beat " + b)
    starts[b] = round(max(0.0, words[map_[j]][0] - (j - i) / 2.6), 3)
out = {"starts": starts, "end": words[-1][1]}
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out, indent=1))
