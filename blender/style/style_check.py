"""Style gate: compare our frames to the reference channel's measured look.
usage: python3 style_check.py video_or_image [more...]
Fails if saturation, vivid-pixel share, contrast, highlights or cool-blue presence are below the reference ranges."""
import sys,subprocess,json,os,numpy as np,tempfile
T=dict(S=(0.34,'mean saturation'),S50=(0.22,'share of vivid pixels (sat>0.5)'),C=(0.19,'contrast (luma std)'),
       bright=(0.004,'share of bright highlights (luma>0.85)'),L=(0.33,'mean brightness'))
def frames(p):
    vf="fps=1,scale=180:320" if p.lower().endswith(('.mp4','.mov','.mkv')) else "scale=180:320"
    raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,320,180,3).astype(np.float32)/255
fail=0
for p in sys.argv[1:]:
    a=frames(p); res={}
    mx=a.max(-1); mn=a.min(-1); sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
    lum=0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
    res['S']=float(np.median(sat.mean((1,2)))); res['S50']=float(np.median((sat>0.5).mean((1,2))))
    res['C']=float(np.median(lum.std((1,2)))); res['bright']=float(np.median((lum>0.85).mean((1,2)))); res['L']=float(np.median(lum.mean((1,2))))
    b=a[...,2];r=a[...,0];g=a[...,1]; cool=float(np.mean(((b>r+0.12)&(b>g-0.05)&(sat>0.3)).mean((1,2))>0.08))
    print(p)
    for k,(t,name) in T.items():
        ok=res[k]>=t; fail|= not ok
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {res[k]:.3f} (reference ≥ {t})")
    ok=cool>=0.35; fail|= not ok
    print(f"  {'PASS' if ok else 'FAIL'} frames with cool sky/teal-blue present: {cool*100:.0f}% (reference ≥ 35%, median 59%)")
sys.exit(1 if fail else 0)
