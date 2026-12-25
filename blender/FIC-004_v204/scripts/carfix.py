"""CROWE 1 cars: drop the model's flat 27 m² ground plate; plates sit (unparented, cars are static) on the front bumper, which is +Y
on this model.  blender -b film.blend --python carfix.py -- OUT.blend"""
import bpy, bmesh, sys, math
from mathutils import Vector as V, Matrix
OUT = sys.argv[sys.argv.index('--') + 1]
car = bpy.data.objects['CroweCar']; me = car.data
bm = bmesh.new(); bm.from_mesh(me); zmin = min(v.co.z for v in bm.verts)
kill = [f for f in bm.faces if max(v.co.z for v in f.verts) < zmin + 0.03 and f.calc_area() > 0.5]
print('ground faces', len(kill)); bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
for cname, pname in (('CroweCar', 'PlateCar'), ('CroweCarParked', 'PlateParked')):
    c = bpy.data.objects[cname]; p = bpy.data.objects[pname]
    c.rotation_euler = (0, 0, 0)
    M = Matrix.LocRotScale(c.location, c.rotation_euler, c.scale)
    band = [M @ v.co for v in c.data.vertices if 0.3 < (M @ v.co).z < 0.6]
    fy = max(v.y for v in band); cx = sum(v.x for v in band) / len(band)
    p.parent = None; p.matrix_parent_inverse = Matrix(); p.location = V((cx, fy + 0.012, 0.42)); p.rotation_euler = (0, 0, math.radians(180))
    for ch in list(p.children):          # lime highlight box rides with the plate
        mw = ch.matrix_world.copy()
    print(cname, 'plate at', tuple(round(x, 2) for x in p.location))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
