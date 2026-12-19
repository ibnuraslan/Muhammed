import os,sys
sys.argv=[sys.argv[0]]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_character as B, bpy, numpy as np
for name in ["officer","mara","elias","merchant"]:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B.FINAL, name+".blend"))
    ob=bpy.data.objects[name]; spec=B.C[name]
    eye,hr=B.face_frame(ob,spec)
    # use Basis coordinates
    V=B.world_co(ob); rel=V-np.array(eye)
    me=ob.data
    img=max((B.img_of(m) for m in me.materials), key=lambda i:i.size[0])
    a=B.img_np(img); Hh,Ww=a.shape[:2]
    uv=me.uv_layers.active.data; uvs=np.empty(len(uv)*2,np.float32); uv.foreach_get("uv",uvs); uvs=uvs.reshape(-1,2)
    lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",lv); vuv=np.zeros((len(V),2),np.float32); vuv[lv]=uvs
    px=np.clip((vuv[:,0]%1)*Ww,0,Ww-1).astype(int); py=np.clip((vuv[:,1]%1)*Hh,0,Hh-1).astype(int)
    hh,ss,vv=B.rgb_to_hsv(a[py,px,:3])
    zone=(rel[:,0]>-0.7*hr)&(np.abs(rel[:,2])<1.0*hr)&(np.abs(rel[:,1])<0.75*hr)
    w=zone&(vv>0.62)&(ss<0.3)
    for zb in np.arange(-1.0,1.0,0.1):
        m=w&(rel[:,2]/hr>=zb)&(rel[:,2]/hr<zb+0.1)
        if m.sum(): print(name, round(zb,1), m.sum(), np.round(np.median(rel[m],0)/hr,2))
