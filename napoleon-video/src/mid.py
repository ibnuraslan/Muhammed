import json,sys,subprocess
from PIL import Image, ImageDraw
sec,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fr=[float(x) for x in (sys.argv[4].split(',') if len(sys.argv)>4 else ['.5'])]
S=json.load(open('tl_nap.json'))['shots']; frames=[]
for i in range(a,b+1):
  for f in fr: frames.append(int((S[i]['start']+(S[i]['end']-S[i]['start'])*f)*24))
out='/tmp/claude-0/mid'; subprocess.run(['node','tfr.js',sec,out]+[str(x) for x in frames])
ims=[]
for k,x in enumerate(frames):
  try: im=Image.open(f'{out}/t{x}.jpg').resize((640,360))
  except: im=Image.new('RGB',(640,360))
  ImageDraw.Draw(im).text((6,6),f'f{x} c{a+k//len(fr)}',fill=(255,255,0)); ims.append(im)
for p in range(0,len(ims),9):
  sh=Image.new('RGB',(1920,1080))
  for j,im in enumerate(ims[p:p+9]): sh.paste(im,((j%3)*640,(j//3)*360))
  sh.save(f'{out}/sheet_{sec}_{p//9}.jpg',quality=85); print(f'{out}/sheet_{sec}_{p//9}.jpg')
