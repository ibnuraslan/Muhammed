from PIL import Image, ImageDraw, ImageFont, ImageEnhance
F = '/home/user/Muhammed/toolkit/audio/Anton.ttf'
im = Image.open('thumb/t7700.jpg').convert('RGB').crop((250, 110, 1930, 1055)).resize((1280, 720), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(1.3); im = ImageEnhance.Contrast(im).enhance(1.12)
g = Image.new('L', (1280, 720), 0); d = ImageDraw.Draw(g)
for x in range(700):
    d.line([(1279 - x, 0), (1279 - x, 720)], fill=int(215 * (1 - x / 700) ** 1.3))
im = Image.composite(Image.new('RGB', (1280, 720), (8, 8, 14)), im, g)
d = ImageDraw.Draw(im); y = 70
for t, size, col in [('THE NIGHT', 140, (255, 255, 255)), ('WITCHES', 165, (255, 214, 90)), ('vs. THE NAZIS', 98, (255, 255, 255))]:
    f = ImageFont.truetype(F, size); d.text((1240, y), t, font=f, fill=col, anchor='ra', stroke_width=max(3, size // 22), stroke_fill=(0, 0, 0)); y += int(size * 1.08)
im.save('/home/user/Muhammed/nightwitches-video/thumbnail.jpg', quality=92); print(y)
