import json,sys
from PIL import Image, ImageDraw
S=json.load(open('tl_nap.json'))['shots']; cues=[int(x) for x in sys.argv[1].split(',')]; out=sys.argv[2]
ims=[]
for c in cues:
  for f in (.15,.5,.85):
    fr=int((S[c]['start']+(S[c]['end']-S[c]['start'])*f)*24)
    try: im=Image.open(f'../out/{fr:05d}.jpg').resize((480,270))
    except: im=Image.new('RGB',(480,270),(255,0,255))
    ImageDraw.Draw(im).text((4,4),f'c{c} f{fr}',fill=(255,255,0)); ims.append(im)
for p in range(0,len(ims),12):
  sh=Image.new('RGB',(1440,1080))
  for j,im in enumerate(ims[p:p+12]): sh.paste(im,((j%3)*480,(j//3)*270))
  sh.save(f'{out}_{p//12}.jpg',quality=85); print(f'{out}_{p//12}.jpg')
