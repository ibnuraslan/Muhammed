import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
PFX=argv[0]; RANGES=[[int(x) for x in r.split(',')] for r in argv[1].split(';')]
sc=bpy.context.scene; a=bpy.data.objects[PFX+'_Rig']; P='mixamorig:'
def cls(name):
    n=name[len(P):] if name.startswith(P) else name
    for s in ('Left','Right'):
        if n.startswith(s) and any(k in n for k in ('Arm','Hand')): return s
    if n in ('Hips','Spine','Spine1','Spine2'): return 'T'
    return None
obs=[bpy.data.objects[PFX+'_Body'],bpy.data.objects[PFX+'_Shirt']]
labels=[]
for ob in obs:
    names=[g.name for g in ob.vertex_groups]; lab=[]
    for v in ob.data.vertices:
        best=None;bw=0
        for g in v.groups:
            if g.weight>bw: bw=g.weight; best=names[g.group]
        lab.append(cls(best) if best else None)
    labels.append(np.array(lab,dtype=object))
polys=[]
for ob,lab in zip(obs,labels):
    pl={k:[] for k in ('Left','Right','T')}
    for p in ob.data.polygons:
        ls=set(lab[list(p.vertices)])
        if len(ls)==1:
            k=ls.pop()
            if k in pl: pl[k].append(list(p.vertices))
    polys.append(pl)
TOL=0.002
res=[]
for f in [ff for (F0,F1,ST) in RANGES for ff in range(F0,F1+1,ST)]:
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    V={k:[] for k in ('Left','Right','T')}; Pg={k:[] for k in V}
    sh={s:a.matrix_world@a.pose.bones[P+s+'Arm'].head for s in ('Left','Right')}
    off=0; allco=[]
    for ob,lab,pl in zip(obs,labels,polys):
        e=ob.evaluated_get(dg); me=e.to_mesh(); M=np.array(ob.matrix_world)
        co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        co=co@M[:3,:3].T+M[:3,3]; e.to_mesh_clear()
        for k in V:
            V[k].append(co[lab==k]); Pg[k]+= [[i+off for i in p] for p in pl[k]]
        allco.append(co); off+=len(co)
    allv=[Vector(x) for x in np.concatenate(allco)]
    T={k:BVHTree.FromPolygons(allv,Pg[k]) for k in V}
    V={k:np.concatenate(v) for k,v in V.items()}
    out={}
    for A_,B_ in (('Left','T'),('Right','T'),('Left','Right'),('Right','Left')):
        cnt=0; mind=9; s=sh[A_]
        for p in V[A_]:
            pv=Vector(p)
            if (pv-s).length<0.06: continue
            hit=T[B_].find_nearest(pv,0.04)
            if hit[0] is None: continue
            d=(pv-hit[0]).dot(hit[1])
            if d< -TOL: cnt+=1
            mind=min(mind,(pv-hit[0]).length if d>=0 else d)
        out[A_+'>'+B_]=(cnt,round(mind*1000,1))
    res.append((f,out)); print("FRAME",f,out,flush=True)
print("MAX", {k:max(r[1][k][0] for r in res) for k in res[0][1]})
