"""CC-BY credit line (client rule Dec 28): ONE small line, fontsize ~0.008*H, white @ 55% opacity, soft shadow, ~60 px (at 1920)
above the bottom edge, laid over the LAST 2 s of the final action shot. No end card, no logo card, no title, ever.
The full attribution is wider than the frame at 0.008*H in the only house font, so the size is capped to fit 94% of the width.
python3 credit_line.py OUT_DIR  -> OUT_DIR/credit_540.png, OUT_DIR/credit_1440.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Montserrat-ExtraBold.ttf")
T = ("3D models CC BY 4.0: 1catalogue, Al, Daniel Brück, Jasmin Daniel, Libau Media, Matthew Collings, Simon T Griffiths, "
     "allenbranch, assg709, ayumi ikeda, mornaista, swingonaset")  # CC0 assets need no on-screen credit (in CREDITS.md)
for W, H in ((540, 960), (1080, 1920), (1440, 2560)):
    k = H / 1920.0; s = round(H * 0.008 * 4)           # render at 4x for crisp small text, then downsample
    f = ImageFont.truetype(FP, s); w = f.getlength(T)
    if w > 0.94 * W * 4:
        s = int(s * 0.94 * W * 4 / w); f = ImageFont.truetype(FP, s); w = f.getlength(T)
    BW, BH = W * 4, H * 4
    x = (BW - w) / 2; asc, desc = f.getmetrics(); y = BH - 60 * k * 4 - asc
    sh = Image.new("L", (BW, BH), 0); ImageDraw.Draw(sh).text((x + 4 * k * 4 / 2, y + 4 * k * 4 / 2), T, font=f, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(3 * k * 4)).point(lambda v: int(v * 0.6))
    im = Image.new("RGBA", (BW, BH), (0, 0, 0, 0)); im.putalpha(sh)
    tx = Image.new("L", (BW, BH), 0); ImageDraw.Draw(tx).text((x, y), T, font=f, fill=255)
    white = Image.new("RGBA", (BW, BH), (255, 255, 255, 0)); white.putalpha(tx.point(lambda v: int(v * 0.55)))
    im = Image.alpha_composite(im, white).resize((W, H), Image.LANCZOS)
    im.save(os.path.join(OUT, f"credit_{W}.png"))
    print(f"CREDIT {W}x{H} font {s / 4:.1f}px ({s / 4 / H:.4f}*H) width {w / 4:.0f}px")
