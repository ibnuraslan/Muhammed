# WTF-010_v201 "A Robot Powered by Living Muscle": build status

## 23:45 UTC, Dec 23: VO FINDING (for the director; a direct reply to the director session was refused by the platform)
- The file named `WTF-010_VO.mp3` held the WTF-011 script (secret apartment). The director has since removed it.
- **The real WTF-010 recording exists. It is `blender/director/vo/WTF-009_VO.mp3`** (34.59 s). Its faster-whisper transcript matches the
  WTF-010 script word for word: "When scientists clapped their hands, this tiny robot started swimming ... ever recorded at the time."
- The other files are shifted too: `WTF-011_VO.mp3` holds the WTF-012 script (brain cells / Doom), and `WTF-002_VO.mp3` is correct (cockroaches).
  So from 009 on, the file named NNN appears to hold script NNN+1. Files 003–008 were not checked.
- Decision: this film is built to the timing of the WTF-009 file, copied here as `WTF-010_v201_VO.mp3` with its word timings in `scripts/vo.words.json`.
  If the director confirms a different file, retime with `pipeline/retime_to_vo.py`.
- Plan: visual-storytelling-director sub-agent is running (blender/director/plans/WTF-010_PLAN.md).
