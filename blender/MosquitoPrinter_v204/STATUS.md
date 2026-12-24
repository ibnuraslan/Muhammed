# C26 MosquitoPrinter v204 status

## Dec 24 2026: v204 delivered to the branch (director review of v203: FAIL, one fault)
- Fault: MAIN's broken mouth at 0:34.25–34.75 (teeth and lower lip jut out below the moustache).
- Cause: the add-on teeth/tongue/mouth-bag meshes sit in front of the lips in profile; the shot used the open-mouth "wonder" face.
  With all mouth keys at 0 the teeth still showed, so a shape-key change alone could not fix it.
- Fix: closed-mouth "wonder" face; teeth, tongue and mouth bag hidden in f2076–2099. A scan of the other MAIN close-ups found the
  same fault on the first frames of the 3b close-up (f291–299); hidden there as well. Other shots unchanged.
- Re-rendered 17 preview frames (f2077–2099, f291–299). Full-res (1080×1920) checks on f291/297/301 and f2077/2089/2099: clean.
- Watched the whole final preview (1155 frames). style_check PASS 4/5; peak −6.4 dB.
- Packed .blend 93.2 MB, frames 1–2310, sound strip = v204 mix (= v203 mix); factory-startup renders match the preview.
