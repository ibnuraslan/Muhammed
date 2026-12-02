import sys,glob,os
from PIL import Image, ImageDraw
d,out=sys.argv[1],sys.argv[2]; fr=sys.argv[3:]
ims=[(f,Image.open(f'{d}/t{f}.jpg').resize((640,360))) for f in fr if os.path.exists(f'{d}/t{f}.jpg')]
cols=3; rows=(len(ims)+cols-1)//cols
sh=Image.new('RGB',(640*cols,370*rows),(20,20,20)); dr=ImageDraw.Draw(sh)
for i,(f,im) in enumerate(ims):
    x,y=640*(i%cols),370*(i//cols); sh.paste(im,(x,y)); dr.text((x+4,y+361),f'f{f}',fill=(255,230,80))
sh.save(out,quality=85)
