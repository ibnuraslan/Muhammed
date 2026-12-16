import sys, numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)/255
l=(0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2])
hi=np.percentile(l,99.3); lo=np.percentile(l,1.0)
a=(a-lo)/(hi-lo)*0.88; a=np.clip(a,0,1)
l=(0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2])[...,None]
a=l+(a-l)*float(sys.argv[3])
a=np.clip(a,0,1); a=a+0.15*(a-0.5)*(1-np.abs(2*a-1))*2
Image.fromarray((np.clip(a,0,1)*255+0.5).astype(np.uint8)).save(sys.argv[2])
