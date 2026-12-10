"""Prepare the PitBull (Joseph AYYAD, CC-BY) as a reusable library blend: fix teeth/tongue/claw scale, reweight from body, metre scale."""
import bpy, sys
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--")+1:]; p=a[0]; out=a[1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=p)
O=bpy.data.objects
for o in list(O):
    if o.name.startswith("Icosphere"): O.remove(o)
body=O["Object_19"]; arm=O["Object_10"]
parts={"Object_13":"DogTeeth","Object_15":"DogEyes","Object_21":"DogTongue","Object_17":"DogClaws"}
for nm,new in parts.items():
    o=O[nm]; o.data.transform(Matrix.Translation((0,1.13,0.6)) @ Matrix.Scale(1.346,4))
    # reweight from body surface
    for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
    dt=o.modifiers.new("dt",'DATA_TRANSFER'); dt.object=body; dt.use_vert_data=True; dt.data_types_verts={'VGROUP_WEIGHTS'}
    dt.vert_mapping='POLYINTERP_NEAREST'; dt.layers_vgroup_select_src='ALL'; dt.layers_vgroup_select_dst='NAME'
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.datalayout_transfer(modifier="dt")
    # move it before armature
    while o.modifiers.find("dt")>0: bpy.ops.object.modifier_move_up(modifier="dt")
    bpy.ops.object.modifier_apply(modifier="dt")
    o.name=new
    if new!="DogClaws":
        import bmesh
        bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
        seen=set(); comps=[]
        for v in bm.verts:
            if v.index in seen: continue
            st=[v]; c=[]; seen.add(v.index)
            while st:
                x=st.pop(); c.append(x.index)
                for e in x.link_edges:
                    y=e.other_vert(x)
                    if y.index not in seen: seen.add(y.index); st.append(y)
            comps.append(c)
        bm.free()
        names={vg.index:vg.name for vg in o.vertex_groups}
        assign={}
        for c in comps:
            if new in ("DogTeeth","DogEyes"): assign.setdefault("Head_M_026",[]).extend(c); continue
            if new=="DogTongue": assign.setdefault("Jaw_M_027",[]).extend(c); continue
            sc_={}
            for i in c:
                for g in o.data.vertices[i].groups:
                    n=names[g.group]
                    if n in ("Head_M_026","Jaw_M_027","joint1_028"):
                        n="Jaw_M_027" if n!="Head_M_026" else n
                        sc_[n]=sc_.get(n,0)+g.weight
            dom=max(sc_,key=sc_.get) if sc_ else "Head_M_026"
            assign.setdefault(dom,[]).extend(c)
        print("RIGID",new,len(comps),{k:len(v) for k,v in assign.items()})
        for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
        for dom,idx in assign.items():
            g=o.vertex_groups.new(name=dom); g.add(idx,1.0,'REPLACE')
body.name="DogBody"; arm.name="DogRig"
# keep tongue/lower teeth on Jaw: tongue verts near jaw get mostly jaw weight from body anyway
for o in list(O):
    if o.type=='EMPTY' and not o.children: pass
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out, [o.name for o in O])
