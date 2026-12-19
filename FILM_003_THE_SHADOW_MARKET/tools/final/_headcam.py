"""front ortho head renders with a 1 cm grid (for measuring eye / mouth centres)"""
import os, sys
os.environ.setdefault("PAINT_VERSION", "1")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy, paint_look_test as PL
from mathutils import Vector
from PIL import Image, ImageDraw
FINAL = os.path.join(PL.FILM, "02_Characters", "final")
out = []
for n in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(FINAL, n + ".blend"))
    sc = bpy.context.scene; ob = bpy.data.objects[n]
    e = Vector(ob["eye_world"])
    for o in bpy.data.objects:
        if o.type == "MESH": o.data.materials[0] = o.data.materials[0]
    sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.color_type = "TEXTURE"; sc.display.shading.light = "FLAT"
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 0.30
    cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (e.x + 2, 0, e.z); cam.rotation_euler = (1.5708, 0, 1.5708)
    sc.render.resolution_x = sc.render.resolution_y = 600
    p = f"/home/user/Muhammed/FILM_003_THE_SHADOW_MARKET/review/final_checks/_head_{n}.png"
    sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = Image.open(p).convert("RGB"); d = ImageDraw.Draw(im)
    for k in range(-15, 16):
        px = 300 + k * 20
        col = (255, 255, 0) if k % 5 == 0 else (90, 90, 90)
        d.line([(px, 0), (px, 8)], fill=col); d.line([(0, px), (8, px)], fill=col)
        if k % 5 == 0:
            d.text((px + 2, 10), f"{k}", fill=col); d.text((10, px - 5), f"{-k}", fill=col)
    d.line([(300, 0), (300, 600)], fill=(0, 255, 255)); d.line([(0, 300), (600, 300)], fill=(0, 255, 255))
    im.save(p); print("HEAD", n, tuple(round(x, 4) for x in e))
