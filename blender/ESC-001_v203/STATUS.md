# ESC-001_v203: hair fix in the final desk shots (from v202, which stays untouched)

## 02:55 UTC Dec 25
Director review of v202: nearly passes; ONE fault: MAIN's hair reads grey/silver in the final REPLY/desk shots and the end card
(under the warehouse top lights). Fix: from the desk cut only (script f3773 = VO f3191 on), the hair albedo is multiplied by a warm
dark brown (#7A5638), sheen 0.35 → 0.05 and specular 0.55 → 0.25 (constant keys; every earlier frame is unchanged). Checked on test
frames (f3101 unchanged, f3261/3301/3373 dark brown). Only the 92 preview frames f3191–3373 are re-rendered; segment 4 re-encoded.

## 03:15 UTC: v203 done (NOT sent to the client)
- 92 frames re-rendered; segment 4 re-encoded; preview + 2K assembled. The first 48 s are bit-identical to v202 (framemd5). Watched
  48–58.2 s (the changed range + context): the hair reads dark brown in the REPLY, slump and end-card shots. style_check PASS.
