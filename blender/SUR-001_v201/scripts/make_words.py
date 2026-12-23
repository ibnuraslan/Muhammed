"""Script-timed word list (no VO yet): 2.7 words/s + 0.4 s per line break, starting at 0.0 s (as the director plan).
python3 make_words.py SCRIPTS.md OUT.json -> [[start, end, word], ...]. Replace with the VO transcript when it lands."""
import sys, re, json
t = open(sys.argv[1]).read().split('## SUR-001')[1].split('(205 words)')[0]
lines = [l.strip() for l in t.split('\n')[1:] if l.strip()]
s = 0.0; out = []
for l in lines:
    ws = re.findall(r"[A-Za-z0-9',]+[.!?…]*|—", l.replace('...', ' ').replace('—', ' '))
    ws = [w for w in l.replace('...', ' ').split() if re.search(r'[A-Za-z0-9]', w)]
    for w in ws:
        out.append([round(s, 3), round(s + 1 / 2.7, 3), w]); s += 1 / 2.7
    s += 0.4
json.dump(out, open(sys.argv[2], 'w')); print(len(out), 'words, ends', round(out[-1][1], 2))
