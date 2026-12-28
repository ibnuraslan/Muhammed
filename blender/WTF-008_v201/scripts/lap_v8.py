import bpy, math
from mathutils import Vector as V
sc = bpy.context.scene; OB = bpy.data.objects
L0 = V(sc['L0']); CL = bpy.data.collections['SET_L']
for o in [o for o in OB if o.name.startswith('Lap_Loop')]: bpy.data.objects.remove(o)
ML, MF = bpy.data.materials['Lap_Loop'], bpy.data.materials['Lap_Fat']
def tube(name, pts, r, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.resolution_u = 24
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = OB.new(name, cu); CL.objects.link(o); cu.materials.append(m); return o
# smooth bowel loops crossing the whole view (their ends hide inside the cavity wall)
for k in range(6):
    z0 = -0.34 + 0.12 * k
    pts = [L0 + V((x, 0.14 + 0.04 * math.sin(k * 1.7 + x * 3), z0 + 0.035 * math.sin(x * 4.5 + k))) for x in (-1.0, -0.6, -0.3, 0.0, 0.3, 0.6, 1.0)]
    tube(f'Lap_Loop{k}', pts, 0.062, ML)
# a fat pad in the fold between two loops
pts = [L0 + V((x, 0.07, -0.16 + 0.03 * math.sin(x * 4.5 + 1.5))) for x in (-1.0, -0.5, 0.0, 0.5, 1.0)]
tube('Lap_LoopFat', pts, 0.04, MF)
# a grasper tip probing in from the lower right (the surgeons are searching)
mg = bpy.data.materials.new('Lap_Steel'); mg.use_nodes = True; b = mg.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.6, 0.62, 0.65, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = 0.25
a, t = L0 + V((0.55, -0.25, -0.40)), L0 + V((0.14, 0.02, -0.08)); d = t - a
bpy.ops.mesh.primitive_cylinder_add(radius=0.014, depth=d.length, location=(a + t) / 2); g = bpy.context.active_object
g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = d.to_track_quat('Z', 'Y'); g.name = 'Lap_Grasp'; g.data.materials.append(mg)
for c in g.users_collection: c.objects.unlink(g)
CL.objects.link(g)
for i, s in enumerate((-1, 1)):
    bpy.ops.mesh.primitive_cone_add(radius1=0.010, radius2=0.002, depth=0.05, location=t + d.normalized() * 0.022); j = bpy.context.active_object
    j.rotation_mode = 'QUATERNION'; j.rotation_quaternion = d.to_track_quat('Z', 'Y'); j.rotation_mode = 'XYZ'
    j.rotation_euler.rotate_axis('X', math.radians(s * 14)); j.data.materials.append(mg)
    for c in j.users_collection: c.objects.unlink(j)
    CL.objects.link(j); j.name = f'Lap_Jaw{i}'
cam_l = bpy.data.cameras.new('LapCam'); cam_l.lens = 20; co = OB.new('LapCam', cam_l); sc.collection.objects.link(co)
co.location = L0 + V((0, -0.36, 0.04)); co.rotation_euler = (math.radians(86), 0, 0); sc.camera = co
for c in sc.collection.children:
    if c.name != 'SET_L': c.hide_render = True
r = sc.render; r.resolution_x, r.resolution_y = 1350, 1200; r.resolution_percentage = 100; sc.cycles.samples = 48
sc.render.use_motion_blur = False; sc.render.use_compositing = False; bpy.data.lights['Lap_Light'].energy = 8; r.filepath = '/tmp/claude-0/s/791086215351/scratchpad/fix8/lap_raw.png'; r.image_settings.file_format = 'PNG'
sc.frame_set(1200); bpy.ops.render.render(write_still=True)
