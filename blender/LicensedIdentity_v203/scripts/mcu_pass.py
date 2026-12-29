"""v203 director audit: every face close-up becomes a medium close-up at 50-65 mm (head to mid-chest ~0.85 m of frame
height; sensor 36 mm on the 1920 px side -> distance = 0.425 * lens / 18). Runs on the BUILT film (film.py output),
on the baked camera. Decided per framing (between the joins), so a shot never switches mid-way.
blender -b film.blend --python mcu_pass.py -- OUT.blend UITEX_DIR
Also mounts the IDENTITY NOT RECOGNIZED / VERIFIED wall screens for the final framing (no HUD pills in mid-air)."""
import bpy, sys, os, math, statistics
from mathutils import Vector as V
OUT, UITEX = sys.argv[sys.argv.index('--') + 1:][:2]
sc = bpy.context.scene; cam = sc.camera; cd = cam.data; FEND = sc.frame_end
P_ = 'mixamorig:'
RIGS = [o for o in bpy.data.objects if o.type == 'ARMATURE' and P_ + 'Head' in o.pose.bones]
main = bpy.data.objects['Main_Rig']
def evc(n):
    o = bpy.data.objects[n]; dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg)
    bb = [e.matrix_world @ V(c) for c in e.bound_box]; return sum(bb, V()) / 8
sc.frame_set(100)
EYE_REL = (main.matrix_world @ main.pose.bones[P_ + 'Head'].matrix).inverted() @ ((evc('Main_Eye_L') + evc('Main_Eye_R')) / 2)
def faces():
    out = []
    for r in RIGS:
        e = r.matrix_world @ r.pose.bones[P_ + 'Head'].matrix @ EYE_REL
        if e.z > -5: out.append(e)
    return out
def faces_r():
    out = []
    for r in RIGS:
        e = r.matrix_world @ r.pose.bones[P_ + 'Head'].matrix @ EYE_REL
        if e.z > -5: out.append((e, r))
    return out
def cam_state():
    M = cam.matrix_world; loc = M.translation.copy(); fwd = (M.to_3x3() @ V((0, 0, -1))).normalized()
    return loc, loc + fwd * cd.dof.focus_distance, cd.lens
SKIP = ('Main_', 'Dbl_', 'G1_', 'G2_', 'Sup', 'X_', 'Extra_')
def _owner(ob):
    while ob is not None and ob.type != 'ARMATURE': ob = ob.parent
    return ob
def clear(o, d, dist, rig=None):
    # the subject's own body is skipped; OTHER people are obstacles (a friend's head filled the frame, f1121-1160)
    dg = bpy.context.evaluated_depsgraph_get(); p = o.copy(); left = dist
    while left > 0:
        hit, loc, _, _, ob, _ = sc.ray_cast(dg, p, d, distance=left)
        if not hit: return dist
        own = _owner(ob)
        if own is not None and rig is not None and own is not rig and not ob.hide_render:
            return max(0.0, (loc - o).length - 0.12)
        if ob.hide_render or not ob.visible_camera or ob.name.startswith(('Extra_',)) or own is not None or (rig is None and ob.name.startswith(SKIP)):
            st = (loc - p).length + 0.01; p = p + d * st; left -= st; continue
        return max(0.0, (loc - o).length - 0.12)
    return dist
joins = sorted(int(j) for j in sc.get('joins', []))
bounds = []; a = 1
for j in joins + [FEND]:
    if j >= a: bounds.append((a, j)); a = j + 1
