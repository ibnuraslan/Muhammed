import sys,json,numpy as np
w,h=180,320; a=np.fromfile(sys.argv[1],np.uint8).reshape(-1,h,w,3).astype(np.float32)/255
out=[]
for f in a:
    r,g,b=f[...,0],f[...,1],f[...,2]
    mx=f.max(-1); mn=f.min(-1); sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
    lum=0.2126*r+0.7152*g+0.0722*b
    top=f[:int(h*0.25)]; tmx=top.max(-1); tmn=top.min(-1); tsat=((tmx-tmn)/np.maximum(tmx,1e-6)).mean()
    out.append(dict(L=float(lum.mean()),C=float(lum.std()),S=float(sat.mean()),S50=float((sat>0.5).mean()),
      dark=float((lum<0.08).mean()),bright=float((lum>0.85).mean()),
      top=[float(x) for x in top.reshape(-1,3).mean(0)],topS=float(tsat),
      blue=float(((b>r+0.12)&(b>g)&(sat>0.35)).mean())))
json.dump(out,open(sys.argv[2],'w'))
