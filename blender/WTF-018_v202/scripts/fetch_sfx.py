"""Fetch CC0 SFX previews from Freesound (proxy-authenticated). python3 fetch_sfx.py OUT_DIR -> OUT_DIR/<name>.mp3 + credits.json.
WTF-018: visible sources only (dolphin, fish, bubbles, water, tablet marks, MAIN's clothes)."""
import sys, os, json, urllib.request, urllib.parse
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {'whoosh': ('underwater whoosh', 2.5), 'swish': ('water swish', 2), 'bubbles': ('underwater bubbles', 4), 'plunge': ('underwater plunge', 3),
     'gulp': ('gulp swallow', 1.5), 'bloop': ('bloop', 1.2), 'tick': ('ui tick soft', 0.6), 'click': ('dolphin click', 3),
     'cloth': ('cloth rustle', 1.5), 'lapping': ('water lapping boat', 8), 'emerge': ('water splash emerge', 3), 'puff': ('underwater burst', 2)}
H = {'User-Agent': 'curl/8.5.0'}
def op(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30)
cred = {}
for name, (q, dmax) in Q.items():
    if os.path.exists(f'{OUT}/{name}.mp3'): continue
    url = 'https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode({'query': q, 'filter': f'license:"Creative Commons 0" duration:[0.2 TO {dmax}]',
          'fields': 'id,name,username,license,duration,previews,url', 'sort': 'rating_desc', 'page_size': 5})
    try: r = json.load(op(url))['results']
    except Exception as e: print('ERR', name, e); continue
    if not r: print('NONE', name); continue
    h = r[0]; open(f'{OUT}/{name}.mp3', 'wb').write(op(h['previews']['preview-hq-mp3']).read())
    cred[name] = dict(id=h['id'], name=h['name'], author=h['username'], license=h['license'], url=h['url'], dur=h['duration'])
    print('GOT', name, '|', h['name'], '|', h['username'], '|', round(h['duration'], 2))
old = json.load(open(f'{OUT}/credits.json')) if os.path.exists(f'{OUT}/credits.json') else {}
old.update(cred); json.dump(old, open(f'{OUT}/credits.json', 'w'), indent=1)
