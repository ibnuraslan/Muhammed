# C32 HighwayHouse v102: sound mix (VO + synced library SFX)

Output: `../HighwayHouse_v102_MIX.wav` and `../HighwayHouse_v102_MIX.mp3` (48 kHz stereo, exactly
2574 frames / 60 fps = 42.9 s = 2,059,200 samples, about -14 LUFS integrated, true peak -1.5 dBTP).
The VO is copied as `../HighwayHouse_v102_VO.mp3` and starts at frame 1 (t = 0).

## Re-time or re-level a cue (one command)

1. Edit `cues.json`. A one-shot's `frame` is the frame its hit lands on (the sync point inside the
   clip comes from `kit/SYNC.json`, so you only change `frame`). A bed (`"loop": true`) runs from
   `start` to `end`. Frame 1 = t 0, t = (frame - 1) / 60.
2. Run:

   ```
   bash blender/HighwayHouse_v102/sfx/make_mix.sh
   ```

   This fetches and trims the kit if `kit/` is missing, mixes, masters, writes the WAV and MP3, and prints the QC
   (length, loudness, true peak, VO-over-SFX margin). It exits non-zero if a check fails.
   After editing `sfx_map.json` (a different source clip, trim or filter), run `bash make_mix.sh --rebuild-kit`.

Cue keys: `sound` (a kit clip, see `sfx_map.json`), `frame`, `gain_db`, `pan` (-1 L .. +1 R), `note` (the visible
source). Optional keys: `dur`, `fade_out`, `after` and `until` (frames: hard gate in or out at a cut), `lowpass` (Hz),
`sync` (overrides SYNC.json). Beds also take `gain_end_db` (a ramp), `fade_in` and `fade_out`.

## Files

| File | Role |
|---|---|
| `cues.json` | the cue list: 111 cues (88 one-shots, 23 bed segments), each with the visible source in `note` |
| `sfx_map.json` | kit clip → library path (`src`), trim (`start`/`dur`), sync rule, optional ffmpeg `af` |
| `fetch_lib.sh` | downloads only the clips the map uses from branch `claude/sfx-library` (`gh api`) into `lib_raw/` |
| `build_kit.py` | trims, filters and normalises them into `kit/` and writes `kit/SYNC.json` |
| `mix.py` | renders the cues and mixes them over the VO with ducking and a margin guard (based on the v101 mixer) |
| `make_mix.sh` | the one command: mix, loudnorm master, exact-length WAV and MP3, QC |
| `check_mix.py` | QC: sample-exact length, ebur128 I and true peak (WAV + MP3), VO-over-SFX margin per spoken 400 ms |

`kit/`, `lib_raw/` and `build/` are git-ignored, so no audio clips are committed. Everything rebuilds from the library.

## Mix chain

- Kit: one-shots peak-normalised to -1 dBFS, beds RMS-normalised to -20 dBFS. The cue `gain_db` sets the level.
- SFX bus +4 dB, soft-limited, then ducked 8 dB while the VO speaks (40 ms attack, 350 ms release).
- Margin guard: in every 400 ms window inside a spoken word, the K-weighted SFX bus is held ≥ 7 dB under
  the VO, using a smoothed extra cut. The client minimum is 4 dB.
- The VO goes in at unity, then a two-pass `loudnorm` (aimed at -13.7, which lands at -14.0 LUFS), ceiling
  -1.5 dBTP, then padding or trimming to exactly 2,059,200 samples. MP3 is 320 kbps CBR. LAME's gapless header
  makes the decoded length exact; ffprobe's header estimate reads 42.936 s.

## Sources and licence

All 55 source clips come from the project's CC0 SFX library (branch `claude/sfx-library`: 33 from BigSoundBank and
22 from OpenGameArt, all marked `CC0 1.0`, attribution_needed = no in `SFX_INDEX.csv`).
Beds: roadworks (construction), countryside birdsong (day), highway traffic, night countryside, house room tone.
