"""CC0 Freesound previews for the visible actions: python3 fetch_sfx.py OUTDIR  -> OUTDIR/<key>.mp3 + OUTDIR/credits.txt"""
import sys, json, urllib.request, urllib.parse, os
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {'leaves': ('leaves rustle branch', 0.5, 4), 'swish': ('stick swish whoosh', 0.2, 2), 'plop': ('plop', 0.1, 2),
     'pour': ('water pouring bottle', 1.5, 8), 'splash': ('splash', 0.3, 3), 'cloth': ('cloth rustle movement', 0.3, 3),
     'cap': ('bottle cap open twist', 0.2, 2), 'page': ('paper page flip', 0.2, 2), 'sheets': ('bed sheets rustle', 0.8, 5),
     'river': ('river stream ambience birds', 10, 120), 'room': ('room tone quiet office', 10, 120), 'click': ('click switch', 0.05, 1.5),
     'drip': ('water drop drip single', 0.1, 1.5), 'reel': ('fishing reel', 0.5, 5), 'steel': ('metal tick small tool', 0.05, 1.5),
     'creak': ('stool creak', 0.3, 3), 'squelch': ('wet squelch small', 0.1, 2)}
cred = open(f'{OUT}/credits.txt').read().splitlines() if os.path.exists(f'{OUT}/credits.txt') else []
import time
for k, (q, d0, d1) in Q.items():
    if os.path.exists(f'{OUT}/{k}.mp3'): continue
    time.sleep(4)
    u = 'https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode({'query': q, 'filter': f'license:"Creative Commons 0" duration:[{d0} TO {d1}]',
        'fields': 'id,name,username,duration,previews,license', 'page_size': 5, 'sort': 'rating_desc'})
    try:
        r = json.load(urllib.request.urlopen(u, timeout=40))['results']
    except Exception as e:
        print('FAIL', k, e); continue
    if not r: print('NONE', k); continue
    s = r[0]; urllib.request.urlretrieve(s['previews']['preview-hq-mp3'], f'{OUT}/{k}.mp3')
    cred.append(f"{k}: \"{s['name']}\" by {s['username']} (freesound.org/s/{s['id']}, CC0)"); print(cred[-1])
open(f'{OUT}/credits.txt', 'w').write('\n'.join(cred) + '\n')
