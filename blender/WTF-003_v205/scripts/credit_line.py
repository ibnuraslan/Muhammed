"""Client rule (Dec 28): NO end card / logo card. The CC-BY credit is ONE small line laid over the LAST 2 s of the final shot:
fontsize ~0.008*H, white at 55% opacity, soft shadow, ~60 px (at 1920) above the bottom edge.
python3 credit_line.py FILM.mp4 OUT.mp4   (W, H read from the video)"""
import sys, os, subprocess, tempfile, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1], sys.argv[2]
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
TEXT = '3D models CC BY 4.0 (Sketchfab): antonia.sundberg, ferofluid, Azakha, The Center for Digital Humanities UArizona, Somar52, foxart3d'
info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                                           '-of', 'json', src]))
W, H = info['streams'][0]['width'], info['streams'][0]['height']; dur = float(info['format']['duration'])
fs = max(6, round(0.008 * H)); font = ImageFont.truetype(FP, fs)
tmp = ImageDraw.Draw(Image.new('L', (1, 1)))
while True:
    x0, y0, x1, y1 = tmp.textbbox((0, 0), TEXT, font=font)
    if x1 - x0 <= 0.95 * W or fs <= 6: break
    fs -= 1; font = ImageFont.truetype(FP, fs)
x = (W - (x1 - x0)) / 2 - x0; y = H - round(60 * H / 1920) - (y1 - y0) - y0
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).text((x + max(1, H // 1400), y + max(1, H // 960)), TEXT, font=font, fill=200)
sh = sh.filter(ImageFilter.GaussianBlur(max(1, H / 900)))
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.putalpha(sh.point(lambda v: int(v * 0.6)))
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(txt).text((x, y), TEXT, font=font, fill=(255, 255, 255, round(255 * 0.55)))
im = Image.alpha_composite(im, txt)
d = tempfile.mkdtemp(); im.save(f'{d}/credit.png')
crf = '18' if W <= 540 else '22'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', f'{d}/credit.png', '-filter_complex',
                f"[0:v][1:v]overlay=0:0:enable='between(t,{dur - 2:.3f},{dur:.3f})'[v]", '-map', '[v]', '-map', '0:a', '-c:v', 'libx264',
                '-crf', crf, '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], check=True)
print('CREDIT_LINE', out, f'{W}x{H}', 'font', fs, 'px, shown', round(dur - 2, 2), '-', round(dur, 2), 's')
