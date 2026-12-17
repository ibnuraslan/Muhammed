import numpy as np, json
from PIL import Image, ImageDraw
Y0=0.004555
im=np.array(Image.open('look/flat_front.png').convert('RGB')).astype(int)
r,g,b=im[:,:,0],im[:,:,1],im[:,:,2]; V=im.max(2)
def px2w(x,row): return (Y0+(x-500)*1e-4, 0.895+(650-row)*1e-4)
# --- eye opening (his left eye, screen right), then mirrored
neutral=((r-b)<33)&(V>45)
cols={}
for x in range(540,780):
    rows=[row for row in range(470,560) if neutral[row,x]]
    if not rows: continue
    # take the run containing/nearest the eye centre row 518
    runs=[];s=rows[0];p=rows[0]
    for q in rows[1:]:
        if q!=p+1: runs.append((s,p)); s=q
        p=q
    runs.append((s,p))
    best=min(runs,key=lambda t: 0 if t[0]<=518<=t[1] else min(abs(t[0]-518),abs(t[1]-518)))
    if best[1]-best[0]>=4 and best[0]<=532 and best[1]>=505: cols[x]=best
xs=sorted(cols); print('eye cols',xs[0],xs[-1],len(xs))
# keep largest contiguous span of columns
spans=[];s=xs[0];p=xs[0]
for q in xs[1:]:
    if q!=p+1: spans.append((s,p)); s=q
    p=q
spans.append((s,p)); sp=max(spans,key=lambda t:t[1]-t[0]); print('span',sp)
top=np.array([cols[x][0] for x in range(sp[0],sp[1]+1)],float); bot=np.array([cols[x][1] for x in range(sp[0],sp[1]+1)],float)
k=np.ones(9)/9
top=np.convolve(np.pad(top,4,mode='edge'),k,'valid'); bot=np.convolve(np.pad(bot,4,mode='edge'),k,'valid')
eyeL=[(px2w(x,t)[0],px2w(x,t)[1],px2w(x,bb)[1]) for x,t,bb in zip(range(sp[0],sp[1]+1),top,bot)]
# --- lip line: darkest reddish row per column
lip=[]
for x in range(360,640):
    seg=im[880:960,x]; vv=seg.max(1); red=seg[:,0]-seg[:,2]
    i=int(np.argmin(vv-0.3*red)); dark=float(np.median(im[880:960,x].max(1))-vv[i])
    lip.append((x,880+i,dark))
lip=np.array(lip)
print('lip contrast by x', [ (int(a),int(b_),round(c,1)) for a,b_,c in lip[::20]])
json.dump({'eyeL':eyeL,'lip':[(px2w(x,row)[0],px2w(x,row)[1],c) for x,row,c in lip]},open('feat2d.json','w'))
vis=Image.open('look/flat_front.png').convert('RGB'); d=ImageDraw.Draw(vis)
for x,t,bb in zip(range(sp[0],sp[1]+1),top,bot): d.point((x,t),fill=(0,255,0)); d.point((x,bb),fill=(0,255,0)); d.point((1000-x,t),fill=(0,255,255)); d.point((1000-x,bb),fill=(0,255,255))
for x,row,c in lip: d.point((x,row),fill=(255,255,0) if c>15 else (255,0,0))
vis.crop((150,380,850,1000)).resize((1050,930)).save('look/feat2d.png')
