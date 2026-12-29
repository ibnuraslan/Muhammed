"""FIC-005 props and effects: folded / bunched tee, chest decal (stitch + blood bloom), fire and smoke cards, glass shatter,
highlight frames, stretcher, foil blanket, display board, keyed visibility helpers."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler
from hlib import srgb, coll, link_to, mat_basic, emit_mat, iter_fcurves
import set_museum as SM
V = Vector

def vis(o, ranges, fend):
    """visible only inside [a,b] ranges (hide_render + hide_viewport keyed together, CONSTANT)"""
    o.hide_render = o.hide_viewport = True
    o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_viewport', frame=1)
    for a, b in ranges:
        o.hide_render = o.hide_viewport = False
        o.keyframe_insert('hide_render', frame=a); o.keyframe_insert('hide_viewport', frame=a)
        o.hide_render = o.hide_viewport = True
        o.keyframe_insert('hide_render', frame=b + 1); o.keyframe_insert('hide_viewport', frame=b + 1)
    for fc in iter_fcurves(o.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def key_val(sock_owner, path, keys, idb=None):
    for f, v in keys:
        setattr(sock_owner, path, v) if not isinstance(sock_owner, bpy.types.NodeSocket) else None
        if isinstance(sock_owner, bpy.types.NodeSocket): sock_owner.default_value = v; sock_owner.keyframe_insert('default_value', frame=f)
        else: sock_owner.keyframe_insert(path, frame=f)

def fabric_mat(name, img):
    m = SM.img_mat(name, img, rough=0.85)
    N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    P.inputs['Sheen Weight'].default_value = 0.4
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m

def folded_tee(name, img, coll_):
    """folded tee: 0.32 x 0.26 x 0.05 soft slab, UV top = the tee_fold texture, soft folds displaced"""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=32, size=1); o = bpy.context.active_object; o.name = name
    o.scale = (0.32, 0.26, 1); bpy.ops.object.transform_apply(scale=True)
    rng = random.Random(len(name))
    for v in o.data.vertices:
        x, y = v.co.x / 0.16, v.co.y / 0.13
        v.co.z = 0.005 * math.sin(x * 6 + 1) * math.cos(y * 4) + 0.002 * math.sin(y * 17 + x * 3) - 0.012 * max(0, abs(x) - 0.82) * 6 - 0.01 * max(0, abs(y) - 0.85) * 6
    so = o.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = 0.028; so.offset = -1; so.use_rim = True
    sd = o.modifiers.new('Sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    o.data.materials.append(fabric_mat(name + 'M', img)); link_to(o, coll_)
    for p in o.data.polygons: p.use_smooth = True
    return o

def bunched_tee(name, coll_, img):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.13); o = bpy.context.active_object; o.name = name
    o.scale = (1.5, 1.05, 0.32); bpy.ops.object.transform_apply(scale=True)
    tx = bpy.data.textures.new(name + 'T', 'CLOUDS'); tx.noise_scale = 0.045; tx.noise_depth = 3
    d = o.modifiers.new('D', 'DISPLACE'); d.texture = tx; d.strength = 0.07; d.mid_level = 0.5
    sd = o.modifiers.new('Sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT')
    o.data.materials.append(fabric_mat(name + 'M', img)); link_to(o, coll_)
    for p in o.data.polygons: p.use_smooth = True
    return o

def chest_decal(shirt, UI, blood_keys):
    """copy the worn tee's chest-left faces (rest pose, keeps vertex groups + armature) 1.5 mm out; projected UV;
    stitch always, blood alpha keyed (blood_keys = [(frame, 0..1)])"""
    me = shirt.data.copy(); o = shirt.copy(); o.data = me; o.name = 'Main_Decal'
    for c in shirt.users_collection: c.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); mw = shirt.matrix_world
    y0, y1, z0, z1 = -0.02, 0.20, 0.90, 1.46
    kill = [f for f in bm.faces if not all((mw @ v.co).x > 0.0 and y0 < (mw @ v.co).y < y1 and z0 < (mw @ v.co).z < z1 for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    uvl = bm.loops.layers.uv.active
    for f in bm.faces:
        for l in f.loops:
            p = mw @ l.vert.co; l[uvl].uv = ((p.y - y0) / (y1 - y0), (p.z - z0) / (z1 - z0))
            l.vert.co += l.vert.normal * 0.0015 if False else V((0, 0, 0))
    for v in bm.verts: v.co += v.normal * 0.0016
    bm.to_mesh(me); bm.free()
    for md in list(o.modifiers):
        if md.type == 'CORRECTIVE_SMOOTH': o.modifiers.remove(md)
    m = bpy.data.materials.new('DecalM'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t1 = N.new('ShaderNodeTexImage'); t1.image = bpy.data.images.load(os.path.join(UI, 'decal_stitch.png')); t1.extension = 'CLIP'
    t2 = N.new('ShaderNodeTexImage'); t2.image = bpy.data.images.load(os.path.join(UI, 'decal_blood.png')); t2.extension = 'CLIP'
    bf = N.new('ShaderNodeMath'); bf.operation = 'MULTIPLY'; bf.name = 'BloodAmt'; L.new(t2.outputs['Alpha'], bf.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(bf.outputs[0], mx.inputs['Factor']); L.new(t1.outputs['Color'], mx.inputs[6]); L.new(t2.outputs['Color'], mx.inputs[7])
    al = N.new('ShaderNodeMath'); al.operation = 'MAXIMUM'; L.new(t1.outputs['Alpha'], al.inputs[0]); L.new(bf.outputs[0], al.inputs[1])
    L.new(mx.outputs[2], P.inputs['Base Color']); L.new(al.outputs[0], P.inputs['Alpha']); P.inputs['Roughness'].default_value = 0.75
    for f, v in blood_keys:
        bf.inputs[1].default_value = v; bf.inputs[1].keyframe_insert('default_value', frame=f)
    me.materials.clear(); me.materials.append(m)
    return o

# ---------------- fire / smoke cards (emission, noise-shaped alpha, camera-facing on Z)
def fire_mat(name, seed=0, hot='#FFE27A', mid='#FF7A1A', strength=9.0, f0=1, f1=3600):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['UV'], mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '3D'; nz.inputs['Scale'].default_value = 3.2; nz.inputs['Detail'].default_value = 4
    L.new(mp.outputs[0], nz.inputs['Vector'])
    mp.inputs['Location'].default_value = (seed, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=f0)
    mp.inputs['Location'].default_value = (seed, -(f1 - f0) / 60.0 * 1.6, (f1 - f0) / 60.0 * 0.5); mp.inputs['Location'].keyframe_insert('default_value', frame=f1)
    for fc in iter_fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    gr = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], gr.inputs[0])
    # shape: wide at the bottom, tongues at the top; |x-0.5| falloff
    ax = N.new('ShaderNodeMath'); ax.operation = 'SUBTRACT'; ax.inputs[1].default_value = 0.5; L.new(gr.outputs['X'], ax.inputs[0])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(ax.outputs[0], ab.inputs[0])
    w = N.new('ShaderNodeMath'); w.operation = 'MULTIPLY_ADD'; w.inputs[1].default_value = 1.6; L.new(ab.outputs[0], w.inputs[0]); L.new(gr.outputs['Y'], w.inputs[2])
    sh = N.new('ShaderNodeMath'); sh.operation = 'SUBTRACT'; L.new(nz.outputs['Fac'], sh.inputs[0]); L.new(w.outputs[0], sh.inputs[1])
    # soft card edges: fade toward the sides and the bottom so no rectangular border ever shows
    ed = N.new('ShaderNodeMath'); ed.operation = 'MULTIPLY_ADD'; ed.inputs[1].default_value = 2.0; ed.inputs[2].default_value = -0.55; L.new(ab.outputs[0], ed.inputs[0])
    ec = N.new('ShaderNodeMath'); ec.operation = 'MAXIMUM'; ec.inputs[1].default_value = 0.0; L.new(ed.outputs[0], ec.inputs[0])
    eb = N.new('ShaderNodeMath'); eb.operation = 'SUBTRACT'; eb.inputs[0].default_value = 0.12; L.new(gr.outputs['Y'], eb.inputs[1])
    ebm = N.new('ShaderNodeMath'); ebm.operation = 'MAXIMUM'; ebm.inputs[1].default_value = 0.0; L.new(eb.outputs[0], ebm.inputs[0])
    ebs = N.new('ShaderNodeMath'); ebs.operation = 'MULTIPLY'; ebs.inputs[1].default_value = 5.0; L.new(ebm.outputs[0], ebs.inputs[0])
    et = N.new('ShaderNodeMath'); et.operation = 'ADD'; L.new(ec.outputs[0], et.inputs[0]); L.new(ebs.outputs[0], et.inputs[1])
    sh2 = N.new('ShaderNodeMath'); sh2.operation = 'SUBTRACT'; L.new(sh.outputs[0], sh2.inputs[0]); L.new(et.outputs[0], sh2.inputs[1]); sh = sh2
    cr = N.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = -0.45; cr.inputs['From Max'].default_value = -0.05; L.new(sh.outputs[0], cr.inputs['Value'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(cr.outputs['Result'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].color = (*srgb('#C21A05'), 1); ramp.color_ramp.elements[1].color = (*srgb(hot), 1)
    e3 = ramp.color_ramp.elements.new(0.45); e3.color = (*srgb(mid), 1)
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength; L.new(ramp.outputs['Color'], em.inputs['Color'])
    em.name = 'E'
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    al = N.new('ShaderNodeMath'); al.operation = 'GREATER_THAN'; al.inputs[1].default_value = 0.02; L.new(cr.outputs['Result'], al.inputs[0])
    L.new(al.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0])
    return m

def smoke_mat(name, seed=0, col='#8A8F96', f0=1, f1=3600, dens=0.75):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    P.inputs['Base Color'].default_value = (*srgb(col), 1); P.inputs['Roughness'].default_value = 1.0
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['UV'], mp.inputs['Vector'])
    mp.inputs['Location'].default_value = (seed, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=f0)
    mp.inputs['Location'].default_value = (seed, -(f1 - f0) / 60.0 * 0.35, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=f1)
    for fc in iter_fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], nz.inputs['Vector'])
    gd = N.new('ShaderNodeTexGradient'); gd.gradient_type = 'SPHERICAL'
    mq = N.new('ShaderNodeMapping'); mq.inputs['Location'].default_value = (-0.5, -0.5, 0); mq.inputs['Scale'].default_value = (2, 2, 2)
    L.new(tc.outputs['UV'], mq.inputs['Vector']); L.new(mq.outputs[0], gd.inputs['Vector'])
    ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; L.new(nz.outputs['Fac'], ml.inputs[0]); L.new(gd.outputs['Fac'], ml.inputs[1])
    cr = N.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.08; cr.inputs['From Max'].default_value = 0.45; cr.inputs['To Max'].default_value = dens
    cr.name = 'Dens'; L.new(ml.outputs[0], cr.inputs['Value']); L.new(cr.outputs['Result'], P.inputs['Alpha'])
    return m

def card(name, loc, w, h, mat, coll_, cam):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = name
    o.scale = (w, h, 1); o.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for v in o.data.vertices: v.co.z += h / 2          # pivot at the bottom
    o.location = loc; o.data.materials.append(mat); link_to(o, coll_)
    c = o.constraints.new('LOCKED_TRACK'); c.target = cam; c.track_axis = 'TRACK_NEGATIVE_Y'; c.lock_axis = 'LOCK_Z'
    o.visible_shadow = False
    return o

def scale_keys(o, keys, interp='BEZIER'):
    for f, s in keys:
        o.scale = (s, s, s) if isinstance(s, (int, float)) else s; o.keyframe_insert('scale', frame=f)

# ---------------- glass shatter: jittered grid of triangle shards replacing a pane at f_break
def shatter(pane, f_break, push, coll_, fend, n=(5, 6), floor_z=0.0, seed=1, spread=1.0, hide_pane=True, use_pane_mat=False, hold=0, floor_out=None):
    rng = random.Random(seed)
    bpy.context.view_layer.update()
    mw = pane.matrix_world; bb = [mw @ V(c) for c in pane.bound_box]
    mn = V([min(p[i] for p in bb) for i in range(3)]); mx = V([max(p[i] for p in bb) for i in range(3)])
    dim = mx - mn; thin = min(range(3), key=lambda i: dim[i]); ax = [i for i in range(3) if i != thin]
    nu, nv = n; P = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            u = i / nu; v = j / nv
            if 0 < i < nu: u += rng.uniform(-0.35, 0.35) / nu
            if 0 < j < nv: v += rng.uniform(-0.35, 0.35) / nv
            p = mn.copy(); p[ax[0]] = mn[ax[0]] + u * dim[ax[0]]; p[ax[1]] = mn[ax[1]] + v * dim[ax[1]]; p[thin] = (mn[thin] + mx[thin]) / 2
            P[i, j] = p
    mat = (pane.material_slots[0].material if use_pane_mat else None) or bpy.data.materials.get('Glass') or pane.material_slots[0].material; shards = []
    c_thin = (mn[thin] + mx[thin]) / 2; side = 1 if push[thin] >= 0 else -1
    for i in range(nu):
        for j in range(nv):
            quads = [(P[i, j], P[i + 1, j], P[i + 1, j + 1]), (P[i, j], P[i + 1, j + 1], P[i, j + 1])]
            for tri in quads:
                c = sum(tri, V()) / 3
                bm = bmesh.new(); th = V((0, 0, 0)); th[thin] = 0.004
                vs = [bm.verts.new(p - c - th) for p in tri] + [bm.verts.new(p - c + th) for p in tri]
                bm.faces.new(vs[:3]); bm.faces.new(vs[3:][::-1])
                for k in range(3): bm.faces.new((vs[k], vs[(k + 1) % 3], vs[3 + (k + 1) % 3], vs[3 + k]))
                me = bpy.data.meshes.new('Shard'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
                o = bpy.data.objects.new('Shard', me); coll_.objects.link(o); o.location = c; shards.append(o)
                vel = V(push) * rng.uniform(0.6, 1.3) * spread + V((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(0.0, 0.9))) * spread
                rv = V((rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(-14, 14)))
                p = c.copy(); r = V((0, 0, 0)); t = 0.0; dt = 1 / 60.0; landed = False
                o.keyframe_insert('location', frame=f_break); o.keyframe_insert('rotation_euler', frame=f_break)
                if hold:      # cracked web: shards nudged and tilted in place, then they go
                    jit = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.004; jit[thin] = side * rng.uniform(0.002, 0.012)
                    o.location = c + jit; o.rotation_euler = Euler((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06)))
                    o.keyframe_insert('location', frame=f_break + 1); o.keyframe_insert('rotation_euler', frame=f_break + 1)
                    o.keyframe_insert('location', frame=f_break + hold); o.keyframe_insert('rotation_euler', frame=f_break + hold)
                    p = o.location.copy(); r = V(o.rotation_euler)
                for f in range(f_break + hold + 2, f_break + hold + 90, 2):
                    fz = floor_z if (floor_out is None or (p[thin] - c_thin) * side >= 0) else floor_out
                    if not landed:
                        for _ in range(2):
                            vel.z -= 9.81 * dt; p += vel * dt; r += rv * dt
                        if p.z <= fz + 0.004:
                            p.z = fz + 0.004; landed = True; r.x = 0; r.y = math.pi * rng.randint(0, 1) * 0
                    flat = (math.pi / 2, 0, r.z) if thin == 1 else ((0, math.pi / 2, r.z) if thin == 0 else (0, 0, r.z))
                    o.location = p; o.rotation_euler = Euler(r if not landed else flat)
                    o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
                    if landed: break
    for s in shards: vis(s, [(f_break, fend)], fend)
    if hide_pane: vis(pane, [(1, f_break - 1)], fend)
    return shards

def outline(name, c, w, h, coll_, rot=(90, 0, 0), col='#3FE0FF', thick=0.012, strength=8.0):
    """emissive rectangular highlight frame (device), pivot at centre"""
    bm = bmesh.new(); hw, hh = w / 2, h / 2; t = thick
    for (x0, y0, x1, y1) in ((-hw, hh - t, hw, hh), (-hw, -hh, hw, -hh + t), (-hw, -hh, -hw + t, hh), (hw - t, -hh, hw, hh)):
        vs = [bm.verts.new((x0, y0, 0)), bm.verts.new((x1, y0, 0)), bm.verts.new((x1, y1, 0)), bm.verts.new((x0, y1, 0))]; bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    o.location = c; o.rotation_euler = [math.radians(a) for a in rot]; me.materials.append(emit_mat(name + 'M', col, strength))
    o.visible_shadow = False
    return o

def pop(o, f_in, f_out, fend, s0=1.35):
    vis(o, [(f_in, f_out)], fend)
    s1 = o.scale.copy()
    o.scale = s1 * s0; o.keyframe_insert('scale', frame=f_in); o.scale = s1; o.keyframe_insert('scale', frame=f_in + 8)

def stretcher(c, coll_, yaw=0.0):
    """ambulance stretcher: aluminium frame on legs and wheels, mattress, pillow (local X = length)"""
    R = Matrix.Rotation(math.radians(yaw), 3, 'Z'); c = V(c); out = []
    al = mat_basic('Alu', '#C8CDD3', rough=0.3, metal=1.0); mat = mat_basic('Mattress', '#1F4E8C', rough=0.55, coat=0.2)
    def bx(nm, off, size, m, bev=0.0):
        o = SM.box(nm, c + R @ V(off), size, m, coll_, bevel=bev); o.rotation_euler.z = math.radians(yaw); out.append(o); return o
    bx('StrFrame', (0, 0, 0.78), (1.95, 0.58, 0.04), al)
    for sx in (-0.85, 0.85):
        for sy in (-0.24, 0.24):
            bx('StrLeg', (sx, sy, 0.42), (0.04, 0.04, 0.72), al); bx('StrWheel', (sx, sy, 0.05), (0.1, 0.04, 0.1), mat_basic('Rubber', '#222222', rough=0.8), 0.02)
    for sy in (-0.31, 0.31): bx('StrRail', (0, sy, 0.92), (1.5, 0.025, 0.025), al)
    bx('StrMat', (0, 0, 0.86), (1.9, 0.56, 0.1), mat, 0.04)
    bx('StrPillow', (-0.78, 0, 0.95), (0.32, 0.46, 0.1), mat_basic('Pillow', '#F4F6F8', rough=0.7), 0.05)
    return out

def foil_blanket(c, size, coll_, yaw=0.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=30, y_subdivisions=20, size=1); o = bpy.context.active_object; o.name = 'FoilBlanket'
    o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True)
    rng = random.Random(5)
    for v in o.data.vertices:
        e = max(0, abs(v.co.y) / (size[1] / 2) - 0.55) / 0.45
        v.co.z = -0.16 * e * e + 0.008 * math.sin(v.co.x * 23 + rng.random()) + 0.006 * math.cos(v.co.y * 31)
    o.location = c; o.rotation_euler.z = math.radians(yaw)
    o.data.materials.append(mat_basic('Foil', '#F0C25A', rough=0.42, metal=0.85)); link_to(o, coll_)
    so = o.modifiers.new('S', 'SOLIDIFY'); so.thickness = 0.004
    for p in o.data.polygons: p.use_smooth = True
    return o

# ---------------- white undershirt (revealed when the paramedic cuts the bloody tee away) + gauze pad on the wound
# (the body asset has no torso faces under the shirt, so the reveal is a white undershirt: a shrunk copy of the worn tee)
WOUND = V((0.0, 0.09, 1.01))     # rig-local rest position of the stain (chest-left, low: same place as the decal's blood)
def undershirt(shirt):
    me = shirt.data.copy(); o = shirt.copy(); o.data = me; o.name = 'Main_Under'
    for c in shirt.users_collection: c.objects.link(o)
    o.animation_data_clear()
    if me.shape_keys: o.shape_key_clear()
    rig = shirt.parent; toL = (rig.matrix_world.inverted() if rig else Matrix()) @ shirt.matrix_world
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    for v in bm.verts: v.co += v.normal * -0.006
    bm.to_mesh(me); bm.free()
    at = me.attributes.new('blood', 'FLOAT', 'POINT')
    for v in me.vertices:
        p = toL @ v.co
        d = ((p.y - WOUND.y) ** 2 + ((p.z - WOUND.z) * 0.8) ** 2) ** 0.5
        at.data[v.index].value = 0.0 if p.x < 0 else max(0.0, min(1.0, 1 - (d - 0.035) / 0.06))
    for md in list(o.modifiers):
        if md.type != 'ARMATURE': o.modifiers.remove(md)
    m = bpy.data.materials.new('Undershirt'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    an = N.new('ShaderNodeAttribute'); an.attribute_name = 'blood'
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 38.0; nz.inputs['Detail'].default_value = 6
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.6; L.new(an.outputs['Fac'], ad.inputs[2])
    st = N.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 0.55; st.inputs['From Max'].default_value = 0.75; L.new(ad.outputs[0], st.inputs['Value'])
    gate = N.new('ShaderNodeMath'); gate.operation = 'MULTIPLY'; L.new(st.outputs[0], gate.inputs[0]); L.new(an.outputs['Fac'], gate.inputs[1])
    g2 = N.new('ShaderNodeMath'); g2.operation = 'MINIMUM'; L.new(gate.outputs[0], g2.inputs[0]); g2.inputs[1].default_value = 1.0
    gz = N.new('ShaderNodeMath'); gz.operation = 'MULTIPLY'; L.new(an.outputs['Fac'], gz.inputs[0]); gz.inputs[1].default_value = 3.0
    g3 = N.new('ShaderNodeMath'); g3.operation = 'MINIMUM'; L.new(gz.outputs[0], g3.inputs[0]); L.new(g2.outputs[0], g3.inputs[1])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(g3.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*srgb('#F2F0EA'), 1); mx.inputs[7].default_value = (*srgb('#8E1414'), 1)
    L.new(mx.outputs[2], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.85
    me.materials.clear(); me.materials.append(m)
    for p_ in me.polygons: p_.use_smooth = True
    return o
def gauze_pad(rig, bone_name, coll_):
    """taped gauze pad on the wound, child of the spine bone (rest pose: the rig must be in its rest pose when this runs)"""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = 'GauzePad'
    o.scale = (0.012, 0.095, 0.075); bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new('B', 'BEVEL'); bv.width = 0.004; bv.segments = 3
    m = bpy.data.materials.new('GauzePadM'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    vc = N.new('ShaderNodeVectorMath'); vc.operation = 'DISTANCE'; L.new(tc.outputs['Generated'], vc.inputs[0]); vc.inputs[1].default_value = (0.5, 0.45, 0.55)
    r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = 0.12; r.inputs['From Max'].default_value = 0.24
    r.inputs['To Min'].default_value = 0.9; r.inputs['To Max'].default_value = 0.0; L.new(vc.outputs['Value'], r.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(r.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*srgb('#FBFAF6'), 1); mx.inputs[7].default_value = (*srgb('#A01818'), 1)
    L.new(mx.outputs[2], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.95
    o.data.materials.append(m); link_to(o, coll_)
    bpy.context.view_layer.update()
    o.location = rig.matrix_world @ (WOUND + V((0.108, 0, -0.03)))
    pb = rig.pose.bones[bone_name]; o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone_name
    bpy.context.view_layer.update()
    bm_w = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
    o.matrix_parent_inverse = bm_w.inverted()
    return o

# ---------------- volumetric fire (procedural: emissive Principled Volume, 4D noise scrolling upward; no sim cache, packs in the .blend)
def vol_fire_mat(name, seed=0.0, f0=1, f1=3600, strength=7.0, speed=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    out = N['Material Output']; pv = N.new('ShaderNodeVolumePrincipled')
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    # height t (0 bottom .. 1 top) and radial distance
    t = N.new('ShaderNodeMath'); t.operation = 'MULTIPLY'; L.new(sep.outputs[2], t.inputs[0]); t.inputs[1].default_value = 0.5
    rx = N.new('ShaderNodeCombineXYZ'); L.new(sep.outputs[0], rx.inputs[0]); L.new(sep.outputs[1], rx.inputs[1])
    rl = N.new('ShaderNodeVectorMath'); rl.operation = 'LENGTH'; L.new(rx.outputs[0], rl.inputs[0])
    om = N.new('ShaderNodeMath'); om.operation = 'SUBTRACT'; om.inputs[0].default_value = 1.0; L.new(t.outputs[0], om.inputs[1])
    wp = N.new('ShaderNodeMath'); wp.operation = 'POWER'; L.new(om.outputs[0], wp.inputs[0]); wp.inputs[1].default_value = 0.7
    wq = N.new('ShaderNodeMath'); wq.operation = 'MAXIMUM'; L.new(wp.outputs[0], wq.inputs[0]); wq.inputs[1].default_value = 0.02
    dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; L.new(rl.outputs['Value'], dv.inputs[0]); L.new(wq.outputs[0], dv.inputs[1])
    mask = N.new('ShaderNodeMath'); mask.operation = 'SUBTRACT'; mask.inputs[0].default_value = 1.0; L.new(dv.outputs[0], mask.inputs[1]); mask.use_clamp = True
    # turbulence: 4D noise, coordinates scrolled upward over time, W evolving
    mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs['Vector']); mp.inputs['Scale'].default_value = (2.4, 2.4, 1.3)
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 2.3; nz.inputs['Detail'].default_value = 5
    nz.inputs['Roughness'].default_value = 0.62; nz.inputs['Distortion'].default_value = 0.6; L.new(mp.outputs[0], nz.inputs['Vector'])
    dur = (f1 - f0) / 60.0
    mp.inputs['Location'].default_value = (seed, seed * 0.7, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=f0)
    mp.inputs['Location'].default_value = (seed, seed * 0.7, -dur * speed); mp.inputs['Location'].keyframe_insert('default_value', frame=f1)
    nz.inputs['W'].default_value = seed; nz.inputs['W'].keyframe_insert('default_value', frame=f0)
    nz.inputs['W'].default_value = seed + dur * 0.9; nz.inputs['W'].keyframe_insert('default_value', frame=f1)
    for fc in iter_fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    # d = clamp(mask*1.35 + (noise-0.5)*1.6 - 0.4)
    a1 = N.new('ShaderNodeMath'); a1.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], a1.inputs[0]); a1.inputs[1].default_value = 3.4; a1.inputs[2].default_value = -2.15
    a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY_ADD'; L.new(mask.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = 1.05; L.new(a1.outputs[0], a2.inputs[2])
    d = N.new('ShaderNodeMath'); d.operation = 'MULTIPLY'; L.new(a2.outputs[0], d.inputs[0]); d.inputs[1].default_value = 1.8; d.use_clamp = True
    cr = N.new('ShaderNodeValToRGB'); L.new(d.outputs[0], cr.inputs['Fac']); el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*srgb('#C21800'), 1); el[1].position = 1.0; el[1].color = (*srgb('#FFD25A'), 1)
    for pos, col in ((0.3, '#FF4A00'), (0.65, '#FF8C10')):
        e = el.new(pos); e.color = (*srgb(col), 1)
    tf = N.new('ShaderNodeMath'); tf.operation = 'MULTIPLY_ADD'; L.new(t.outputs[0], tf.inputs[0]); tf.inputs[1].default_value = -0.55; tf.inputs[2].default_value = 1.0
    es = N.new('ShaderNodeMath'); es.operation = 'MULTIPLY'; L.new(d.outputs[0], es.inputs[0]); L.new(tf.outputs[0], es.inputs[1])
    es2 = N.new('ShaderNodeMath'); es2.operation = 'MULTIPLY'; L.new(es.outputs[0], es2.inputs[0]); es2.inputs[1].default_value = strength; es2.name = 'FireStrength'
    dn = N.new('ShaderNodeMath'); dn.operation = 'MULTIPLY'; L.new(d.outputs[0], dn.inputs[0]); dn.inputs[1].default_value = 3.0
    L.new(dn.outputs[0], pv.inputs['Density']); pv.inputs['Color'].default_value = (*srgb('#2A1A10'), 1)
    L.new(cr.outputs['Color'], pv.inputs['Emission Color']); L.new(es2.outputs[0], pv.inputs['Emission Strength'])
    L.new(pv.outputs[0], out.inputs['Volume'])
    return m
def vol_fire(name, loc, r, h, mat, coll_):
    """flame volume: unit sphere stretched to radius r, height h, pivot at its base"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0); o = bpy.context.active_object; o.name = name
    for v in o.data.vertices: v.co.z += 1.0
    o.scale = (r, r, h / 2.0); o.location = loc; o.data.materials.append(mat); link_to(o, coll_)
    o.visible_shadow = False; o.visible_diffuse = True
    return o
