"""C17: shrink packed textures so the farm package stays under 95 MB (run before package_for_farm.py).
blender -b film_vo.blend --python pack_shrink.py -- out.blend tmpdir
Each image datablock is converted from ITS OWN bytes and repacked into the same datablock: nothing is merged or
de-duplicated by name, so no texture can be swapped. ImageMagick does the conversion (8-bit):
  - images with real alpha (foliage cut-outs) -> PNG, everything opaque -> JPEG q92
  - character skin / clothes / hair colour maps keep 2048 px, every other map max 1024 px
  - EXR maps: Blender's float pixels -> 8-bit raw RGBA -> ImageMagick (no EXR reader here)
The sky HDRI is left as is. Colour space settings are restored after the reload."""
import bpy, sys, os, subprocess
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; out, tmp = a[0], a[1]
os.makedirs(tmp, exist_ok=True)
KEEP2K = ("male_casualsuit", "lightskinned_male", "short02", "young_caucasian", "middleage_caucasian")
before = after = 0
for i, im in enumerate(list(bpy.data.images)):
    if im.source != 'FILE' or im.filepath.lower().endswith(".hdr") or im.name.lower().endswith(".hdr"): continue
    disk = bpy.path.abspath(im.filepath)
    if not im.packed_file and not os.path.exists(disk): print("SHRINK_MISSING", im.name, disk); continue
    old = im.packed_file.size if im.packed_file else os.path.getsize(disk); cs = im.colorspace_settings.name
    ext = os.path.splitext(im.filepath or im.name)[1].lower() or ".png"
    src = os.path.join(tmp, "src%03d%s" % (i, ext))
    if ext == ".exr":     # ImageMagick here has no EXR reader: take the float pixels (data maps, 0..1) as 8-bit raw RGBA
        w, h = im.size; px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px)
        raw = os.path.join(tmp, "src%03d.rgba" % i); (np.clip(px, 0, 1) * 255 + 0.5).astype(np.uint8).tofile(raw)
        src = os.path.join(tmp, "src%03d.png" % i)
        subprocess.run(["convert", "-size", "%dx%d" % (w, h), "-depth", "8", "rgba:" + raw, "-flip", src], check=True)
    elif im.packed_file:
        open(src, "wb").write(im.packed_file.data)
    else:
        src = disk
    opaque = subprocess.run(["identify", "-format", "%[opaque]", src + "[0]"], capture_output=True, text=True).stdout.strip().lower() == "true"
    data = cs in ("Non-Color", "Linear Rec.709", "Raw")
    cap = 2048 if (not data and any(k in im.name for k in KEEP2K)) else 1024
    dst = os.path.join(tmp, "img%03d%s" % (i, ".jpg" if opaque else ".png"))
    cmd = ["convert", src + "[0]", "-resize", "%dx%d>" % (cap, cap), "-depth", "8"]
    cmd += (["-alpha", "off", "-quality", "92"] if opaque else ["-define", "png:compression-level=9"])
    subprocess.run(cmd + [dst], check=True)
    if im.packed_file: im.unpack(method='REMOVE')
    im.filepath = dst; im.source = 'FILE'; im.reload(); im.colorspace_settings.name = cs
    im.pack()
    new = im.packed_file.size; before += old; after += new
    print("SHRINK %-45s %6.2f -> %5.2f MB %s %s" % (im.name, old / 1e6, new / 1e6, tuple(im.size), "jpg" if opaque else "png-alpha"))
print("SHRINK_TOTAL %.1f -> %.1f MB" % (before / 1e6, after / 1e6))
bpy.ops.wm.save_as_mainfile(filepath=out)
