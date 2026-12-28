"""Re-bake the three ghost silhouettes with arms hanging (armature-space aim, no axis guessing).
blender -b packed.blend --python reghost.py -- OUT.blend"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast as CS
OUT = sys.argv[sys.argv.index('--') + 1]
P = 'mixamorig:'
def pose_down(rig, spread=0.18, bend=12):
    for s, sg in (('Left', 1), ('Right', -1)):
        for bn, d in ((s + 'Arm', Vector((0.0, 0.0, -1.0))), (s + 'ForeArm', Vector((0.0, 0.0, -1.0)))):
            pb = rig.pose.bones[P + bn]; bpy.context.view_layer.update()
            M = pb.matrix.copy(); cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
            # armature space: rig faces +X (Tripo rest), side axis is Y
            want = Vector((0.08 if 'Fore' in bn else 0.0, sg * spread * (0.4 if 'Fore' in bn else 1.0), -1.0)).normalized()
            q = cur.rotation_difference(want)
            R = q.to_matrix().to_4x4(); t = M.translation.copy()
            NM = R @ Matrix.Translation(-t) @ M; NM = Matrix.Translation(t) @ NM
            pb.matrix = NM; bpy.context.view_layer.update()
sc = bpy.context.scene; sc.frame_set(1)
G = [bpy.data.objects[f'Ghost{k}'] for k in range(3)]
specs = ((bpy.data.objects['Main_Rig'], 'Grafter'), (bpy.data.objects['Second_Rig'], 'Rich'), (bpy.data.objects['Main_Rig'], 'Grafter'))
for k, (rig, cname) in enumerate(specs):
    ad = rig.animation_data; act = ad.action if ad else None
    cons = []
    for pb in rig.pose.bones:
        for c in pb.constraints:
            if c.type in ('IK', 'COPY_ROTATION', 'DAMPED_TRACK') and not c.mute: cons.append(c); c.mute = True
    if ad: ad.action = None
    for pb in rig.pose.bones: pb.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    pose_down(rig)
    if k == 2: rig.pose.bones[P + 'Spine'].rotation_mode = 'XYZ'; rig.pose.bones[P + 'Spine'].rotation_euler = (math.radians(8), 0, 0)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.collections[cname].objects if o.type == 'MESH' and not o.name.endswith(('_p',))]
    hid = {o: o.hide_render for o in meshes}
    for o in meshes: o.hide_render = False
    tmpc = bpy.data.collections.new('tmpg'); sc.collection.children.link(tmpc)
    g = CS.bake_pose(rig, meshes, f'GhostNew{k}', tmpc, decimate=0.3)
    for o, h in hid.items(): o.hide_render = h
    old = G[k].data; G[k].data = g.data; G[k].data.materials.clear(); G[k].data.materials.append(old.materials[0])
    bpy.data.objects.remove(g); bpy.data.collections.remove(tmpc)
    if ad: ad.action = act
    for c in cons: c.mute = False
    for pb in rig.pose.bones: pb.matrix_basis = Matrix()
    print('REGHOST', k, len(G[k].data.vertices))
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SAVED', round(os.path.getsize(OUT) / 1e6, 1))
