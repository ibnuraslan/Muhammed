"""Anchors old (scratch-timed plan) frame -> new frame on the VO (VO strip starts at f19 = 0.30 s pre-roll).
python3 make_anchors.py words_scratch.json VO.words.json OUT.json"""
import json, sys, math
old = json.load(open(sys.argv[1])); vo = json.load(open(sys.argv[2])); OUT = sys.argv[3]
PRE = 19
ow = [w for w in old if w[2] not in ('—', '-')]
# script "one and a half" is "1 .5" in the transcript
seq = [w[2].lower().strip('.,') for w in ow]
i = next(k for k in range(len(seq)) if seq[k:k + 4] == ['one', 'and', 'a', 'half'])
ow = ow[:i] + [[ow[i][0], ow[i + 1][1], '1'], [ow[i + 2][0], ow[i + 3][1], '.5']] + ow[i + 4:]
assert len(ow) == len(vo), (len(ow), len(vo))
for a, b in zip(ow, vo):
    assert a[2].lower().strip('.,!?') == b[2].lower().strip('.,!?') or a[2] in ('1', '.5', 'six'), (a, b)
KEY = {'storm', 'sewers,', 'subway', 'rivers.', 'seal', 'wall', '500', 'Empire', 'start', '24', '20', 'week,', 'parked', 'month,', 'buses,',
       'traffic', 'lower', 'year,', '75', 'phone', 'swim', 'grab', 'back', 'two', 'By', 'eight', 'five', 'top', 'Meaning', 'meaning', 'roof', 'surrounded'}
sent_start = [0] + [k + 1 for k in range(len(ow) - 1) if ow[k][2].endswith('.')]
idx = sorted(set(sent_start) | {k for k, w in enumerate(ow) if w[2] in KEY})
KEEP = set(sent_start)
F = lambda t: 1 + round(t * 60)
AN = [[1, 1, None]]
for k in idx:
    o = F(ow[k][0]); n = PRE + round(vo[k][0] * 60)
    if o > AN[-1][0] and n > AN[-1][1]: AN.append([o, n, None])
END_OLD = 5916; END_NEW = PRE + round((vo[-1][1] + 1.2) * 60)
AN.append([END_OLD, END_NEW, None])
# smooth: drop interior anchors (key words first, then sentence starts) until every segment plays at 0.6x-1.3x
def ratios(A): return [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(A, A[1:])]
while True:
    r = ratios(AN); bad = [i for i, x in enumerate(r) if x < 0.62 or x > 1.3]
    if not bad: break
    i = bad[0]; cand = [j for j in (i, i + 1) if 0 < j < len(AN) - 1]
    if not cand: break
    j = max(cand, key=lambda j: abs(math.log(r[j - 1] if j - 1 < len(r) else 1)) + abs(math.log(r[j] if j < len(r) else 1)))
    AN.pop(j)
json.dump({'fps': 60, 'end': END_NEW, 'pre': PRE, 'anchors': AN}, open(OUT, 'w'), indent=0)
r = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(AN, AN[1:])]
print('anchors', len(AN), 'end', END_NEW, 'speed ratios min %.2f max %.2f' % (min(r), max(r)))
for a, b, x in zip(AN, AN[1:], r):
    if x < 0.6 or x > 1.3: print('  extreme', a, b, round(x, 2))
