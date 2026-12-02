import json,sys,os
S=json.load(open('tl_nap.json'))['shots']; cues=[int(x) for x in sys.argv[1].split(',')]; n=0
for c in cues:
  f0=round(S[c]['start']*24); f1=round(S[c]['end']*24)
  for f in range(f0-1,f1+2):
    p=f'../out/{f:05d}.jpg'
    if os.path.exists(p): os.remove(p); n+=1
print('deleted',n)
