"""Beauty stills of a cast character with the Zack look.
  blender -b char.blend --python blender/look/beauty.py -- SHOT out.png [--before] [--res WxH] [--samples N]
        [--hdri file.hdr --hdri-rot DEG] [--save out.blend]
SHOT: hero (full body on the glow, floor shadow) | closeup (3/4 face+chest, 75 mm) |
      face (front 3/4 face, for before/after) | env (full body in an HDRI room, glossy floor)
--before keeps the original Tripo shaders (for the before/after sheet)."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look_scene as LS, zack_look as ZL

argv = sys.argv[sys.argv.index('--') + 1:]
shot, out = argv[0], argv[1]
def opt(k, d): return type(d)(argv[argv.index(k) + 1]) if k in argv else d
res = tuple(int(x) for x in opt('--res', '1080x1920').split('x'))
P = ZL.detect_prefix()
rig = bpy.data.objects.get(f'{P}_Rig')
if '--before' not in argv:
    ZL.upgrade(P, '--no-delight' not in argv)
fr = ZL.face_frame(P)
E = fr['E']                                    # body object space == world (rig at origin)
fz = LS.foot_z(P)
LS.render_settings(res, opt('--samples', 256), transparent=(shot != 'env'))

def cam_at(az, el_z, dist, target, lens):
    a = math.radians(az)
    loc = Vector(target) + Vector((math.cos(a) * dist, math.sin(a) * dist, 0)); loc.z = el_z
    return LS.camera(loc, target, lens)

if shot in ('hero', 'env') and rig:
    LS.relaxed_stance(rig)
if shot == 'hero':
    LS.world_soft()
    tgt = Vector((0, 0, fz + 0.93))
    cam_at(8, fz + 1.05, 6.2, tgt, 75)
    LS.light_rig(Vector((0.0, 0, fz + 1.3)), dist=3.2, scale=2.2)
    sc = LS.shadow_catcher(); sc.location.z = fz
    LS.compositor(True, res)
elif shot == 'closeup':
    LS.world_soft()
    if rig:
        LS.rot_world(rig, 'mixamorig:Head', (0, 0, 1), 8)
        LS.rot_world(rig, 'mixamorig:Neck', (1, 0, 0), -3)
    tgt = E + Vector((-0.03, 0.0, -0.08))
    cam_at(30, E.z - 0.03, 1.30, tgt, 75)
    LS.light_rig(E, key_az=28, key_el=24)
    LS.compositor(True, res)
elif shot == 'face':
    LS.world_soft()
    tgt = E + Vector((-0.02, 0, -0.05))
    cam_at(18, E.z + 0.0, 0.85, tgt, 75)
    LS.light_rig(E, key_az=30, key_el=24)
    LS.compositor(True, res)
elif shot == 'env':
    hdri = opt('--hdri', '')
    img = LS.world_hdri(hdri, opt('--hdri-rot', 0.0), opt('--hdri-strength', 1.0))
    # floor: real geometry carrying the HDRI's own ground (projected from the capture point),
    # glossy so the character reflects and casts a soft shadow
    import env_floor
    env_floor.build(img, opt('--hdri-rot', 0.0), cap_h=opt('--cap-h', 1.6), floor_z=fz,
                    strength=opt('--hdri-strength', 1.0))
    tgt = Vector((0, 0, fz + 0.9))
    cam_at(opt('--cam-az', 12.0), fz + 1.25, 5.0, tgt, 50)
    # a soft key + rim on top of the HDRI so the face reads (photographic fill flash)
    k, f, r = LS.light_rig(Vector((0, 0, fz + 1.5)), dist=2.6, scale=1.8)
    k.data.energy *= opt('--key-mult', 0.6); f.data.energy *= 0.0; r.data.energy *= 0.7
    LS.compositor(False, res)
bpy.context.scene.render.filepath = out
bpy.context.scene.render.image_settings.file_format = 'PNG'
bpy.context.scene.render.image_settings.color_depth = '8'
if '--save' in argv:
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=opt('--save', ''), compress=True)
bpy.ops.render.render(write_still=True)
print('[beauty] wrote', out)
