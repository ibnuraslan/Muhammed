# Beauty stills (Dec 18 2026)
- Model: the new main character, Tripo HD v3.5 multiview (model 01a28abb-0d19-78e8-bae8-f383de1e9f5e, GLB export at 4096), unrigged. It was split into parts by `tripo_static.py` and upgraded by `zack_look.py`.
- (c) HDRI: *Empty Warehouse 01* by Sergej Majboroda, CC0, polyhaven.com (4k, rotated 40°).
- Renders: Cycles CPU, 1080×1920, 256 spp, OIDN Albedo+Normal Accurate. Grade per LOOK_RECIPE.md.
- To reproduce: `blender -b hero_static.blend --python blender/look/beauty.py -- hero|closeup|env out.png [--hdri file --hdri-rot 40]`
