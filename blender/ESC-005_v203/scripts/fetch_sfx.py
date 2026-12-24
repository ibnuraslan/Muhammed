"""CC0 SFX from Freesound (connected service; the proxy authenticates). python3 fetch_sfx.py OUTDIR
Writes OUTDIR/<name>.mp3 (HQ preview) and OUTDIR/credits.json."""
import sys, os, json, urllib.request, urllib.parse
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = [('steps_tile', 'footsteps shoes tile floor walking', 2, 30), ('whoosh', 'whoosh fast swish', 0.3, 3), ('whoosh2', 'swoosh air pass', 0.3, 3),
     ('flap', 'split flap display', 0.5, 12), ('beep', 'scanner beep short', 0.1, 2), ('button', 'push button click', 0.05, 2),
     ('hum', 'electric hum power up', 0.5, 6), ('jet', 'jet airplane takeoff', 5, 40), ('terminal', 'airport terminal ambience', 20, 300),
     ('clack', 'metal clunk mechanical', 0.1, 3), ('turnstile', 'turnstile gate', 0.3, 4), ('drum', 'mechanical counter rolling', 0.5, 8),
     ('bike', 'bicycle freewheel', 1, 10), ('water', 'boat water splash pass', 1, 10), ('jetpass', 'jet flyby', 2, 15),
     ('hydraulic', 'hydraulic lift rise', 0.5, 6), ('wind', 'wind field outdoor ambience', 10, 200), ('cloth', 'cloth rustle movement', 0.2, 3),
     ('shuffle', 'crowd shuffle feet', 1, 20), ('rise_clack', 'sign stand set down', 0.1, 3), ('ding', 'positive chime ding', 0.2, 3)]
H = {'User-Agent': 'sfx-fetch/1.0'}
def op(u, t=40): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=t)
cred = {}
for name, q, dmin, dmax in Q:
    p = os.path.join(OUT, name + '.mp3')
    url = 'https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode({'query': q, 'filter': f'license:"Creative Commons 0" duration:[{dmin} TO {dmax}]',
          'fields': 'id,name,duration,username,previews,url,avg_rating,num_downloads', 'sort': 'downloads_desc', 'page_size': 5})
    try:
        d = json.load(op(url))
    except Exception as e:
        print('ERR', name, e); continue
    if not d['results']: print('NONE', name); continue
    r = d['results'][0]
    if not os.path.exists(p):
        open(p, 'wb').write(op(r['previews']['preview-hq-mp3'], 60).read())
    cred[name] = dict(id=r['id'], title=r['name'], user=r['username'], url=r['url'], duration=r['duration'], license='CC0')
    print('GOT', name, '|', r['name'], '|', r['username'], '|', round(r['duration'], 1))
json.dump(cred, open(os.path.join(OUT, 'credits.json'), 'w'), indent=1)
