"""Generate a dark crumpled-paper background (9:16) like the reference short.

Builds a height field from hundreds of random folds (creases) plus ridged
noise, lights it from the top-left, and tones it to near-black charcoal.

Usage: python3 make_background.py [out.png] [--seed N] [--w 1080 --h 1920]
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter


def value_noise(w, h, cell, rng):
    gw, gh = w // cell + 2, h // cell + 2
    g = Image.fromarray(np.uint8(rng.random((gh, gw)) * 255))
    g = g.resize((gw * cell, gh * cell), Image.BICUBIC)
    return np.asarray(g, np.float32)[:h, :w] / 127.5 - 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="assets/background.png")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--w", type=int, default=1080)
    ap.add_argument("--h", type=int, default=1920)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    W, H = a.w, a.h
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    hgt = np.zeros((H, W), np.float32)
    # folds: each is a tent ("|distance|") along a random line, fading out
    # with distance from its centre so creases end like real crumples
    for _ in range(650):
        cx, cy = rng.random() * W, rng.random() * H
        th = rng.random() * np.pi
        nx, ny = np.cos(th), np.sin(th)
        d = (xx - cx) * nx + (yy - cy) * ny          # across the crease
        along = -(xx - cx) * ny + (yy - cy) * nx      # along the crease
        L = rng.uniform(40, 260)
        env = np.exp(-(along / L) ** 2 - (d / (L * 0.6)) ** 2)
        hgt += rng.choice([-1, 1]) * rng.uniform(0.3, 1.0) * np.abs(d) * env * 0.12
    # ridged noise for small wrinkles
    for cell, amp in ((120, 5.0), (55, 2.0)):
        hgt += (1 - np.abs(value_noise(W, H, cell, rng))) * amp

    gy, gx = np.gradient(hgt)
    n = np.stack([-gx, -gy, np.full_like(gx, 1.0)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    light = np.array([-0.55, -0.65, 0.5], np.float32)
    light /= np.linalg.norm(light)
    shade = np.clip(n @ light, 0, 1)

    grain = value_noise(W, H, 2, rng) * 0.5 + rng.normal(0, 0.5, (H, W))
    vig = 1 - 0.55 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
    lum = (10 + shade ** 1.8 * 78) * vig + grain * 2.5
    img = Image.fromarray(np.uint8(np.clip(lum, 0, 255))).filter(ImageFilter.GaussianBlur(0.8))
    img.convert("RGB").save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
