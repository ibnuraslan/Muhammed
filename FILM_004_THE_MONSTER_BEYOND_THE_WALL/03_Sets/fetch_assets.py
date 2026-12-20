"""Fetch CC0 Poly Haven textures/HDRIs used by the FILM_004 beyond-the-wall sets into 03_Sets/tex/ (gitignored).
    python3 03_Sets/fetch_assets.py
All Poly Haven assets are CC0 (https://polyhaven.com/license) - see CREDITS.txt."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, "tex"); os.makedirs(TEX, exist_ok=True)
TEXTURES = ["bark_brown_02", "japanese_cedar_bark", "forest_leaves_02", "forest_ground_04", "mud_forest",
            "mossy_rock", "rock_pitted_mossy", "mossy_cobblestone", "cobblestone_floor_04", "castle_wall_varriation",
            "large_sandstone_blocks_01", "brown_planks_05", "dark_wooden_planks", "roof_planks", "leafy_grass",
            "sparse_grass", "aerial_rocks_02", "moss_wood"]
HDRIS = ["kloofendal_misty_morning_puresky", "kloofendal_overcast_puresky"]
MAPS = {"Diffuse": "diff", "nor_gl": "nor", "Rough": "rough", "Displacement": "disp"}

def get(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 1000: return
    req = urllib.request.Request(url, headers={"User-Agent": "veyr-set-builder"})
    with urllib.request.urlopen(req) as r, open(dst, "wb") as f: f.write(r.read())
    print("got", os.path.basename(dst))

def files(a):
    req = urllib.request.Request(f"https://api.polyhaven.com/files/{a}", headers={"User-Agent": "veyr-set-builder"})
    return json.load(urllib.request.urlopen(req))

for a in TEXTURES:
    fl = files(a)
    for k, short in MAPS.items():
        if k not in fl: continue
        e = fl[k]["2k"]; e = e.get("jpg") or e.get("png")
        get(e["url"], os.path.join(TEX, f"{a}_{short}.jpg"))
for h in HDRIS:
    e = files(h)["hdri"]["2k"]["hdr"]; get(e["url"], os.path.join(TEX, f"{h}.hdr"))
