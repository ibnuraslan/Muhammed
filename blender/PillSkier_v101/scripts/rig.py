# rig.py -- IN.blend OUT.blend  : rotate to face -Y, build armature, computed weights, glove recolour
import bpy, sys, math, numpy as np
from mathutils import Vector, Matrix
a=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
body=bpy.data.objects["BODY"]
FACE=float(a[2]) if len(a)>2 else -90
body.data.transform(Matrix.Rotation(math.radians(FACE),4,'Z')); body.data.update()
bpy.context.view_layer.objects.active=body; body.select_set(True)
H=max(v.co.z for v in body.data.vertices)
s=H/1.88
J={ # joint positions for 1.88 m A-pose (x lateral, character left=+x)
 'pelvis':(0,0,0.97),'spine':(0,0,1.10),'chest':(0,0,1.28),'neck':(0,0,1.50),'head':(0,0,1.60),'headtop':(0,0,1.88),
 'clav':(0.03,0,1.44),'shoulder':(0.19,0,1.43),'elbow':(0.25,0,1.13),'wrist':(0.27,0,0.86),'handtip':(0.285,0,0.70),
 'hip':(0.09,0,0.93),'knee':(0.085,0,0.50),'ankle':(0.085,0.02,0.09),'toe':(0.085,-0.14,0.02)}
import json
if len(a)>3: J.update({k:tuple(v) for k,v in json.loads(a[3]).items()})
RS=float(a[4]) if len(a)>4 else 1.0
LEGZ=float(a[5]) if len(a)>5 else 1.02
ARMX=float(a[6]) if len(a)>6 else 0.2
EXCLX=float(a[7]) if len(a)>7 else 0.0
J={k:Vector(v)*s for k,v in J.items()}
def M(k,side=1): v=J[k].copy(); v.x*=side; return v
# armature
ad=bpy.data.armatures.new("RIG"); arm=bpy.data.objects.new("RIG",ad); bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
def B(n,h,t,p=None):
    b=ad.edit_bones.new(n); b.head=h; b.tail=t; b.roll=0
    if p: b.parent=ad.edit_bones[p]; b.use_connect=False
    return b
B('root',Vector((0,0,0)),Vector((0,0.3*s,0)))
B('pelvis',M('pelvis'),M('spine'),'root'); B('spine',M('spine'),M('chest'),'pelvis'); B('chest',M('chest'),M('neck'),'spine')
B('neck',M('neck'),M('head'),'chest'); B('head',M('head'),M('headtop'),'neck')
for side,sx in (('L',1),('R',-1)):
    B('clav.'+side,M('clav',sx),M('shoulder',sx),'chest')
    B('uarm.'+side,M('shoulder',sx),M('elbow',sx),'clav.'+side)
    B('farm.'+side,M('elbow',sx),M('wrist',sx),'uarm.'+side)
    B('hand.'+side,M('wrist',sx),M('handtip',sx),'farm.'+side)
    B('thigh.'+side,M('hip',sx),M('knee',sx),'pelvis')
    B('shin.'+side,M('knee',sx),M('ankle',sx),'thigh.'+side)
    B('foot.'+side,M('ankle',sx),M('toe',sx),'shin.'+side)
for b in ad.edit_bones:  # roll so local X ~ world X
    b.align_roll(Vector((0,-1,0)) if abs(b.vector.normalized().z)>0.5 else Vector((0,0,1)))
bpy.ops.object.mode_set(mode='OBJECT')
# computed weights
V=np.array([v.co[:] for v in body.data.vertices])
bones=[b for b in ad.bones if b.name!='root']
def segd(P,h,t):
    h=np.array(h);t=np.array(t);d=t-h;u=np.clip(((P-h)@d)/(d@d),0,1);return np.linalg.norm(P-(h+u[:,None]*d),axis=1)
