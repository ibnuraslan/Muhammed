"""Script-timed word list (no VO yet): 2.7 words/s + 0.4 s per sentence break -> WORDS.json [[start, end, word], ...]
python3 make_words.py SCRIPTS.md OUT.json"""
import sys, re, json
txt = open(sys.argv[1]).read()
sec = txt[txt.index('## ESC-005'):]
para = [l for l in sec.split('\n')[1:] if l.strip() and not l.startswith('(')][0].strip()
sents = re.split(r'(?<=\.)\s+', para)
t = 0.0; out = []
for i, s in enumerate(sents):
    if i: t += 0.4
    for w in s.split():
        out.append([round(t, 3), round(t + 1 / 2.7 * 0.92, 3), w]); t += 1 / 2.7
json.dump(out, open(sys.argv[2], 'w'))
print(len(out), 'words', round(t, 2), 's', len(sents), 'sentences')
