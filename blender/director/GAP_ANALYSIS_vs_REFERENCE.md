# Da Kras vs the reference channel: where the gap is (Dec 16 2026)
The client's estimate is that we're at about 10%. This is the evidence-based breakdown from batch 01 (12 shorts) against our 64 delivered films.

| Area | Reference | Da Kras today | Priority |
|---|---|---|---|
| **Sound** | ~2 synced SFX/s + continuous ambience bed; nearly every action is audible | 0–2 SFX per film; silence between words | **1** |
| **Faces & performance** | Big readable reactions on every beat; eyes lead; gestures on stressed words | Neutral faces, stiff arms, few reactions | **2** |
| **Picture-per-phrase** | Every abstract word gets a concrete visual (ghost outline, year signs, glow) | Many phrases have no matching visual change | **3** |
| **Focus devices** | Rim-glow on the named object, 3D UI pins and timers, arrows and overlays | Rare | 4 |
| **Set detail** | Dense, story-relevant dressing; brand inside the world | Sparse sets; logo only on a card or crate | 5 |
| **Story structure** | Spine prop, pattern then break, twist, bookend callback | Mostly linear narration-follow | 6 |
| **Camera** | Continuous; push-ins, macro hero shots, scale dives, thought-cloud flights | Continuous, but fewer macro shots or dives; more mid-shots | 7 |
| **Rendering look** | Game-engine realism, warm practicals, detailed hands | Clean but plainer; hands are our weak point | 8 |

## What changes now (applied to every new film)
1. **Sound pass becomes a full layer:** an ambience bed plus per-action SFX, planned in field 14 with frame numbers.
   This needs a larger licensed library (see below).
2. **Performance pass:** a facial expression and gesture for every beat. The DaKras face rig needs expressions
   (HQ pipeline: Tripo character + face rig + lip-sync).
3. **Phase D rule:** every abstract word gets its picture (VI-102). Every named object gets a focus device (VI-101).
4. **Set-dressing minimum** (20+ story props), with DA KRAS branding inside the world (VI-109).
5. **Structure:** each plan names a spine prop, a pattern/break or twist, and a bookend (VI-100, 111–113).

## Blockers to raise with the client
- **SFX library:** the current one is about 100 basic clips. A per-action sound layer needs thousands of clean, licensed clips.
  Options: Epidemic Sound or Artlist (paid, commercial), or the free CC0 Freesound/Sonniss GDC bundles.
  Freesound needs its API token working (an earlier session was blocked on it).
- **Render engine and time:** their look relies on dense sets, hair and VFX. That costs render time, so the HQ pipeline
  (Batch 3 Part 2) is where it lands first.
