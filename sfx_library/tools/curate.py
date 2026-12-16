"""Merge OGA + BSB builds into the final library with caps, de-dup, global renumbering, INDEX.csv, LICENSES.md.
usage: curate.py <outdir> <oga rows> <oga lib> <oga meta> <bsb rows> <bsb lib>"""
import sys, os, re, csv, json, shutil, collections
OUT, OGA_ROWS, OGA_LIB, OGA_META, BSB_ROWS, BSB_LIB = sys.argv[1:7]
CAP_ONESHOT = 70
CAP_BED = 8
SUB_MERGE = {('ambience', 'transportation'): 'transport', ('ambience', 'restaurant-bar'): 'restaurant',
             ('ambience', 'room'): 'room-tone', ('ambience', 'misc'): 'misc'}
BED_CAPS = {'amusement': 3, 'protest': 3, 'religious': 3, 'designed': 2, 'sport': 3, 'celebration': 4, 'misc': 6}
SMALL_CAP = {('tech', 'av'): 10, ('tech', 'radio'): 10, ('tech', 'servo'): 10, ('misc', 'misc'): 12,
             ('tech', 'clock'): 30, ('tech', 'phone'): 45, ('tech', 'appliance'): 25, ('tech', 'typing'): 40,
             ('tech', 'machine'): 30, ('tech', 'mechanical'): 15, ('tech', 'alarm'): 15, ('tech', 'electric'): 20,
             ('animals', 'bird'): 50, ('animals', 'cat-domestic'): 25, ('animals', 'dog'): 30, ('animals', 'farm'): 30,
             ('animals', 'horse'): 20, ('doors', 'doorbell'): 20, ('magic', 'bell'): 40, ('foley', 'dice'): 15,
             ('foley', 'game'): 5, ('cartoon', 'toy'): 15, ('vehicles', 'train'): 35, ('impacts', 'fireworks'): 8,
             ('body', 'cough'): 8, ('body', 'kiss'): 4, ('body', 'snore'): 4, ('crowd', 'cheer'): 30, ('whoosh', 'designed'): 100}

ogameta = {x['path']: x for x in json.load(open(OGA_META))}
rows = []
for l in open(OGA_ROWS):
    r = json.loads(l)
    if r.get('marker'): continue
    r['srcfile'] = os.path.join(OGA_LIB, r['path']); m = ogameta[r['pack']]
    r['source'] = f"OpenGameArt: https://opengameart.org{r['pack']} (author: {m['author']})"; r['prio'] = 2 if '_clip_' in r['path'] else 1
    r['srcname'] = 'oga'; rows.append(r)
for l in open(BSB_ROWS):
    r = json.loads(l)
    r['srcfile'] = os.path.join(BSB_LIB, r['path'])
    r['source'] = f"BigSoundBank #{r['id']}: {r['src_url']} (author: {r['author']})"; r['prio'] = 0
    r['srcname'] = 'bsb'; rows.append(r)
SYN_ROWS = os.environ.get('SYN_ROWS'); SYN_LIB = os.environ.get('SYN_LIB')
if SYN_ROWS:
    for l in open(SYN_ROWS):
        r = json.loads(l); r['srcfile'] = os.path.join(SYN_LIB, r['path'])
        r['source'] = 'Da Kras Films original: synthesized in-house (filtered noise), no third-party material'
        r['prio'] = 0; r['srcname'] = 'synth'; rows.append(r)
WHOOSH = {'swosh', 'swoosh', 'swish', 'whoosh', 'woosh', 'swing', 'swipe', 'swoop', 'whip', 'megaswosh', 'swhoosh', 'swooshes', 'whooshes'}
fixed = 0
for r in rows:
    if r['srcname'] != 'oga' or r['cat'] == 'ambience': continue
    if WHOOSH & set(r['tags']) and r['duration'] < 4 and r['cat'] not in ('whoosh',):
        r['cat'], r['sub'] = 'whoosh', 'swish'; r['stem'] = 'swish_' + r['stem'].split('_', 1)[1]; fixed += 1
