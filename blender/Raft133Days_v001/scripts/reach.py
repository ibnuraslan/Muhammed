import bpy
sc=bpy.context.scene; OB=bpy.data.objects
bad={}
for f in range(1, sc.frame_end+1, 4):
    sc.frame_set(f)
    for rn in ("Sailor","Rescuer"):
        r=OB[rn]
        if any(not c.hide_render for c in r.children if c.type=='MESH') is False: continue
        for s in "LR":
            e=((r.matrix_world@r.pose.bones["wrist."+s].head)-(r.matrix_world@r.pose.bones["IK_hand."+s].head)).length
            if e>0.04: bad.setdefault((rn,s),[]).append((f,round(e,2)))
for k,v in bad.items():
    rng=[]; 
    for f,e in v:
        if rng and f-rng[-1][1]<=8: rng[-1][1]=f; rng[-1][2]=max(rng[-1][2],e)
        else: rng.append([f,f,e])
    print("REACH",k,[(a,b,e) for a,b,e in rng])
