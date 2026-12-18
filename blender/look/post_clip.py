"""Frames -> captioned MP4 (and 2K upscale), caption style per HQ_V2_BRIEF "CAPTION STYLE".
  python3 post_clip.py FRAMES_DIR OUT.mp4 [--fps 30] [--up2k OUT_2k.mp4] [--burn-frame]
Captions are lowercase, 2-4 words, one line, Montserrat ExtraBold, px = H*0.034, white fill,
1 px dark stroke @960, shadow (+1,+3) blur 3 black 80 %, centred, text top at y = H*0.765."""
import sys, os, glob, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
CAPS = [(1, 75, 'meet our new'), (76, 150, 'main character'), (151, 225, 'real skin, wet eyes'), (226, 300, 'and a real smile')]

def caption(im, text):
    W, H = im.size; k = H / 960
    f = ImageFont.truetype(FONT, round(H * 0.034))
    d0 = ImageDraw.Draw(im); bb = d0.textbbox((0, 0), text, font=f)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]; y = H * 0.765 - bb[1]
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((x + 1 * k, y + 3 * k), text, font=f, fill=(0, 0, 0, 204))
    sh = sh.filter(ImageFilter.GaussianBlur(3 * k))
    im = Image.alpha_composite(im.convert('RGBA'), sh)
    d = ImageDraw.Draw(im)
    d.text((x, y), text, font=f, fill=(255, 255, 255, 255), stroke_width=max(1, round(k)), stroke_fill=(20, 20, 20, 255))
    return im.convert('RGB')

def main():
    a = sys.argv[1:]; src, out = a[0], a[1]
    fps = int(a[a.index('--fps') + 1]) if '--fps' in a else 30
    frames = sorted(glob.glob(os.path.join(src, '*.png')))
    tmp = tempfile.mkdtemp()
    for i, p in enumerate(frames, 1):
        im = Image.open(p).convert('RGB')
        txt = next((t for s, e, t in CAPS if s <= i <= e), None)
        if txt: im = caption(im, txt)
        if '--burn-frame' in a:
            ImageDraw.Draw(im).text((6, 6), str(i), fill=(0, 0, 0))
        im.save(os.path.join(tmp, '%04d.png' % i))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(tmp, '%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', '-movflags', '+faststart', out], check=True)
    if '--up2k' in a:
        o2 = a[a.index('--up2k') + 1]
        # upscale the clean frames, then caption at 2K so the text stays sharp
        tmp2 = tempfile.mkdtemp()
        for i, p in enumerate(frames, 1):
            im = Image.open(p).convert('RGB').resize((1440, 2560), Image.LANCZOS)
            im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
            txt = next((t for s, e, t in CAPS if s <= i <= e), None)
            if txt: im = caption(im, txt)
            im.save(os.path.join(tmp2, '%04d.png' % i))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(tmp2, '%04d.png'),
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'slow', '-movflags', '+faststart', o2], check=True)
    print('wrote', out)

if __name__ == '__main__':
    main()
