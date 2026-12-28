"""ESC-001 v201: procedural textures (PIL). python3 textures.py NE_DIR OUT_DIR
World map + US East Coast floor map from Natural Earth (public domain), laptop screens, ream wrapper, logo box decal,
trailer door (logo + MAX 20 t), email sheet (abstract text lines, nothing readable), flip-card faces."""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
NE, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
LOGO_D = os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')
LOGO_W = os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_white.png')
def font(px): return ImageFont.truetype(FONT, px)

def polys(path):
    g = json.load(open(path))
    for ft in g['features']:
        geo = ft['geometry']
        if geo['type'] == 'Polygon': yield [geo['coordinates'][0]]
        elif geo['type'] == 'MultiPolygon':
            for p in geo['coordinates']: yield [p[0]]
        elif geo['type'] == 'LineString': yield [geo['coordinates']]
        elif geo['type'] == 'MultiLineString':
            for l in geo['coordinates']: yield [l]

# ---------------------------------------------------------------- world map (2:1)
W, H = 2048, 1024
im = Image.new('RGB', (W, H), '#6CCBE3'); d = ImageDraw.Draw(im)
for x in range(0, W, 64): d.line([(x, 0), (x, H)], fill='#7DD3E8', width=2)
for y in range(0, H, 64): d.line([(0, y), (W, y)], fill='#7DD3E8', width=2)
for (ring,) in polys(f'{NE}/ne_110m_land.geojson'):
    pts = [((lon + 180) / 360 * W, (90 - lat) / 180 * H) for lon, lat in ring]
    if len(pts) > 2:
        d.polygon(pts, fill='#F3E6C4', outline='#2E7D8C')
        d.line(pts + [pts[0]], fill='#2E7D8C', width=3)
im.save(f'{OUT}/world_map.png')

# ---------------------------------------------------------------- US East Coast floor map, I-95 road band
LON0, LON1, LAT0, LAT1 = -88.0, -72.0, 24.0, 41.0
MW, MH = 3200, 4000                      # 16 m x 20 m in the hall -> 200 px / m
def P(lon, lat): return ((lon - LON0) / (LON1 - LON0) * MW, (LAT1 - lat) / (LAT1 - LAT0) * MH)
im = Image.new('RGB', (MW, MH), '#5EC4DE'); d = ImageDraw.Draw(im)
for (ring,) in polys(f'{NE}/ne_50m_land.geojson'):
    if not any(LON0 - 5 < lon < LON1 + 5 and LAT0 - 5 < lat < LAT1 + 5 for lon, lat in ring): continue
    pts = [P(lon, lat) for lon, lat in ring]
    d.polygon(pts, fill='#EFE3C2')
for (line,) in polys(f'{NE}/ne_50m_admin_1_states_provinces_lines.geojson'):
    if not any(LON0 - 2 < lon < LON1 + 2 and LAT0 - 2 < lat < LAT1 + 2 for lon, lat in line): continue
    d.line([P(lon, lat) for lon, lat in line], fill='#C9B48A', width=8)
for (ring,) in polys(f'{NE}/ne_50m_land.geojson'):
    if not any(LON0 - 5 < lon < LON1 + 5 and LAT0 - 5 < lat < LAT1 + 5 for lon, lat in ring): continue
    pts = [P(lon, lat) for lon, lat in ring]; d.line(pts + [pts[0]], fill='#2E7D8C', width=10)
# 1 m floor grid (painted lines) for scale cues
for x in range(0, MW, 200): d.line([(x, 0), (x, MH)], fill=None or '#00000000', width=0)
I95 = [(-77.04, 38.90), (-77.30, 38.30), (-77.44, 37.54), (-77.40, 36.70), (-77.79, 35.94), (-78.40, 35.45), (-78.88, 35.05),
       (-79.40, 34.62), (-79.76, 34.20), (-80.40, 33.50), (-80.95, 32.75), (-81.20, 32.10), (-81.50, 31.30), (-81.66, 30.33),
       (-81.35, 29.70), (-81.02, 29.21), (-80.75, 28.60), (-80.60, 28.08), (-80.38, 27.40), (-80.10, 26.70), (-80.13, 26.12), (-80.19, 25.76)]
