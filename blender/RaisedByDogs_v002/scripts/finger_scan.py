import bpy, sys
from mathutils import Vector
sc=bpy.context.scene; O=bpy.data.objects
TT=sc["TABLE_TOP"]; tb=O["Table"]
bb=[tb.matrix_world@Vector(c) for c in tb.bound_box]
tx0,tx1=min(v.x for v in bb),max(v.x for v in bb); ty0,ty1=min(v.y for v in bb),max(v.y for v in bb)
print("TABLE",round(TT,4),round(tx0,2),round(tx1,2),round(ty0,2),round(ty1,2))
def hand_idx(body):
    gi={g.index:g.name for g in body.vertex_groups if g.name.startswith(("finger","metacarpal","wrist"))}
    return [v.index for v in body.data.vertices if any(g.group in gi and g.weight>0.3 for g in v.groups)]
res={}
# in memory only: keep every body vertex in the evaluated mesh (the outfit masks never touch the hands)
for rig in ("Girl","Resc1","Resc2"):
    b=O[rig+".body"]
    if b.animation_data and b.animation_data.action:
        try: fcs=list(b.animation_data.action.fcurves)
        except Exception: fcs=[fc for l in b.animation_data.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            if fc.data_path.startswith("modifiers"): fc.mute=True
    for m in b.modifiers:
        if m.type=='MASK': m.show_viewport=False; m.show_render=False
for rig in ("Girl","Resc1","Resc2"):
    body=O[rig+".body"]; res[rig]=hand_idx(body)
worst=[]
def scan(f0,f1,step,rigs,surf):
    for f in range(f0,f1+1,step):
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
        for rig in rigs:
            body=O[rig+".body"]
            if body.hide_render: continue
            e=body.evaluated_get(dg); me=e.to_mesh(); M=body.matrix_world
            pts=[M@me.vertices[i].co for i in res[rig]]; e.to_mesh_clear()
            if surf=="table":
                inside=[p for p in pts if tx0<p.x<tx1 and ty0<p.y<ty1]
                if inside:
                    d=min(p.z for p in inside)-TT
                    worst.append((round(d*1000,1),f,rig,"table"))
            else:
                low=sorted(pts,key=lambda p:p.z)[:40]; dmin=9
                for p in low:
                    loc,n,i,dist=GT.ray_cast(Vector((p.x,p.y,p.z+0.3)),Vector((0,0,-1)),1.0)
                    if loc is not None: dmin=min(dmin,p.z-loc.z)
                worst.append((round(dmin*1000,1),f,rig,"ground"))
from mathutils.bvhtree import BVHTree
dg0=bpy.context.evaluated_depsgraph_get(); G=O["Ground"]; ge=G.evaluated_get(dg0); gm=ge.to_mesh()
GT=BVHTree.FromPolygons([G.matrix_world@v.co for v in gm.vertices],[pl.vertices[:] for pl in gm.polygons]); ge.to_mesh_clear()
scan(sc["T2"],sc.frame_end,1,["Girl"],"table")
tab=[w for w in worst if w[3]=="table"]
print("TABLE frames",len(tab),"min mm",min(tab) if tab else None,"below0",len([w for w in tab if w[0]<0]))
worst.clear()
scan(1,sc["T2"]-1,1,["Girl","Resc1","Resc2"],"ground")
g=[w for w in worst]
print("GROUND frames",len(g),"min",sorted(g)[:8],"below -3mm",len([w for w in g if w[0]<-3]))
