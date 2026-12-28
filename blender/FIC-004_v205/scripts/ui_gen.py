"""FIC-004 screen / label / paper textures (PIL).  python3 ui_gen.py OUT_DIR
Clean LETHE corporate UI: white + teal, cyan accents; lime = 'this one', red = guilt/alarm. Text never mirrored (planes are UV'd
so +U reads left-to-right from the front)."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FRB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def F(p, s): return ImageFont.truetype(p, s)
TEAL = (16, 132, 140); DTEAL = (8, 52, 66); CYAN = (60, 230, 255); WHITE = (250, 252, 252); LIME = (170, 255, 40)
RED = (255, 52, 64); PINK = (255, 90, 170); ORANGE = (255, 150, 40); INK = (24, 34, 44); GREY = (120, 136, 146); GREEN = (40, 220, 120)

def new(w, h, col=WHITE): return Image.new('RGB', (w, h), col)
def ctext(d, xy, t, font, fill, anchor='mm'): d.text(xy, t, font=font, fill=fill, anchor=anchor)
def rr(d, box, r, fill=None, outline=None, width=1): d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
def glow_box(im, box, col, width=10, r=24, blur=14):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); rr(gd, box, r, outline=col + (255,), width=width)
    g2 = g.filter(ImageFilter.GaussianBlur(blur)); im.paste(g2, (0, 0), g2); im.paste(g, (0, 0), g)
def save(im, n): im.save(os.path.join(OUT, n + '.png'))

def droplet(d, cx, cy, s, col):
    d.ellipse((cx - s, cy - s * 0.2, cx + s, cy + s * 1.8), fill=col)
    d.polygon([(cx - s * 0.93, cy + s * 0.4), (cx, cy - s * 1.4), (cx + s * 0.93, cy + s * 0.4)], fill=col)

def wordmark(d, cx, cy, size, col=TEAL, drop=CYAN):
    f = F(FB, size); d.text((cx, cy), 'LETHE', font=f, fill=col, anchor='mm')
    w = d.textlength('LETHE', font=f); ex = cx + w / 2 - size * 0.32
    droplet(d, ex, cy - size * 0.95, size * 0.13, drop)

def bg_grad(w, h, top, bot):
    im = new(w, h)
    for y in range(h):
        t = y / (h - 1); im.paste(tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)), (0, y, w, y + 1))
    return im

# ---------- lobby ad screen (landscape 1600x900): 0 brand, 1 headline, 2 headline + red outline on GUILT
for k in range(3):
    im = bg_grad(1600, 900, (232, 250, 250), (180, 232, 236)); d = ImageDraw.Draw(im)
    # molecule
    import random; rnd = random.Random(4)
    pts = [(1180 + 200 * math.cos(a), 430 + 200 * math.sin(a)) for a in [i * 1.047 + 0.3 for i in range(6)]] + [(1180, 430)]
    for p in pts[:-1]: d.line([p, pts[-1]], fill=(120, 200, 210), width=10)
    for i, p in enumerate(pts): d.ellipse((p[0] - 46, p[1] - 46, p[0] + 46, p[1] + 46), fill=CYAN if i % 2 else TEAL)
    wordmark(d, 470, 300, 170)
    if k >= 1:
        ctext(d, (470, 520), 'GUILT REMOVAL', F(FB, 86), INK); ctext(d, (470, 620), 'PROCEDURE', F(FB, 86), INK)
        ctext(d, (470, 730), 'Feel nothing. Live freely.', F(FR, 40), GREY)
        if k == 2:
            f = F(FB, 86); w = d.textlength('GUILT REMOVAL', font=f); x0 = 470 - w / 2; gw = d.textlength('GUILT', font=f)
            glow_box(im, (x0 - 18, 466, x0 + gw + 18, 576), RED, 9, 18)
    else:
        ctext(d, (470, 520), 'A NEW KIND OF MEDICINE', F(FB, 54), INK)
    save(im, f'ad_{k}')

# ---------- procedure monitor: client cards (landscape 1200x750); 0 idle, 1..3 cards
def card(n, label, col, conf=False, hl=False):
    im = bg_grad(1200, 750, (14, 40, 52), (8, 26, 36)); d = ImageDraw.Draw(im)
    wordmark(d, 150, 60, 44, CYAN, WHITE); ctext(d, (1050, 60), 'CLIENT FILE', F(FRB, 30), (150, 200, 210))
    rr(d, (60, 120, 1140, 700), 28, fill=(22, 60, 74), outline=col, width=6)
    # ghost silhouette (no face)
    sx, sy = 300, 420
    d.ellipse((sx - 85, sy - 210, sx + 85, sy - 40), fill=(90, 130, 145)); d.rounded_rectangle((sx - 170, sy - 20, sx + 170, sy + 260), 120, fill=(90, 130, 145))
    ctext(d, (sx, sy - 120), '?', F(FB, 120), (40, 70, 84))
    d.text((520, 190), f'CLIENT {n}', font=F(FB, 64), fill=WHITE)
    d.text((520, 300), label, font=F(FB, 72), fill=col)
    d.text((520, 420), 'GUILT LEVEL', font=F(FRB, 34), fill=(150, 200, 210))
    rr(d, (520, 470, 1090, 520), 25, fill=(30, 50, 60)); rr(d, (520, 470, 1080, 520), 25, fill=RED)
    d.text((520, 560), 'STATUS: SCHEDULED FOR REMOVAL', font=F(FRB, 30), fill=(200, 220, 225))
    if conf:
        rr(d, (520, 615, 930, 675), 12, fill=ORANGE); ctext(d, (725, 645), 'CONFIDENTIAL', F(FB, 36), INK)
    return im
save(card('0412', 'HOMICIDE', RED), 'card_1'); save(card('0413', 'INFIDELITY', PINK), 'card_2'); save(card('0415', 'FRAUD', ORANGE, True), 'card_3')
im = bg_grad(1200, 750, (14, 40, 52), (8, 26, 36)); d = ImageDraw.Draw(im); wordmark(d, 600, 330, 150, CYAN, WHITE); ctext(d, (600, 480), 'CLIENT QUEUE', F(FRB, 44), (150, 200, 210)); save(im, 'card_0')

# ---------- guilt meter (portrait 500x900) states
for p in (100, 80, 60, 40, 20, 0):
    im = bg_grad(500, 900, (12, 34, 44), (6, 20, 28)); d = ImageDraw.Draw(im)
    ctext(d, (250, 80), 'GUILT', F(FB, 72), RED if p else GREEN)
    rr(d, (170, 150, 330, 760), 40, fill=(30, 50, 60), outline=(90, 120, 130), width=6)
    h = int(590 * p / 100)
    if h: rr(d, (182, 750 - h, 318, 750), 30, fill=RED)
    ctext(d, (250, 830), f'{p}%', F(FB, 90), WHITE if p else GREEN)
    save(im, f'meter_{p}')

# ---------- canister label + console states (landscape 1000x600)
im = new(800, 260, (240, 248, 248)); d = ImageDraw.Draw(im); ctext(d, (400, 90), 'GUILT', F(FB, 110), RED); ctext(d, (400, 200), '1 UNIT  ·  DO NOT OPEN', F(FRB, 40), INK); save(im, 'canister_label')
for k, nm in enumerate(('console_idle', 'console_delete', 'console_error')):
    im = bg_grad(1000, 600, (14, 40, 52), (8, 26, 36)); d = ImageDraw.Draw(im); wordmark(d, 130, 60, 40, CYAN, WHITE)
    d.text((60, 120), 'EXTRACTED UNIT  #0415-A', font=F(FRB, 40), fill=WHITE)
    for i, (t, c) in enumerate((('STORE', TEAL), ('TRANSFER', TEAL), ('DELETE', RED))):
        box = (60 + i * 310, 230, 340 + i * 310, 360); rr(d, box, 24, fill=c if not (t == 'DELETE' and k >= 1) else (255, 120, 120))
        ctext(d, ((box[0] + box[2]) / 2, 295), t, F(FB, 46), WHITE)
    if k == 1: glow_box(im, (672, 222, 948, 368), WHITE, 8, 26)
    if k == 2:
        rr(d, (40, 390, 960, 580), 24, fill=RED); ctext(d, (500, 445), 'ERROR', F(FB, 64), WHITE); ctext(d, (500, 525), 'GUILT CANNOT BE DESTROYED', F(FB, 44), WHITE)
    save(im, nm)

# ---------- chair labels (landscape 900x260)
for nm, t, c, on in (('label_recipient_off', 'RECIPIENT', (90, 120, 130), False), ('label_recipient_on', 'RECIPIENT', CYAN, True), ('label_source', 'SOURCE', (255, 120, 90), True)):
    im = new(900, 260, (10, 30, 40)); d = ImageDraw.Draw(im); ctext(d, (450, 130), t, F(FB, 120), c)
    if on: glow_box(im, (20, 20, 880, 240), c, 10, 30)
    save(im, nm)

# ---------- kiosk wall (portrait 1000x1400) normal + cyan outline on the headline
for k in range(2):
    im = bg_grad(1000, 1400, (240, 252, 252), (205, 238, 240)); d = ImageDraw.Draw(im)
    wordmark(d, 500, 130, 110)
    ctext(d, (500, 330), 'GUILT CARRIERS', F(FB, 104), DTEAL); ctext(d, (500, 450), 'APPLY HERE', F(FB, 80), TEAL)
    ctext(d, (500, 560), 'Paid in full on the day of transfer', F(FR, 38), GREY)
    rr(d, (120, 640, 880, 1320), 30, fill=(255, 255, 255), outline=(150, 210, 215), width=5)
    ctext(d, (500, 700), 'APPLICANTS TODAY', F(FRB, 40), DTEAL)
    for i in range(11):
        n = 380 + i; y = 770 + i * 48
        d.text((200, y), f'#{n:04d}', font=F(FM, 36), fill=INK); d.text((520, y), 'WAITING' if n > 388 else 'CALLED', font=F(FRB, 32), fill=TEAL if n > 388 else GREY)
    if k: glow_box(im, (70, 250, 930, 510), CYAN, 12, 30)
    save(im, f'kiosk_{k}')
im = new(900, 300, (8, 24, 30)); d = ImageDraw.Draw(im); ctext(d, (450, 80), 'NOW SERVING', F(FRB, 54), (150, 200, 210)); ctext(d, (450, 200), '0388', F(FB, 140), (255, 80, 70)); save(im, 'serving')
# price board roll states + lime
for k, t in enumerate(('$0', '$80,000', '$170,000', '$250,000', '$250,000')):
    im = bg_grad(1400, 500, (8, 30, 38), (4, 18, 24)); d = ImageDraw.Draw(im)
    ctext(d, (700, 210), t, F(FB, 210), LIME if k == 4 else WHITE); ctext(d, (700, 400), 'PER TRANSFER', F(FB, 80), CYAN)
    if k == 4: glow_box(im, (170, 90, 1230, 330), LIME, 12, 30)
    save(im, f'price_{k}')
im = new(300, 520, (252, 250, 240)); d = ImageDraw.Draw(im); wordmark(d, 150, 70, 46); ctext(d, (150, 200), 'TICKET', F(FRB, 34), GREY); ctext(d, (150, 300), '0391', F(FB, 96), INK)
for x in range(0, 300, 20): d.line((x, 470, x + 10, 470), fill=GREY, width=3)
save(im, 'ticket')

# ---------- hospital invoice (A4 portrait 1000x1400) + paid stamp version
def invoice(paid=False):
    im = new(1000, 1400, (252, 252, 248)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, 1000, 170), 0, fill=(30, 120, 170)); ctext(d, (500, 85), "ST. AURA CHILDREN'S HOSPITAL", F(FB, 54), WHITE)
    d.text((70, 230), 'SURGERY ESTIMATE', font=F(FB, 64), fill=INK)
    d.text((70, 340), 'PATIENT:', font=F(FRB, 44), fill=GREY); d.text((330, 340), 'MIA KOVAC', font=F(FB, 52), fill=INK)
    d.text((70, 420), 'AGE:', font=F(FRB, 44), fill=GREY); d.text((330, 420), '7', font=F(FB, 52), fill=INK)
    for i, (a, b) in enumerate((('Spinal surgery', '$182,000'), ('Intensive care, 9 days', '$41,500'), ('Rehabilitation', '$16,500'))):
        y = 560 + i * 80; d.text((70, y), a, font=F(FR, 40), fill=INK); d.text((930, y), b, font=F(FRB, 40), fill=INK, anchor='ra'); d.line((70, y + 62, 930, y + 62), fill=(220, 220, 220), width=2)
    d.text((70, 860), 'TOTAL DUE', font=F(FB, 60), fill=INK); d.text((930, 850), '$240,000', font=F(FB, 84), fill=(220, 40, 50), anchor='ra')
    d.text((70, 1000), 'Payment required before scheduling.', font=F(FR, 36), fill=GREY)
    if paid:
        st = Image.new('RGBA', (760, 330), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        rr(sd, (10, 10, 750, 320), 30, outline=(30, 170, 90, 255), width=16)
        ctext(sd, (380, 105), 'PAID — LETHE', F(FB, 84), (30, 170, 90, 255)); ctext(sd, (380, 230), 'SPONSOR: V. CROWE', F(FB, 64), (30, 170, 90, 255))
        st = st.rotate(6, expand=True, resample=Image.BICUBIC); im.paste(st, (90, 1010), st)
    return im
save(invoice(), 'invoice'); im = invoice(True); glow_box(im, (80, 1000, 920, 1385), LIME, 12, 30); save(im, 'invoice_paid')

# ---------- tablet contract (portrait 900x1200): 0 blank, 1 signing (scribble partial), 2 signed + stamp, 3 cyan outline on payment
import random
def contract(k):
    im = new(900, 1200, (250, 252, 252)); d = ImageDraw.Draw(im); wordmark(d, 450, 90, 80)
    ctext(d, (450, 200), 'GUILT CARRIER AGREEMENT', F(FB, 50), DTEAL)
    r = random.Random(2)
    for i in range(9):
        y = 270 + i * 34; d.line((70, y, 830 - r.randint(0, 220), y), fill=(200, 210, 214), width=10)
    d.text((70, 610), 'PAYMENT', font=F(FRB, 44), fill=GREY); d.text((830, 590), '$250,000', font=F(FB, 80), fill=DTEAL, anchor='ra')
    if k == 3: glow_box(im, (55, 580, 845, 690), CYAN, 10, 22)
    d.text((70, 760), 'I accept the transfer of guilt from', font=F(FR, 34), fill=INK); d.text((70, 805), 'an anonymous LETHE client.', font=F(FR, 34), fill=INK)
    d.line((70, 1000, 830, 1000), fill=INK, width=4); d.text((70, 1015), 'SIGNATURE', font=F(FRB, 28), fill=GREY)
    if k >= 1:
        pts = []; n = 60 if k >= 2 else 30
        for i in range(n): x = 110 + i * 10; pts.append((x, 950 + 30 * math.sin(i * 0.7) - (i % 7) * 4))
        d.line(pts, fill=(20, 40, 120), width=7, joint='curve')
    if k == 2:
        rr(d, (520, 1060, 860, 1170), 20, fill=GREEN); ctext(d, (690, 1115), 'SIGNED ✓', F(FRB, 52), WHITE)
    return im
for k in range(4): save(contract(k), f'contract_{k}')

# ---------- transfer screen, wristband, drawing, mia band, phone, plate, walk signal
for k, (t, c) in enumerate((('TRANSFERRING…', CYAN), ('TRANSFER COMPLETE', GREEN))):
    im = bg_grad(1200, 750, (14, 40, 52), (8, 26, 36)); d = ImageDraw.Draw(im); wordmark(d, 150, 60, 44, CYAN, WHITE)
    ctext(d, (600, 300), t, F(FB, 92), c); rr(d, (150, 420, 1050, 480), 30, fill=(30, 50, 60)); rr(d, (150, 420, 1050 if k else 700, 480), 30, fill=c)
    ctext(d, (600, 580), 'RECIPIENT  #0391', F(FRB, 48), WHITE); save(im, f'transfer_{k}')
im = new(1200, 120, (60, 220, 240)); d = ImageDraw.Draw(im); ctext(d, (600, 60), 'GUILT CARRIER  ·  #0391', F(FB, 70), (8, 40, 52)); save(im, 'wristband')
im = new(1200, 120, (255, 200, 220)); d = ImageDraw.Draw(im); ctext(d, (600, 60), 'MIA KOVAC  ·  ROOM 12', F(FB, 66), (90, 30, 60)); save(im, 'band_mia')
im = new(900, 700, (255, 254, 248)); d = ImageDraw.Draw(im)
d.ellipse((90, 90, 250, 250), fill=(255, 215, 40)); [d.line((170, 170, 170 + 140 * math.cos(a), 170 + 140 * math.sin(a)), fill=(255, 200, 30), width=10) for a in [i * 0.785 for i in range(8)]]
d.ellipse((520, 220, 600, 300), outline=(40, 90, 200), width=10); d.line((560, 300, 560, 470), fill=(40, 90, 200), width=10); d.line((560, 360, 480, 300), fill=(40, 90, 200), width=10); d.line((560, 360, 640, 330), fill=(40, 90, 200), width=10)
d.line((560, 470, 500, 600), fill=(40, 90, 200), width=10); d.line((560, 470, 620, 600), fill=(40, 90, 200), width=10)
d.ellipse((690, 330, 740, 380), outline=(230, 60, 120), width=8); d.line((715, 380, 715, 480), fill=(230, 60, 120), width=8); d.line((715, 480, 680, 560), fill=(230, 60, 120), width=8); d.line((715, 480, 750, 560), fill=(230, 60, 120), width=8)
d.line((715, 410, 640, 330), fill=(230, 60, 120), width=8)
d.line((0, 640, 900, 640), fill=(60, 180, 60), width=30); ctext(d, (560, 140), 'DAD', F(FB, 120), (220, 50, 50)); save(im, 'drawing_dad')
im = bg_grad(600, 1100, (20, 30, 40), (10, 16, 22)); d = ImageDraw.Draw(im); ctext(d, (300, 160), '14:32', F(FB, 120), WHITE)
rr(d, (40, 300, 560, 620), 40, fill=(30, 44, 56)); ctext(d, (300, 380), 'MARKET', F(FRB, 54), (180, 200, 210)); ctext(d, (300, 500), '+12%', F(FB, 140), GREEN)
d.line([(80, 580), (180, 560), (260, 570), (360, 520), (440, 470), (520, 420)], fill=GREEN, width=10); save(im, 'phone_market')
im = new(1040, 220, (250, 250, 245)); d = ImageDraw.Draw(im); rr(d, (8, 8, 1032, 212), 24, outline=INK, width=10); ctext(d, (520, 115), 'CROWE 1', F(FB, 140), INK); save(im, 'plate')
im = new(400, 400, (12, 12, 14)); d = ImageDraw.Draw(im)
c = (80, 255, 160); d.ellipse((175, 60, 235, 120), fill=c); d.polygon([(170, 130), (240, 130), (270, 240), (250, 250), (225, 190), (240, 340), (215, 345), (200, 260), (185, 345), (160, 340), (175, 190), (150, 250), (130, 240)], fill=c)
save(im, 'walk')

# ---------- dream card flip (landscape 1400x900): 0 = the crosswalk panel back side frame, 1 = SOURCE, 2 = + sponsor line; portrait slot left
for k in range(3):
    im = bg_grad(1400, 900, (14, 40, 52), (8, 26, 36)); d = ImageDraw.Draw(im); wordmark(d, 170, 70, 48, CYAN, WHITE)
    rr(d, (60, 130, 1340, 860), 30, fill=(22, 60, 74), outline=ORANGE, width=6)
    rr(d, (110, 190, 520, 700), 20, fill=(60, 90, 100))       # portrait slot (a render of Victor is laid over it in Blender)
    d.text((580, 200), 'CLIENT 0415', font=F(FB, 66), fill=WHITE)
    if k >= 1:
        d.text((580, 320), 'SOURCE:', font=F(FRB, 50), fill=(255, 150, 140)); d.text((580, 390), 'VICTOR CROWE', font=F(FB, 76), fill=RED)
        glow_box(im, (555, 300, 1325, 500), RED, 10, 24)
    if k >= 2:
        d.text((580, 560), 'TRANSFER SPONSOR', font=F(FRB, 42), fill=(170, 210, 220))
        d.text((580, 620), 'PAID $250,000', font=F(FB, 64), fill=LIME); d.line((580, 700, 1080, 700), fill=LIME, width=10)
        d.text((580, 740), '→ RECIPIENT: SAM KOVAC', font=F(FB, 52), fill=CYAN)
    save(im, f'dcard_{k}')
# replay panel label
im = new(1100, 160, (255, 60, 70)); d = ImageDraw.Draw(im); ctext(d, (550, 80), 'ERASED: CROSSWALK INCIDENT', F(FB, 54), WHITE); save(im, 'erased')
# penthouse display (landscape 1600x1000): 0 idle, 1 purchased, 2 purchased + lime, 3 + source->recipient, 4 = 3 with red RECIPIENT pop
for k in range(5):
    im = bg_grad(1600, 1000, (10, 36, 48), (6, 22, 30)); d = ImageDraw.Draw(im); wordmark(d, 800, 120, 110, CYAN, WHITE)
    if k == 0:
        ctext(d, (800, 450), 'PRIVATE CLIENT SUITE', F(FB, 80), (170, 220, 230)); ctext(d, (800, 560), 'V. CROWE', F(FB, 64), WHITE)
    else:
        ctext(d, (800, 300), 'TRANSFER #2', F(FB, 110), WHITE)
        ctext(d, (800, 440), 'PURCHASED ✓', F(FRB, 104), LIME if k >= 2 else GREEN)
        ctext(d, (800, 560), '$250,000', F(FB, 80), (200, 230, 235))
        if k == 2: glow_box(im, (380, 380, 1220, 500), LIME, 12, 28)
        if k >= 3:
            ctext(d, (800, 700), 'SOURCE: V. CROWE', F(FB, 70), (255, 140, 130)); ctext(d, (800, 790), '↓', F(FRB, 60), WHITE)
            ctext(d, (800, 880), 'RECIPIENT: SAM KOVAC', F(FB, 84), RED if k == 4 else CYAN)
            if k == 4: glow_box(im, (200, 825, 1400, 940), RED, 12, 28)
    save(im, f'display_{k}')
# dream crime props: forged contract
im = new(800, 1000, (250, 248, 240)); d = ImageDraw.Draw(im); ctext(d, (400, 90), 'LAST WILL', F(FB, 80), INK)
for i in range(12): d.line((60, 180 + i * 40, 740 - (i * 37) % 200, 180 + i * 40), fill=(190, 190, 180), width=10)
pts = [(120 + i * 9, 820 + 28 * math.sin(i * 0.6)) for i in range(60)]; d.line(pts, fill=(255, 40, 60), width=10); ctext(d, (400, 920), 'SIGNATURE', F(FRB, 32), GREY); save(im, 'forged')
im = new(1200, 300, (30, 34, 40)); d = ImageDraw.Draw(im); ctext(d, (600, 150), 'JEWELLERY', F(FB, 150), (255, 210, 120)); save(im, 'shopsign')
im = new(1400, 260, (8, 20, 26)); d = ImageDraw.Draw(im); wordmark(d, 700, 140, 190, (230, 250, 252), CYAN); save(im, 'lethe_sign')
im = new(1100, 160, (255, 255, 255)); d = ImageDraw.Draw(im); ctext(d, (550, 80), 'GUILT TRANSFER SUITE', F(FB, 80), DTEAL); save(im, 'suite_sign')
print('UI_DONE', len(os.listdir(OUT)))
