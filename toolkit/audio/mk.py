import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
OUT='../three/out/%05d.jpg'
F='Anton.ttf'
def base(fr, crop=None, sat=1.25, con=1.1):
    im=Image.open(OUT%fr).convert('RGB')
    if crop: im=im.crop(crop)
    im=im.resize((1280,720),Image.LANCZOS)
    im=ImageEnhance.Color(im).enhance(sat); im=ImageEnhance.Contrast(im).enhance(con)
    return im
def grad(im, side='left', w=0.6, a=230):
    g=Image.new('L',(1280,720),0); d=ImageDraw.Draw(g)
    W=int(1280*w)
    for x in range(W):
        v=int(a*(1-x/W)**1.4)
        X = x if side=='left' else 1279-x
        d.line([(X,0),(X,720)],fill=v)
    return Image.composite(Image.new('RGB',(1280,720),(10,8,6)),im,g)
def text(im, lines, x, y, anchor='la'):
    d=ImageDraw.Draw(im)
    for t,size,col in lines:
        f=ImageFont.truetype(F,size)
        d.text((x,y),t,font=f,fill=col,anchor=anchor,stroke_width=max(3,size//22),stroke_fill=(0,0,0))
        y+=int(size*1.08)
    return im
W=(255,255,255); R=(225,30,40); Y=(255,214,90)
# A: hero face, text left
a=base(820,(260,0,1920,934)); a=grad(a,'left',.62)
text(a,[('NO COUNTRY.',150,W),('STILL',150,R),('FIGHTING.',150,R)],50,120); a.save('thumbA.jpg',quality=93)
# B: exploding locomotive
b=base(8710,(0,60,1920,1140) if False else (0,0,1920,1080),1.3,1.15); b=grad(b,'right',.6)
text(b,[('60,000 MEN',120,Y),('vs. ALL',120,W),('OF RUSSIA',120,W)],1240,140,'ra'); b.save('thumbB.jpg',quality=93)
# C: soldiers on armoured flatcar with flag
c=base(760,(0,0,1920,1080)); c=grad(c,'left',.55,200)
text(c,[('THE ARMY',130,W),('WITHOUT A',130,W),('COUNTRY',150,R)],50,130); c.save('thumbC.jpg',quality=93)
