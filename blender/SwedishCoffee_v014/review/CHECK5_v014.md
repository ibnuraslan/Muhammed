# v014 check: the client's hat fix (one preview, as asked)
- The cause in v013: the cocked hat and the crown were sized from the MakeHuman base mesh, not the shaped head and hair, so they floated about 2-4 cm above the hair.
- The fix: each is fitted to the evaluated scalp and hair, with its inner rim 3 mm off the hair's per-angle cross-section, and held by a Child Of constraint on the head bone. The crown's gems are held the same way.
- Close renders from 4 angles (front, both sides, back): guard f1, f300, f600; king f250 (balcony), f450 (bent toward the cup), f1460 (ball), f1530 (kneeling). The hat and crown rest on the hair with no visible gap: `review/hats_v014.jpg`.
- `review/preview.mp4`: one full preview of the exact v014 package (every 5th frame, with the VO). I watched every page. Nothing else changed from v013.
- Render check on the exact file: PASS (see README). Full-res times: f20 98.0 s, f900 92.3 s, f1700 106.2 s.
- The `review/*.json` check outputs and CHECK1-4 were carried over from v013; the bodies, props and camera are identical.
