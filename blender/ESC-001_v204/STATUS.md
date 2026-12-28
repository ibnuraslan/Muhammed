# ESC-001_v204: Dec 28 credit rule (from v203, which stays untouched)

## 18:45 UTC Dec 28
- Client rule (Dec 28) + MASTER_CHECKLIST read. The film had no logo card but a 2 s held end card with a two-line credit → removed;
  the film now ends on the final shot (56.23 s, 1,687 frames, verified), and the credit is one small line over the last 2 s.
- Re-composite only (no re-render). Fixed an assembly issue on the way: the last frame was being dropped by `-shortest`; the mix
  is now padded so the video sets the length.
- Audio peak −6.0 dB, 4 kHz highpass mean −41.6 dB. style_check PASS. Watched the ending (53–56.23 s) at 2K.