def embers(name, base, spread, ranges, coll_, n=24, seed=1, rise=(1.0, 2.0), life=(34, 56)):
    """small glowing sparks rising and drifting from base over the given frame ranges (keyed, deterministic)"""
    rng = random.Random(seed); em = emit_mat(name + 'M', '#FFB04A', 30.0); out = []
    for k in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.009); o = bpy.context.active_object; o.name = f'{name}{k}'
        o.data.materials.append(em); link_to(o, coll_); o.visible_shadow = False
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=1)
        for a, b in ranges:
            f = a + rng.randint(0, 30)
            while f < b - 10:
                lf = rng.randint(*life); p0 = V(base) + V((rng.uniform(-spread, spread), rng.uniform(-spread, spread), rng.uniform(0, 0.15)))
                dr = V((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(*rise)))
                o.scale = (0, 0, 0); o.location = p0; o.keyframe_insert('scale', frame=f - 1); o.keyframe_insert('location', frame=f - 1)
                o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f)
                for s_ in (0.33, 0.66, 1.0):
                    o.location = p0 + V((dr.x * s_ + 0.06 * math.sin(s_ * 9 + k), dr.y * s_, dr.z * s_ ** 0.8)); o.keyframe_insert('location', frame=f + int(lf * s_))
                o.scale = (0.2, 0.2, 0.2); o.keyframe_insert('scale', frame=f + lf)
                o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f + lf + 1)
                f += lf + rng.randint(2, 16)
        out.append(o)
    return out

# ---------------- trauma shears (orange grips, steel blades); built with bmesh (no operators); pivot at the grip
def shears(coll_):
    steel = mat_basic('ShearSteel', '#C9CED6', rough=0.25, metal=1.0); orng = mat_basic('ShearGrip', '#F26A1B', rough=0.5)
    me = bpy.data.meshes.new('Shears'); me.materials.append(steel); me.materials.append(orng); bm = bmesh.new()
    def box(c, size, rz, mi):
        m = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
        r = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
        for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = mi
    for sg in (1, -1):
        box(V((0.075, sg * 0.004, 0)), (0.13, 0.009, 0.004), sg * 3, 0)          # blade
        box(V((-0.02, sg * 0.022, 0)), (0.05, 0.026, 0.012), sg * 10, 1)         # grip
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('Shears', me); link_to(o, coll_)
    bv = o.modifiers.new('B', 'BEVEL'); bv.width = 0.002; bv.segments = 2
    return o
