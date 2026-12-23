# Content-sheet films (client sheet, Dec 23 2026): shared brief
Scripts (verbatim from the client's sheet) are in SCRIPTS.md next to this file. FIC-001 is LicensedIdentity (already being rebuilt), so skip it.
TRUE WTF films (WTF-002..012): scripts in WTF_SCRIPTS.md; WTF-013..022: scripts in WTF2_SCRIPTS.md. Same rules.
Films: SUR-001, FIC-002, FIC-003, FIC-004, FIC-005, ESC-001, ESC-002, ESC-003, ESC-004, ESC-005.
NOTE ESC-004: the script text is about digging on the Moon, not cigarettes (sheet mismatch). Use the SCRIPT text as written, and flag it in STATUS.md.

VO: the client records it after reading the script. Until it arrives, time the film from the script at 2.7 words/s plus 0.4 s per
sentence break, keep TIMING.md, and retime with blender/pipeline/retime_to_vo.py when the VO lands. When a VO file appears at
blender/director/vo/<ID>_VO.mp3 on claude/beautiful-ptolemy-c5vrcq, retime to it before the final render.

Follow EVERYTHING in blender/briefs/batch3_nl/CAST_AND_BRIEF.md: the cast table and rigs, the method, quality rules, known faults
and delivery. That includes the MAIN CHARACTER RULE: MAIN appears in every film in a real, visible role, as the lead wherever the
script allows. Match the cast to the script's pronouns: use WOMAN/OLDER/YOUNG/SECOND where the script needs them, with MAIN supporting.
For ESC (scale) films, MAIN is the on-screen presenter/doer: he prints the emails, stretches the wire, stands in the line, etc.

Folder blender/<ID>_v201, branch claude/<id-lowercase>-v201. Never send anything to the client. No paid renders. No secrets.
Commits end with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01XfwPSmLbHQF2WV66wM8mt5
