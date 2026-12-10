import bpy, re, hashlib
import numpy as np
def h(im):
    if im.size[0]==0: return None
    a=np.empty(im.size[0]*im.size[1]*im.channels,dtype=np.float32); im.pixels.foreach_get(a)
    return hashlib.md5(a.tobytes()).hexdigest()
first={}; merged=[]
for im in list(bpy.data.images):
    key=re.sub(r"\.\d{3}$","",im.name)
    if key in first and im.size[:]==first[key].size[:]:
        merged.append((first[key],im))
    else: first.setdefault(key,im)
print("NIMAGES",len(bpy.data.images))
bad=0
for a,b in merged:
    ha,hb=h(a),h(b); same=ha==hb
    if not same: bad+=1
    users=[u.name for u in bpy.data.user_map(subset=[b])[b]]
    print("MERGE", a.name, "<-", b.name, tuple(a.size), "SAME" if same else "DIFFERENT", a.filepath, "|", b.filepath, "| users of b:", users)
print("MERGED",len(merged),"DIFFERENT",bad)
