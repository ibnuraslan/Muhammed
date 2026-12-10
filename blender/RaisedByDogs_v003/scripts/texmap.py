import bpy, sys, json, numpy as np
out=sys.argv[sys.argv.index("--")+1]; res={}
def thumb(im):
    w,h=im.size; c=im.channels
    a=np.empty(w*h*c,dtype=np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,c)[...,:3]
    ys=np.linspace(0,h-1,32).astype(int); xs=np.linspace(0,w-1,32).astype(int)
    # block means
    bh,bw=h//32,w//32
    a=a[:bh*32,:bw*32].reshape(32,bh,32,bw,3).mean(axis=(1,3))
    return a.round(4).tolist()
for m in bpy.data.materials:
    if not m.node_tree: continue
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image and n.image.size[0]>0:
            res[m.name+"|"+n.name]=thumb(n.image)
json.dump(res,open(out,"w")); print("TEXMAP",len(res))
