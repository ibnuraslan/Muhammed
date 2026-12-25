# WTF-014_v202: build status (director review of v201: FAIL -> fixes)

## 21:19 UTC, Dec 24: v202 built from v201 (v201 untouched), full preview render started
Director notes (v201 times) and the fix in v202:
- Full-screen graphics held > 1 s (7.25-10.0 s body, 21.25-23.75 s womb, 27.25-28.75 s and 30.0-33.75 s DNA/tumour): those holds are now
  moving two-shots of the monitor in the room with MAIN reacting (camera drifting); full-screen pushes only on key words, each <= ~0.8 s
  (f548 mass, f1360-1405 twins, f1752-1795 tumour, f2005-2030 skeleton).
- 18.75-19.75 s blank white blur: the tray -> face move now pulls back over the tray and bench to MAIN (keys f1112, f1135).
- 25.5-27.0 s console only: now a medium with MAIN, his arm and the console in one frame (f1534-1600).
- Credit end card: 2 s card at 35.18-37.17 s (film extended by 2 s, camera still pushing in on the boy). The film uses no CC-BY assets, so the
  card credits the CC0 SFX authors and the studio.
- MAIN's hair read grey: Main_Hair base colour multiplied by a dark warm brown, specular down, coat off (now his usual dark hair).
- Frames 1-2230. Measured ~5.5-6 s per preview frame (2 workers x 2 threads). ETA ~23:10 UTC, then watch + assemble + 2K.

## 22:22 UTC: container restart survived; cabinet fault found and fixed
- The container restarted at ~21:50; the 358 finished frames survived and the render resumed.
- Watching the new two-shots showed MAIN's legs passing THROUGH the tall teal cabinet (its front was 5 cm inside his standing spot;
  v201 has the same fault, mostly hidden there). The cabinet moved to x 3.13 (doors with it); checked clean at f470, f590, f1641, f1845, f1900.
  All B-set frames (f307-2045) are re-rendered on the repacked file. ETA ~23:45 UTC.

## 00:05 UTC, Dec 25: v202 PREVIEW DONE AND WATCHED
- All 1115 preview frames rendered here; every frame watched on contact pages, plus the final MP4 at 0.2 s (`checks/final_mp4_0.2s_page*.jpg`).
- `WTF-014_v202_preview.mp4` (540x960, 37.17 s, VO + 41 SFX cues + captions + end card) and `WTF-014_v202_2K.mp4` (1440x2560).
- style_check PASS 5/5; audio peak -6.1 dB. Full-screen holds: twins ~0.8-1.0 s, tumour ~1.0 s, skeleton ~0.6 s. Known items in README.md.
- Status for FINAL_PACKAGES.md: ON HOLD pending the director's review (not edited from this session).