print('reclassified to whoosh:', fixed)
rows = [r for r in rows if not (r['srcname'] == 'oga' and r['cat'] == 'misc')]
rows = [r for r in rows if os.path.exists(r['srcfile'])]
rows = [r for r in rows if r['cat'] != 'ambience' or (r.get('bed') and r['duration'] >= 28)]
seen, uniq = set(), []
for r in sorted(rows, key=lambda r: r['prio']):
    if r['fp'] in seen: continue
    seen.add(r['fp']); uniq.append(r)
groups = collections.defaultdict(list)
for r in uniq:
    sub = SUB_MERGE.get((r['cat'], r['sub']), r['sub'])
    r['sub'] = sub
    groups[(r['cat'], sub)].append(r)
chosen = []
for (c, s), lst in groups.items():
    if c == 'ambience':
        cap = BED_CAPS.get(s, CAP_BED)
        lst.sort(key=lambda r: (r['prio'], -r['duration']))
    else:
        cap = SMALL_CAP.get((c, s), CAP_ONESHOT)
        lst.sort(key=lambda r: (r['prio'], r['path']))
    # spread picks across the list instead of taking only the first N
    if len(lst) > cap:
        step = len(lst) / cap
        lst = [lst[int(i * step)] for i in range(cap)]
    chosen += lst
if os.path.exists(OUT):
    for d in os.listdir(OUT):
        p = os.path.join(OUT, d)
        if os.path.isdir(p): shutil.rmtree(p)
os.makedirs(OUT, exist_ok=True)
counters = collections.Counter(); final = []
for r in sorted(chosen, key=lambda r: (r['cat'], r['sub'], r['stem'], r['srcname'], r['path'])):
    stem = re.sub(r'-+', '-', f"{r['sub']}_{r['stem'].split('_', 1)[1]}")
    key = f"{r['cat']}/{r['sub']}/{stem}"; counters[key] += 1
    rel = f"{r['cat']}/{r['sub']}/{stem}_{counters[key]:03d}.mp3"
    os.makedirs(os.path.dirname(os.path.join(OUT, rel)), exist_ok=True)
    shutil.copy(r['srcfile'], os.path.join(OUT, rel))
    r['final'] = rel; final.append(r)
with open(os.path.join(OUT, 'INDEX.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['path', 'category', 'tags', 'duration', 'source', 'licence', 'attribution_needed'])
    for r in final:
        tags = list(dict.fromkeys(r['tags'] + (['ambience-bed', 'stereo'] if r['cat'] == 'ambience' else ['one-shot'])))
        w.writerow([r['final'], f"{r['cat']}/{r['sub']}", ' '.join(tags), f"{r['duration']:.2f}", r['source'], 'CC0 1.0', 'no'])
json.dump([{k: r[k] for k in ('final', 'srcname', 'cat', 'sub', 'duration')} for r in final], open('final_rows.json', 'w'))
cnt = collections.Counter(r['cat'] for r in final)
print('clips', len(final), 'from', collections.Counter(r['srcname'] for r in final))
for c, n in sorted(cnt.items()): print(f'{c:14} {n}')

packs = collections.Counter(r['pack'] for r in final if r['srcname'] == 'oga')
nb = sum(1 for r in final if r['srcname'] == 'bsb')
ns = sum(1 for r in final if r['srcname'] == 'synth')
with open(os.path.join(OUT, 'LICENSES.md'), 'w') as f:
    f.write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'licenses_head.md')).read()
            .replace('{N}', str(len(final))).replace('{NB}', str(nb)).replace('{NO}', str(len(final) - nb - ns)).replace('{NP}', str(len(packs))).replace('{NS}', str(sum(1 for r in final if r['srcname'] == 'synth'))))
    f.write('| Pack | Author | Licence | Clips used |\n|---|---|---|---|\n')
    for p, n in sorted(packs.items()):
        m = ogameta[p]
        f.write(f"| [{m['title'].replace('|', '/')}](https://opengameart.org{p}) | {m['author']} | CC0 1.0 | {n} |\n")
