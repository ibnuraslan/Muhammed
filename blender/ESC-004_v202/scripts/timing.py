"""Script timing until the VO arrives (brief): 2.7 words/s + 0.4 s per sentence break (one break per script paragraph).
python3 timing.py SCRIPTS.md OUT_DIR -> words.json ([start,end,word]), TIMING.md"""
import sys, re, json, os
src, out = sys.argv[1], sys.argv[2]
t = open(src).read()
sec = t.split('## ESC-004')[1].split('## ESC-005')[0]
paras = [p.strip() for p in sec.split('\n') if p.strip() and not p.startswith(':') and not p.startswith('(') and 'Line Up Every' not in p]
WPS, BRK = 2.7, 0.4
words, rows, tt = [], [], 0.0
for k, p in enumerate(paras):
    if k: tt += BRK
    p0 = tt
    for w in p.replace('**', '').split():
        words.append([round(tt, 3), round(tt + 1 / WPS, 3), w]); tt += 1 / WPS
    rows.append((k + 1, p0, tt, p.replace('**', '')))
json.dump(words, open(os.path.join(out, 'words.json'), 'w'), indent=0)
F = lambda s: 1 + round(s * 60)
with open(os.path.join(out, 'TIMING.md'), 'w') as f:
    f.write('# ESC-004 timing (from the script; no VO yet)\n\n2.7 words/s + 0.4 s per sentence break. Frame = 1 + round(s x 60).\n'
            'Retime with `blender/pipeline/retime_to_vo.py` when `blender/director/vo/ESC-004_VO.mp3` lands.\n\n'
            '| # | start s | end s | frames | sentence |\n|---|---|---|---|---|\n')
    for n, a, b, p in rows: f.write(f'| {n} | {a:.2f} | {b:.2f} | {F(a)}–{F(b)} | {p} |\n')
    f.write(f'\nWords: {len(words)}. Speech ends {tt:.2f} s (f{F(tt)}). Film end with logo tail: 114.80 s = f6889.\n')
print(len(words), round(tt, 2), F(tt))
