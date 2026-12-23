"""Fetch CC0 Freesound clips (HQ previews) for the visible-source SFX.  python3 fetch_sfx.py OUT_DIR -> OUT_DIR/<key>.mp3 + credits.txt"""
import sys, os, json, urllib.request, urllib.parse
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {  # key: (query, min_dur, max_dur)
 'paper': ('paper', 0.2, 3), 'crinkle': ('paper crumple', 0.2, 3), 'cloth': ('cloth rustle', 0.3, 2.5),
 'whoosh': ('whoosh swish fast', 0.2, 1.5), 'idle': ('car engine idle', 4, 30), 'pulloff': ('car accelerate', 1, 12),
 'pop': ('pop bubble short', 0.05, 1.0), 'creak': ('wood creak short', 0.3, 3), 'capflap': ('fabric flap', 0.2, 2),
 'patter': ('light objects falling', 0.5, 10), 'tick': ('counter tick click', 0.02, 0.6), 'tap': ('hand tap wood', 0.1, 1.5),
 'thump': ('thud', 0.1, 2), 'slap': ('slap', 0.05, 1.5), 'skid': ('car brake skid', 0.8, 5),
 'click': ('relay click', 0.05, 0.8), 'horn': ('car horn honk', 0.3, 3), 'steps': ('footsteps pavement walking', 2, 12),
 'sneaker': ('footsteps woman pavement', 1, 12), 'laugh': ('crowd laughing', 1, 8), 'crate': ('wooden box lid', 0.2, 3),
 'cardslide': ('cardboard slide', 0.2, 2), 'roar': ('car pass by fast', 1.5, 8), 'grind': ('stone slide', 0.3, 6),
 'hum': ('hydraulic', 0.5, 8), 'squeak': ('squeak', 0.1, 2), 'bed': ('street ambience traffic distant', 20, 300),
 'stomp': ('stomp footstep', 0.1, 1.5), 'tiptoe': ('tiptoe footsteps', 0.5, 8), 'pocket': ('clothes rustle', 0.2, 3),
 'knuckle': ('knuckles cracking', 0.1, 3), 'doorslap': ('hit metal car', 0.1, 2), 'clap': ('single clap', 0.05, 1),
}
import time
cj = os.path.join(OUT, 'credits.json')
cred_d = json.load(open(cj)) if os.path.exists(cj) else {}
for k, (q, a, b) in Q.items():
    p = os.path.join(OUT, k + '.mp3')
    if k in cred_d: continue
    time.sleep(3)
    url = 'https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode({'query': q, 'filter': f'license:"Creative Commons 0" duration:[{a} TO {b}]',
          'fields': 'id,name,username,duration,previews,url', 'page_size': 5, 'sort': 'rating_desc'})
    try:
        d = json.load(urllib.request.urlopen(url, timeout=30))
    except Exception as e:
        print('ERR', k, e); continue
    if not d.get('results'): print('NONE', k); continue
    r = d['results'][0]
    if not os.path.exists(p):
        open(p, 'wb').write(urllib.request.urlopen(r['previews']['preview-hq-mp3'], timeout=60).read())
    cred_d[k] = f"- {r['name']} — {r['username']} — CC0 — https://freesound.org/people/{r['username']}/sounds/{r['id']}/  ({k})"
    json.dump(cred_d, open(cj, 'w'), indent=0)
    print('GOT', k, r['name'], round(r['duration'], 1))
open(os.path.join(OUT, 'credits.txt'), 'w').write('\n'.join(v for k, v in sorted(cred_d.items()) if os.path.exists(os.path.join(OUT, k + '.mp3'))) + '\n')
