# SETTINGS: WTF-006_v201_60fps.blend
- Frame range **1–1640** @ 60 fps (27.3 s). VO strip packed (frame 1). Resolution 1080×1920 @ 100 %. Output PNG `//render/WTF006_####`.
- Cycles 96 samples max, adaptive 0.03, OpenImageDenoise; bounces 6 / diffuse 3 / glossy 3 / transmission 6 / transparent 12; caustics off;
  persistent data off; simplify subdivision 2; motion blur 0.5 (start). AgX, look Punchy.
- Camera: one camera (FilmCam); two portal reframes at f366→367 and f1216→1217 (the X-ray monitor shows the matching stage still).
- Logo: DA KRAS FILMS on the tray towel, readable f1300–1440 (overhead macro f1330–1415); also on the scanner foot (S1, small).
- Test frames at full res (4-core CPU, 96 spp adaptive): f1 568 s, f800 307 s, f1600 518 s. See README "Render check".
- Frame range note: the client VO ends at 25.96 s; frames 1561–1640 are the tail. The preview adds a 2 s credit end card after f1640 (not in the .blend).
