# ESC-002_v203 STATUS

## 21:14 UTC: director review of v202 = FAIL (hook, sky, credit card, audio OK)
1. No character on screen 0:09.25–0:17.75 and 0:34.25–0:39.75 (Earth graphics).
2. Near-empty frames: 0:22.25–0:22.75, 0:25.5, 0:30.75–0:31.5, 0:40.0–0:40.5.

## 21:45 UTC: v203 fixes built, local re-render running (709 preview frames, ~3.4 h CPU)
- Both space sequences: MAIN floats in the left foreground, locked to the camera (root, hands and focus keyed every frame),
  watches Earth and reacts (face beats every ~1 s, points at the line and at the chain, open palm). f/16 so MAIN and Earth are both sharp.
- 0:22.25: the crane rises over MAIN's shoulder (arms out to the stands) instead of a pitch-only frame.
- 0:25.5: the flag whip lands behind MAIN at the flag, the pitch beyond.
- 0:30.75: the camera stays on MAIN as he looks up and points (low behind him, stands beyond).
- 0:40.25: the arrival lands close on MAIN and the spool (no empty corner from 120 m).
- Re-render list = per-frame diff of camera + MAIN bones (v202 vs v203); the breathing pass keeps v202's random sequence so
  reused frames match their neighbours.

## 01:50 UTC (Dec 25): v203 package complete, ON HOLD for director re-review
- Re-render done (709 + 31 preview frames, local CPU). Watched every re-rendered frame + the assembled preview start to finish.
- In that watch, two unflagged aerials still ran > 2 s without a readable MAIN (0:25.5–0:28.75, 0:31.75–0:34.25): added 0.5 s
  reaction cuts to MAIN at 0:26.5 (at the wheel, camera on the cart) and 0:33.0 (low, pointing up). Longest gap now ≈ 1.5 s.
- style_check PASS 5/5; audio peak −6.5 dBFS; packed .blend loads with factory startup, frames 1–2742.
- Report for the director: README.md (fix table + checks). Nothing sent to the client.
