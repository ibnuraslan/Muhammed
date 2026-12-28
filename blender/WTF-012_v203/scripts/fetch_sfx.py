"""CC0 SFX from Freesound (top-rated match per cue name).  python3 fetch_sfx.py OUT_DIR -> OUT_DIR/<name>.mp3 + sfx_credits.json"""
import sys, os, json, urllib.request, urllib.parse
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {  # name: (query, min_dur, max_dur): every cue has its source on screen (game monitor, chip electrodes, culture monitor, cloth)
 'laser': ('retro laser shot', 0.1, 1.2), 'splat': ('slime splat', 0.1, 1.5), 'spawn': ('8bit powerup', 0.1, 1.5),
 'boot': ('retro game start', 0.3, 3.0), 'zap': ('electric zap short', 0.1, 1.5), 'blip': ('ui blip', 0.05, 0.6),
 'step8': ('8bit footstep', 0.05, 0.8), 'whoosh': ('whoosh', 0.4, 2.0), 'cloth': ('cloth movement', 0.2, 2.0),
 'hum': ('computer hum', 3.0, 30.0),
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
