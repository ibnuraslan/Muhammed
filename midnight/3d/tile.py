import sys
from PIL import Image
fs=sys.argv[2:]; out=sys.argv[1]
cols=2; rows=(len(fs)+1)//2
W=Image.new('RGB',(960*cols,540*rows))
for i,f in enumerate(fs):
    W.paste(Image.open(f).convert('RGB').resize((960,540)),((i%cols)*960,(i//cols)*540))
W.save(out,quality=82)
