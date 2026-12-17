# selfcross.py -- OUT.json STEP : forearm/hand vertices inside the torso volume (per-slice convex hull in pelvis space, shrunk 1.5 cm),
# and left/right hands closer than 8 cm (crossed / clasped). This film's rig names (uarm/farm/hand, pelvis/spine/chest/neck).
import bpy, sys, json, numpy as np
from bpy_extras.object_utils import world_to_camera_view
a=sys.argv[sys.argv.index("--")+1:]; OUT=a[0]; STEP=int(a[1])
sc=bpy.context.scene; cam=sc.camera
def hull(P):
    P=sorted(set(map(tuple,np.round(P,4))))
    if len(P)<3: return None
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];up=[]
    for p in P:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return np.array(lo[:-1]+up[:-1])
def inside(h,q,m=0.015):
    # q (N,2); inside convex ccw polygon with margin m
    ok=np.ones(len(q),bool)
    for i in range(len(h)):
        a=h[i]; b=h[(i+1)%len(h)]; e=b-a; n=np.array([e[1],-e[0]])/max(np.linalg.norm(e),1e-9)  # outward for ccw
        ok&=((q-a)@n)<-m
    return ok
res={"frames":{},"counts":{}}
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE' and 'farm.L' in o.pose.bones]
info={}
for r in rigs:
    b=[c for c in r.children if c.type=='MESH' and 'BODY' in c.name]
    if not b: continue
    b=b[0]; gi={g.index:g.name for g in b.vertex_groups}
    dom=np.array([gi[max(v.groups,key=lambda g:g.weight).group] if v.groups else '' for v in b.data.vertices])
    tor=np.isin(dom,['pelvis','spine','chest'])
    probe=np.array([d.startswith(('farm','hand')) for d in dom])
    info[r.name]=(b,tor,probe)
for f in range(sc.frame_start,sc.frame_end+1,STEP):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for r in rigs:
        if r.name not in info: continue
        b,tor,probe=info[r.name]
        if b.hide_render: continue
        e=b.evaluated_get(dg); me=e.to_mesh(); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); e.to_mesh_clear()
        co=co.reshape(-1,3)
        if len(co)!=len(tor): continue
        # pelvis space
        M=np.array(r.matrix_world @ r.pose.bones['pelvis'].matrix); Mi=np.linalg.inv(M)
        W=(np.array(b.matrix_world)@np.c_[co,np.ones(len(co))].T).T[:,:3]
        L=(Mi@np.c_[W,np.ones(len(W))].T).T[:,:3]   # pelvis bone space: Y along the spine
        T=L[tor]; Pr=L[probe]; hits=0
        y0,y1=T[:,1].min(),T[:,1].max()
        for ys in np.arange(y0,y1,0.04):
            sl=T[(T[:,1]>=ys)&(T[:,1]<ys+0.04)]
            if len(sl)<20: continue
            h=hull(sl[:,[0,2]]); 
            if h is None: continue
            q=Pr[(Pr[:,1]>=ys)&(Pr[:,1]<ys+0.04)]
            if len(q): hits+=int(inside(h,q[:,[0,2]]).sum())
        # crossed hands
        hl=r.matrix_world@r.pose.bones['hand.L'].tail; hr=r.matrix_world@r.pose.bones['hand.R'].tail
        vis=world_to_camera_view(sc,cam,r.matrix_world@r.pose.bones['chest'].head)
        seen=0<=vis.x<=1 and 0<=vis.y<=1 and vis.z>0
        if hits>=5: res["frames"].setdefault(str(f),[]).append([r.name,"HAND_IN_TORSO",hits,seen]); res["counts"]["HAND_IN_TORSO"]=res["counts"].get("HAND_IN_TORSO",0)+1
        if (hl-hr).length<0.08: res["frames"].setdefault(str(f),[]).append([r.name,"HANDS_CROSS",round((hl-hr).length,3),seen]); res["counts"]["HANDS_CROSS"]=res["counts"].get("HANDS_CROSS",0)+1
json.dump(res,open(OUT,"w"),indent=1); print("SELFCROSS",res["counts"])
