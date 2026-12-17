import bpy, numpy as np, time
def ridge_smooth(obj, thr=0.35, rings=3, iters=12, log=print):
    me=obj.data; n=len(me.vertices)
    co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    ed=np.empty(len(me.edges)*2,np.int64); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
    deg=np.bincount(ed.ravel(),minlength=n).astype(float)
    def lap(c):
        s=np.zeros((n,3)); np.add.at(s,ed[:,0],c[ed[:,1]]); np.add.at(s,ed[:,1],c[ed[:,0]])
        return s/np.maximum(deg,1)[:,None]-c
    el=np.linalg.norm(co[ed[:,0]]-co[ed[:,1]],axis=1)
    ml=np.zeros(n); np.add.at(ml,ed[:,0],el); np.add.at(ml,ed[:,1],el); ml/=np.maximum(deg,1)
    L=lap(co); r=np.linalg.norm(L,axis=1)/np.maximum(ml,1e-9)
    region=(np.abs(co[:,1])>0.095)&(co[:,2]>0.455)&(co[:,2]<0.66)
    m=region&(r>thr)
    log('ridge seeds',int(m.sum()),'region',int(region.sum()), 'r pctl', np.percentile(r[region],[50,90,99]))
    for _ in range(rings):
        nb=m[ed[:,0]]|m[ed[:,1]]; m[ed[nb].ravel()]=True
    m&=region
    w=m.astype(float)
    for _ in range(2):  # soften mask edge
        s=np.zeros(n); np.add.at(s,ed[:,0],w[ed[:,1]]); np.add.at(s,ed[:,1],w[ed[:,0]]); w=np.maximum(w, 0.5*s/np.maximum(deg,1))
    c=co.copy()
    for i in range(iters):
        c=c+0.5*w[:,None]*lap(c)
        c=c-0.53*w[:,None]*lap(c)   # Taubin anti-shrink
    me.vertices.foreach_set('co',c.ravel()); me.update()
    log('ridge smoothed verts',int((w>0).sum()))
    return m
if __name__=='__main__':
    import sys
    for nm in ('Leo_HI','Leo_Body'):
        t=time.time(); ridge_smooth(bpy.data.objects[nm]); print(nm,time.time()-t)
