"""CC-BY credit overlay (client rule, Dec 28 2026): ONE small line, font px = 0.008 x H, white at 55 % opacity,
soft shadow, ~60 px (at 1920 H) above the bottom edge. Shown only over the final action shot (see assemble_preview.sh).
No logo card, no end card, no title.
usage: python3 credit.py OUT_DIR WIDTH [WIDTH ...]   -> OUT_DIR/<W>/credit.png (W x 16/9 W, RGBA)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEXT = ("CC BY 4.0, Sketchfab: Comrade1280, BellePelouse, exleute, G., JinnMx, Rafael Benites de Souza, "
        "Una.K.Carlstr\u00f8m, bogdanzloy20280, LisaGrint, luntikboy")
FONT = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
MAXW = 0.92            # widest the line may be, as a share of W; wider lines are condensed horizontally to fit
OPAC = 0.55


def make(W, out):
    H = round(W * 16 / 9)
    S = 4                                                  # supersample, then scale down (sharp small text)
    font = ImageFont.truetype(FONT, round(0.008 * H * S))
    x0, y0, x1, y1 = font.getbbox(TEXT)
    tw, th = x1 - x0, y1 - y0
    pad = 6 * S
    txt = Image.new("L", (tw + 2 * pad, th + 2 * pad), 0)
    ImageDraw.Draw(txt).text((pad - x0, pad - y0), TEXT, font=font, fill=255)
    sq = min(1.0, MAXW * W * S / tw)                       # horizontal condense factor (1.0 = none)
    nw, nh = max(1, round(txt.width * sq / S)), max(1, round(txt.height / S))
    txt = txt.resize((nw, nh), Image.LANCZOS)
    shadow = txt.filter(ImageFilter.GaussianBlur(max(1.0, H / 960)))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx = (W - nw) // 2
    base = H - round(60 * H / 1920)                        # bottom of the glyphs ~60 px (at 1920) above the edge
    cy = base - (nh - round(6 * S / S))
    off = max(1, round(H / 1280))
    sh = Image.new("RGBA", (nw, nh), (0, 0, 0, 0)); sh.putalpha(shadow.point(lambda v: int(v * 0.6)))
    img.alpha_composite(sh, (cx + off, cy + off))
    fg = Image.new("RGBA", (nw, nh), (255, 255, 255, 0)); fg.putalpha(txt.point(lambda v: int(v * OPAC)))
    img.alpha_composite(fg, (cx, cy))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    print(f"{out}: {W}x{H} font {0.008 * H:.1f}px condense {sq:.3f} line {nw}px")


if __name__ == "__main__":
    for w in sys.argv[2:]:
        make(int(w), os.path.join(sys.argv[1], w, "credit.png"))
