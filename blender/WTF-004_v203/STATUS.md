# WTF-004_v203: status log

## 02:47 UTC Dec 25: director review of v202 = FAIL (one fault) -> v203
- MAIN's hair read charcoal-grey / clay in the clinic close-ups (13.5-16 s) and the closing push-in (31.5-33.5 s); near-black in bed.
  Cause: the clinic key light lifts the hair's grey base tint and gloss. Fix (scripts/anim.py, "v203" block): from f727 (MAIN is
  only in the clinic after that) the hair tint is darker (Map Range.001 0.42-0.78 -> 0.10-0.22), rougher (0.30-0.62 -> 0.55-0.85)
  and with less specular (0.5 -> 0.15); keyed CONSTANT, so the river and bed shots are unchanged.
- For one consistent look, every clinic shot with MAIN in frame is re-rendered (not only the two cited ranges):
  f727-957, f1018-1149, f1261-1353, f1691-1759, f1901-2009 (319 preview frames). All other frames reused from v202.
- Watched every re-rendered range of the assembled v203 preview: the hair is near-black in all clinic shots, matching the bed shot;
  no other change. Frame scan: no flat/black frames. Style: see checks/style_check.txt. Audio + captions + credit (last 2 s) unchanged.
- Delivered 03:55 UTC Dec 25: WTF-004_v203_preview.mp4, WTF-004_v203_2K.mp4, WTF-004_v203_60fps.blend (90.7 MB, matches the preview), segments/.