pts = [P(*p) for p in I95]
d.line(pts, fill='#3A3D42', width=56, joint='curve')
for p in pts: d.ellipse([p[0] - 28, p[1] - 28, p[0] + 28, p[1] + 28], fill='#3A3D42')
d.line(pts, fill='#F2F2F2', width=4, joint='curve')
im = im.filter(ImageFilter.SMOOTH)
im.save(f'{OUT}/eastcoast_map.png')
json.dump({'lon': [LON0, LON1], 'lat': [LAT0, LAT1], 'px': [MW, MH], 'i95': I95}, open(f'{OUT}/eastcoast_map.json', 'w'))

# ---------------------------------------------------------------- laptop screens (16:10)
SW, SH = 1600, 1000
def wifi(d, cx, cy, s, col, width):
    for k, r in enumerate((1.0, 0.68, 0.36)):
        R = s * r; d.arc([cx - R, cy - R, cx + R, cy + R], 225, 315, fill=col, width=width)
    d.ellipse([cx - width, cy - width, cx + width, cy + width], fill=col)
def base_screen():
    im = Image.new('RGB', (SW, SH), '#EAF6FA'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SW, 70], fill='#1F6F8B')
    d.rectangle([0, 70, 360, SH], fill='#D3ECF3')
    for k in range(9):                                   # inbox rows: envelope icon + abstract lines
        y = 110 + k * 96
        d.rounded_rectangle([400, y, SW - 40, y + 80], 12, fill='#FFFFFF', outline='#BFE0EA', width=3)
        d.rectangle([425, y + 18, 485, y + 62], outline='#1F6F8B', width=5); d.line([(425, y + 18), (455, y + 42), (485, y + 18)], fill='#1F6F8B', width=5)
        d.rounded_rectangle([510, y + 20, 510 + 260 + (k * 53) % 200, y + 34], 7, fill='#7A8C93')
        d.rounded_rectangle([510, y + 48, 510 + 520 + (k * 97) % 300, y + 60], 6, fill='#B9C7CC')
    for k in range(6): d.rounded_rectangle([30, 110 + k * 70, 300 - (k * 37) % 90, 140 + k * 70], 10, fill='#9FCFDC')
    return im, d
im, d = base_screen(); wifi(d, SW - 70, 52, 36, '#FFFFFF', 7); im.save(f'{OUT}/screen_online.png')
im, d = base_screen()
ov = Image.new('RGBA', (SW, SH), (234, 246, 250, 170)); im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'))
d = ImageDraw.Draw(im)
cx, cy = SW // 2, SH // 2 - 40
d.rounded_rectangle([cx - 330, cy - 290, cx + 330, cy + 330], 40, fill='#FFFFFF', outline='#E23B3B', width=10)
wifi(d, cx, cy + 120, 230, '#9AA6AB', 34)
d.line([(cx - 120, cy - 150), (cx + 120, cy + 90)], fill='#E23B3B', width=46); d.line([(cx + 120, cy - 150), (cx - 120, cy + 90)], fill='#E23B3B', width=46)
d.rectangle([0, 0, SW, 70], fill='#E23B3B'); wifi(d, SW - 70, 52, 36, '#FFFFFF', 7)
d.line([(SW - 100, 18), (SW - 40, 66)], fill='#FFFFFF', width=7)
im.save(f'{OUT}/screen_offline.png')
im, d = base_screen()
d.rounded_rectangle([400, 100, SW - 40, SH - 40], 18, fill='#FFFFFF', outline='#BFE0EA', width=4)
for k in range(10): d.rounded_rectangle([450, 160 + k * 52, 450 + 900 - (k * 131) % 420, 182 + k * 52], 10, fill='#C3CFD3')
d.rounded_rectangle([SW - 520, SH - 230, SW - 90, SH - 90], 40, fill='#2BB673')
d.polygon([(SW - 470, SH - 160), (SW - 400, SH - 210), (SW - 400, SH - 110)], fill='#FFFFFF')
d.text((SW - 375, SH - 160), 'REPLY', font=font(78), fill='#FFFFFF', anchor='lm')
d.rectangle([0, 0, SW, 70], fill='#E23B3B'); wifi(d, SW - 70, 52, 36, '#FFFFFF', 7)
im.save(f'{OUT}/screen_reply.png')

