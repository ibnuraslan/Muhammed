"""Anchors: the plan's phrase starts (script timing the film was built to) -> the client VO's word starts.
python3 make_anchors.py VO.words.json OUT.anchors.json"""
import json, sys, re
W = json.load(open(sys.argv[1]))
norm = lambda t: re.sub(r"[^a-z0-9']", "", t.lower())
words = [norm(w[2]) for w in W]
PH = [(4.4, "melt"), (9.2, "you'd"), (13.3, "but instead"), (18.1, "and give"), (21.5, "each person"),
      (26.0, "that's enough"), (30.3, "and wrap"), (34.5, "now take"), (40.5, "that alone"), (44.2, "enough to circle"),
      (45.2, "twice"), (46.5, "and everyone")]   # sentence-level + key words only: smooth warp (no speed jumps every second)
i = 0; AN = [[1, 1, None]]
for old, ph in PH:
    toks = [norm(t) for t in ph.split()]
    while i < len(words) and words[i:i + len(toks)] != toks: i += 1
    assert i < len(words), ph
    new = W[i][0]; AN.append([1 + round(old * 60), 1 + round(new * 60), None]); i += 1
end_old = 3120; last_word = W[-1][1]; end_new = 1 + round((last_word + 1.5) * 60)
AN.append([1 + round(50.5 * 60), 1 + round(last_word * 60) + 6, None]); AN.append([end_old, end_new, None])
for a, b in zip(AN, AN[1:]):
    assert b[1] > a[1], (a, b)
json.dump({"fps": 60, "end": end_new, "anchors": AN}, open(sys.argv[2], 'w'), indent=0)
for a in AN: print(a[0], '->', a[1], f"x{0:.0f}")
print('END', end_new, 'ratios', [round((b[1]-a[1])/(b[0]-a[0]),2) for a, b in zip(AN, AN[1:])])
