"""python3 slim_tex.py list.json OUTDIR  -> converts every listed texture to <=1024 px (skin diffuse <=2048):
JPEG q88 when it has no real alpha, else 8-bit PNG. Writes OUTDIR/map.json {src: dst}."""
import sys, os, json
from PIL import Image
L = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
mp = {}
for i, (src, name) in enumerate(L):
    try:
        im = Image.open(src)
    except Exception as e:
        print("SKIP", src, e); continue
    big = 2048 if any(k in name.lower() for k in ("skin", "diffuse", "young", "middleage", "litsphere")) and "normal" not in name.lower() else 1024
    if any(k in name.lower() for k in ("nor", "rough", "metal", "_ao", "spec", "bump", "disp")) and not any(k in src for k in ("/ui/",)):
        big = 512
    if any(k in src for k in ("/ui/", "/portraits/")): big = 1024
    im.load()
    if im.mode in ("I;16", "I", "F"): im = im.convert("L") if "nor" not in name.lower() else im.convert("RGB")
    alpha = False
    if im.mode in ("RGBA", "LA", "P"):
        a = im.convert("RGBA").split()[3]
        alpha = a.getextrema()[0] < 250
    w, h = im.size
    if max(w, h) > big:
        s = big / max(w, h); im = im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    base = "%03d_%s" % (i, os.path.splitext(os.path.basename(src))[0][:40])
    if alpha:
        dst = os.path.join(OUT, base + ".png"); im.convert("RGBA").save(dst, optimize=True)
    else:
        dst = os.path.join(OUT, base + ".jpg"); im.convert("RGB").save(dst, quality=88, optimize=True)
    mp[src] = dst
json.dump(mp, open(os.path.join(OUT, "map.json"), "w"))
print("SLIM", len(mp), "files", sum(os.path.getsize(v) for v in mp.values()) // 1048576, "MB")