# ---------------------------------------------------------------- ream wrapper (box-projected onto a 0.30 x 0.21 x 0.05 ream)
logo = Image.open(LOGO_D).convert('RGBA'); logoW = Image.open(LOGO_W).convert('RGBA')
im = Image.new('RGB', (1024, 512), '#F7F3EA'); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1024, 70], fill='#E8B33A'); d.rectangle([0, 442, 1024, 512], fill='#E8B33A')
d.rectangle([0, 230, 1024, 282], fill='#EDE6D6')          # v205: plain wrapper (no logo, director audit)
im.save(f'{OUT}/ream_wrap.png')
# box decal (kraft cardboard with the logo)
im = Image.new('RGB', (1024, 1024), '#C89B63'); d = ImageDraw.Draw(im)
for y in range(0, 1024, 9): d.line([(0, y), (1024, y)], fill='#C3955D', width=1)
d.rectangle([0, 470, 1024, 554], fill='#B98B55')
im.save(f'{OUT}/box_logo.png')                              # v205: plain kraft (no logo)

# ---------------------------------------------------------------- trailer rear doors (2.5 x 2.7 m): logo upper half, MAX 20 t stencil
im = Image.new('RGB', (1250, 1350), '#F4F4F0'); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1250, 1350], outline='#B8BCBF', width=18)
d.line([(625, 0), (625, 1350)], fill='#9EA3A6', width=10)
for x in (300, 950):
    d.rectangle([x - 14, 0, x + 14, 1350], fill='#C9CDCF')
d.rounded_rectangle([300, 640, 950, 860], 30, fill='#E8B33A')   # v205: no logo on the trailer door
d.text((625, 752), 'MAX 20 t', font=font(150), fill='#1E1E1E', anchor='mm')
im.save(f'{OUT}/trailer_door.png')
# trailer side panel (plain with a teal stripe + small logo)
im = Image.new('RGB', (2048, 512), '#F4F4F0'); d = ImageDraw.Draw(im)
d.rectangle([0, 380, 2048, 430], fill='#2E9BAA')
lg = logo.resize((560, 240)); im.paste(lg, (744, 90), lg)
im.save(f'{OUT}/trailer_side.png')

# ---------------------------------------------------------------- email sheet (A4, abstract lines, envelope mark)
im = Image.new('RGB', (840, 1188), '#FFFFFF'); d = ImageDraw.Draw(im)
d.rectangle([60, 60, 160, 130], outline='#2E9BAA', width=8); d.line([(60, 60), (110, 100), (160, 60)], fill='#2E9BAA', width=8)
d.rounded_rectangle([190, 70, 560, 92], 10, fill='#8A979C'); d.rounded_rectangle([190, 108, 470, 124], 8, fill='#B6C2C6')
d.line([(60, 170), (780, 170)], fill='#D6DEE0', width=4)
for k in range(24):
    w = 720 - (k * 173) % 260 if (k + 1) % 6 else 300
    d.rounded_rectangle([60, 210 + k * 38, 60 + w, 226 + k * 38], 8, fill='#B9C5C9')
im.save(f'{OUT}/email_sheet.png')

# ---------------------------------------------------------------- reader-figure shirt tints and misc
print('TEXTURES', sorted(os.listdir(OUT)))
