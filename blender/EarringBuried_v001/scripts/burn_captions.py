"""Burn the fixed-style captions (HQ_V2_BRIEF.md CAPTION STYLE) onto rendered frames.
python3 burn_captions.py captions.json IN_DIR OUT_DIR FPS_OF_FRAMES [frame_start_film=1] [step=1]
IN_DIR holds frames named *_NNNN.(png|jpg) in FILM frame numbers (60 fps timeline); step = film frames per image.
Style: Montserrat ExtraBold, lowercase, 1 line, size H*0.034, white, 1 px dark stroke @960,
drop shadow (+1,+3) blur 3 black 80%, centred, text top at y = H*0.765. All values scale with H."""
import sys, os, json, glob, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cap = json.load(open(sys.argv[1])); IN, OUT = sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
fps = cap['fps']; chunks = cap['chunks']; end = cap['end']
def text_at(frame):
    t = (frame - 1) / fps
    cur = None
    for i, (txt, on) in enumerate(chunks):
        if t >= on: cur = txt
    return cur if t <= end + 0.05 else None
files = sorted(glob.glob(os.path.join(IN, '*.png')) + glob.glob(os.path.join(IN, '*.jpg')))
for fp in files:
    m = re.search(r'(\d+)\.(png|jpg)$', fp); fr = int(m.group(1))
    im = Image.open(fp).convert('RGB'); W, H = im.size; k = H / 960.0
    txt = text_at(fr)
    if txt:
        font = ImageFont.truetype(FONT, round(H * 0.034))
        tw = font.getbbox(txt)
        x = (W - (tw[2] - tw[0])) / 2 - tw[0]; y = H * 0.765 - tw[1]
        sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).text((x + 1 * k, y + 3 * k), txt, font=font, fill=204)
        sh = sh.filter(ImageFilter.GaussianBlur(3 * k / 2))
        im.paste(Image.new('RGB', im.size, (0, 0, 0)), (0, 0), sh)
        d = ImageDraw.Draw(im)
        d.text((x, y), txt, font=font, fill=(255, 255, 255), stroke_width=max(1, round(1 * k)), stroke_fill=(20, 20, 20))
    im.save(os.path.join(OUT, os.path.splitext(os.path.basename(fp))[0] + '.jpg'), quality=93)
print('captions burned', len(files))
