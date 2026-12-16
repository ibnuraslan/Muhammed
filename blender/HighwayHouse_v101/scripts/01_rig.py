"""Rig a decimated Tripo cast mesh: hand-built armature + computed (region/z-band) weights.
blender -b char.blend --python 01_rig.py -- NAME LEGS(0/1) OUT.blend
Mesh must face +X on input (Tripo export); it is turned to face -Y."""
import bpy, sys, numpy as np, math
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--')+1:]; NAME, LEGS, OUT = a[0], int(a[1]), a[2]
o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
o.name = NAME
o.data.transform(Matrix.Rotation(-math.pi/2, 4, 'Z')); o.data.update()
me = o.data
co = np.array([v.co for v in me.vertices]); X, Y, Z = co[:, 0], co[:, 1], co[:, 2]
H = Z.max(); ss = lambda e0, e1, x: (lambda t: t*t*(3-2*t))(np.clip((x-e0)/(e1-e0), 0, 1))
# ---- arm split per slice from the gap between arm and torso
def arm_split(side):
    zs, sp = [], []
    for zc in np.arange(0.38*H, 0.75*H, 0.01):
        m = (np.abs(Z-zc) < 0.006) & (side*X > 0.02); s = np.sort(side*X[m])
        if len(s) < 5: continue
        d = np.diff(s); ok = (s[:-1] > 0.06) & (s[:-1] < 0.42); d = np.where(ok, d, 0); i = np.argmax(d)
        if d[i] > 0.012: zs.append(zc); sp.append((s[i]+s[i+1])/2)
    zs, sp = np.array(zs), np.array(sp)
    # keep the contiguous band ending at the highest gap slice
    return zs, sp
ARM = {}
w_arm = np.zeros(len(co)); side_of = np.sign(X)
for side in (1, -1):
    zs, sp = arm_split(side)
    zt = zs.max(); zb = zs.min()
    lat = side*X
    split = np.interp(Z, zs, sp)
    inarm = (lat > split) & (Z <= zt) & (Z >= zb-0.15)
    if zt < 0.66*H:  # arm fused to the body above the gap (Benny): treat lat>split as arm up to just above the elbow
        inarm = (lat > split) & (Z <= 0.66*H) & (Z >= zb-0.15); zt = 0.66*H
    # above the armpit: lateral beyond the top split, fading out over the shoulder
    above = (Z > zt) & (Z < zt+0.30)
    sp_top = sp[-3:].mean()
    wa = np.where(inarm, 1.0, 0.0)
    wab = ss(sp_top-0.025, sp_top+0.03, lat) * (1-ss(0.80*H+0.0, 0.80*H+0.08, Z))
    wa = np.where(above, wab, wa)
    wa = np.where(side*X > 0, wa, 0)
    w_arm = np.maximum(w_arm, wa)
    loose = (lat > split) & (Z < 0.80*H) & (side*X > 0)
    m = loose & (np.abs(Z-0.635*H) < 0.01); E = co[m].mean(0)
    m = inarm & (np.abs(Z-0.49*H) < 0.01); W = co[m].mean(0)
    m = inarm & (np.abs(Z-(0.49*H-0.07)) < 0.01); Hd = co[m].mean(0)
    m = inarm & (np.abs(Z-zt+0.01) < 0.01); Tc = co[m].mean(0)
    S = Vector((side*(sp_top+0.035), Tc[1], 0.805*H))
    ARM[side] = dict(S=S, E=Vector(E), W=Vector(W), Hd=Vector(Hd), zt=zt)
    print('ARM', side, 'gap z', zb, zt, 'S', S, 'E', E, 'W', W)
