"""Script timing -> VO timing anchors (sentence starts and ends), by word alignment.
python3 anchors.py words.json vo.words.json TIMING.md OUT_anchors.json"""
import sys, json, re, difflib
sw = json.load(open(sys.argv[1])); vw = json.load(open(sys.argv[2])); out = sys.argv[4]
norm = lambda t: re.sub(r'[^a-z0-9]', '', t.lower().replace('tonnes', 'tons').replace('tonne', 'ton'))
# merge VO number splits like "7" ",000"
vm = []
for w in vw:
    if vm and re.match(r'^[,.]\d', w[2]): vm[-1] = [vm[-1][0], w[1], vm[-1][2] + w[2]]
    else: vm.append(list(w))
S = [norm(w[2]) for w in sw]; Vn = [norm(w[2]) for w in vm]
sm = difflib.SequenceMatcher(None, S, Vn, autojunk=False)
m = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): m[a + k] = b + k
print('matched', len(m), 'of', len(S))
# sentence (paragraph) boundaries from the script timing: a gap > 0.3 s between words
starts = [0] + [i for i in range(1, len(sw)) if sw[i][0] - sw[i - 1][1] > 0.3]
ends = [s - 1 for s in starts[1:]] + [len(sw) - 1]
F = lambda t: 1 + round(t * 60)
def near(i, d):
    j = i
    while j not in m: j += d
    return j
an = []
for s, e in zip(starts, ends):
    si = near(s, 1); ei = near(e, -1)
    an.append([F(sw[si][0]), F(vm[m[si]][0])]); an.append([F(sw[ei][1]), F(vm[m[ei]][1])])
vo_end = vm[-1][1]; END = F(vo_end + 1.76)
an.append([6889, END])
an.sort()
clean = []
for o, n in an:
    if clean and (o <= clean[-1][0] or n <= clean[-1][1]): continue
    clean.append([o, n])
json.dump({'fps': 60, 'end': END, 'anchors': [[o, n, None] for o, n in clean]}, open(out, 'w'), indent=0)
for (o0, n0), (o1, n1) in zip(clean, clean[1:]):
    r = (n1 - n0) / (o1 - o0)
    if r < 0.75 or r > 1.25: print('RATIO', o0, o1, '->', n0, n1, round(r, 2))
print('anchors', len(clean), 'END', END, 'overall', round((clean[-1][1] - clean[0][1]) / (clean[-1][0] - clean[0][0]), 3))
