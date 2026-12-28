"""All in-house UI / ad / document textures for LicensedIdentity v201 (fictional brands only).
python3 ui_gen.py PORTRAIT_DIR OUT_DIR"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
PD, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
R = random.Random(5)
def F(sz): return ImageFont.truetype(FONT, sz)
def P(name): return Image.open(os.path.join(PD, name)).convert('RGBA')
def grad(w, h, c0, c1, vertical=True):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for i in range(h if vertical else w):
        t = i / max(1, (h if vertical else w) - 1); c = tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3))
        d.line([(0, i), (w, i)] if vertical else [(i, 0), (i, h)], fill=c)
    return im
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def paste_face(im, face, box, crop=(0.18, 0.08, 0.82, 0.92)):
    w, h = face.size; f = face.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    bw, bh = box[2] - box[0], box[3] - box[1]
    f = ImageOps.contain(f, (bw, bh)); im.paste(f, (box[0] + (bw - f.size[0]) // 2, box[3] - f.size[1]), f)
def text(d, xy, s, sz, fill, anchor='la'):
    d.text(xy, s, font=F(sz), fill=fill, anchor=anchor)
def save(im, name): im.convert('RGB').save(os.path.join(OUT, name), quality=92)

# ---------------- ad mock-ups (12 for the screen wall, also used on the tablet)
ADS = [('AURA', 'RUN YOUR CITY', '#FF5A36', '#FFB13B', 'p_smile.png'), ('NOVA MOBILE', 'ALWAYS ON', '#1E3C72', '#2CD3D9', 'p_cool.png'),
       ('ZIPPY', 'DELIVERED IN 10', '#7B2FF7', '#F107A3', 'p_grin34.png'), ('SHADOW RUN', 'NEW SEASON', '#0F2027', '#2C5364', 'p_serious.png'),
       ('PURE', 'FRESH EVERY DAY', '#11998E', '#38EF7D', 'p_smile.png'), ('VOLT', 'CHARGE AHEAD', '#232526', '#FFD200', 'p_wow.png'),
       ('HALO BANK', 'SAVE SMARTER', '#0B486B', '#3B8D99', 'p_neutral.png'), ('MINTO', 'COOL BREATH', '#00B4DB', '#C9FFBF', 'p_grin34.png'),
       ('SKYLINE', 'FLY FOR LESS', '#2193B0', '#6DD5ED', 'p_cool.png'), ('BOLT TAXI', 'RIDE NOW', '#F7971E', '#FFD200', 'p_smile.png'),
       ('ECHO AI', 'ASK ME ANYTHING', '#141E30', '#2CD3D9', 'p_neutral.png'), ('FLEXI GYM', 'NO EXCUSES', '#CB356B', '#BD3F32', 'p_wow.png')]
for i, (brand, tag, c0, c1, face) in enumerate(ADS):
    W, H = 1024, 512
    im = grad(W, H, hexc(c0), hexc(c1), vertical=False).convert('RGBA'); d = ImageDraw.Draw(im)
    for k in range(6):
        cx_, cy_, r_ = R.randint(0, W), R.randint(0, H), R.randint(80, 400); d.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], outline=(255, 255, 255, 30), width=3)
    paste_face(im, P(face), (520, 10, 1010, 512))
    text(d, (50, 150), brand, 92 if len(brand) < 8 else 70, (255, 255, 255)); text(d, (54, 270), tag, 40, (255, 255, 255, 230))
    d.rounded_rectangle([54, 350, 300, 420], 30, fill=(255, 255, 255)); text(d, (177, 385), 'LEARN MORE', 26, hexc(c0), 'mm')
    save(im, f'ad_{i:02d}.png')
# the billboard (portrait-ish 2:1, AURA sneaker)
im = grad(2048, 1024, hexc('#FF5A36'), hexc('#FFB13B'), vertical=False).convert('RGBA'); d = ImageDraw.Draw(im)
paste_face(im, P('p_grin34.png'), (1000, 0, 2040, 1024)); text(d, (110, 300), 'AURA', 260, (255, 255, 255)); text(d, (120, 590), 'RUN YOUR CITY', 90, (255, 255, 255))
save(im, 'billboard.png')
# ---------------- EMP monitor: likeness catalogue with his face mesh
im = Image.new('RGB', (1280, 720), (12, 22, 30)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1280, 70], fill=(18, 40, 52)); text(d, (30, 18), 'ECHOSELF  ·  LIKENESS STUDIO', 34, (191, 246, 255))
f = P('p_neutral.png').resize((520, 520)); im.paste(f, (60, 120), f)
for x in range(60, 580, 26): d.line([(x, 120), (x, 640)], fill=(44, 211, 217), width=1)
for y in range(120, 640, 26): d.line([(60, y), (580, y)], fill=(44, 211, 217), width=1)
for k in range(9):
    y = 130 + k * 60; d.rounded_rectangle([640, y, 1240, y + 48], 8, fill=(22, 50, 64)); text(d, (660, y + 10), f'MODEL #{4471 + k}   ·   {R.choice(["AD", "GAME", "VOICE", "AVATAR"])}', 26, (200, 236, 240))
    d.rectangle([1160, y + 14, 1220, y + 34], fill=(56, 239, 125) if k % 3 else (255, 210, 0))
save(im, 'emp_monitor.png')
# ---------------- wall pad (idle / invalid / ok) + elevator indicator atlas (12..1 + open)
def pad(name, col, label):
    im = Image.new('RGB', (360, 600), (8, 14, 18)); d = ImageDraw.Draw(im)
    cx, cy = 180, 250
    for r in range(20, 150, 14): d.arc([cx - r, cy - r * 1.25, cx + r, cy + r * 1.25], 200 + r % 40, 520 - r % 30, fill=col, width=5)
    text(d, (180, 470), label, 30 if len(label) < 14 else 26, col, 'mm'); save(im, name)
pad('pad_idle.png', (44, 211, 217), 'PLACE THUMB'); pad('pad_invalid.png', (255, 59, 48), 'FINGERPRINT INVALID'); pad('pad_ok.png', (56, 239, 125), 'MATCH')
im = Image.new('RGB', (360, 120 * 13), (6, 8, 10)); d = ImageDraw.Draw(im)
for k in range(13):
    y = 60 + 120 * k
    d.polygon([(70, y - 22), (130, y - 22), (100, y + 22)], fill=(255, 170, 60))
    text(d, (230, y), str(12 - k) if k < 12 else 'L', 78, (255, 170, 60), 'mm')
save(im, 'elev_atlas.png')

def rr(d, box, r, **k): d.rounded_rectangle(box, r, **k)
BLUE = (44, 211, 217); LIME = (150, 255, 60); RED = (255, 59, 48); GREEN = (56, 239, 125)
# ---------------- game screen (16:9): a hero with his face doing a victory pose (flat ad-style frame)
im = grad(1280, 720, hexc('#1A0B3B'), hexc('#5B1FA6')).convert('RGBA'); d = ImageDraw.Draw(im)
for k in range(40): d.line([(R.randint(0, 1280), R.randint(0, 400)), (R.randint(0, 1280), R.randint(400, 720))], fill=(255, 80, 200, 60), width=2)
d.rectangle([0, 560, 1280, 720], fill=(30, 15, 60)); paste_face(im, P('p_wide.png'), (380, 60, 900, 600), crop=(0.1, 0.0, 0.9, 1.0))
text(d, (40, 30), 'SHADOW RUN', 64, (255, 230, 80)); text(d, (1240, 40), 'SCORE 98450', 40, (255, 255, 255), 'ra')
rr(d, [40, 620, 440, 660], 10, fill=(80, 40, 120)); rr(d, [40, 620, 400, 660], 10, fill=(80, 255, 140)); text(d, (1240, 640), 'PLAYER 1', 36, (255, 255, 255), 'rm')
save(im, 'game.png')
# ---------------- rally banner + placards
im = Image.new('RGB', (2000, 400), (29, 63, 138)); d = ImageDraw.Draw(im); text(d, (1000, 200), 'VOTE 9  ·  CITY FIRST', 170, (255, 255, 255), 'mm'); save(im, 'banner.png')
for k, (s_, bg, fg) in enumerate((('VOTE 9', (255, 255, 255), (29, 63, 138)), ('CITY FIRST', (29, 63, 138), (255, 255, 255)), ('VOTE 9', (230, 57, 70), (255, 255, 255)), ('YES!', (255, 210, 0), (20, 20, 20)))):
    im = Image.new('RGB', (620, 420), bg); d = ImageDraw.Draw(im); text(d, (310, 210), s_, 120 if len(s_) < 7 else 90, fg, 'mm'); save(im, f'placard_{k}.png')
# ---------------- whiteboard
im = Image.new('RGB', (1720, 920), (246, 247, 245)); d = ImageDraw.Draw(im)
for k, (t_, c) in enumerate((('Q4 LIKENESS PIPELINE', (20, 60, 140)), ('· 4471 new faces', (30, 30, 30)), ('· voice clones +38%', (30, 30, 30)), ('· resale to partners', (180, 30, 30)))):
    text(d, (80, 90 + k * 140), t_, 64 if k == 0 else 54, c)
for k in range(5): rr(d, [1150 + (k % 2) * 260, 120 + (k // 2) * 230, 1370 + (k % 2) * 260, 320 + (k // 2) * 230], 6, fill=[(255, 236, 120), (255, 190, 210), (170, 230, 255)][k % 3])
save(im, 'whiteboard.png')
# ---------------- tablet: mock-up triptych, payout counter, contract pages, permission rows
def tablet_bg(): im = Image.new('RGB', (1200, 1600), (245, 247, 249)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 1200, 120], fill=(14, 46, 53)); text(d, (60, 60), 'ECHOSELF', 56, (191, 246, 255), 'lm'); return im, d
im, d = tablet_bg(); text(d, (600, 220), 'YOUR FACE, EVERYWHERE', 64, (14, 46, 53), 'mm')
for k, (nm, y) in enumerate((('billboard.png', 330), ('game.png', 760), ('ad_10.png', 1180))):
    a = Image.open(os.path.join(OUT, nm)).convert('RGB'); a = ImageOps.fit(a, (1000, 360)); im.paste(a, (100, y)); d.rectangle([100, y, 1100, y + 360], outline=(44, 211, 217), width=6)
save(im, 'tablet_mockups.png')
im, d = tablet_bg(); text(d, (600, 260), 'CONTRACT  #4471', 72, (14, 46, 53), 'mm')
for k in range(14): d.line([(120, 380 + k * 52), (1080 - (k * 37) % 300, 380 + k * 52)], fill=(160, 170, 175), width=12)
text(d, (120, 1180), 'SIGNATURE', 40, (90, 100, 110)); d.line([(120, 1400), (1080, 1400)], fill=(30, 30, 30), width=4)
pts = [(160 + i * 18, 1330 - int(60 * math.sin(i * 0.55) * math.exp(-i / 40.0))) for i in range(48)]; d.line(pts, fill=(20, 60, 160), width=8)
save(im, 'tablet_contract.png')
rows = ['FACE', 'VOICE', 'FINGERPRINTS', 'NAME']
for n in range(5):
    im, d = tablet_bg(); text(d, (600, 230), 'PERMISSIONS GRANTED', 70, (14, 46, 53), 'mm')
    for k, r in enumerate(rows):
        y = 380 + k * 270; on = k < n
        rr(d, [80, y, 1120, y + 220], 30, fill=(232, 250, 222) if on else (236, 239, 242))
        rr(d, [120, y + 50, 240, y + 170], 18, outline=(60, 200, 40) if on else (150, 160, 165), width=10)
        if on: d.line([(140, y + 110), (180, y + 150), (225, y + 70)], fill=(60, 200, 40), width=16)
        text(d, (290, y + 110), r if r != 'NAME' else 'NAME  ·  THEO MARLOW', 66 if r != 'NAME' else 54, (14, 46, 53), 'lm')
    save(im, f'tablet_perm_{n}.png')
im, d = tablet_bg(); text(d, (600, 300), 'NEW LICENSEE', 80, (14, 46, 53), 'mm'); f = P('p_cold.png').resize((520, 520)); im.paste(f, (340, 420), f)
rr(d, [300, 1000, 900, 1120], 40, fill=(150, 255, 60)); text(d, (600, 1060), 'TRANSFER LIKENESS', 44, (14, 46, 53), 'mm'); save(im, 'tablet_licensee.png')
# ---------------- phone screens (9:19.5) ; payout counter atlas (8 values)
def phone_bg(c=(10, 18, 24)): im = Image.new('RGB', (600, 1300), c); d = ImageDraw.Draw(im); text(d, (40, 40), '9:41', 34, (230, 230, 230)); return im, d
vals = ['$0', '$1,240', '$5,800', '$12,450', '$24,900', '$36,300', '$48,900', '$48,900']
at = Image.new('RGB', (600, 1300 * len(vals)))
for k, v in enumerate(vals):
    im, d = phone_bg((8, 30, 26)); text(d, (300, 300), 'ECHOSELF PAY', 44, (150, 255, 60), 'mm'); text(d, (300, 560), v, 120, (255, 255, 255), 'mm')
    text(d, (300, 700), 'earned from your likeness', 32, (170, 200, 190), 'mm')
    for j in range(5): rr(d, [60, 820 + j * 90, 540, 890 + j * 90], 14, fill=(20, 52, 44)); text(d, (90, 855 + j * 90), f'+ ${(j + 3) * 37 + k * 11}  ·  {["AD", "GAME", "VOICE", "AVATAR", "AD"][j]}', 30, (150, 255, 60), 'lm')
    at.paste(im, (0, 1300 * k))
at.save(os.path.join(OUT, 'phone_pay_atlas.png'))
im, d = phone_bg((240, 244, 247)); text(d, (300, 160), 'Assistant', 44, (20, 30, 40), 'mm'); f = P('p_smile.png').resize((380, 380)); im.paste(f, (110, 260), f)
rr(d, [60, 720, 540, 880], 40, fill=(44, 211, 217)); text(d, (300, 800), 'Weather today: sunny', 36, (255, 255, 255), 'mm'); save(im, 'phone_assistant.png')
im, d = phone_bg((250, 250, 250)); text(d, (300, 200), 'shared clip', 36, (60, 60, 60), 'mm'); f = P('p_serious.png').resize((520, 520)).filter(ImageFilter.GaussianBlur(4)); im.paste(f, (40, 330), f)
d.rectangle([40, 330, 560, 850], outline=(255, 59, 48), width=8); text(d, (300, 930), 'THIEF?!', 80, (255, 59, 48), 'mm'); save(im, 'phone_thief.png')
im, d = phone_bg((12, 24, 40))
for k in range(12): rr(d, [50 + (k % 4) * 130, 250 + (k // 4) * 150, 150 + (k % 4) * 130, 350 + (k // 4) * 150], 26, fill=[(60, 90, 160), (200, 80, 60), (60, 160, 110), (220, 180, 50)][k % 4])
rr(d, [180, 700, 420, 940], 50, fill=(20, 120, 90)); text(d, (300, 820), 'CS', 90, (255, 255, 255), 'mm'); text(d, (300, 990), 'CIVIC SAVINGS', 34, (230, 240, 240), 'mm'); save(im, 'phone_home.png')
im, d = phone_bg((235, 237, 240)); rr(d, [140, 420, 460, 740], 160, outline=(140, 140, 140), width=18); d.line([(200, 680), (400, 480)], fill=(140, 140, 140), width=18)
text(d, (300, 860), 'ACCOUNT', 70, (90, 90, 95), 'mm'); text(d, (300, 950), 'UNAVAILABLE', 70, (90, 90, 95), 'mm'); text(d, (300, 1080), '$48,900', 50, (170, 170, 175), 'mm'); save(im, 'phone_unavailable.png')
# ---------------- licence card + passport page (the other man's photo)
im = Image.new('RGB', (856, 540), (222, 236, 246)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 856, 90], fill=(30, 80, 150)); text(d, (30, 45), 'DRIVER LICENSE', 46, (255, 255, 255), 'lm')
f = P('p_neutral.png').resize((280, 280)); im.paste(f, (40, 150), f)
for k, t_ in enumerate(('THEO MARLOW', 'DOB 04-11-1991', 'CLASS C', 'EXP 2031')): text(d, (360, 170 + k * 70), t_, 40 if k == 0 else 32, (20, 30, 50))
save(im, 'licence.png')
im2 = im.copy(); d2 = ImageDraw.Draw(im2); rr(d2, [20, 110, 836, 520], 20, outline=(255, 59, 48), width=10); text(d2, (600, 470), 'NO MATCH', 60, (255, 59, 48), 'mm'); save(im2, 'licence_nomatch.png')
im = Image.new('RGB', (1000, 700), (238, 230, 214)); d = ImageDraw.Draw(im)
for k in range(30): d.line([(0, k * 24), (1000, k * 24 + 40)], fill=(228, 218, 200), width=2)
f = P('p_other.png').resize((340, 340)); im.paste(f, (50, 120), f); text(d, (50, 50), 'PASSPORT', 44, (110, 60, 50))
for k, t_ in enumerate(('SURNAME  MARLOW', 'GIVEN  THEO', 'NATIONALITY  ·  ·  ·', 'DATE OF BIRTH  04 NOV 1991')): text(d, (430, 150 + k * 80), t_, 34, (40, 40, 50))
text(d, (50, 600), 'P<MARLOW<<THEO<<<<<<<<<<<<<<<<', 36, (60, 60, 70)); save(im, 'passport_page.png')
im = Image.new('RGB', (600, 860), (120, 30, 40)); d = ImageDraw.Draw(im); text(d, (300, 220), 'PASSPORT', 64, (226, 196, 120), 'mm'); d.ellipse([200, 360, 400, 560], outline=(226, 196, 120), width=8); save(im, 'passport_cover.png')
# ---------------- laptop screens: search, results grid (ads -> cctv), bulletin
def lap_bg(): im = Image.new('RGB', (1440, 900), (246, 247, 249)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 1440, 90], fill=(32, 36, 44)); return im, d
im, d = lap_bg(); text(d, (720, 330), 'FINDFACE', 110, (32, 36, 44), 'mm'); rr(d, [320, 440, 1120, 530], 45, outline=(160, 170, 180), width=5)
f = P('p_neutral.png').resize((80, 80)); im.paste(f, (340, 445), f); text(d, (450, 485), 'search by face', 36, (150, 155, 160), 'lm'); save(im, 'laptop_search.png')
for n, kind in ((0, 'ads'), (1, 'cctv')):
    im, d = lap_bg(); text(d, (40, 45), 'FINDFACE  ·  2,418 results', 40, (230, 230, 230), 'lm')
    for k in range(12):
        x = 40 + (k % 4) * 350; y = 120 + (k // 4) * 255
        if kind == 'ads' or k in (0, 3, 5, 10):
            a = Image.open(os.path.join(OUT, f'ad_{k:02d}.png')).convert('RGB'); a = ImageOps.fit(a, (330, 235)); im.paste(a, (x, y))
        else:
            c = Image.new('RGB', (330, 235), (40, 46, 50)); dc = ImageDraw.Draw(c); f = P('p_serious.png').convert('L').resize((180, 180)).filter(ImageFilter.GaussianBlur(2))
            c.paste(f.convert('RGB'), (75, 50), f.convert('L').point(lambda v: 255 if v > 3 else 0)); dc.text((10, 8), f'CAM 0{k % 9}  02:1{k}', font=F(20), fill=(230, 230, 230)); dc.ellipse([300, 10, 318, 28], fill=(255, 40, 40))
            im.paste(c, (x, y))
    save(im, f'laptop_results_{kind}.png')
im, d = lap_bg(); d.rectangle([0, 90, 1440, 190], fill=(20, 40, 90)); text(d, (40, 140), 'CITY POLICE  ·  HOMICIDE INVESTIGATION', 50, (255, 255, 255), 'lm')
f = P('p_serious.png').resize((420, 420)); im.paste(f, (60, 230), f); text(d, (540, 260), 'WANTED FOR QUESTIONING', 50, (180, 20, 20))
for k in range(6): d.line([(540, 360 + k * 50), (1360 - k * 60, 360 + k * 50)], fill=(170, 175, 180), width=14)
alley = Image.new('RGB', (380, 240), (200, 196, 188)); da = ImageDraw.Draw(alley); da.polygon([(0, 240), (130, 60), (250, 60), (380, 240)], fill=(150, 146, 140))
for k in range(-2, 8): da.line([(k * 60, 200), (k * 60 + 120, 120)], fill=(255, 215, 0), width=14)
im.paste(alley, (540, 640)); save(im, 'laptop_bulletin.png')
# ---------------- holo / verdict panels (RGBA, alpha for emissive planes)
def panel(name, lines, col, w=1400, h=420):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, [8, 8, w - 8, h - 8], 36, fill=col + (70,), outline=col + (255,), width=10)
    for k, t_ in enumerate(lines): text(d, (w // 2, h // 2 + (k - (len(lines) - 1) / 2) * 140), t_, 120, (255, 255, 255, 255), 'mm')
    im.save(os.path.join(OUT, name))
panel('panel_notrecognized.png', ['IDENTITY', 'NOT RECOGNIZED'], RED); panel('panel_verified.png', ['IDENTITY', 'VERIFIED'], GREEN)
# v203: the door scanner screen (opaque, dark) in its three states: idle, NOT RECOGNIZED, VERIFIED
for nm_, ln_, col_ in (('door_idle.png', ['ECHOSELF', 'SECURE ACCESS'], BLUE), ('door_notrecognized.png', ['IDENTITY', 'NOT RECOGNIZED'], RED), ('door_verified.png', ['IDENTITY', 'VERIFIED'], GREEN)):
    im_ = Image.new('RGB', (1400, 420), (8, 12, 16)); d_ = ImageDraw.Draw(im_); rr(d_, [20, 20, 1380, 400], 30, fill=tuple(int(c * 0.22) for c in col_), outline=col_, width=10)
    for k_, t_ in enumerate(ln_): text(d_, (700, 210 + (k_ - 0.5) * 140), t_, 120, (255, 255, 255), 'mm')
    im_.save(os.path.join(OUT, nm_))
panel('panel_match.png', ['MATCH 99.2%'], RED, 1000, 260); panel('panel_viral.png', ['VIRAL  ·  4.2M'], RED, 1100, 260)
panel('panel_wanted.png', ['WANTED'], RED, 1000, 300)
im = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rr(d, [6, 6, 506, 250], 60, fill=(150, 255, 60, 230)); text(d, (256, 128), '+$', 150, (10, 40, 10, 255), 'mm'); im.save(os.path.join(OUT, 'plus_dollar.png'))
for nm, col in (('icon_face', BLUE), ('icon_voice', BLUE), ('icon_print', BLUE), ('icon_name', BLUE)):
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([16, 16, 496, 496], outline=col + (255,), width=14)
    if nm == 'icon_face': d.ellipse([150, 110, 362, 360], outline=col + (255,), width=14); d.arc([190, 230, 322, 320], 20, 160, fill=col + (255,), width=12)
    if nm == 'icon_voice':
        for k in range(9): hh = int(40 + 140 * abs(math.sin(k * 1.3))); d.line([(120 + k * 34, 256 - hh), (120 + k * 34, 256 + hh)], fill=col + (255,), width=16)
    if nm == 'icon_print':
        for r in range(30, 200, 26): d.arc([256 - r, 256 - r * 1.2, 256 + r, 256 + r * 1.2], 200, 520, fill=col + (255,), width=10)
    if nm == 'icon_name': text(d, (256, 256), 'TM', 200, col + (255,), 'mm')
    im.save(os.path.join(OUT, nm + '.png'))
# CCTV HUD + phone-video chrome (RGBA overlays, 9:16)
im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for (x, y, dx, dy) in ((60, 60, 1, 1), (1020, 60, -1, 1), (60, 1380, 1, -1), (1020, 1380, -1, -1)): d.line([(x, y), (x + 120 * dx, y)], fill=(255, 255, 255, 230), width=8); d.line([(x, y), (x, y + 120 * dy)], fill=(255, 255, 255, 230), width=8)
text(d, (90, 110), 'CAM 04  ·  CIVIC SAVINGS', 44, (255, 255, 255, 240)); text(d, (90, 170), '2026-11-02  02:14:37', 40, (255, 255, 255, 240))
d.ellipse([900, 105, 950, 155], fill=(255, 40, 40, 255)); text(d, (965, 130), 'REC', 44, (255, 255, 255, 240), 'lm')
for y in range(0, 1920, 6): d.line([(0, y), (1080, y)], fill=(0, 0, 0, 28), width=2)
im.save(os.path.join(OUT, 'hud_cctv.png'))
im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 1080, 150], fill=(0, 0, 0, 110)); text(d, (60, 75), '‹', 80, (255, 255, 255, 255), 'lm')
text(d, (540, 75), 'shared video', 44, (255, 255, 255, 255), 'mm'); d.ellipse([930, 50, 980, 100], fill=(255, 40, 40, 255))
rr(d, [60, 1330, 1020, 1342], 6, fill=(255, 255, 255, 120)); rr(d, [60, 1330, 640, 1342], 6, fill=(255, 40, 40, 255)); im.save(os.path.join(OUT, 'hud_phone.png'))
print('UI_DONE')
# ---------------- atlases (vertical stacks; row 0 at the top) for keyed screen swaps
def atlas(name, files, size):
    at = Image.new('RGB', (size[0], size[1] * len(files)))
    for k, f in enumerate(files):
        im = Image.open(os.path.join(OUT, f)).convert('RGB')
        if f == 'phone_pay_atlas.png': pass
        at.paste(ImageOps.fit(im, size), (0, size[1] * k))
    at.save(os.path.join(OUT, name), quality=92); print(name, len(files))
pay = Image.open(os.path.join(OUT, 'phone_pay_atlas.png'))
for k in range(7): pay.crop((0, 1300 * k, 600, 1300 * (k + 1))).save(os.path.join(OUT, f'phone_pay_{k}.png'))
atlas('atlas_phone.png', [f'phone_pay_{k}.png' for k in range(7)] + ['phone_home.png', 'phone_unavailable.png'], (600, 1300))
atlas('atlas_tablet.png', ['tablet_mockups.png', 'tablet_contract.png'] + [f'tablet_perm_{n}.png' for n in range(5)] + ['tablet_licensee.png'], (1200, 1600))
atlas('atlas_laptop.png', ['laptop_search.png', 'laptop_results_ads.png', 'laptop_results_cctv.png', 'laptop_bulletin.png'], (1440, 900))
atlas('atlas_pad.png', ['pad_idle.png', 'pad_invalid.png', 'pad_ok.png'], (360, 600))
im = Image.open(os.path.join(OUT, 'emp_monitor.png')).convert('RGB'); d = ImageDraw.Draw(im)
d.rectangle([0, 600, 1280, 720], fill=(14, 52, 34)); text(d, (40, 660), 'THEO MARLOW', 54, (255, 255, 255), 'lm'); text(d, (1240, 660), 'VERIFIED  ·  MATCH 100%', 38, (56, 239, 125), 'rm')   # v203: a status bar in the UI, not a floating pill
im.save(os.path.join(OUT, 'emp_name.png'))
atlas('atlas_emp.png', ['emp_monitor.png', 'emp_name.png'], (1280, 720))
atlas('atlas_licence.png', ['licence.png', 'licence_nomatch.png'], (856, 540))
