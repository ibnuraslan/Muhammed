"""2 s end card with the CC-BY credit line (director rule: credits only on an end card, never mid-film).
python3 end_card.py FILM.mp4 OUT.mp4 W H   -> appends a 2 s card (blurred, dimmed last frame + centred credit text) to FILM.mp4"""
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
src, out, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
LINES = ['3D models CC BY 4.0 (Sketchfab):', 'antonia.sundberg · ferofluid · Azakha', 'The Center for Digital Humanities UArizona',
         'Somar52 · foxart3d']
d = tempfile.mkdtemp()
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.05', '-i', src, '-frames:v', '1', f'{d}/last.png'], check=True)
im = Image.open(f'{d}/last.png').convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(H / 60))
im = ImageEnhance.Brightness(im).enhance(0.55)
dr = ImageDraw.Draw(im); font = ImageFont.truetype(FP, round(H * 0.022)); y = H * 0.44
for t in LINES:
    x0, y0, x1, y1 = dr.textbbox((0, 0), t, font=font)
    dr.text(((W - (x1 - x0)) / 2 - x0, y), t, font=font, fill=(255, 255, 255), stroke_width=max(1, H // 960), stroke_fill=(20, 20, 20))
    y += (y1 - y0) * 1.7
im.save(f'{d}/card.png')
crf = '18' if W <= 540 else '22'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', '2', '-framerate', '30', '-i', f'{d}/card.png', '-f', 'lavfi', '-t', '2',
                '-i', 'anullsrc=r=48000:cl=stereo', '-c:v', 'libx264', '-crf', crf, '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k',
                '-shortest', f'{d}/card.mp4'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', f'{d}/card.mp4', '-filter_complex', '[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]',
                '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', crf, '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out], check=True)
print('END_CARD', out, round(dur + 2, 2), 's')
