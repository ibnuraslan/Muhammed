"""Burn the script captions into preview frames (preview only; the .blend has no captions).
python3 burn_captions.py PREV_DIR OUT_DIR captions.json   (frames f_NNNN.jpg, frame number from the name)"""
import sys, os, json, glob, re
from PIL import Image, ImageDraw, ImageFont
src, dst, cj = sys.argv[1:4]; os.makedirs(dst, exist_ok=True)
caps = json.load(open(cj))
def chunks(text, n=6):
    w = text.split(); return [" ".join(w[i:i + n]) for i in range(0, len(w), n)]
plan = [tuple(c) for c in caps]   # [frame_in, frame_out, text] at 60 fps (from the VO word timings)
for p in sorted(glob.glob(os.path.join(src, "f_*.jpg"))):
    fr = int(re.findall(r"(\d+)", os.path.basename(p))[0]); im = Image.open(p).convert("RGB"); W, H = im.size
    txt = next((c for a, b, c in plan if a <= fr < b), None)
    if txt:
        g = ImageDraw.Draw(im); fs = int(W * 0.062)
        ft = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", fs)
        # wrap to 2 lines max
        words = txt.split(); lines = []; cur = ""
        for w_ in words:
            if g.textlength((cur + " " + w_).strip(), font=ft) > W * 0.86: lines.append(cur); cur = w_
            else: cur = (cur + " " + w_).strip()
        lines.append(cur)
        y = int(H * 0.64)
        for ln in lines:
            tw = g.textlength(ln, font=ft); x = (W - tw) / 2
            g.text((x, y), ln, font=ft, fill=(255, 255, 255), stroke_width=max(2, fs // 9), stroke_fill=(0, 0, 0))
            y += int(fs * 1.2)
    im.save(os.path.join(dst, os.path.basename(p)), quality=90)
print("captions burned", dst)