log = []
for (f0, f1) in bounds:
    samp = list(range(f0, f1 + 1, 3)) or [f0]
    rows = []
    for f in samp:
        sc.frame_set(f); loc, tgt, lens = cam_state(); fc = [e for e in faces() if (e - tgt).length < 0.17]   # a face target (a phone held near a face is a prop insert)
        if not fc: rows.append(None); continue
        d0 = (loc - tgt).length; hgt = 2 * d0 * 18.0 / lens
        rows.append((min(fc, key=lambda e: (e - tgt).length), loc, tgt, lens, d0, hgt))
    hits = [r for r in rows if r and (r[5] < 0.82 or (r[3] < 45 and r[4] < 1.0))]
    if len(hits) < 0.5 * len(rows): continue
    lensF = min(65.0, max(50.0, statistics.median(r[3] for r in hits))); needF = 0.425 * lensF / 18.0
    # per frame line of sight (from the face out to where the camera was); if a wall blocks the pull-back, swing the line
    # of sight around the face (+-30/60/90 deg) and take the first angle that is clear for the whole framing
    from mathutils import Matrix
    base = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); loc, tgt, lens = cam_state(); fc = faces()
        fr_ = faces_r(); er = min(fr_, key=lambda t: (t[0] - tgt).length) if fr_ else (tgt, None); eye, rig_ = er
        tg = V((eye.x, eye.y, eye.z - 0.12)); dv = loc - tg
        if dv.length < 1e-4: dv = V((0, -1, 0))
        dv.z = max(min(dv.z, 0.35 * dv.length), -0.25 * dv.length); dv.normalize()
        base[f] = (tg, dv, rig_)
    best = None
    for ang in (0, 30, -30, 60, -60, 90, -90):
        R = Matrix.Rotation(math.radians(ang), 3, 'Z'); mf = needF
        for f in list(range(f0, f1 + 1, 3)) + [f1]:
            sc.frame_set(f); tg, dv, rg = base[f]; mf = min(mf, clear(tg, (R @ dv).normalized(), needF, rg))
            if mf < needF * 0.97: break
        if best is None or mf > best[1]: best = (ang, mf)
        if mf >= needF * 0.97: break
    ang, minfree = best; R = Matrix.Rotation(math.radians(ang), 3, 'Z')
    plan = {f: (tg, (R @ dv).normalized()) for f, (tg, dv, rg) in base.items()}
    prev = None
    for f, (tg, dv) in plan.items():
        loc = tg + dv * needF; e = (tg - loc).to_track_quat('-Z', 'Y').to_euler()
        if prev is not None: e.make_compatible(prev)
        prev = e
        cam.location = loc; cam.rotation_euler = e; cd.lens = lensF; cd.dof.focus_distance = needF; cd.dof.aperture_fstop = 2.8
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        cd.keyframe_insert('lens', frame=f); cd.dof.keyframe_insert('focus_distance', frame=f); cd.dof.keyframe_insert('aperture_fstop', frame=f)
    log.append((f0, f1, round(lensF), round(needF, 2), round(minfree, 2), ang))
