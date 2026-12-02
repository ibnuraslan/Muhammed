import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
OUT='/home/user/nap/out/%05d.jpg'; F='/home/user/Muhammed/toolkit/audio/Anton.ttf'
fr=int(sys.argv[1]); crop=tuple(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 else (0,0,1920,1080)
im=Image.open(OUT%fr).convert('RGB').crop(crop).resize((1280,720),Image.LANCZOS)
im=ImageEnhance.Color(im).enhance(1.25); im=ImageEnhance.Contrast(im).enhance(1.12)
g=Image.new('L',(1280,720),0); d=ImageDraw.Draw(g)
for x in range(760):
    d.line([(x,0),(x,720)],fill=int(215*(1-x/760)**1.4))
im=Image.composite(Image.new('RGB',(1280,720),(10,8,6)),im,g)
d=ImageDraw.Draw(im); y=70
for t,size,col in [('WHAT HAPPENED',118,(255,255,255)),('AFTER',118,(255,255,255)),('WATERLOO?',150,(255,214,90))]:
    f=ImageFont.truetype(F,size); d.text((52,y),t,font=f,fill=col,stroke_width=max(3,size//22),stroke_fill=(0,0,0)); y+=int(size*1.08)
im.save(sys.argv[3] if len(sys.argv)>3 else '/home/user/Muhammed/napoleon-video/thumbnail.jpg',quality=92)
