"""CC0 Freesound previews for the SFX cues (visible sources only). python3 fetch_sfx.py OUT_DIR  -> OUT_DIR/<key>.mp3 + sfx_credits.json"""
import sys, os, json, urllib.request, urllib.parse
H = {'User-Agent': 'sfx-fetch/1.0'}
def op(u, t=40): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=t)
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {'lap': 'water lapping', 'wash': 'water waves gentle', 'drain_rush': 'water draining', 'trickle': 'water stream small',
     'gurgle': 'drain gurgle', 'rubber_slap': 'rubber slap', 'hatch': 'metal hatch close', 'grind': 'concrete rumble',
     'button': 'button press switch', 'step_stone': 'footsteps stone', 'boat_bump': 'boat bump', 'creak': 'boat creak wood',
     'cloth': 'cloth rustle', 'pat': 'pocket pat', 'pop': 'pop mouth', 'whoosh': 'swoosh fast air', 'wind': 'wind gust',
     'pour': 'water pouring', 'click': 'click', 'flipflop': 'flip flop footsteps', 'splash_small': 'small splash'}
cred = {}
for k, q in Q.items():
    p = os.path.join(OUT, k + '.mp3')
    if os.path.exists(p): continue
    u = 'https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode({'query': q, 'filter': 'license:"Creative Commons 0" duration:[0.3 TO 30]',
        'fields': 'id,name,duration,previews,license,username,url', 'page_size': 5, 'sort': 'rating_desc'})
    import time; time.sleep(4)
    try:
        d = json.load(op(u))
    except Exception as e:
        print('ERR', k, e); continue
    if not d.get('results'): print('NONE', k); continue
    r = d['results'][0]
    open(p, 'wb').write(op(r['previews']['preview-hq-mp3'], 60).read())
    cred[k] = dict(id=r['id'], name=r['name'], user=r['username'], url=r.get('url'), license='CC0')
    print('GOT', k, r['id'], r['name'], round(r['duration'], 1))
old = json.load(open(os.path.join(OUT, 'sfx_credits.json'))) if os.path.exists(os.path.join(OUT, 'sfx_credits.json')) else {}
old.update(cred); json.dump(old, open(os.path.join(OUT, 'sfx_credits.json'), 'w'), indent=1)
