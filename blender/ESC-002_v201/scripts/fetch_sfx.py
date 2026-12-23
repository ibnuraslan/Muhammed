"""CC0 SFX from Freesound (top-rated match per cue name).  python3 fetch_sfx.py OUT_DIR -> OUT_DIR/<name>.mp3 + sfx_credits.json"""
import sys, os, json, urllib.request, urllib.parse
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {  # name: (query, min_dur, max_dur)  (simple queries; multi-word ones returned nothing)
 'whoosh': ('whoosh', 0.4, 2.0), 'whoosh_big': ('swoosh air pass', 0.8, 3.0), 'lever': ('lever', 0.2, 2.0),
 'pour': ('foundry', 2.0, 20.0), 'sizzle': ('sizzle hot metal', 1.0, 10.0), 'chain': ('chain', 0.5, 4.0),
 'bubble': ('lava bubble', 0.3, 4.0), 'footstep': ('footstep', 0.1, 1.5), 'rollers': ('machine', 1.5, 10.0),
 'wirehiss': ('hiss', 0.5, 4.0), 'capstan': ('motor', 1.5, 10.0), 'click': ('click', 0.05, 1.0),
 'twang': ('twang', 0.3, 3.0), 'snip': ('snip', 0.1, 1.5), 'tick': ('soft click tick', 0.05, 0.6),
 'thud': ('heavy metal thud', 0.2, 2.0), 'rattle': ('metal rattle short', 0.2, 2.0), 'pat': ('pat', 0.1, 1.0),
 'knock': ('knock', 0.1, 1.0), 'clink': ('metal ring clink', 0.1, 1.5), 'creak': ('creak', 0.2, 2.0),
 'cartmotor': ('electric motor', 2.0, 20.0), 'brake': ('brake squeak', 0.3, 3.0), 'tink': ('small metal piece drop', 0.1, 1.5),
 'chime': ('soft magic chime', 0.5, 3.0), 'shimmer': ('sparkle shimmer', 0.5, 4.0), 'cloth': ('cloth movement', 0.2, 2.0),
}
def api(params):
    u = 'https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode(params)
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'sfx-fetch/1.0'}), timeout=60))
cred = {}
for name, (q, a, b) in Q.items():
    p = os.path.join(OUT, name + '.mp3')
    try:
        d = api({'query': q, 'filter': f'license:"Creative Commons 0" duration:[{a} TO {b}]', 'sort': 'rating_desc',
                 'fields': 'id,name,username,license,duration,previews', 'page_size': 5})
    except Exception as e:
        print('ERR', name, e); continue
    if not d['results']: print('NONE', name); continue
    r = d['results'][0]
    if not os.path.exists(p):
        open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(r['previews']['preview-hq-mp3'], headers={'User-Agent': 'sfx-fetch/1.0'}), timeout=60).read())
    cred[name] = dict(id=r['id'], title=r['name'], author=r['username'], license='CC0', url=f"https://freesound.org/s/{r['id']}/", dur=round(r['duration'], 2))
    print('GOT', name, '|', r['name'], '|', r['username'], round(r['duration'], 1))
json.dump(cred, open(os.path.join(OUT, 'sfx_credits.json'), 'w'), indent=1)
# hand-picked replacements (the top match was wrong): name -> Freesound id
FIX = {'whoosh': 733890, 'whoosh_low': 830856, 'pour': 474849, 'bubble': 577880, 'rollers': 435731, 'capstan': 435731}
import time
for name, sid in FIX.items():
    u = f'https://freesound.org/apiv2/sounds/{sid}/?fields=id,name,username,duration,previews,license'
    for _ in range(3):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'sfx-fetch/1.0'}), timeout=60)); break
        except Exception as e:
            print('retry', name, e); time.sleep(20)
    else: continue
    open(os.path.join(OUT, name + '.mp3'), 'wb').write(urllib.request.urlopen(urllib.request.Request(r['previews']['preview-hq-mp3'], headers={'User-Agent': 'sfx-fetch/1.0'}), timeout=60).read())
    cred[name] = dict(id=r['id'], title=r['name'], author=r['username'], license='CC0', url=f"https://freesound.org/s/{r['id']}/", dur=round(r['duration'], 2))
    print('FIX', name, '|', r['name'], '|', r['username'])
    time.sleep(2)
json.dump(cred, open(os.path.join(OUT, 'sfx_credits.json'), 'w'), indent=1)
