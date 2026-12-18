# Beauty stills (Dec 18 2026)
- Model: the new main character, Tripo HD v3.5 multiview (model 01a28abb-0d19-78e8-bae8-f383de1e9f5e, GLB export at 4096), unrigged. It was split into parts by `tripo_static.py` and upgraded by `zack_look.py`.
- Shot (c), the HDRI warehouse, was REJECTED by the client (Dec 18): never use a photo/HDRI background, only the aqua glow. Removed.
- These two stills use skin v1. They will be re-rendered with skin v2 once the face+hand test is approved.
- Renders: Cycles CPU, 1080×1920, 256 spp, OIDN Albedo+Normal Accurate. Grade per LOOK_RECIPE.md.
- To reproduce: `blender -b hero_static.blend --python blender/look/beauty.py -- hero|closeup out.png`
