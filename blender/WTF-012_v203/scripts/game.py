"""WTF-012: an ORIGINAL generic retro shooter for the lab monitor (no Doom assets, names or logos).
Numpy/PIL raycaster: teal tech corridor with orange light strips, one-eyed green slime blobs, crosshair, a stubby blaster, HUD.
python3 game.py OUT_DIR [fps=30]  -> OUT_DIR/g_NNNN.png (frame index n at time n/fps s, VO timeline)
Events (VO seconds): enemy appears 8.8 | turn 16.9 | move forward 17.6 | shoot 18.4 | find + fire 20.9-22.7."""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw

W, H = 256, 144
OUT = sys.argv[1]; FPS = int(sys.argv[2]) if len(sys.argv) > 2 else 30
T_END = float(sys.argv[3]) if len(sys.argv) > 3 else 35.0
os.makedirs(OUT, exist_ok=True)
# map: 1 wall panel, 2 orange strip wall, 3 door frame
_M = np.ones((14, 14), np.int32)
_M[3:13, 3:11] = 0                                             # hall 8 wide x 10 deep
for _i in range(3, 13, 2):
    _M[_i, 2] = _M[_i, 11] = 2                                 # orange light panels on the side walls
for _i in range(3, 11, 3):
    _M[2, _i] = 2
_M[2, 6] = _M[2, 7] = 3                                        # far door
_M[5, 4] = 3                                                   # one pillar left
MAP = _M

def smooth(a, b, t0, t1, t):
    if t <= t0: return a
    if t >= t1: return b
    u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); return a + (b - a) * u

ENEMIES = [
    (8.8, 18.55, lambda t: (smooth(8.6, 8.0, 8.8, 12.0, t), smooth(7.6, 8.6, 8.8, 16.0, t))),
    (19.5, 22.05, lambda t: (smooth(3.6, 4.3, 19.5, 21.0, t), smooth(7.4, 8.1, 19.5, 21.5, t))),
    (20.1, 22.62, lambda t: (smooth(4.6, 5.2, 20.1, 21.5, t), smooth(5.6, 6.2, 20.1, 22.0, t))),
]
def _ang(p, e): return math.atan2(e[1] - p[1], e[0] - p[0])
def player(t):
    x = 6.5; y = 12.3
    y = smooth(y, 11.0, 17.6, 18.35, t)
    y = smooth(y, y - 1.6, 23.0, 33.5, t)
    A0 = -math.pi / 2
    A1 = _ang((6.5, 11.0), ENEMIES[0][2](18.55))
    A2 = _ang((6.5, 11.0), ENEMIES[1][2](22.05))
    A3 = _ang((6.5, 11.0), ENEMIES[2][2](22.62))
    a = A0
    a = smooth(a, A1, 16.9, 17.5, t)
    a = smooth(a, A2, 20.9, 21.5, t)
    a = smooth(a, A3, 22.15, 22.45, t)
    a = smooth(a, A0, 23.0, 24.0, t)
    bob = math.sin(t * 2.2) * 0.6 + (math.sin(t * 9) * 1.4 if (17.6 < t < 18.35 or t > 23.0) else 0)
    return x, y, a, bob

SHOTS = [18.4, 21.98, 22.56]

# textures
def wall_tex(kind):
    tx = np.zeros((64, 64, 3), np.float32)
    base = np.array([40, 150, 170]) if kind != 3 else np.array([120, 70, 150])
    tx[:] = base
    tx[::16, :] = base * 0.6; tx[:, ::32] = base * 0.6               # panel seams
    tx[30:34, :] = base * 0.75
    rivet = np.zeros((64, 64), bool); rivet[4::16, 4::32] = True; rivet[4::16, 28::32] = True
    tx[rivet] = [200, 215, 220]
    if kind == 2:
        tx[22:42, 6:58] = [255, 150, 40]; tx[26:38, 10:54] = [255, 205, 110]   # orange light strip
    if kind == 3:
        tx[:, 26:38] = [40, 44, 52]; tx[8:12, 27:37] = [70, 255, 150]          # door slot + green lamp
    return np.clip(tx, 0, 255)
TEX = {k: wall_tex(k) for k in (1, 2, 3)}

