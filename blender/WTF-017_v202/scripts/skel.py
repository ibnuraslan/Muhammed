# exec'd after set.py. The Roman man: a CC-BY rigged skeleton (danielmclogan), re-posed into a curl (fetal, on his side) and placed
# on the ash layer at the bottom of the jar. Static (posed once, no animation).
C_SK = coll('SKELETON')
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(SF, 'skel_anim.glb'))
new = [o for o in bpy.data.objects if o not in before]
for o in new:
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o, do_unlink=True)
new = [o for o in bpy.data.objects if o not in before]
SK_ARM = [o for o in new if o.type == 'ARMATURE'][0]; SK_MESH = [o for o in new if o.type == 'MESH'][0]
SK_ROOT = bpy.data.objects.new('Skeleton_ROOT', None); C_SK.objects.link(SK_ROOT)
for o in new:
    link_to(o, C_SK)
    if o.parent is None: o.parent = SK_ROOT
SK_ARM.animation_data_clear()
for pb in SK_ARM.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
vl.update()
AW = SK_ARM.matrix_world
def bh(n): return AW @ SK_ARM.pose.bones[n].head
B = lambda s: [b.name for b in SK_ARM.pose.bones if s in b.name][0]
LT, RT = bh(B('L_Thigh')), bh(B('R_Thigh')); LF, LTOE = bh(B('L_Foot')), bh(B('L_Toe0'))
Lax = (LT - RT); Lax.z = 0; Lax.normalize()
Uax = V((0, 0, 1)); Fax = Lax.cross(Uax).normalized()          # forward = left x up (right-handed: F x L = U)
if (LTOE - LF).dot(Fax) < 0: print('SKEL: toe points against computed forward (mirrored model?)')
print('SKEL axes F', tuple(round(v, 2) for v in Fax), 'L', tuple(round(v, 2) for v in Lax))
def rotw(name, axis_w, deg):
    """rotate a pose bone about a WORLD axis through its head (children follow)"""
    pb = SK_ARM.pose.bones[name]
    ax = (AW.inverted().to_3x3() @ axis_w).normalized()
    hd = pb.head.copy()                                          # armature space (current pose)
    R = Matrix.Translation(hd) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-hd)
    pb.matrix = R @ pb.matrix
    vl.update()
POSE = [(B('L_Thigh'), Lax, -122), (B('R_Thigh'), Lax, -130), (B('L_Calf'), Lax, 150), (B('R_Calf'), Lax, 152),
        (B('Spine1'), Lax, 18), (B('Spine2'), Lax, 22), (B('Spine4'), Lax, 15), (B('Neck1'), Lax, 15), (B('Head1'), Lax, 18),
        (B('L_Foot'), Lax, -35), (B('R_Foot'), Lax, -35)]
for n, ax, d in POSE: rotw(n, ax, d)
# arms: down to the sides first (adduct), then forward and folded, hands under the chin
rotw(B('L_UpperArm'), Fax, -48); rotw(B('R_UpperArm'), Fax, 48)
rotw(B('L_UpperArm'), Lax, -75); rotw(B('R_UpperArm'), Lax, -82)
rotw(B('L_Forearm'), Lax, -72); rotw(B('R_Forearm'), Lax, -80)
vl.update()
# lie him on his right side: rotate the root so the body's left axis points up
dg = bpy.context.evaluated_depsgraph_get()
def mesh_bb():
    dg = bpy.context.evaluated_depsgraph_get(); ev = SK_MESH.evaluated_get(dg); M = SK_MESH.matrix_world
    ps = [M @ v.co for v in ev.data.vertices]
    return V([min(p[i] for p in ps) for i in range(3)]), V([max(p[i] for p in ps) for i in range(3)])
mn, mx = mesh_bb(); print('SKEL curled bb', tuple(round(v, 3) for v in (mx - mn)))
TG = V((0, -0.55, 0.83)).normalized()                            # left side up-and-toward the camera: the curl reads top-down AND in the section
q = Lax.rotation_difference(TG)
u2 = q @ Uax; want = V((-1, 0, 0)); want = (want - TG * want.dot(TG)).normalized()
q = u2.rotation_difference(want) @ q                               # spine horizontal, skull toward -X
SK_ROOT.rotation_mode = 'QUATERNION'; SK_ROOT.rotation_quaternion = q; vl.update()
mn, mx = mesh_bb(); dim = mx - mn
s = 0.80 / max(dim.x, dim.y)                                     # fits the ~1.1 m inner diameter with clearance (head-to-feet ~0.8 m)
SK_ROOT.scale = (s, s, s); vl.update()
mn, mx = mesh_bb(); c = (mn + mx) / 2
SK_ROOT.location -= V((c.x - 0.0, c.y - 0.04, mn.z - 0.10))        # lies on the ash layer (top z~0.085)
vl.update(); mn, mx = mesh_bb(); c = (mn + mx) / 2
SK_ROOT.location -= V((c.x, c.y - 0.04, mn.z - 0.10)); vl.update()
mn, mx = mesh_bb(); print('SKEL in jar bb', tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx))
# bone shader: cream, slightly aged, keeps the model's albedo variation
for m in SK_MESH.data.materials:
    if not m or not m.use_nodes: continue
    P = m.node_tree.nodes.get('Principled BSDF')
    if not P: continue
    L = m.node_tree.links; N = m.node_tree.nodes
    src = P.inputs['Base Color'].links[0].from_socket if P.inputs['Base Color'].links else None
    mx_ = N.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; mx_.blend_type = 'MULTIPLY'; mx_.inputs['Factor'].default_value = 0.6
    mx_.inputs[7].default_value = (*srgb('#F0DDBA'), 1)
    if src: L.new(src, mx_.inputs[6])
    else: mx_.inputs[6].default_value = (1, 1, 1, 1)
    L.new(mx_.outputs[2], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.55
    P.inputs['Metallic'].default_value = 0.0
# ash layer under him (grey, displaced), inside the inner bottom of the jar
ash = bpy.data.objects.new('AshLayer', bpy.data.meshes.new('AshLayer')); C_SK.objects.link(ash)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=0.30)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=8, use_grid_fill=True)
for v in bm.verts:
    r = math.hypot(v.co.x, v.co.y); v.co.z = 0.085 + 0.03 * max(0, 1 - r / 0.36)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y + 0.08 < 0.005], context='FACES')
bm.to_mesh(ash.data); bm.free(); ash.data.materials.append(M_ASH)
txa = bpy.data.textures.new('ash_n', 'CLOUDS'); txa.noise_scale = 0.05
da = ash.modifiers.new('D', 'DISPLACE'); da.texture = txa; da.strength = 0.02; da.texture_coords = 'GLOBAL'
ash.data.polygons.foreach_set('use_smooth', [True] * len(ash.data.polygons)); ash.location.y = 0.08
SKEL_HEAD = None
for b in SK_ARM.pose.bones:
    if 'Head1' in b.name: SKEL_HEAD = SK_ARM.matrix_world @ b.head
SKEL_C = (mn + mx) / 2
print('SKEL head', tuple(round(v, 3) for v in SKEL_HEAD), 'centre', tuple(round(v, 3) for v in SKEL_C))