print('MCU_PASS', len(log), log)
# ---- physical verdict screens: on the wall behind the character, beside the head, at eye level, in the final framing
def wall_screen(name, img, f_in, f_out, rig, side=0.17, w=0.8, h=0.24, up=0.14, lead=25):
    for nn in (name, name + 'Bezel'):
        if bpy.data.objects.get(nn): bpy.data.objects.remove(bpy.data.objects[nn], do_unlink=True)
    fm = f_in + lead; sc.frame_set(fm)   # the framing at the start of the beat (when the VO says it)
    eye = rig.matrix_world @ rig.pose.bones[P_ + 'Head'].matrix @ EYE_REL; c = cam.matrix_world.translation.copy()
    fwd = eye - c; fwd.z = 0; fwd.normalize(); right = fwd.cross(V((0, 0, 1))).normalized()
    best = None
    def fits(loc, n, wall, ww, hh):
        R_ = (-n).to_track_quat('Y', 'Z').to_matrix(); ax, az = R_.col[0], R_.col[2]
        dg = bpy.context.evaluated_depsgraph_get()
        for sx in (-0.5, 0.5):
            for sz in (-0.5, 0.5):
                q = loc + ax * ww * sx + az * hh * sz + n * 0.08
                hit, l2, n2, _, ob2, _ = sc.ray_cast(dg, q, -n, distance=0.2)
                if not hit or ob2.name != wall or (l2 - q).length > 0.11: return False   # off the wall, or something in front
        return True
    for shrink in (1.0, 0.6, 0.4):
      if best: break
      for side_ in (side, side * 1.6, side * 2.4):
        for sgn in (1, -1):
            a = eye + right * side_ * sgn + V((0, 0, up)); d = a - c; d.z = 0; d.normalize()
            dg = bpy.context.evaluated_depsgraph_get(); p = V((a.x, a.y, a.z)) + d * 0.3
            for _ in range(12):
                hit, loc, n, _, ob, _ = sc.ray_cast(dg, p, d, distance=12.0)
                if not hit: break
                if ob.hide_render or not ob.visible_camera or ob.name.startswith(SKIP) or (ob.parent and ob.parent.type == 'ARMATURE'): p = loc + d * 0.02; continue
                if abs(n.z) < 0.3 and (loc - a).length < 6.0:
                    k_ = max(1.0, min(3.0, (loc - c).length / 2.5))
                    if fits(loc, n.normalized(), ob.name, w * k_ * shrink, h * k_ * shrink): best = (loc, n.normalized(), ob.name, shrink)
                break
            if best: break
        if best: break
    if not best: print('WALL_SCREEN none', name); return
    loc, n, hitn, shrink = best; rot = (-n).to_track_quat('Y', 'Z').to_euler()
    k = max(1.0, min(3.0, (loc - c).length / 2.5)) * shrink; w *= k; h *= k   # readable at the wall's distance (a big wall display)
    C = bpy.data.collections.get('DEV') or sc.collection
    bz = bpy.data.objects.new(name + 'Bezel', bpy.data.meshes.new(name + 'Bezel')); C.objects.link(bz)
    import bmesh; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(bz.data); bm.free()
    bz.scale = (w + 0.05, 0.03, h + 0.05); bz.location = loc + n * 0.016; bz.rotation_euler = rot
    mb = bpy.data.materials.new(name + 'Bezel_m'); mb.use_nodes = True; pb = mb.node_tree.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value = (0.012, 0.013, 0.016, 1); pb.inputs['Roughness'].default_value = 0.35; pb.inputs['Metallic'].default_value = 0.4; bz.data.materials.append(mb)
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', t) for i, t in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    sp = bpy.data.objects.new(name, me); C.objects.link(sp); sp.location = loc + n * 0.032; sp.rotation_euler = rot; sp.visible_shadow = False
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True; N = m.node_tree.nodes; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(UITEX, img), check_existing=True)
    m.node_tree.links.new(t.outputs['Color'], P.inputs['Base Color']); m.node_tree.links.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = 3.0
    sp.data.materials.append(m)
    for f_, hd in ((1, True), (f_in, False), (f_out + 1, True)):
        sp.hide_render = hd; sp.keyframe_insert('hide_render', frame=f_); sp.hide_viewport = hd; sp.keyframe_insert('hide_viewport', frame=f_)
    for f_ in range(f_in, f_out + 1):          # readable: stop down while the verdict shows
        cd.dof.aperture_fstop = 8.0; cd.dof.keyframe_insert('aperture_fstop', frame=f_)
    print('WALL_SCREEN', name, hitn, tuple(round(x, 2) for x in loc), 'scale', round(k, 2))
# wall_screen('ScreenNotRecognized', 'panel_notrecognized.png', 3800, 3905, bpy.data.objects['Main_Rig'])   # v203: replaced by the door scanner screen (f_perf DoorScreen)
# wall_screen('ScreenVerified', 'panel_verified.png', 5262, 5340, bpy.data.objects['Dbl_Rig'])   # v203: replaced by the door scanner screen (f_perf DoorScreen)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
