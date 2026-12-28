"""Fetch CC0 SFX previews from Freesound (search, CC0 filter, duration window). python3 fetch_sfx.py OUT_DIR"""
import json, sys, os, urllib.request, urllib.parse
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {'whoosh': ('whoosh swoosh', 0.4, 1.6), 'whoosh2': ('soft whoosh', 0.4, 1.8), 'roll': ('motorized machine moving servo', 1.0, 4.0),
     'hum': ('ct scanner hum', 1.0, 5.0), 'blip': ('monitor beep ui', 0.05, 0.8), 'beep': ('heart monitor beep single', 0.05, 0.6),
     'cloth': ('cloth rustle', 0.3, 1.5), 'cloth2': ('clothes movement', 0.3, 1.5), 'clink': ('metal clink small', 0.1, 1.0),
     'keys': ('keys jingle', 0.3, 1.5), 'slide': ('rubber tube slide', 0.5, 3.0), 'snip': ('surgical scissors', 0.1, 1.0),
     'click': ('switch click', 0.05, 0.5), 'pat': ('pat on clothes', 0.1, 0.8), 'scrape': ('metal scrape light', 0.3, 2.0)}
cred = []
for k, (q, d0, d1) in Q.items():
    p = os.path.join(OUT, k + '.mp3')
    url = 'https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode({'query': q, 'filter': f'license:"Creative Commons 0" duration:[{d0} TO {d1}]',
          'fields': 'id,name,username,license,previews,duration', 'page_size': 8, 'sort': 'rating_desc'})
    try:
        r = json.load(urllib.request.urlopen(url, timeout=30))['results']
    except Exception as e:
        print('FAIL', k, e); continue
    if not r: print('NONE', k); continue
    s = r[0]
    if not os.path.exists(p):
        urllib.request.urlretrieve(s['previews']['preview-hq-mp3'], p)
    cred.append(f"| {k}.mp3 | Freesound #{s['id']} \"{s['name']}\" by {s['username']} | CC0 | https://freesound.org/s/{s['id']}/ |")
    print('OK', k, s['id'], s['name'], round(s['duration'], 2))
open(os.path.join(OUT, 'SFX_CREDITS.md'), 'w').write('| file | source | licence | url |\n|---|---|---|---|\n' + '\n'.join(cred) + '\n')
