"""CC0 Freesound clips for every visible action. python3 fetch_sfx.py OUT_DIR  -> OUT_DIR/<name>.mp3 + sfx_credits.json"""
import sys, os, json, urllib.request, urllib.parse
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {  # name: (query, min_s, max_s)
    'tin_lid': ('tin box open', 0.2, 6), 'pills_rattle': ('pills rattle', 0.3, 5), 'pill_click': ('tablet', 0.1, 3),
    'glove': ('leather glove', 0.3, 4), 'cloth': ('cloth rustle jacket', 0.3, 4), 'whoosh': ('whoosh swish fast', 0.2, 2.0),
    'stamp': ('footstep snow', 0.2, 3), 'ski': ('cross country skiing', 3, 60), 'pole': ('pole snow stab', 0.1, 4),
    'shot': ('distant rifle shot', 0.3, 5), 'thud_snow': ('snow impact thud', 0.1, 3), 'shimmer': ('magic shimmer', 0.5, 5),
    'tick': ('digital counter tick', 0.05, 2), 'breath': ('heavy breathing cold', 1, 20), 'wind': ('cold wind', 10, 120),
    'click': ('mechanical click metal', 0.1, 2), 'blast': ('explosion distant muffled', 1, 8), 'debris': ('snow falling', 1, 15),
    'bodyfall': ('fall in snow', 0.2, 4), 'plane': ('propeller plane flyby', 3, 40), 'idle': ('airplane engine idle', 3, 60),
    'gulp': ('swallow gulp', 0.2, 3), 'pop': ('pop ui', 0.05, 1.5), 'crate': ('wood creak', 0.3, 4), 'branch': ('branch swish', 0.2, 3),
    'zap': ('glow hum', 0.5, 6)}
H = {'User-Agent': 'sfx-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60)
cred = {}
for name, (q, lo, hi) in Q.items():
    p = os.path.join(OUT, name + '.mp3')
    if os.path.exists(p): continue
    u = 'https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode({'query': q, 'filter': 'license:"Creative Commons 0" duration:[%s TO %s]' % (lo, hi),
                                                                            'fields': 'id,name,duration,previews,username', 'page_size': 8, 'sort': 'score'})
    try: d = json.load(get(u))
    except Exception as e: print('ERR', name, e); continue
    r = (d.get('results') or [None])[0]
    if not r: print('NONE', name); continue
    open(p, 'wb').write(get(r['previews']['preview-hq-mp3']).read())
    cred[name] = dict(id=r['id'], name=r['name'], user=r['username'], license='CC0', url='https://freesound.org/s/%d/' % r['id'])
    print('GOT', name, r['id'], r['name'], round(r['duration'], 1))
old = json.load(open(os.path.join(OUT, 'sfx_credits.json'))) if os.path.exists(os.path.join(OUT, 'sfx_credits.json')) else {}
old.update(cred); json.dump(old, open(os.path.join(OUT, 'sfx_credits.json'), 'w'), indent=1)