# edge smoothing of the arm membership
ed = np.zeros(len(me.edges)*2, dtype=np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
def smooth(w, it=6):
    for _ in range(it):
        acc = np.zeros(len(w)); cnt = np.zeros(len(w))
        np.add.at(acc, ed[:, 0], w[ed[:, 1]]); np.add.at(acc, ed[:, 1], w[ed[:, 0]])
        np.add.at(cnt, ed[:, 0], 1); np.add.at(cnt, ed[:, 1], 1)
        w = 0.5*w + 0.5*acc/np.maximum(cnt, 1)
    return w
w_arm = smooth(w_arm)
# ---- legs
crotch = 0.46*H if LEGS else -1
yc = np.median(Y[(Z > 0.45*H) & (Z < 0.55*H)])
LEG = {}
w_leg = np.zeros(len(co))
if LEGS:
    for zc in np.arange(0.40*H, 0.56*H, 0.005):
        m = (np.abs(Z-zc) < 0.004) & (np.abs(X) < 0.08) & (w_arm < 0.5)
        if m.sum() and np.abs(X[m]).min() < 0.004: crotch = zc; break
    w_leg = ss(crotch+0.09, crotch-0.02, Z) * (1-w_arm)
    for side in (1, -1):
        legm = (side*X > 0) & (Z < crotch-0.02) & (w_arm < 0.5)
        K = co[legm & (np.abs(Z-0.285*H) < 0.01)].mean(0); A = co[legm & (np.abs(Z-0.05*H) < 0.008)].mean(0)
        Hp = co[legm & (np.abs(Z-(crotch-0.04)) < 0.01)].mean(0)
        toe_y = Y[legm & (Z < 0.04)].min()
        LEG[side] = dict(Hp=Vector((Hp[0], yc, 0.505*H)), K=Vector(K), A=Vector(A), T=Vector((A[0], toe_y+0.03, 0.02)))
        print('LEG', side, LEG[side])
    print('crotch', crotch)
# ---- armature
arm = bpy.data.armatures.new(NAME+'_arm'); ao = bpy.data.objects.new(NAME+'_rig', arm)
bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
def mk(n, h, t, par=None, roll_x=True):
    b = arm.edit_bones.new(n); b.head = h; b.tail = t
    b.align_roll(Vector((1, 0, 0)) if roll_x else Vector((0, 0, 1)))
    if par: b.parent = par; b.use_connect = False
    return b
V = lambda x, y, z: Vector((x, y, z))
root = mk('root', V(0, 0, 0), V(0, -0.25, 0), roll_x=False); root.use_deform = False
hips = mk('hips', V(0, yc, 0.53*H), V(0, yc, 0.60*H), root)
spine = mk('spine', V(0, yc, 0.60*H), V(0, yc, 0.70*H), hips)
chest = mk('chest', V(0, yc, 0.70*H), V(0, yc, 0.815*H), spine)
neck = mk('neck', V(0, yc, 0.815*H), V(0, yc+0.01, 0.87*H), chest)
head = mk('head', V(0, yc+0.01, 0.87*H), V(0, yc+0.01, 1.0*H), neck)
for side, sfx in ((1, '.L'), (-1, '.R')):
    A_ = ARM[side]
    u = mk('upperarm'+sfx, A_['S'], A_['E'], chest); f = mk('forearm'+sfx, A_['E'], A_['W'], u)
    h = mk('hand'+sfx, A_['W'], A_['W']+(A_['Hd']-A_['W']).normalized()*0.11, f)
    if LEGS:
        L_ = LEG[side]
        t = mk('thigh'+sfx, L_['Hp'], L_['K'], hips); s = mk('shin'+sfx, L_['K'], L_['A'], t)
        ft = mk('foot'+sfx, L_['A'], L_['T'], s)
        ik = mk('foot_ik'+sfx, L_['A'], L_['A']+V(0, -0.15, 0), None); ik.use_deform = False
        pl = mk('pole'+sfx, L_['K']+V(0, -0.5, 0), L_['K']+V(0, -0.6, 0), root); pl.use_deform = False
bpy.ops.object.mode_set(mode='OBJECT')
if LEGS:
    for sfx in ('.L', '.R'):
        c = ao.pose.bones['shin'+sfx].constraints.new('IK'); c.target = ao; c.subtarget = 'foot_ik'+sfx
        c.pole_target = ao; c.pole_subtarget = 'pole'+sfx; c.pole_angle = -math.pi/2; c.chain_count = 2
        c2 = ao.pose.bones['foot'+sfx].constraints.new('COPY_ROTATION'); c2.target = ao; c2.subtarget = 'foot_ik'+sfx
for pb in ao.pose.bones: pb.rotation_mode = 'QUATERNION'
# ---- weights
G = {}
def add(n, w):
    w = np.clip(w, 0, 1)
    if n not in G: G[n] = np.zeros(len(co))
    G[n] += w
w_t = (1-w_arm)*(1-w_leg)
bands = [('hips', -9, 0.57*H), ('spine', 0.57*H, 0.675*H), ('chest', 0.675*H, 0.815*H), ('neck', 0.815*H, 0.875*H), ('head', 0.875*H, 9)]
bw = 0.03
prev = np.zeros(len(co))
for i, (n, z0, z1) in enumerate(bands):
    up = ss(z1-bw, z1+bw, Z) if i < len(bands)-1 else np.zeros(len(co))
    lo = ss(z0-bw, z0+bw, Z) if i > 0 else np.ones(len(co))
    add(n, w_t*lo*(1-up))
for side, sfx in ((1, '.L'), (-1, '.R')):
    A_ = ARM[side]; sel = (side*X > 0)
    wa = np.where(sel, w_arm, 0)
    zE, zW = A_['E'].z, A_['W'].z
    add('upperarm'+sfx, wa*ss(zE-0.035, zE+0.035, Z))
    add('forearm'+sfx, wa*(1-ss(zE-0.035, zE+0.035, Z))*ss(zW-0.02, zW+0.02, Z))
    add('hand'+sfx, wa*(1-ss(zW-0.02, zW+0.02, Z)))
    if LEGS:
        L_ = LEG[side]; sw = ss(-0.03, 0.03, side*X)
        wl = w_leg*sw
        zK, zA = L_['K'].z, L_['A'].z
        add('thigh'+sfx, wl*ss(zK-0.04, zK+0.04, Z))
        add('shin'+sfx, wl*(1-ss(zK-0.04, zK+0.04, Z))*ss(zA-0.015, zA+0.03, Z))
        add('foot'+sfx, wl*(1-ss(zA-0.015, zA+0.03, Z)))
tot = sum(G.values()); 
for n in G: G[n] = G[n]/np.maximum(tot, 1e-6)
print('zero-weight verts', int((tot < 1e-3).sum()))
for n, w in G.items():
    vg = o.vertex_groups.new(name=n)
    nz = np.nonzero(w > 1e-3)[0]
    for i in nz: vg.add([int(i)], float(w[i]), 'REPLACE')
o.parent = ao; md = o.modifiers.new('Armature', 'ARMATURE'); md.object = ao
ao['H'] = float(H); ao['crotch'] = float(crotch)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('RIG_OK', OUT)
