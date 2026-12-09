import bpy, math
from mathutils import Vector
sc=bpy.context.scene
cam=bpy.data.cameras.new("Cam"); co=bpy.data.objects.new("Cam",cam); sc.collection.objects.link(co); sc.camera=co
co.location=(2.6,-3.2,1.6); co.rotation_euler=(Vector((0,0,0.7))-co.location).to_track_quat('-Z','Y').to_euler()
sc.cycles.samples=4; sc.render.resolution_x=64; sc.render.resolution_y=112
import numpy as np
def test(tag):
    sc.render.filepath="//dbg.png"; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(bpy.path.abspath("//dbg.png")); px=np.array(im.pixels[:]); print("DBG",tag,round(px.mean(),3)); bpy.data.images.remove(im)
test("all")
for name in ["UnderVolume","UnderDome","Sea","SeaFar","Shafts","Plankton"]:
    o=bpy.data.objects[name]; o.hide_render=True
    for c in o.children: c.hide_render=True
    test("no "+name)
