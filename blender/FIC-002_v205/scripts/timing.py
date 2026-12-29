"""Provisional VO timing from the script (brief: 2.7 words/s + 0.4 s per sentence break, VO from 0.00 s).
python3 timing.py OUT_words.json  -> [[start, end, word], ...] and prints the sentence table for TIMING.md"""
import sys, json, re
S = ("A mysterious restaurant has no menu. You sit down, and the chef brings you the meal you will eat right before you die. "
     "A young man thinks it's a scam until the woman beside him receives hospital soup and begins crying. His own plate arrives: "
     "cheap birthday cake. He laughs. He hates cake. For years, nothing happens. Then one night his daughter surprises him with a "
     "birthday party. She brings out the exact cake. He remembers the restaurant and panics. He refuses to eat it. Everyone laughs. "
     "His daughter looks hurt. So he takes one tiny bite. Nothing happens. Relieved, he drives home. At a red light, another car "
     "crashes into him. Police later search the wreckage. In the passenger seat is the restaurant receipt. Printed at the bottom: "
     "FINAL MEAL CONFIRMED.")
sents = [x.strip() for x in re.split(r'(?<=[.])\s+', S) if x.strip()]
t = 0.0; words = []; rows = []
for k, s in enumerate(sents):
    if k: t += 0.4
    t0 = t
    for w in s.split():
        words.append([round(t, 3), round(t + 1 / 2.7, 3), w]); t += 1 / 2.7
    rows.append((t0, t, s))
json.dump(words, open(sys.argv[1], 'w'))
for a, b, s in rows: print(f"| {a:5.2f}–{b:5.2f} | {1 + round(a * 60)}–{1 + round(b * 60)} | {s} |")
print('WORDS', len(words), 'END', round(t, 2))
