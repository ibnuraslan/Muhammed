import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; cols=int(sys.argv[2]); fs=sys.argv[3:]
W,H=420,560
s=Image.new('RGB',(cols*W,((len(fs)+cols-1)//cols)*H)); d=ImageDraw.Draw(s)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB'); im.thumbnail((W,H)); s.paste(im,((i%cols)*W,(i//cols)*H)); d.text(((i%cols)*W+6,(i//cols)*H+6),f.split('/')[-1],fill='black')
s.save(out,quality=88)
