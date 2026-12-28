"""Write CREDITS.md for FIC-002 v201 from the asset logs. python3 gen_credits.py OUT.md
Lists only the assets the film uses (USED below), Sketchfab CC-BY via Objaverse, Poly Haven CC0, SFX library CC0."""
import json, sys, re
SF = json.load(open('/home/user/work/assets/sfm/credits.json'))
USED_SF = ['soup2', 'cake2', 'sedan2', 'volvo', 'tlight2', 'police', 'balloons', 'partyhat', 'wineglass', 'candle', 'placeset', 'pendant']
ph = {}
for f in ('/home/user/work/assets/ph.log',):
    for l in open(f):
        if l.startswith('CREDIT'):
            p = [x.strip() for x in l[6:].split('|')]; ph[p[0]] = p
for extra in [('brown_photostudio_02', 'Brown Photostudio 02', 'Sergej Majboroda'), ('herringbone_parquet', 'Herringbone Parquet', 'Poly Haven'),
              ('painted_plaster_wall', 'Painted Plaster Wall', 'Poly Haven'), ('marble_01', 'Marble 01', 'Poly Haven'), ('wood_floor_deck', 'Wood Floor Deck', 'Poly Haven'),
              ('asphalt_02', 'Asphalt 02', 'Poly Haven'), ('concrete_floor_02', 'Concrete Floor 02', 'Poly Haven'), ('red_brick_03', 'Red Brick 03', 'Poly Haven'),
              ('beige_wall_001', 'Beige Wall 001', 'Poly Haven')]:
    ph.setdefault(extra[0], list(extra))
USED_PH = ['round_wooden_table_01', 'painted_wooden_chair_01', 'dining_chair_02', 'Shelf_01', 'wine_bottles_01', 'potted_plant_01', 'potted_plant_02',
           'potted_plant_04', 'fancy_picture_frame_01', 'industrial_wall_sconce', 'sofa_02', 'modern_coffee_table_01', 'side_table_01',
           'standing_picture_frame_01', 'hanging_picture_frame_02', 'wall_clock', 'brown_photostudio_02', 'herringbone_parquet', 'painted_plaster_wall',
           'marble_01', 'wood_floor_deck', 'asphalt_02', 'concrete_floor_02', 'red_brick_03', 'beige_wall_001']
L = ['# CREDITS: FIC-002_v201 (The Restaurant That Serves Your Final Meal)', '',
     '## Characters', '- MAIN: Tripo 01a29ec3 (studio account), rig from C27 FortyFruitTree_v201 with the C32 hair/skin fix.',
     '- WOMAN, OLDER, SECOND: Tripo HD v3.5 cast, rigged on claude/cast-nl-rigs (studio account). Recolours/overlays in-house (scripts/f_perf.py).', '',
     '## Sketchfab models (via the Objaverse mirror), CC BY 4.0: credit in the video description + the 5 s on-screen line', '']
for k in USED_SF:
    c = SF[k]; L.append(f"- \"{c['title']}\" by {c['author']} ({c['author_profile']}) — CC BY 4.0 — {c['source']} — used as {k}")
L += ['', '## Poly Haven (CC0, polyhaven.com)', '']
for k in USED_PH:
    p = ph.get(k, [k, k, 'Poly Haven']); L.append(f"- {p[1]} — {p[2]} — CC0 — https://polyhaven.com/a/{k}")
L += ['', '## Sound effects', '- All SFX: Da Kras Films sfx_library (branch claude/sfx-library), CC0 1.0 (BigSoundBank / OpenGameArt / Freesound CC0). Clip list: scripts/sfx_pick.txt.',
      '', '## In-house', '- Menu, receipt, banner, sticker, ward label textures (scripts/make_tex.py, DejaVu fonts, Bitstream Vera licence), restaurant name THE LAST COURSE (fictional).',
      '- Counter, cloches, plates, hospital tray, rose, fork, popper, streamers, torch, police cap, airbag, glass cubes, buildings: procedural (scripts/).']
open(sys.argv[1], 'w').write('\n'.join(L) + '\n')
names = sorted({SF[k]['author'] for k in USED_SF})
print('CC-BY authors:', ', '.join(names))
