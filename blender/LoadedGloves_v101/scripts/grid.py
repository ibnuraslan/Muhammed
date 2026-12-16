# draw a labelled z grid (every 0.1 m) and x grid on ortho renders
import sys
from PIL import Image, ImageDraw
src,out,H=sys.argv[1],sys.argv[2],float(sys.argv[3])
im=Image.open(src).convert('RGB'); d=ImageDraw.Draw(im)
W,Hp=im.size; s=H*1.05/Hp; cz=H/2
for k in range(0,int(H*10)+1):
    z=k/10; y=Hp/2-(z-cz)/s; d.line([(0,y),(W,y)],fill=(255,0,0) if k%5==0 else (255,150,150),width=1); d.text((2,y-10),f'{z:.1f}',fill=(255,0,0))
for k in range(-4,5):
    x=W/2+k*0.1/s; d.line([(x,0),(x,Hp)],fill=(0,0,255) if k==0 else (150,150,255),width=1); d.text((x+2,2),f'{k/10:.1f}',fill=(0,0,255))
im.save(out)
