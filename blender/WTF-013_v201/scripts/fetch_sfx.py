"""CC0 SFX from Freesound (top-rated match per cue name).  python3 fetch_sfx.py OUT_DIR -> OUT_DIR/<name>.mp3 + sfx_credits.json"""
import sys, os, json, urllib.request, urllib.parse
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {  # name: (query, min_dur, max_dur): every cue has its source on screen (WTF-013: silk, mandibles, spider legs, moth wings, web, MAIN)
 'chew': ('chewing', 0.3, 4.0), 'skitter': ('scratching insect', 0.3, 4.0), 'flutter': ('wings flapping', 0.3, 4.0),
 'rustle': ('paper rustle soft', 0.2, 2.5), 'whoosh': ('swoosh fast air', 0.3, 1.5), 'cloth': ('clothes rustle', 0.2, 2.0),
 'squish': ('squelch', 0.1, 1.2), 'stick': ('sticky tape', 0.1, 1.5),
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
old = json.load(open(os.path.join(OUT, 'sfx_credits.json'))) if os.path.exists(os.path.join(OUT, 'sfx_credits.json')) else {}
old.update(cred); json.dump(old, open(os.path.join(OUT, 'sfx_credits.json'), 'w'), indent=1)
