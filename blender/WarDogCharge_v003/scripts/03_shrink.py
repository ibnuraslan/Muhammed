"""WarDogCharge v003 stage C: keep the package under 95 MB (GitHub plain-git limit 100 MB).
blender -b B.blend --python 03_shrink.py -- <VO.mp3 absolute> <out.blend>
Scales every image larger than 1024 px down to 1024 (MPFB clothes/skin/teeth 2K-4K maps; faces are never larger
than ~1/3 of the frame width here) and repacks it as PNG with Image.pack() (keeps alpha: brows/lashes stay clean).
Also points the VO at an absolute path so package_for_farm.py can pack it."""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; VO, OUT = a[0], a[1]
for s in bpy.data.sounds: s.filepath = VO
n = 0
for im in bpy.data.images:
    if im.source != 'FILE' or im.size[0] <= 1024 and im.size[1] <= 1024: continue
    w, h = im.size; k = 1024 / max(w, h)
    before = (w, h); im.scale(max(1, int(w * k)), max(1, int(h * k)))
    if im.file_format not in ('PNG',): im.file_format = 'PNG'
    im.pack(); n += 1
    print("SHRINK", im.name, before, "->", tuple(im.size))
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SHRINK_DONE", n, OUT)
