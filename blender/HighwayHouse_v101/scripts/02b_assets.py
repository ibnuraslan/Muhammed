"""Import free assets into prototype collections and place them. blender -b set.blend --python 02b_assets.py -- ASSETS OUT.blend"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--')+1:]; AS, OUT = a[0], a[1]
sc = bpy.context.scene; R_ = math.radians
D = json.load(open(bpy.data.filepath.replace('.blend', '_dims.json')))
PROTO = bpy.data.collections.new('PROTO'); sc.collection.children.link(PROTO)
bpy.context.view_layer.layer_collection.children['PROTO'].exclude = True
def coll(n): return bpy.data.collections[n]
def load(key, target=None, axis='max', rotz=0.0):
    """import into collection P_key; normalise: rotate rotz, scale so dims[axis]=target, centre XY, base z=0"""
    c = bpy.data.collections.new('P_'+key); PROTO.children.link(c)
    before = set(bpy.data.objects)
    m = json.load(open(f'{AS}/MANIFEST.json')); m = m if isinstance(m, list) else m.get('assets', m)
    f = [x for x in m if x['key'] == key][0]['file']
    if f.endswith('.blend'):
        with bpy.data.libraries.load(f, link=False) as (src, dst): dst.objects = src.objects
        new = [o for o in dst.objects if o]
        for o in new: sc.collection.objects.link(o)
    else:
        bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    for o in list(new):
        if o.type == 'MESH':
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            ex = [max(p[i] for p in bb)-min(p[i] for p in bb) for i in range(3)]
            if len(o.data.vertices) <= 64 and ex[2] < 0.01*max(ex[0], ex[1]):
                print('DROP plane', key, o.name); new.remove(o); bpy.data.objects.remove(o)
    root = bpy.data.objects.new('R_'+key, None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(cn) for o in new if o.type == 'MESH' for cn in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    dims = mx-mn
    s = 1.0 if target is None else target/(max(dims) if axis == 'max' else dims['xyz'.index(axis)])
    ctr = (mn+mx)/2
    root.matrix_world = Matrix.Rotation(rotz, 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((-ctr.x, -ctr.y, -mn.z))
    for o in new + [root]:
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o)
    print('LOAD', key, 'dims', tuple(round(x*s, 2) for x in dims), 'n', len(new))
    return c
def inst(c, name, loc, rz=0.0, col='EXT', scale=1.0, parent=None):
    e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = c
    e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (scale,)*3; coll(col).objects.link(e)
    if parent: e.parent = parent
    return e
random.seed(32)
# ---- house: front faces -Y at origin
P_house = load('house_b', None)
coll('EXT').children.link(P_house)   # linked directly (door is animated)
# ---- trees: outside the ring and in the yard corners
P_tr = [load('tree_b', 8.5, 'z'), load('tree_c', 9.5, 'z'), load('tree_b', 7.0, 'z')]
for i in range(28):
    t = random.uniform(0, 2*math.pi); r = random.uniform(D['RS']+6, D['RS']+40)
    x, y = r*math.cos(t), r*math.sin(t)
    if abs(x) < 9 and y < 0: continue  # keep the service road / tunnel view clear
    if -60 < y < -46: continue
    inst(P_tr[i % 3], f'Tree{i}', (x, y, 0), random.uniform(0, 6.28), scale=random.uniform(0.85, 1.2))
for i, (x, y) in enumerate([(-13.2, -4.5), (13.4, -2.5)]):
    inst(P_tr[i % 3], f'YardTree{i}', (x, y, 0), random.uniform(0, 6.28), scale=0.55)
# ---- picket fence round the yard edge (inside the wall)
P_fence = load('fence', 2.4, 'x')
n = 40
for i in range(n):
    t = 2*math.pi*i/n
    if abs(t - (1.5*math.pi - 0.25)) < 0.09: continue   # gap at the path to the tunnel
    r = D['RI']-1.6
    inst(P_fence, f'Fence{i}', (r*math.cos(t), r*math.sin(t), 0), t+math.pi/2, scale=1.0)
# ---- vehicles (prototypes only; animation script places them)
for k, L in (('car_sedan_a', 4.5), ('car_sedan_b', 4.5), ('car_suv', 4.8), ('hatchback', 4.1), ('truck', 16.5), ('excavator', 9.5), ('bulldozer', 6.0)):
    load(k, L, 'max')
for k, L, ax in (('kitchen_table', 1.6, 'max'), ('chair', 0.95, 'z'), ('dishes', 1.07, 'max'), ('picture_frame', None, 'max'), ('cardboard_box', None, 'max'), ('dish_rack', 0.45, 'max')):
    load(k, L, ax)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('ASSETS_OK')
