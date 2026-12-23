"""CREDITS.md + the 5 s on-screen CC-BY credit line.  python3 gen_credits.py SFM_CREDITS.json SFX_CREDITS.txt PH_LOGS... OUT.md OUT_line.txt"""
import json, sys, re, os
sfm, sfx, out_md, out_line = sys.argv[1], sys.argv[2], sys.argv[-2], sys.argv[-1]
USED = ['nikon', 'ringlight', 'softbox', 'camrig', 'flightcase', 'bench_desk', 'officechair', 'officechair2', 'monitor', 'curvedmon', 'monstera', 'plant2',
        'pothos', 'plant7', 'elevator', 'facade_brno', 'facade_berlin', 'facade_scan', 'storefront', 'storefront_haight', 'billboard', 'volvo', 'oldsmobile',
        'vaz', 'cctv', 'atm', 'arcade']
C = json.load(open(sfm))
L = ['# CREDITS: LicensedIdentity_v201', '', '## Character',
     '- Main character ("the Grafter"): Tripo model 01a29ec3 (studio\'s own Tripo account), rigged for C27 FortyFruitTree_v201 (Mixamo skeleton, 22 face keys); hair/skin shading from C32 HighwayHouse_v201; suit/hoodie wardrobe and support-cast looks in-house (`scripts/wardrobe.py`, `scripts/cast.py`).', '',
     '## Sketchfab models (via the Objaverse mirror), CC BY 4.0 unless noted: credit in the video description + the 5 s on-screen line', '']
authors = []
for k in USED:
    c = C.get(k)
    if not c: continue
    lic = 'CC BY 4.0' if 'Attribution' in c['license'] else 'CC0'
    L.append(f"- \"{c['title']}\" by {c['author']} ({c['author_profile']}) — {lic} — {c['source']} — used as {k.replace('_', ' ')}")
    if lic != 'CC0' and c['author'] not in authors: authors.append(c['author'])
L += ['', '## Poly Haven (CC0, polyhaven.com)', '']
seen = set()
for p in sys.argv[3:-2]:
    if not os.path.exists(p): continue
    for line in open(p):
        if line.startswith('CREDIT '):
            parts = [x.strip() for x in line[7:].split('|')]
            if parts[0] in seen: continue
            seen.add(parts[0]); L.append(f'- {parts[1]} — {parts[2]} — CC0 — https://polyhaven.com/a/{parts[0]}')
L += ['', '## Sound effects (CC0)', '']
for line in open(sfx):
    if '|' in line and not line.startswith('#'): L.append('- ' + line.strip())
L += ['', '## Font', '- Montserrat ExtraBold (SIL OFL 1.1)', '', '## Fictional brands', '- ECHOSELF, CIVIC SAVINGS, AURA, NOVA MOBILE, ZIPPY, SHADOW RUN, FINDFACE, VOTE 9 / CITY FIRST and all UI are designed in-house and fictional.']
open(out_md, 'w').write('\n'.join(L) + '\n')
line = '3D models CC BY 4.0: ' + ', '.join(authors)
open(out_line, 'w').write(line); print(len(authors), 'authors;', len(line), 'chars')
