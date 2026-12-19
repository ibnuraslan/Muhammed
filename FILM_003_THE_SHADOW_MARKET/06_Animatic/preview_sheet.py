import sys,os,glob
from PIL import Image,ImageDraw
fs=sorted(glob.glob(os.path.join(os.path.dirname(__file__),'renders/stills/*.png')))
sel=[f for f in fs if os.path.basename(f)[:3] in sys.argv[1:]] if len(sys.argv)>1 else fs
w,h=480,270;cols=3
rows=(len(sel)+cols-1)//cols
S=Image.new('RGB',(cols*w,rows*h))
for i,f in enumerate(sel):
    im=Image.open(f).convert('RGB').resize((w,h));d=ImageDraw.Draw(im);d.rectangle((0,0,40,16),fill=(0,0,0));d.text((3,2),os.path.basename(f)[:3],fill=(255,255,0))
    S.paste(im,((i%cols)*w,(i//cols)*h))
S.save(os.environ.get('SHEET_OUT','/tmp/animatic_sheet.png'))
