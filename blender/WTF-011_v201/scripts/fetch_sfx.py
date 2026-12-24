"""Fetch CC0 SFX previews from Freesound (proxy-authenticated). python3 fetch_sfx.py OUT_DIR
Writes OUT_DIR/<name>.mp3 + OUT_DIR/credits.json."""
import sys, os, json, urllib.request, urllib.parse
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = {  # name: (query, max duration s)
 'leather': ('leather creak', 3), 'pageflip': ('page flip book', 2), 'chair_creak': ('wooden chair creak', 3),
 'chair_scrape': ('chair scrape floor', 3), 'steps_wood': ('footsteps wooden floor shoes', 8), 'tray_set': ('tray put down table', 2),
 'metal_set': ('metal lid put down', 2), 'cloche_lift': ('metal lid lift', 2), 'tray_scrape': ('plastic tray slide', 3),
 'sob': ('woman sob crying', 6), 'plate_slide': ('plate slide table', 2), 'slap_table': ('hand slap table', 2),
 'whoosh': ('whoosh swish fast', 2), 'sofa': ('sofa cushion sit', 3), 'switch': ('light switch click', 1.5),
 'popper': ('party popper', 2), 'rustle': ('paper streamer rustle', 3), 'cheer': ('surprise party cheer', 5),
 'laugh_m': ('man laughing', 5), 'laugh_grp': ('people laughing small group', 6), 'fork_tap': ('fork tap plate', 2),
 'fork_plate': ('fork on plate ceramic', 2), 'chew': ('chewing eating cake', 4), 'exhale': ('relieved sigh exhale', 3),
 'engine': ('car interior engine idle', 20), 'indicator': ('car indicator ticking', 8), 'brake': ('car brake squeak stop', 4),
 'approach': ('car engine approaching fast', 6), 'crash': ('car crash impact', 4), 'glass': ('glass shatter car window', 4),
 'airbag': ('airbag deploy pop', 2), 'grit': ('footsteps broken glass', 6), 'torch': ('flashlight click', 1.5),
 'paper': ('paper receipt rustle', 3), 'stool_slide': ('stool slide floor', 3), 'cup_set': ('paper cup set down', 2),
}
H = {'User-Agent': 'curl/8.5.0'}
def op(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30)
cred = {}
for name, (q, dmax) in Q.items():
    if os.path.exists(f'{OUT}/{name}.mp3'): continue
    url = 'https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode({'query': q, 'filter': f'license:"Creative Commons 0" duration:[0.2 TO {dmax}]',
          'fields': 'id,name,username,license,duration,previews,url', 'sort': 'rating_desc', 'page_size': 5})
    try:
        r = json.load(op(url))['results']
    except Exception as e: print('ERR', name, e); continue
    if not r: print('NONE', name); continue
    h = r[0]; open(f'{OUT}/{name}.mp3', 'wb').write(op(h['previews']['preview-hq-mp3']).read())
    cred[name] = dict(id=h['id'], name=h['name'], author=h['username'], license=h['license'], url=h['url'], dur=h['duration'])
    print('GOT', name, '|', h['name'], '|', h['username'], '|', round(h['duration'], 2))
old = json.load(open(f'{OUT}/credits.json')) if os.path.exists(f'{OUT}/credits.json') else {}
old.update(cred); json.dump(old, open(f'{OUT}/credits.json', 'w'), indent=1)
