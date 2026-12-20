"""All in-film UI / screen graphics (fictional brands only). python3 ui_gen.py PORTRAIT_DIR OUT_DIR FONT"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance, ImageChops

PD, OUT, FONT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
TEAL = (25, 195, 201); NAVY = (10, 32, 56); WHITE = (255, 255, 255); RED = (255, 59, 74); GREEN = (34, 214, 122)
GREY = (150, 160, 170); GOLD = (255, 196, 40); MAG = (240, 70, 150)


def font(px):
    return ImageFont.truetype(FONT, px)


def save(im, name):
    im.save(os.path.join(OUT, name))


def portrait(name, size, circle=False, bg=None):
    p = Image.open(os.path.join(PD, name + ".png")).convert("RGBA")
    w, h = p.size
    # crop to head and shoulders
    p = p.crop((int(w * 0.14), 0, int(w * 0.86), int(h * 0.72)))
    p = p.resize(size, Image.LANCZOS)
    if bg:
        b = Image.new("RGBA", size, bg); b.alpha_composite(p); p = b
    if circle:
        m = Image.new("L", size, 0); ImageDraw.Draw(m).ellipse((0, 0, size[0] - 1, size[1] - 1), fill=255)
        p.putalpha(ImageOps.fit(m, size))
    return p


def grad(size, c0, c1, vertical=True):
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im)
    n = size[1] if vertical else size[0]
    for i in range(n):
        t = i / max(1, n - 1)
        c = tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3)) + (255,)
        if vertical: d.line([(0, i), (size[0], i)], fill=c)
        else: d.line([(i, 0), (i, size[1])], fill=c)
    return im


def text(d, xy, s, px, fill=WHITE, anchor="la"):
    d.text(xy, s, font=font(px), fill=fill, anchor=anchor)


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def echoself(size=(900, 220), col=TEAL):
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    px = int(size[1] * 0.62)
    f = font(px)
    # mirrored E | E glyph + wordmark
    gl = Image.new("RGBA", (px, px + 20), (0, 0, 0, 0)); ImageDraw.Draw(gl).text((0, 0), "E", font=f, fill=col)
    bb = gl.getbbox(); gl = gl.crop(bb)
    im.alpha_composite(ImageOps.mirror(gl), (10, (size[1] - gl.size[1]) // 2))
    d.rectangle((14 + gl.size[0], size[1] * 0.2, 20 + gl.size[0], size[1] * 0.8), fill=col)
    im.alpha_composite(gl, (24 + gl.size[0], (size[1] - gl.size[1]) // 2))
    text(d, (int(60 + 2 * gl.size[0]), size[1] // 2), "ECHOSELF", int(px * 0.62), col, "lm")
    return im


save(echoself(), "echoself_logo.png")
save(echoself(col=WHITE), "echoself_logo_white.png")

# ---------------- ads
def ad_billboard():
    im = grad((1600, 800), (255, 120, 60), (255, 60, 120), vertical=False)
    d = ImageDraw.Draw(im)
    for i in range(6):
        d.ellipse((900 + i * 60, -200 + i * 40, 1700 + i * 60, 600 + i * 40), outline=(255, 255, 255, 60), width=6)
    p = portrait("lead_smile", (760, 760))
    im.alpha_composite(p, (40, 40))
    text(d, (1180, 250), "AURA", 230, WHITE, "mm")
    text(d, (1180, 430), "move like you mean it", 54, WHITE, "mm")
    rrect(d, (1000, 520, 1360, 620), 50, fill=WHITE); text(d, (1180, 570), "shop now", 46, (255, 70, 110), "mm")
    return im


save(ad_billboard(), "ad_billboard.png")


def ad_card(title, sub, c0, c1, face="lead_smile", size=(800, 450)):
    im = grad(size, c0, c1, vertical=False); d = ImageDraw.Draw(im)
    p = portrait(face, (size[1] - 20, size[1] - 20)); im.alpha_composite(p, (10, 20))
    text(d, (int(size[0] * 0.72), int(size[1] * 0.40)), title, int(size[1] * 0.2), WHITE, "mm")
    text(d, (int(size[0] * 0.72), int(size[1] * 0.62)), sub, int(size[1] * 0.07), WHITE, "mm")
    return im


ADS = [("AURA", "move like you mean it", (255, 120, 60), (255, 60, 120)), ("LUMA", "brighter mornings", (40, 120, 255), (30, 210, 220)),
       ("KELP", "eat green", (30, 170, 90), (150, 220, 60)), ("ZIPPY", "rides in minutes", (140, 60, 230), (240, 80, 180)),
       ("NOVA", "your money, smarter", (20, 40, 90), (30, 150, 200)), ("PEAK", "find your summit", (250, 170, 30), (250, 90, 40))]
for i, a in enumerate(ADS):
    save(ad_card(*a), "ad_thumb_%d.png" % i)
# catalogue faces (S2 screen wall)
for i, (f, c) in enumerate((("friend_neutral", (30, 150, 200)), ("stranger_smile", (240, 80, 180)), ("lead_smile", (25, 195, 201)),
                            ("friend_neutral", (250, 170, 30)), ("stranger_smile", (30, 170, 90)), ("lead_neutral", (140, 60, 230)))):
    im = grad((800, 450), c, NAVY, vertical=True); d = ImageDraw.Draw(im)
    im.alpha_composite(portrait(f, (420, 420)), (190, 30))
    text(d, (30, 30), "ECHOSELF  ·  MODEL %03d" % (17 + i * 13), 30, WHITE)
    save(im, "cat_%d.png" % i)


def game():
    im = grad((800, 600), (60, 20, 140), (20, 160, 220)); d = ImageDraw.Draw(im)
    for i in range(14):
        x = random.Random(i).randint(0, 800); d.polygon([(x, 600), (x + 60, 380), (x + 120, 600)], fill=(30, 20, 90))
    d.rectangle((0, 520, 800, 600), fill=(40, 30, 110))
    hero = Image.open(os.path.join(PD, "lead_full_victory.png")).convert("RGBA")
    hero = hero.crop(hero.getbbox()); hero = hero.resize((int(hero.size[0] * 470 / hero.size[1]), 470), Image.LANCZOS)
    im.alpha_composite(hero, (400 - hero.size[0] // 2, 60))
    text(d, (400, 40), "SKY RUNNER", 64, GOLD, "mt")
    rrect(d, (30, 120, 250, 150), 10, fill=(0, 0, 0, 120)); rrect(d, (34, 124, 210, 146), 8, fill=GREEN)
    text(d, (770, 130), "x 2,450", 40, WHITE, "rm")
    return im


save(game(), "game_screen.png")


def phone_assist():
    im = grad((540, 960), (245, 248, 252), (220, 235, 245)); d = ImageDraw.Draw(im)
    text(d, (270, 60), "9:41", 30, NAVY, "mm")
    im.alpha_composite(portrait("lead_smile", (300, 300), circle=True), (120, 170))
    d.ellipse((110, 160, 430, 480), outline=TEAL, width=8)
    rrect(d, (50, 540, 490, 700), 40, fill=TEAL)
    text(d, (270, 590), "weather today:", 38, WHITE, "mm"); text(d, (270, 645), "sunny  24°", 50, WHITE, "mm")
    text(d, (270, 790), "ask me anything", 30, GREY, "mm")
    d.ellipse((235, 840, 305, 910), fill=TEAL)
    return im


save(phone_assist(), "phone_assist.png")

# ---------------- S2 pitch tablet
def pitch(n_plus):
    im = grad((1024, 720), (250, 252, 255), (226, 240, 248)); d = ImageDraw.Draw(im)
    im.alpha_composite(echoself((360, 80)), (30, 20))
    text(d, (990, 60), "likeness program", 30, NAVY, "rm")
    for i, nm in enumerate(("ad_billboard", "game_screen", "phone_assist")):
        t = Image.open(os.path.join(OUT, nm + ".png")).convert("RGBA")
        t = ImageOps.fit(t, (290, 230), Image.LANCZOS)
        x = 40 + i * 320; im.alpha_composite(t, (x, 130)); d.rectangle((x, 130, x + 290, 360), outline=NAVY, width=3)
        if i < n_plus:
            rrect(d, (x + 180, 110, x + 300, 170), 30, fill=GREEN); text(d, (x + 240, 140), "+$", 40, WHITE, "mm")
    rrect(d, (40, 400, 984, 500), 20, fill=NAVY)
    text(d, (70, 450), "you earn per appearance", 34, WHITE, "lm")
    text(d, (960, 450), "$%s" % ("{:,}".format([0, 120, 360, 840][n_plus])), 52, GOLD, "rm")
    text(d, (40, 540), "terms:  ☐ face  ☐ voice  ☐ fingerprints  ☐ legal name  ·  all uses  ·  all licensees  ·  perpetual", 17, GREY, "lm")
    d.line((60, 660, 600, 660), fill=NAVY, width=3); text(d, (60, 680), "sign here", 24, GREY, "lm")
    return im


for n in range(4):
    save(pitch(n), "pitch_%d.png" % n)


def signature(name="Theo Marlow", col=(20, 40, 120)):
    im = Image.new("RGBA", (600, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    rnd = random.Random(7)
    for i in range(160):
        t = i / 159
        x = 20 + t * 540; y = 80 + 30 * math.sin(t * 22) * (0.6 + 0.4 * math.sin(t * 5)) + rnd.uniform(-3, 3) - 25 * math.sin(t * 3)
        pts.append((x, y))
    d.line(pts, fill=col, width=7, joint="curve")
    return im


save(signature(), "signature.png")

# ---------------- S6 phone pay counter
for i in range(12):
    v = int(1240 + (48900 - 1240) * (i / 11) ** 1.6)
    im = grad((540, 960), (12, 40, 70), (20, 110, 140)); d = ImageDraw.Draw(im)
    im.alpha_composite(echoself((360, 80), WHITE), (90, 60)); text(d, (270, 190), "likeness earnings", 34, (200, 230, 240), "mm")
    text(d, (270, 330), "${:,}".format(v), 96, GOLD, "mm")
    text(d, (270, 430), "+{:,} today".format(int(v * 0.07)), 40, GREEN, "mm")
    for k in range(5):
        y = 520 + k * 80; rrect(d, (40, y, 500, y + 64), 16, fill=(255, 255, 255, 30))
        text(d, (60, y + 32), ["AURA billboard", "SKY RUNNER", "assistant app", "LUMA spot", "ZIPPY promo"][k], 30, WHITE, "lm")
        text(d, (480, y + 32), "+${}".format(37 * (k + 2)), 30, GREEN, "rm")
    save(im, "pay_%02d.png" % i)

# ---------------- street man's clip, CCTV, FINDFACE
def cctv_still(face="lead_cold", w=540, h=400, label="CAM 03"):
    im = grad((w, h), (90, 110, 120), (40, 55, 60)); d = ImageDraw.Draw(im)
    p = portrait(face, (int(h * 0.9), int(h * 0.9))); p = ImageEnhance.Color(p).enhance(0.3)
    im.alpha_composite(p, (w // 2 - p.size[0] // 2, h - p.size[1]))
    im = im.filter(ImageFilter.GaussianBlur(2)); d = ImageDraw.Draw(im)
    text(d, (14, 12), label + "  02:14:07", int(h * 0.07), WHITE); d.ellipse((w - 34, 14, w - 14, 34), fill=RED)
    return im


save(cctv_still(w=540, h=960), "phone_clip.png")
for i in range(4):
    save(cctv_still(label="CAM %02d" % (i + 2)), "cctv_%d.png" % i)


def findface_bg():
    im = grad((1024, 680), (248, 250, 253), (232, 238, 246)); d = ImageDraw.Draw(im)
    text(d, (40, 50), "FINDFACE", 54, (60, 90, 230), "lm")
    rrect(d, (330, 22, 990, 82), 30, outline=(150, 160, 180), width=3, fill=WHITE)
    im.alpha_composite(portrait("lead_neutral", (50, 50), circle=True), (345, 27)); text(d, (410, 52), "search by face", 28, GREY, "lm")
    text(d, (40, 120), "1,284 results", 26, GREY, "lm")
    return im


save(findface_bg(), "findface_bg.png")

# ---------------- bank / rally overlays (1080x1920, transparent)
def cctv_overlay():
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (x, y, sx, sy) in ((60, 140, 1, 1), (1020, 140, -1, 1), (60, 1340, 1, -1), (1020, 1340, -1, -1)):
        d.line((x, y, x + 90 * sx, y), fill=WHITE, width=8); d.line((x, y, x, y + 90 * sy), fill=WHITE, width=8)
    text(d, (90, 190), "CAM 04 · CIVIC SAVINGS", 44, WHITE); text(d, (90, 250), "2026-12-03  02:14:07", 40, WHITE)
    d.ellipse((900, 190, 950, 240), fill=RED); text(d, (885, 215), "REC", 40, WHITE, "rm")
    return im


save(cctv_overlay(), "ov_cctv.png")


def match_box():
    im = Image.new("RGBA", (520, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((10, 90, 510, 630), outline=RED, width=12)
    rrect(d, (10, 0, 400, 80), 10, fill=RED); text(d, (205, 40), "MATCH 99.2%", 46, WHITE, "mm")
    return im


save(match_box(), "ov_match.png")


def rally_overlay(n):
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rrect(d, (60, 150, 260, 220), 14, fill=RED); text(d, (160, 185), "LIVE", 44, WHITE, "mm")
    v = [0.4, 1.1, 1.9, 2.8, 3.6, 4.2][n]
    rrect(d, (560, 150, 1020, 220), 14, fill=(0, 0, 0, 150)); text(d, (790, 185), "VIRAL · %.1fM" % v, 44, WHITE, "mm")
    return im


for n in range(6):
    save(rally_overlay(n), "ov_rally_%d.png" % n)
for nm, s, c in (("sign_vote9", "VOTE 9", (30, 90, 220)), ("sign_cityfirst", "CITY FIRST", (230, 60, 60)), ("sign_vote9b", "VOTE 9", (250, 180, 30))):
    im = Image.new("RGBA", (800, 500), c + (255,)); d = ImageDraw.Draw(im); d.rectangle((15, 15, 785, 485), outline=WHITE, width=14)
    text(d, (400, 250), s, 150 if len(s) < 8 else 120, WHITE, "mm"); save(im, nm + ".png")

# ---------------- WANTED bulletin (laptop)
def wanted(stamp=False):
    im = Image.new("RGBA", (1024, 680), (250, 250, 248, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1024, 90), fill=(20, 40, 90)); text(d, (30, 45), "CITY POLICE", 44, WHITE, "lm")
    text(d, (994, 45), "public bulletin", 28, (200, 210, 230), "rm")
    text(d, (30, 140), "WANTED", 84, RED, "lm"); text(d, (30, 210), "HOMICIDE INVESTIGATION", 34, NAVY, "lm")
    im.alpha_composite(portrait("lead_neutral", (280, 280), bg=(225, 230, 235, 255)), (30, 260))
    sk = ImageOps.grayscale(portrait("lead_neutral", (280, 280), bg=(255, 255, 255, 255)).convert("RGB")).filter(ImageFilter.CONTOUR)
    im.paste(sk.convert("RGBA"), (330, 260))
    # stylised alley photo with yellow tape
    al = grad((330, 280), (200, 215, 225), (150, 160, 170)); da = ImageDraw.Draw(al)
    da.polygon([(0, 0), (110, 60), (110, 230), (0, 280)], fill=(170, 120, 100)); da.polygon([(330, 0), (220, 60), (220, 230), (330, 280)], fill=(180, 130, 105))
    da.polygon([(0, 150), (330, 110), (330, 140), (0, 182)], fill=(255, 215, 0)); text(da, (165, 140), "POLICE LINE", 22, (20, 20, 20), "mm")
    im.alpha_composite(al, (640, 260))
    text(d, (30, 580), "suspect seen 12-14 · do not approach · call 555-0100", 26, NAVY, "lm")
    if stamp:
        st = Image.new("RGBA", (700, 240), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
        ds.rectangle((10, 10, 690, 230), outline=RED, width=18); text(ds, (350, 120), "WANTED", 150, RED, "mm")
        st = st.rotate(-12, expand=True, resample=Image.BICUBIC); im.alpha_composite(st, (190, 160))
    return im


save(wanted(False), "wanted_0.png"); save(wanted(True), "wanted_1.png")

# ---------------- contract (S12) rows ticking
def contract(n):
    im = Image.new("RGBA", (1024, 720), (250, 252, 255, 255)); d = ImageDraw.Draw(im)
    im.alpha_composite(echoself((340, 76)), (30, 20)); text(d, (990, 58), "likeness license", 30, NAVY, "rm")
    rows = [("FACE", "full 3d likeness"), ("VOICE", "voice model"), ("FINGERPRINTS", "biometric prints"), ("NAME", "THEO MARLOW")]
    for i, (a, b) in enumerate(rows):
        y = 120 + i * 120
        rrect(d, (30, y, 994, y + 100), 18, fill=(232, 242, 248) if i >= n else (220, 248, 232))
        rrect(d, (50, y + 18, 114, y + 82), 12, outline=NAVY, width=5, fill=WHITE)
        if i < n:
            d.line([(60, y + 50), (78, y + 70), (108, y + 26)], fill=GREEN, width=12)
        text(d, (140, y + 50), a, 56, NAVY, "lm"); text(d, (970, y + 50), b, 32, GREY, "rm")
    im.alpha_composite(signature(), (380, 600)); d.line((360, 700, 980, 700), fill=NAVY, width=3)
    text(d, (30, 660), "signed", 28, GREY, "lm")
    return im


for n in range(5):
    save(contract(n), "contract_%d.png" % n)

# ---------------- holo panels (transparent)
def panel(lines, col, size=(1400, 520)):
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rrect(d, (8, 8, size[0] - 8, size[1] - 8), 40, fill=col + (150,), outline=col + (255,), width=14)
    n = len(lines)
    for i, s in enumerate(lines):
        px = 150
        while font(px).getlength(s) > size[0] - 90: px -= 4
        text(d, (size[0] // 2, int(size[1] * (i + 0.5) / n + (0 if n == 1 else (-20 if i == 0 else 20)))), s, px, WHITE, "mm")
    return im


save(panel(["IDENTITY", "NOT RECOGNIZED"], RED), "panel_notrec.png")
save(panel(["IDENTITY", "VERIFIED"], GREEN), "panel_verified.png")
save(panel(["FINGERPRINT", "INVALID"], RED, (1200, 520)), "pad_msg_invalid.png")
save(panel(["FINGERPRINT", "MATCH"], GREEN, (1200, 520)), "pad_msg_ok.png")
save(panel(["THEO MARLOW ✓"], GREEN, (1200, 300)), "emp_name_ok.png")


def pad(state):
    im = Image.new("RGBA", (400, 520), (8, 24, 40, 255)); d = ImageDraw.Draw(im)
    col = {"idle": TEAL, "scan": TEAL, "bad": RED, "ok": GREEN}[state]
    for i in range(9):
        d.arc((200 - 30 - i * 16, 260 - 50 - i * 20, 200 + 30 + i * 16, 260 + 50 + i * 20), 200, 520, fill=col, width=5)
    if state in ("scan", "bad", "ok"):
        rnd = random.Random(3)
        for k in range(26):
            x, y = rnd.randint(80, 320), rnd.randint(70, 450); d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=WHITE if state == "scan" else col, width=4)
    d.rectangle((0, 0, 399, 519), outline=col, width=10)
    return im


for s in ("idle", "scan", "bad", "ok"):
    save(pad(s), "pad_%s.png" % s)

for nm, draw in (("icon_wave", 0), ("icon_print", 1), ("icon_face", 2), ("icon_id", 3)):
    im = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 390, 390), outline=TEAL + (255,), width=14, fill=(25, 195, 201, 70))
    if draw == 0:
        for i in range(15):
            h = 30 + 120 * abs(math.sin(i * 0.9)); d.line((80 + i * 17, 200 - h / 2, 80 + i * 17, 200 + h / 2), fill=WHITE, width=9)
    elif draw == 1:
        for i in range(7): d.arc((200 - 20 - i * 18, 200 - 30 - i * 20, 200 + 20 + i * 18, 200 + 30 + i * 20), 200, 520, fill=WHITE, width=8)
    elif draw == 2:
        d.ellipse((130, 90, 270, 250), outline=WHITE, width=10); d.arc((110, 220, 290, 380), 200, 340, fill=WHITE, width=10)
    else:
        rrect(d, (90, 120, 310, 280), 16, outline=WHITE, width=10); d.line((130, 170, 270, 170), fill=WHITE, width=8); d.line((130, 220, 230, 220), fill=WHITE, width=8)
    save(im, nm + ".png")

# ---------------- banking app, license, passport
def bank_app(state):
    im = grad((540, 960), (240, 246, 250), (225, 236, 244)); d = ImageDraw.Draw(im)
    rrect(d, (0, 0, 540, 200), 0, fill=(18, 90, 70)); text(d, (270, 110), "CIVIC SAVINGS", 52, WHITE, "mm")
    if state == "load":
        for i in range(12):
            a = i * 30; c = (18, 90, 70, 60 + i * 16)
            x = 270 + 90 * math.cos(math.radians(a)); y = 480 + 90 * math.sin(math.radians(a)); d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=c)
        text(d, (270, 650), "loading account", 36, GREY, "mm")
    else:
        im = ImageEnhance.Color(im).enhance(0.0); d = ImageDraw.Draw(im)
        d.ellipse((190, 330, 350, 490), outline=(110, 110, 110), width=14); d.line((225, 365, 315, 455), fill=(110, 110, 110), width=14)
        text(d, (270, 590), "ACCOUNT", 72, (90, 90, 90), "mm"); text(d, (270, 680), "UNAVAILABLE", 64, (90, 90, 90), "mm")
        text(d, (270, 790), "$ - - - -", 54, (140, 140, 140), "mm")
    return im


save(bank_app("load"), "bankapp_load.png"); save(bank_app("bad"), "bankapp_bad.png")


def license(nomatch=False):
    im = grad((856, 540), (190, 225, 240), (240, 250, 255), vertical=False); d = ImageDraw.Draw(im)
    rrect(d, (0, 0, 856, 110), 0, fill=(20, 60, 120)); text(d, (30, 55), "DRIVER LICENSE", 52, WHITE, "lm")
    im.alpha_composite(portrait("g1_neutral", (260, 300), bg=(210, 220, 230, 255)), (30, 140))   # the photo is NOT his face (client note)
    for i, (a, b) in enumerate((("NAME", "THEO MARLOW"), ("DOB", "04-11-1991"), ("CLASS", "C"))):
        text(d, (330, 170 + i * 100), a, 28, (90, 100, 120)); text(d, (330, 205 + i * 100), b, 46, NAVY)
    if nomatch:
        for k in range(8):
            y = random.Random(k).randint(160, 420); sl = im.crop((330, y, 856, y + 18)); im.paste(sl, (330 + random.Random(k + 9).randint(-40, 40), y))
        d = ImageDraw.Draw(im)
        d.rectangle((10, 10, 846, 530), outline=RED, width=16)
        st = Image.new("RGBA", (600, 170), (0, 0, 0, 0)); ds = ImageDraw.Draw(st); rrect(ds, (0, 0, 600, 170), 20, fill=RED + (230,))
        text(ds, (300, 85), "NO MATCH", 110, WHITE, "mm"); st = st.resize((500, 142)); im.alpha_composite(st, (330, 380))   # on the text, the photo stays clear
    rrect(d, (0, 0, 855, 539), 30, outline=(255, 255, 255), width=4)
    return im


save(license(False), "license.png"); save(license(True), "license_bad.png")


def passport_page():
    im = Image.new("RGBA", (700, 500), (236, 230, 214, 255)); d = ImageDraw.Draw(im)
    for i in range(0, 700, 14): d.line((i, 0, i + 200, 500), fill=(226, 218, 200), width=2)
    text(d, (30, 30), "PASSPORT", 44, (120, 40, 50))
    im.alpha_composite(portrait("friend_neutral", (230, 280), bg=(215, 222, 228, 255)), (30, 100))
    for i, (a, b) in enumerate((("SURNAME", "MARLOW"), ("GIVEN NAMES", "THEO"), ("NATIONALITY", "UTOPIA"))):
        text(d, (290, 110 + i * 95), a, 22, (110, 100, 90)); text(d, (290, 140 + i * 95), b, 40, (30, 30, 40))
    text(d, (30, 420), "P<UTOMARLOW<<THEO<<<<<<<<<<<<<<<<<", 30, (60, 60, 70))
    return im


save(passport_page(), "passport_page.png")
im = Image.new("RGBA", (700, 500), (120, 30, 45, 255)); d = ImageDraw.Draw(im); text(d, (350, 160), "PASSPORT", 70, GOLD, "mm")
d.ellipse((260, 230, 440, 410), outline=GOLD, width=8); save(im, "passport_cover.png")

# ---------------- EMP monitor, dashboards, S21 licensee tablet
def emp_mon(name=False):
    im = grad((960, 540), (10, 40, 64), (12, 70, 96)); d = ImageDraw.Draw(im)
    im.alpha_composite(echoself((300, 70), WHITE), (24, 16))
    for i in range(4):
        rrect(d, (30, 110 + i * 100, 600, 190 + i * 100), 14, fill=(255, 255, 255, 30))
        text(d, (50, 150 + i * 100), ["license #4471", "license #4472", "license #4473", "renewals"][i], 30, WHITE, "lm")
    for i in range(8):
        h = 40 + 30 * (i % 3) + 15 * i; d.rectangle((650 + i * 36, 480 - h, 676 + i * 36, 480), fill=TEAL)
    if name:
        rrect(d, (120, 180, 840, 360), 30, fill=GREEN); text(d, (480, 270), "THEO MARLOW ✓", 72, WHITE, "mm")
    return im


save(emp_mon(False), "emp_mon.png"); save(emp_mon(True), "emp_mon_name.png")
for k in range(3):
    im = grad((960, 540), (12, 50, 80), (18, 90, 120)); d = ImageDraw.Draw(im)
    pts = [(40 + i * 40, 420 - 200 * abs(math.sin(i * 0.4 + k)) - i * 6) for i in range(23)]
    d.line(pts, fill=TEAL, width=8); text(d, (40, 40), ["reach", "licensees", "revenue"][k], 44, WHITE)
    save(im, "dash_%d.png" % k)


def lic_new(stage):
    im = grad((1024, 720), (250, 252, 255), (226, 240, 248)); d = ImageDraw.Draw(im)
    im.alpha_composite(echoself((340, 76)), (30, 20)); text(d, (990, 58), "LICENSEE: NEW", 40, MAG, "rm")
    x = 40 + stage * 300
    card = Image.new("RGBA", (330, 420), (255, 255, 255, 255)); dc = ImageDraw.Draw(card)
    card.alpha_composite(portrait("lead_smile", (300, 300)), (15, 15)); text(dc, (165, 360), "FACE  #4471", 34, NAVY, "mm")
    im.alpha_composite(card, (min(x, 660), 140))
    d.ellipse((780, 560, 880, 660), fill=TEAL); d.ellipse((805, 585, 855, 635), fill=WHITE)
    text(d, (40, 620), "transfer likeness →", 34, NAVY, "lm")
    return im


for s in range(3):
    save(lic_new(s), "licnew_%d.png" % s)

# booth monitor / face-mesh screen (16:9) and a generic "scan" screen
fm0 = Image.open(os.path.join(PD, "lead_neutral.png")).convert("RGBA")
edges = ImageOps.grayscale(fm0.convert("RGB")).filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 18 else 0)
fm = Image.new("RGBA", fm0.size, (60, 240, 255, 0)); fm.putalpha(ImageChops.multiply(edges, fm0.split()[3]))
im = grad((1600, 900), (6, 40, 60), (10, 80, 100)); d = ImageDraw.Draw(im)
for i in range(0, 1600, 50): d.line((i, 0, i, 900), fill=(25, 195, 201, 40))
for i in range(0, 900, 50): d.line((0, i, 1600, i), fill=(25, 195, 201, 40))
fmr = fm.resize((900, 900), Image.LANCZOS); im.alpha_composite(fmr, (350, 0))
text(d, (40, 50), "capture 36/36  ·  mesh 98%", 44, TEAL + (255,), "lm"); im.alpha_composite(echoself((360, 80), WHITE), (1200, 790))
save(im, "scr_facemesh.png")
im = Image.new("RGBA", (1360, 240), (18, 90, 70, 255)); d = ImageDraw.Draw(im); text(d, (680, 120), "CIVIC SAVINGS", 140, WHITE, "mm"); save(im, "sign_civic.png")
print("UI_DONE", len(os.listdir(OUT)))
