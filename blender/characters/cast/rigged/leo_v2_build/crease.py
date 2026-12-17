import bpy, bmesh, numpy as np
def crease_smooth(obj, ang_deg=35, rings=3, iters=40, log=print):
    me=obj.data; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    import math
    th=math.cos(math.radians(ang_deg))
    flag=set()
    for f in bm.faces:
        c=f.calc_center_median()
        if not (abs(c.y)>0.095 and 0.50<c.z<0.66): continue
        nb=[g for e in f.edges for g in e.link_faces if g is not f]
        if not nb: continue
        avg=sum((g.normal for g in nb), f.normal*0); 
        if avg.length==0: continue
        if f.normal.dot(avg.normalized())<th: flag.add(f)
    vm=np.zeros(len(bm.verts),bool)
    for f in flag:
        for v in f.verts: vm[v.index]=True
    bm.free()
    n=len(me.vertices); ed=np.empty(len(me.edges)*2,np.int64); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
    for _ in range(rings):
        nb_=vm[ed[:,0]]|vm[ed[:,1]]; vm[ed[nb_].ravel()]=True
    co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    vm&=(np.abs(co[:,1])>0.09)&(co[:,2]>0.39)&(co[:,2]<0.67)
    deg=np.bincount(ed.ravel(),minlength=n).astype(float)
    w=vm.astype(float)
    def lap(c):
        s=np.zeros((n,3)); np.add.at(s,ed[:,0],c[ed[:,1]]); np.add.at(s,ed[:,1],c[ed[:,0]]); return s/np.maximum(deg,1)[:,None]-c
    c=co.copy()
    for i in range(iters):
        c=c+0.6*w[:,None]*lap(c); c=c-0.62*w[:,None]*lap(c)
    me.vertices.foreach_set('co',c.ravel()); me.update()
    log('crease faces',len(flag),'smoothed verts',int(vm.sum()))
if __name__=='__main__':
    crease_smooth(bpy.data.objects['Leo_Body'])
