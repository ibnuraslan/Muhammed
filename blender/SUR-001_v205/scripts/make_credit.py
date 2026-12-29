"""make_credit.py OUT_DIR -> OUT_DIR/{540,1440,1080}/credit.png
Client rule (Dec 28): no end card ever. The CC-BY credit is ONE small line laid over the last 2 s of the final shot:
fontsize ~0.008 x H, white at 55 % opacity, soft shadow, ~60 px (at 1920) above the bottom edge. Transparent RGBA, full frame."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "Inter-Medium.otf")   # SIL OFL
TEXT = "3D models CC BY 4.0 (Sketchfab): The Center for Digital Humanities UArizona, Somar52, foxart3d, Oldmode, Yu, FrankJohansson"
for W in (540, 1080, 1440):
    H = W * 16 // 9; S = 4   # supersample for clean small text
    font = ImageFont.truetype(FP, round(0.008 * H * S))   # exact 0.008 x H via supersampling
    x0, y0, x1, y1 = font.getbbox(TEXT); tw = x1 - x0
    assert tw <= (W - 2 * round(0.05 * W)) * S, f"credit too wide at {W}: {tw / S}"
    bottom = H - round(60 * H / 1920)              # text bottom ~60 px (at 1920) above the frame edge
    x = (W * S - tw) // 2 - x0; y = bottom * S - y1
    sh = Image.new("L", (W * S, H * S), 0); ImageDraw.Draw(sh).text((x + S, y + S), TEXT, font=font, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(1.6 * S))
    tx = Image.new("L", (W * S, H * S), 0); ImageDraw.Draw(tx).text((x, y), TEXT, font=font, fill=round(0.55 * 255))
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), mask=sh)                # soft shadow
    white = Image.new("RGBA", im.size, (255, 255, 255, 255)); white.putalpha(tx)
    im = Image.alpha_composite(im, white).resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.join(OUT, str(W)), exist_ok=True); im.save(os.path.join(OUT, str(W), "credit.png"))
    print("credit", W, "x", H, "font", round(0.008 * H, 1), "px, width", tw // S, "px")