D=np.stack([segd(V,b.head_local,b.tail_local) for b in bones],1)
names=[b.name for b in bones]
x=V[:,0]; z=V[:,2]
# gating: forbid cross-side bones; legs only below pelvis+; arms only lateral of torso
for i,n in enumerate(names):
    if n.endswith('.L'): D[x< -0.0*s ,i]=9
    if n.endswith('.R'): D[x> 0.0*s ,i]=9
    if n.startswith(('thigh','shin','foot')): D[z>LEGZ*s,i]=9
    if n in('head','neck'): D[z<1.40*s,i]=9
EE=np.array([e.vertices[:] for e in body.data.edges]); DG=np.bincount(EE.ravel(),minlength=len(V))
# arm masks by distance to the arm axis (radius gating)
for side,sx in (('L',1),('R',-1)):
    P=[np.array(M(k,sx)) for k in ('shoulder','elbow','wrist','handtip')]
    du=segd(V,P[0],P[1]); df=segd(V,P[1],P[2]); dh=segd(V,P[2],P[3])
    ds=np.linalg.norm(V-P[0],axis=1)
    mask=(du<0.064*s*RS)|(df<0.058*s*RS)|(dh<0.085*s*RS)|((ds<0.085*s)&(np.abs(x)>0.165*s)&(z<1.47*s))
    mask|=(sx*x>ARMX*s)&(z>0.6*s)&(z<0.98*s)
    mask&=(sx*x>0.12*s)
    if EXCLX>0: mask&=~((np.abs(x)<EXCLX*s)&(z<1.02*s))
    for it in range(8 if len(V)>50000 else 0):
        f=np.zeros(len(V)); np.add.at(f,EE[:,0],mask[EE[:,1]]); np.add.at(f,EE[:,1],mask[EE[:,0]])
        mask=(f/np.maximum(DG,1)>0.5)&(sx*x>0.1*s)
    for i,n in enumerate(names):
        if n.startswith(('uarm','farm','hand')) and n.endswith(side): D[~mask,i]=9
        elif not n.startswith('clav'): D[mask,i]=np.maximum(D[mask,i],9) if True else 0
    globals().setdefault('AM',[]).append(int(mask.sum())); globals().setdefault('MS',[]).append(mask)
print('ARM_MASK',AM)
ARMV=np.zeros(len(V),bool)
for side,sx in (('L',1),('R',-1)): pass
# arm vs torso: vertices near arm chain more than torso
A=D<8.9
W=1.0/np.maximum(D,0.005*s)**4
k=np.argsort(D,1)[:,2:]; np.put_along_axis(W,k,0,1)
W*=A; W/=np.maximum(W.sum(1,keepdims=True),1e-9)
E=np.array([e.vertices[:] for e in body.data.edges])
deg=np.bincount(E.ravel(),minlength=len(V)).astype(float)[:,None]
for it in range(6):
    S=np.zeros_like(W); np.add.at(S,E[:,0],W[E[:,1]]); np.add.at(S,E[:,1],W[E[:,0]])
    W=0.5*W+0.5*S/np.maximum(deg,1); W*=A; W/=np.maximum(W.sum(1,keepdims=True),1e-9)
for i,n in enumerate(names):
    g=body.vertex_groups.new(name=n); idx=np.nonzero(W[:,i]>0.005)[0]
    for j in idx: g.add([int(j)],float(W[j,i]),'REPLACE')
import bmesh
ARM=MS[0]|MS[1]
bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
bad=set()
for e in bm.edges:
    i,j=e.verts[0].index,e.verts[1].index
    if len(V)>50000 and e.calc_length()>0.045*s:
        for f in e.link_faces: bad.add(f)
bmesh.ops.delete(bm,geom=list(bad),context='FACES_ONLY'); bm.to_mesh(body.data); bm.free()
print('CUT_FACES',len(bad))
np.save(a[1]+'.armmask.npy',ARM)
body.parent=arm; mod=body.modifiers.new("arm",'ARMATURE'); mod.object=arm
print("RIG_OK",len(names),"H",H)
bpy.ops.wm.save_as_mainfile(filepath=a[1])