def blob_sprite(phase, hit):
    S = 64; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sq = 1 + 0.08 * math.sin(phase * 6)
    if hit < 0:
        w = 44 * sq; h = 46 / sq
        d.ellipse([32 - w / 2, 62 - h, 32 + w / 2, 62], fill=(70, 200, 60, 255), outline=(20, 90, 20, 255), width=2)
        d.ellipse([32 - w / 2 + 6, 62 - h + 5, 32 - 2, 62 - h + 16], fill=(150, 240, 120, 255))     # shine
        d.ellipse([22, 62 - h + 10, 42, 62 - h + 30], fill=(250, 250, 240, 255), outline=(20, 60, 20, 255), width=2)
        d.ellipse([28, 62 - h + 15, 37, 62 - h + 25], fill=(200, 30, 40, 255))
        d.ellipse([31, 62 - h + 18, 34, 62 - h + 21], fill=(15, 15, 15, 255))
        d.chord([22, 50, 42, 60], 0, 180, fill=(30, 70, 25, 255))
    else:                                           # splat (0..1)
        r = 10 + hit * 26; a = int(255 * (1 - hit * 0.7))
        for k in range(9):
            ang = k * 0.7; rr = r * (0.6 + 0.4 * ((k * 37) % 10) / 10)
            cx = 32 + math.cos(ang) * rr * 0.8; cy = 46 + math.sin(ang) * rr * 0.35
            d.ellipse([cx - 6, cy - 4, cx + 6, cy + 4], fill=(90, 220, 70, a))
        d.ellipse([32 - r * 0.7, 52, 32 + r * 0.7, 62], fill=(60, 170, 50, a))
    return np.asarray(im).astype(np.float32)

def gun_sprite(flash):
    im = Image.new('RGBA', (70, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if flash > 0:
        r = 10 + 10 * flash
        d.ellipse([35 - r, 8 - r * 0.8, 35 + r, 8 + r * 0.8], fill=(255, 230, 120, 230)); d.ellipse([35 - r / 2, 8 - r / 2.5, 35 + r / 2, 8 + r / 2.5], fill=(255, 255, 230, 255))
    d.polygon([(24, 50), (28, 14), (42, 14), (46, 50)], fill=(150, 160, 175, 255), outline=(40, 45, 55, 255))
    d.rectangle([30, 6, 40, 16], fill=(90, 100, 115, 255), outline=(30, 35, 45, 255))
    d.rectangle([31, 24, 39, 30], fill=(60, 220, 255, 255))
    return np.asarray(im).astype(np.float32)

def paste(img, spr, x0, y0):
    h, w = spr.shape[:2]
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    s = spr[ya - y0:yb - y0, xa - x0:xb - x0]; al = s[..., 3:4] / 255
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - al) + s[..., :3] * al

FOV = 1.15
ys = np.arange(H)
def frame(t):
    px, py, pa, bob = player(t)
    img = np.zeros((H, W, 3), np.float32)
    horizon = H // 2 + int(bob)
    # ceiling / floor
    for y in range(H):
        if y < horizon:
            k = (horizon - y) / horizon; img[y] = np.array([70, 95, 140]) * (0.7 + 0.3 * k)
        else:
            k = (y - horizon) / (H - horizon + 1)
            img[y] = np.array([70, 74, 84]) * (0.45 + 0.55 * k)
    # checker floor (cheap floor-casting)
    for y in range(horizon + 1, H):
        dist = (H / 2) / max(1e-3, (y - horizon)) * 1.0
        cols = np.arange(W); ang = pa + (cols / W - 0.5) * FOV
        fx = px + np.cos(ang) * dist / np.cos(ang - pa); fy = py + np.sin(ang) * dist / np.cos(ang - pa)
        chk = ((np.floor(fx * 2) + np.floor(fy * 2)) % 2 == 0)
        shade = min(1, 3.0 / dist)
        img[y, chk] = np.array([96, 100, 112]) * (0.35 + 0.65 * shade)
        img[y, ~chk] = np.array([66, 70, 80]) * (0.35 + 0.65 * shade)
    for y in range(0, horizon - 1, 7):
        img[y:y + 2] = img[y:y + 2] * 0.5 + np.array([150, 220, 255]) * 0.5
    zbuf = np.full(W, 1e9)
    for c in range(W):
        ang = pa + (c / W - 0.5) * FOV; dx, dy = math.cos(ang), math.sin(ang)
        mx, my = int(px), int(py)
        ddx = abs(1 / dx) if dx else 1e30; ddy = abs(1 / dy) if dy else 1e30
        sx = 1 if dx > 0 else -1; sy = 1 if dy > 0 else -1
        sdx = ((mx + 1 - px) if dx > 0 else (px - mx)) * ddx; sdy = ((my + 1 - py) if dy > 0 else (py - my)) * ddy
        side = 0
        for _ in range(64):
            if sdx < sdy: sdx += ddx; mx += sx; side = 0
            else: sdy += ddy; my += sy; side = 1
            if MAP[my, mx] > 0: break
        dist = (sdx - ddx) if side == 0 else (sdy - ddy)
        dist *= math.cos(ang - pa); dist = max(dist, 0.05); zbuf[c] = dist
        hgt = int(H / dist * 1.7)
        wx = (py + dist / math.cos(ang - pa) * dy) if side == 0 else (px + dist / math.cos(ang - pa) * dx)
        u = int((wx % 1) * 64)
        y0 = horizon - hgt // 2; y1 = y0 + hgt
        ya, yb = max(0, y0), min(H, y1)
        if yb <= ya: continue
        v = ((np.arange(ya, yb) - y0) / max(1, hgt) * 64).astype(int).clip(0, 63)
        col = TEX[int(MAP[my, mx])][v, u]
        shade = (0.8 if side else 1.0) * min(1.0, 3.2 / dist + 0.25)
        img[ya:yb, c] = col * shade
    # enemies
    spr_list = []
    for k, (ta, th, pos) in enumerate(ENEMIES):
        if t < ta or t > th + 0.6: continue
        ex, ey = pos(min(t, th))
        hit = -1 if t < th else (t - th) / 0.6
        # entrance: rises out of the floor slot over 0.3 s
        rise = smooth(0.0, 1.0, ta, ta + 0.3, t)
        spr_list.append((math.hypot(ex - px, ey - py), ex, ey, hit, rise, k))
    for dist, ex, ey, hit, rise, k in sorted(spr_list, reverse=True):
        rel = math.atan2(ey - py, ex - px) - pa
        rel = (rel + math.pi) % (2 * math.pi) - math.pi
        if abs(rel) > FOV: continue
        pd = dist * math.cos(rel)
        if pd < 0.2: continue
        sx_ = int((0.5 + math.tan(rel) / (2 * math.tan(FOV / 2))) * W)
        size = int(H / pd * 1.25)
        if size < 2: continue
        spr = blob_sprite(t + k, hit)
        im = Image.fromarray(spr.astype(np.uint8), 'RGBA').resize((size, size), Image.NEAREST)
        s = np.asarray(im).astype(np.float32).copy()
        s[..., :3] *= min(1, 3.5 / pd + 0.3)
        visible_h = int(size * rise)
        if visible_h <= 0: continue
        s = s[:visible_h]
        x0 = sx_ - size // 2; ybase = horizon + int(H / pd * 0.85)
        y0 = ybase - visible_h
        # occlusion per column
        for cc in range(max(0, x0), min(W, x0 + size)):
            if zbuf[cc] > pd:
                col = s[:, cc - x0:cc - x0 + 1]
                paste(img, col, cc, y0)
    # crosshair + gun + HUD
    shot = max([1 - (t - s_) / 0.12 for s_ in SHOTS if 0 <= t - s_ < 0.12] + [0])
    recoil = int(6 * max([1 - (t - s_) / 0.2 for s_ in SHOTS if 0 <= t - s_ < 0.2] + [0]))
    g = Image.fromarray(gun_sprite(shot).astype(np.uint8), 'RGBA').resize((105, 75), Image.NEAREST)
    paste(img, np.asarray(g).astype(np.float32), W // 2 + 22, H - 75 - 12 + recoil + int(abs(bob)))
    cx, cy = W // 2, H // 2
    cc = np.array([120, 255, 140]) if not shot else np.array([255, 255, 160])
    for d_ in (3, 4, 5, 6): img[cy, cx - d_] = cc; img[cy, cx + d_] = cc; img[cy - d_, cx] = cc; img[cy + d_, cx] = cc
    img[H - 22:H] = np.array([40, 44, 54]); img[H - 22] = np.array([120, 130, 150])
    hud = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(hud)
    kills = sum(1 for (_, th, _) in ENEMIES if t > th)
    d.rectangle([6, H - 17, 70, H - 6], fill=(30, 32, 40)); d.rectangle([7, H - 16, 7 + 62, H - 7], fill=(220, 60, 60))
    d.text((80, H - 18), "HP 100", fill=(255, 220, 120)); d.text((140, H - 18), "AMMO %d" % (50 - sum(1 for s_ in SHOTS if t > s_)), fill=(120, 230, 255))
    d.text((208, H - 18), "x%d" % kills, fill=(140, 255, 140))
    a = np.asarray(hud).astype(np.float32)
    # subtle scanlines
    a[::2] *= 0.9
    return a.astype(np.uint8)

n = int(T_END * FPS)
for i in range(n):
    p = os.path.join(OUT, 'g_%04d.png' % i)
    if os.path.exists(p): continue
    Image.fromarray(frame(i / FPS)).save(p)
print('GAME_FRAMES', n)
