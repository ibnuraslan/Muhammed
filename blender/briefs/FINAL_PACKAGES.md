# Final RenderStreet packages (35 films, animated CGI look, hands checked)

> **Nov 19 re-review against the batch-2 rules: batch 1 is ON HOLD — do not render.** 34/35 fail (bald/helmet hair, doll faces, onesies, stiff arms, tiny static wides, bare sets). Only 08 BeethovenDeaf is borderline-keep.

Each package is a single packed `.blend` (1080×1920, 60 fps, Cycles, AgX Punchy), committed as a normal git file on its branch. Next to it are `SETTINGS.md` (render settings and test frames), `CREDITS.md` (the CC-BY block for the video description), `README.md` (known issues) and `beats.json` (for retiming to your voiceover).

Download a file from GitHub: open the branch → the folder → the .blend → **Download raw file**. Or clone the branch:

```
git clone --single-branch -b <branch> https://github.com/ibnuraslan/Muhammed
```

Voiceover: once you have the mp3, run `blender/pipeline/transcribe.py` and `retime_to_vo.py` with the film's `beats.json`, or send it to me and I'll do it.

**Synced to voiceover:** 01–10 (render these versions; the mp3 is in each folder).

| # | Film | Branch | Package folder |
|---|---|---|---|
| 01 | EarInArm | `claude/beautiful-ptolemy-c5vrcq` | `blender/EarInArm_v011/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1572)** — replaces v010 |
| 02 | MonkeyHeadTransplant | `claude/beautiful-ptolemy-c5vrcq` | `blender/MonkeyHeadTransplant_v012/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1656)** |
| 03 | LegoInNose | `claude/beautiful-ptolemy-c5vrcq` | `blender/LegoInNose_v011/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–2036)** |
| 04 | StanleyCup | `claude/beautiful-ptolemy-c5vrcq` | `blender/StanleyCup_v009/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1386)** — replaces v008 |
| 05 | SurgeonBrandsLivers | `claude/beautiful-ptolemy-c5vrcq` | `blender/SurgeonBrandsLivers_v011/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1644)** |
| 06 | PrisonKeyCake | `claude/beautiful-ptolemy-c5vrcq` | `blender/PrisonKeyCake_v010/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1836)** |
| 07 | ShoeBomber | `claude/beautiful-ptolemy-c5vrcq` | `blender/ShoeBomber_v008/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1469)** — replaces v007 |
| 08 | BeethovenDeaf | `claude/beautiful-ptolemy-c5vrcq` | `blender/BeethovenDeaf_v010/` **acting fixed + synced to your voiceover: BORDERLINE KEEP (frames 1–1435)** |
| 09 | DonationBin | `claude/beautiful-ptolemy-c5vrcq` | `blender/DonationBin_v009/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–2388)** — replaces v008 |
| 10 | BellyFat | `claude/beautiful-ptolemy-c5vrcq` | `blender/BellyFat_v010/` **acting fixed + synced to your voiceover: ON HOLD (was ready) (frames 1–1273)** |
| 11 | WW1Assassination | `claude/beautiful-ptolemy-c5vrcq` | `blender/WW1Assassination_v007/` **checked moving + synced to your voiceover: ON HOLD (was ready) (frames 1–1826)** |
| 12 | NoPilotPlane | `claude/beautiful-ptolemy-c5vrcq` | `blender/NoPilotPlane_v011/` **fixed (watched moving, hands/faces zoomed) + synced to your voiceover: ON HOLD (was ready) (frames 1–3481)**, replaces rejected v010 |
| 13 | FrozenTearsGun | `claude/beautiful-ptolemy-c5vrcq` | `blender/FrozenTearsGun_v010/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1655)** |
| 14 | ElectricianPolice | `claude/beautiful-ptolemy-c5vrcq` | `blender/ElectricianPolice_v010/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1446)** |
| 15 | GameBoxBullet | `claude/beautiful-ptolemy-c5vrcq` | `blender/GameBoxBullet_v010/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1311)** |
| 16 | DrunkTrain | `claude/beautiful-ptolemy-c5vrcq` | `blender/DrunkTrain_v007/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1735)** |
| 17 | ToddlerWell | `claude/beautiful-ptolemy-c5vrcq` | `blender/ToddlerWell_v008/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1728)** |
| 18 | NukedWell | `claude/beautiful-ptolemy-c5vrcq` | `blender/NukedWell_v008/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1541)** |
| 19 | SpeakWithoutSight | `claude/beautiful-ptolemy-c5vrcq` | `blender/SpeakWithoutSight_v006/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1645)** |
| 20 | HeadsetBullet | `claude/beautiful-ptolemy-c5vrcq` | `blender/HeadsetBullet_v008/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1203)** |
| 21 | RingBullet | `claude/beautiful-ptolemy-c5vrcq` | `blender/RingBullet_v008/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1395)** |
| 22 | BelugaRescue | `claude/beautiful-ptolemy-c5vrcq` | `blender/BelugaRescue_v008/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1736)** |
| 23 | CaveRescue | `claude/beautiful-ptolemy-c5vrcq` | `blender/CaveRescue_v010/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–2436)** |
| 24 | RooseveltSpeech | `claude/beautiful-ptolemy-c5vrcq` | `blender/RooseveltSpeech_v011/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1307)** |
| 25 | Tsunami2004 | `claude/beautiful-ptolemy-c5vrcq` | `blender/Tsunami2004_v012/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–2066)** |
| 26 | DwarfGiant | `claude/beautiful-ptolemy-c5vrcq` | `blender/DwarfGiant_v008/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–2083)** |
| 27 | SwedishCoffee | `claude/beautiful-ptolemy-c5vrcq` | `blender/SwedishCoffee_v012/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1995)** |
| 28 | ToucanBeak | `claude/beautiful-ptolemy-c5vrcq` | `blender/ToucanBeak_v009/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1931)** |
| 29 | AIAsleep | `claude/beautiful-ptolemy-c5vrcq` | `blender/AIAsleep_v007/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–2046)** |
| 30 | FanCancer | `claude/beautiful-ptolemy-c5vrcq` | `blender/FanCancer_v011/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–2120)** |
| 31 | PopeShot | `claude/beautiful-ptolemy-c5vrcq` | `blender/PopeShot_v012/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1475)** |
| 32 | GoatOwner | `claude/beautiful-ptolemy-c5vrcq` | `blender/GoatOwner_v009/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1793)** |
| 33 | WaterTubes | `claude/beautiful-ptolemy-c5vrcq` | `blender/WaterTubes_v006/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1769)** |
| 34 | EscapeArtist | `claude/beautiful-ptolemy-c5vrcq` | `blender/EscapeArtist_v010/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–2815)** |
| 35 | TitanicIceberg | `claude/beautiful-ptolemy-c5vrcq` | `blender/TitanicIceberg_v014/` **fixed (watched moving) + synced to your voiceover: ON HOLD (was ready) (frames 1–1464)** |

## Batch 2 (37 films, built to the client's VO, Nov 16)

Same format as above: one packed `.blend` per folder on `claude/beautiful-ptolemy-c5vrcq`, with the VO mp3, `SETTINGS.md`, `CREDITS.md`, `README.md` and `beats.json`. Only rows marked READY have been watched moving start to finish by the director.

| # | Film | Package folder | Status |
|---|---|---|---|
| B18 | PhoneCrazy | `blender/PhoneCrazy_v003/` | **READY TO RENDER (frames 1–1931)**, watched moving |
| B19 | ClosetBathroom | `blender/ClosetBathroom_v003/` | **READY TO RENDER (frames 1–1881)**, watched moving |
| B13 | WomanSuckedOut | `blender/WomanSuckedOut_v003/` | **READY TO RENDER (frames 1–1651)**, watched moving |
| B07 | AlcatrazSpoons | `blender/AlcatrazSpoons_v003/` | **READY TO RENDER (frames 1–2007)**, watched moving |
| B12 | IronRodHead | `blender/IronRodHead_v003/` | **READY TO RENDER (frames 1–1909)**, watched moving |
| B16 | TitanImplosion | `blender/TitanImplosion_v003/` | **READY TO RENDER (frames 1–1825)**, watched moving |
| B14 | MomLiftsCar | `blender/MomLiftsCar_v003/` | **READY TO RENDER (frames 1–1577)**, watched moving |
| B24 | TongueFromArm | `blender/TongueFromArm_v003/` | **READY TO RENDER (frames 1–1404)**, watched moving |
| B29 | FakeDrainRescue | `blender/FakeDrainRescue_v004/` on claude/b2v4-fake-drain-rescue (md5 664fac0f31d29050cb9b28a256dc3a7f; new animated style, finger scan 0, texture check CLEAN, worst 98 s) | **READY TO RENDER (frames 1–1752)**, watched moving; v003 superseded |
| B20 | SafetyPin | `blender/SafetyPin_v003/` | **READY TO RENDER (frames 1–1857)**, watched moving |
| B35 | BalconyToddler | `blender/BalconyToddler_v004/` on claude/b2v4-balcony-toddler (md5 36871182d05cf3a3b9cc94ba5a5288ae; new animated style, one continuous camera, finger scan PASS, texture check CLEAN, worst 102.8 s) | **READY TO RENDER (frames 1–1751)**, watched moving; v003 superseded |
| B37 | YardTrench | `blender/YardTrench_v003/` | **READY TO RENDER (frames 1–1825)**, watched moving |
| B11 | FridgeTenYears | `blender/FridgeTenYears_v003/` | **READY TO RENDER (frames 1–1651)**, watched moving |
| B10 | SodaMouse | `blender/SodaMouse_v003/` | **READY TO RENDER (frames 1–1702)**, watched moving |
| B25 | Milgram | `blender/Milgram_v003/` | **READY TO RENDER (frames 1–1982)**, watched moving |
| B03 | WeepingStatue | `blender/WeepingStatue_v004/` on claude/b2v4-weeping-statue (md5 091df1b93c47454867bd2c46d58506ea; new animated style, finger scan PASS, texture check CLEAN, worst 90 s) | **READY TO RENDER (frames 1–1724)**, watched moving; v003 superseded |
| B33 | BogBurials | `blender/BogBurials_v003/` | **READY TO RENDER (frames 1–2187)**, watched moving |
| B26 | TenDimes | `blender/TenDimes_v003/` | **READY TO RENDER (frames 1–1868)**, watched moving |
| B22 | MosquitoDoctor | `blender/MosquitoDoctor_v003/` | **READY TO RENDER (frames 1–2113)**, watched moving |
| B15 | NatashaRyan | `blender/NatashaRyan_v003/` | **READY TO RENDER (frames 1–2136)**, watched moving |
| B04 | LincolnAssassination | `blender/LincolnAssassination_v004/` on claude/b2v4-lincoln-assassination (md5 ddb8bd8b3053dd26b57e1f5bd10b7d65; new animated style, finger scan 0, texture check CLEAN, worst 113.8 s) | **READY TO RENDER (frames 1–1503)**, watched moving; v003 superseded |
| B34 | LakeSword | `blender/LakeSword_v005/` on claude/b2v4-lake-sword (md5 062d134480ede7ab2983a89e846587d7; new animated style, finger scan 0 inside, texture check CLEAN, worst 98.5 s) | **READY TO RENDER (frames 1–1826)**, watched moving; v003/v004 superseded |
| B31 | NeverBathed | `blender/NeverBathed_v005/` on claude/b2v4-never-bathed (md5 bb1cabe66203f5c130ccd78cce60d771; new animated style, matted hair, finger scan 0, texture check CLEAN, worst 85.5 s) | **READY TO RENDER (frames 1–1728)**, watched moving; v003/v004 superseded |
| B05 | LoveCanal | `blender/LoveCanal_v005/` on claude/b2v4-love-canal (md5 ffcafc78c018d319264ad8e5597e477e; new animated style, finger scan 0 on-screen, texture check CLEAN, worst 74.6 s) | **READY TO RENDER (frames 1–1966)**, watched moving; v003/v004 superseded |
| B32 | KidHacker | `blender/KidHacker_v003/` | **READY TO RENDER (frames 1–2234)**, watched moving |
| B28 | CrocodileFriend | `blender/CrocodileFriend_v003/` | **READY TO RENDER (frames 1–1895)**, watched moving |
| B36 | PaperclipHouse | `blender/PaperclipHouse_v004/` on claude/b2v4-paperclip-house (md5 6ba82b0fdb4985adee14bf2b538f9949; new animated style, finger scan 0, texture check CLEAN, worst 104.5 s) | **READY TO RENDER (frames 1–2000)**, watched moving; v003 superseded |
| B23 | HandlessWarrior | `blender/HandlessWarrior_v003/` | **READY TO RENDER (frames 1–1615)**, watched moving |
| B17 | PilotSuckedOut | `blender/PilotSuckedOut_v003/` | **READY TO RENDER (frames 1–1887)**, watched moving |
| B01 | DogShootsOwner | `blender/DogShootsOwner_v003/` | **READY TO RENDER (frames 1–1592)**, watched moving |
| B06 | AshaDegree | `blender/AshaDegree_v003/` | **READY TO RENDER (frames 1–2009)**, watched moving |
| B27 | ChicagoRaised | `blender/ChicagoRaised_v003/` | **READY TO RENDER (frames 1–1923)**, watched moving |
| B30 | MountainTunnel | `blender/MountainTunnel_v004/` on claude/b2v4-mountain-tunnel (md5 be396a59b256cadbcced3badc1dfe3cc; new animated style, finger scan 0, texture check CLEAN, worst 98.7 s) | **READY TO RENDER (frames 1–1991)**, watched moving; v003 superseded |
| B21 | DogBuriedAlive | `blender/DogBuriedAlive_v003/` | **READY TO RENDER (frames 1–1641)**, watched moving |
| B02 | WhaleSwallow | `blender/WhaleSwallow_v005/` | **READY TO RENDER (frames 1–1715)**, watched moving |
| B08 | BatBite | `blender/BatBite_v003/` | **READY TO RENDER (frames 1–1362)**, watched moving |
| B09 | ScaldingCoffee | `blender/ScaldingCoffee_v003/` | **READY TO RENDER (frames 1–1808)**, watched moving |

## Batch 1 rebuilds — READY (client-approved, logo + Render check PASS), branch claude/polish01-03
| # | Film | Package | Frames |
|---|---|---|---|
| 01 | EarInArm | blender/EarInArm_v016/EarInArm_v016_60fps.blend | 1–1572 |
| 02 | MonkeyHeadTransplant | blender/MonkeyHeadTransplant_v016/MonkeyHeadTransplant_v016_60fps.blend | 1–1656 |
| 03 | LegoInNose | blender/LegoInNose_v014/LegoInNose_v014_60fps.blend | 1–2036 |
| 04 | StanleyCup | already rendered by the client | — |
| 05 | SurgeonBrandsLivers | claude/rebuild05-surgeon-brands-livers: blender/SurgeonBrandsLivers_v015/SurgeonBrandsLivers_v015_60fps.blend (client-approved, Render check PASS) | 1–1644 |
| 06 | PrisonKeyCake | claude/rebuild06-prison-key-cake: blender/PrisonKeyCake_v011/PrisonKeyCake_v011_60fps.blend (client-approved, Render check PASS) | 1–1836 |
| 10 | BellyFat | claude/rebuild10-belly-fat: blender/BellyFat_v018/BellyFat_v018_60fps.blend (client-approved "one of the perfect videos", Render check PASS) | 1–1273 |
| 08 | BeethovenDeaf | claude/rebuild08-beethoven-deaf: blender/BeethovenDeaf_v011/BeethovenDeaf_v011_60fps.blend (client-approved, Render check PASS) | 1–1435 |
| 07 | ShoeBomber | claude/rebuild07-shoe-bomber: blender/ShoeBomber_v011/ShoeBomber_v011_60fps.blend (client-approved, Render check PASS) | 1–1469 |
| 09 | DonationBin | claude/rebuild09-donation-bin: blender/DonationBin_v010/DonationBin_v010_60fps.blend (client-approved, Render check PASS) | 1–2388 |
| 13 | FrozenTearsGun | claude/rebuild13-frozen-tears-gun: blender/FrozenTearsGun_v011/FrozenTearsGun_v011_60fps.blend (client-approved, Render check PASS) | 1–1655 |
| 15 | GameBoxBullet | claude/rebuild15-game-box-bullet: blender/GameBoxBullet_v012/GameBoxBullet_v012_60fps.blend (client-approved, Render check PASS) | 1–1311 |
| 14 | ElectricianPolice | claude/rebuild14-electrician-police: blender/ElectricianPolice_v011/ElectricianPolice_v011_60fps.blend (client-approved, Render check PASS) | 1–1446 |
| 16 | DrunkTrain | claude/rebuild16-drunk-train: blender/DrunkTrain_v008 (client-approved; packaging) | 1–1735 |
| 18 | NukedWell | claude/rebuild18-nuked-well: blender/NukedWell_v009/NukedWell_v009_60fps.blend (client-approved, Render check PASS) | 1–1541 |
| 17 | ToddlerWell | claude/rebuild17-toddler-well: blender/ToddlerWell_v010/ToddlerWell_v010_60fps.blend (client-approved, Render check PASS) | 1–1728 |
| 19 | SpeakWithoutSight | claude/rebuild19-speak-without-sight: blender/SpeakWithoutSight_v007/SpeakWithoutSight_v007_60fps.blend (client-approved, Render check PASS) | 1–1645 |
| 20 | HeadsetBullet | claude/rebuild20-headset-bullet: blender/HeadsetBullet_v009/HeadsetBullet_v009_60fps.blend (client-approved, Render check PASS) | 1–1203 |
| 21 | RingBullet | claude/rebuild21-ring-bullet: blender/RingBullet_v009/RingBullet_v009_60fps.blend (client-approved after ring fix, Render check PASS) | 1–1395 |
| 16 | DrunkTrain | claude/rebuild16-drunk-train: blender/DrunkTrain_v008/DrunkTrain_v008_60fps.blend (client-approved, Render check PASS) | 1–1735 |
| 22 | BelugaRescue | claude/rebuild22-beluga-rescue: blender/BelugaRescue_v010/BelugaRescue_v010_60fps.blend (client-approved, Render check PASS) | 1–1736 |
| 24 | RooseveltSpeech | claude/rebuild24-roosevelt-speech: blender/RooseveltSpeech_v012/RooseveltSpeech_v012_60fps.blend (client-approved, Render check PASS) | 1–1307 |
| 26 | DwarfGiant | claude/rebuild26-dwarf-giant: blender/DwarfGiant_v009/DwarfGiant_v009_60fps.blend (client-approved, Render check PASS) | 1–2083 |
| 11 | WW1Assassination | claude/rebuild11-ww1-assassination: blender/WW1Assassination_v009/WW1Assassination_v009_60fps.blend (client-approved, Render check PASS) | 1–1826 |
| 12 | NoPilotPlane | claude/rebuild12-no-pilot-plane: blender/NoPilotPlane_v012/NoPilotPlane_v012_60fps.blend (client-approved, Render check PASS; CC-BY seat credits) | 1–3481 |
| 23 | CaveRescue | claude/rebuild23-cave-rescue: blender/CaveRescue_v012/CaveRescue_v012_60fps.blend (client-approved, Render check PASS; CC-BY ambulance credit) | 1–2436 |
| 25 | Tsunami2004 | claude/rebuild25-tsunami-2004: blender/Tsunami2004_v013/Tsunami2004_v013_60fps.blend (client-approved, Render check PASS) | 1–2066 |

Batch 1 status: 01–26 READY. 27–35 not started (next session).

## Credit overlays (add when captioning the client's renders; client-approved style)
Small white text (Inter Medium 24 px, 85 % opacity, soft shadow), centred at y = h-60, for the whole video, under the captions:
- 12 NoPilotPlane: Seat 3D models: "Seat" by maximmus, "Plane Seat" by icenvain (CC BY 4.0)
- 23 CaveRescue: Ambulance 3D model: "Shvan 92 Ambulance" by Daniel Zhabotinsky (CC BY 4.0)
Check each film's CREDITS.md for any other CC-BY asset before captioning.
| 29 | AIAsleep | claude/rebuild29-ai-asleep: blender/AIAsleep_v008/AIAsleep_v008_60fps.blend (client-approved, Render check PASS) | 1–2040 |
| 30 | FanCancer | claude/rebuild30-fan-cancer: blender/FanCancer_v012/FanCancer_v012_60fps.blend (client-approved, Render check PASS) | 1–2120 |
| 33 | WaterTubes | claude/rebuild33-water-tubes: blender/WaterTubes_v007/WaterTubes_v007_60fps.blend (client-approved, Render check PASS; CC-BY credits) | 1–1769 |
| 27 | SwedishCoffee | claude/rebuild27-swedish-coffee: blender/SwedishCoffee_v014/SwedishCoffee_v014_60fps.blend (client-approved with hat fix, Render check PASS) | 1–1995 |
| 28 | ToucanBeak | claude/rebuild28-toucan-beak: blender/ToucanBeak_v010/ToucanBeak_v010_60fps.blend (client-approved, Render check PASS; CC-BY credits) | 1–1932 |
| 32 | GoatOwner | claude/rebuild32-goat-owner: blender/GoatOwner_v010/GoatOwner_v010_60fps.blend (client-approved, Render check PASS) | 1–1793 |
| 35 | TitanicIceberg | claude/rebuild35-titanic-iceberg: blender/TitanicIceberg_v015/TitanicIceberg_v015_60fps.blend (client-approved, Render check PASS; CC-BY credits) | 1–1464 |
| 34 | EscapeArtist | claude/rebuild34-escape-artist: blender/EscapeArtist_v011/EscapeArtist_v011_60fps.blend (client-approved, Render check PASS) | 1–2815 |
| 31 | PopeShot | claude/rebuild31-pope-shot: blender/PopeShot_v013/PopeShot_v013_60fps.blend (client-approved, Render check PASS; CC-BY credits) | 1–1475 |
Batch 1 status: 35/35 READY.

## Batch 3 (33 films, C01–C33, client's rewritten scripts + client VO + SFX bed)
| # | Film | Package | Frames |
|---|------|---------|--------|
| C01 | CarWontStop | claude/batch3-c01-car-wont-stop: blender/CarWontStop_v002/CarWontStop_v002_60fps.blend (md5 9342c0ab68353e758b298e984d7b59c1; v001 animation repacked with pixel-hash packager, 26 traffic textures fixed, preview from packed file watched, Render check PASS, worst 101 s) | 1–2281 |
| C03 | CaveWrongTurn | claude/batch3-c03-cave-wrong-turn: blender/CaveWrongTurn_v001/CaveWrongTurn_v001_60fps.blend (md5 fc650fd25420597c22ebcaa92dae8e6d; director-approved from the full moving preview, Render check PASS, worst frame 79 s/4-core; CC-BY mixer credit in CREDITS.md; mix review/sfx_mix.wav into the final video) | 1–2173 |
| C04 | MeteorDagger | claude/batch3-c04-meteor-dagger: blender/MeteorDagger_v001/MeteorDagger_v001_60fps.blend (md5 e6f05796d0a57995029fa8d3d6349658; director-approved from the full moving preview, Render check PASS, worst frame 95 s/4-core; VO packed; mix review/sfx_mix.wav into the final video) | 1–2010 |
| C11 | BulletInBrain | claude/batch3-c11-bullet-in-brain: blender/BulletInBrain_v002/BulletInBrain_v002_60fps.blend (md5 22ce25b248c6c96481935022e165e83a; v001 cut repacked with pixel-hash packager, lantern textures fixed, preview from packed file watched, Render check PASS, worst 103 s) | 1–1940 |
| C05 | RaisedByDogs | claude/batch3-c05-raised-by-dogs: blender/RaisedByDogs_v003/RaisedByDogs_v003_60fps.blend (md5 8120574cac95d3dd513396a696736499; v003 = v002 animation repacked with pixel-hash packager, 45 swapped textures fixed, director checked packed full-res frames vs v002, Render check PASS, worst 79 s) | 1–2357 |
| C13 | VenomMan | claude/batch3-c13-venom-man: blender/VenomMan_v003/VenomMan_v003_60fps.blend (md5 4db75f1d346f82f2192e28f7a5272882; v002 replaced after the finger scan; director-approved from the full moving preview, Render check PASS, worst frame 79 s/4-core; VO packed; keep the file's own sample keys; SFX to be replaced with real recordings in the final video) | 1–2300 |
| C10 | PoolDrainTrap | claude/batch3-c10-pool-drain: blender/PoolDrainTrap_v005/PoolDrainTrap_v005_60fps.blend (md5 f261bae6293410607d4c8f74568a5cd2; v004 animation repacked with pixel-hash packager (clock and ambulance textures fixed), finger scan 0, Render check PASS, worst 105 s, VO at frame 31) | 1–1975 |
| C20 | WorldWalker | claude/batch3-c20-world-walker: blender/WorldWalker_v002/WorldWalker_v002_60fps.blend (md5 e7a9c42bbee4be8d3c38c054f62cffc9; v001 animation repacked with pixel-hash packager, houses/plants/hourglass/rucksack/machete textures fixed, preview from packed file watched, Render check PASS, worst 79 s) | 1–2641 |
| C12 | SneezeSpine | claude/batch3-c12-sneeze-spine: blender/SneezeSpine_v003/SneezeSpine_v003_60fps.blend (md5 7925c4683deeb7b8ddae8ac90c22f066; v002 animation repacked with pixel-hash packager, nightstand/bench textures fixed, preview from packed file watched, Render check PASS, worst 78 s) | 1–2174 |
| C16 | FloodedRestaurant | claude/batch3-c16-flooded-restaurant: blender/FloodedRestaurant_v004/FloodedRestaurant_v004_60fps.blend (md5 90b6e8262512c8def3ead276e4d991af; pull-out to river with 95-frame wide hold, finger scan 0, texture check CLEAN, Render check PASS, worst 94 s) | 1–2260 |
| C14 | InsuranceLegs | claude/batch3-c14-insurance-legs: blender/InsuranceLegs_v002/InsuranceLegs_v002_60fps.blend (md5 6e2c32b48352f49abab2a52a8d0e45ec; every-frame finger scan fixed, desk restored, BEZIER motion restored, texture check CLEAN, Render check PASS, worst 95 s) | 1–2371 |
| C09 | BulletHitTwice | claude/batch3-c09-bullet-twice: blender/BulletHitTwice_v003/BulletHitTwice_v003_60fps.blend (md5 9356973e32306f99e046eb78b603dc91; restaged per director notes, smoke fixed, finger scan clean, texture check CLEAN, Render check PASS, worst 90 s) | 1–2320 |
| C02 | NukeUnderFleet | claude/batch3-c02-nuke-under-fleet: blender/NukeUnderFleet_v004/NukeUnderFleet_v004_60fps.blend (md5 ed0221809a4704a0af99d51b7136c7e4; crew in frame, smoke/spray reworked, finger scan 0, texture check CLEAN, Render check PASS, worst 97 s) | scene range |
| C07 | PlaneDoorHandle | claude/batch3-c07-plane-door: blender/PlaneDoorHandle_v003/PlaneDoorHandle_v003_60fps.blend (md5 709473e9cbb15eaa8f93d01b3b63bcca; finger scan 0, texture check CLEAN, Render check PASS, worst 67–103 s) | 1–2169 |
Batch 3 status: 14/33 READY. Batch 3 RESUMED by client; 540x960 30fps finals rendering in sessions "Render 540 G1–G6" (branches claude/render540-group1..6). (C17 WIP at f35a7cf.) (C06 PenguinReturns ON HOLD after final pass: cap-like grey hair, stiff mannequin arms.) (C18 JungleSoldier ON HOLD after its final round: rifle hand-over and logo time failed, d020db9.) (C19 pulled back by the client: fingers sink into the CG table, f1421-1611.)
(C33 LoadedGloves v201 next-level rebuild ON HOLD, director review: claude/loaded-gloves-v201: blender/LoadedGloves_v201/LoadedGloves_v201_60fps.blend (md5 c966ac0ec98683c006949de21484f610; frames 1–2825; preview watched every frame; NATURAL POSTURE + SEATING rules applied, 0 seat crossings; style 5/5; nothing sent to the client).)
(C33 LoadedGloves v202 (director-review fixes) ON HOLD, director review: claude/loaded-gloves-v201: blender/LoadedGloves_v202/LoadedGloves_v202_60fps.blend (md5 829c84bb869f1608ac5b1f80592f3430; frames 1–2825; preview watched every frame; no crouch, POV in focus, real crowd, no outlines, credit on end card, audio peak -6.76 dB; nothing sent to the client).)
(C33 LoadedGloves v203 (director-review fixes 2) ON HOLD, director review: claude/loaded-gloves-v201: blender/LoadedGloves_v203/LoadedGloves_v203_60fps.blend (md5 ffe0af44e6a3dd3cb312b4b877467176; frames 1–2825; preview watched every frame; strand hair on the son, eye-level MAIN close-up; nothing sent to the client).)
(C33 LoadedGloves v204 (director-review fixes 3) ON HOLD, director review: claude/loaded-gloves-v201: blender/LoadedGloves_v204/LoadedGloves_v204_60fps.blend (md5 4f8353ab9861aa5461a6fafbff171b29; frames 1–2825; preview watched every frame; cell wide shot reads seated, MAIN hair dark in his close-up; nothing sent to the client).)
(C33 LoadedGloves v205 (client credit rule Dec 28) ON HOLD, director review: claude/loaded-gloves-v201: blender/LoadedGloves_v205/LoadedGloves_v205_60fps.blend (md5 4f8353ab9861aa5461a6fafbff171b29, same file as v204; no end card, one small CC-BY line over the last 2 s; nothing sent to the client).)
(C33 LoadedGloves v206 (director full audit + client rules Dec 28) ON HOLD, director review: claude/loaded-gloves-v201: blender/LoadedGloves_v206/LoadedGloves_v206_60fps.blend (md5 3b512cf1c6680e0c2939ce1cb0faa18e; frames 1–2825; every frame watched + 4 fps checklist pass; no rings, no end card, ends on father and son; nothing sent to the client).)
(C33 LoadedGloves v207 (director final-review fixes) ON HOLD, director review: claude/loaded-gloves-v201: blender/LoadedGloves_v207/LoadedGloves_v207_60fps.blend (md5 93fdebe0e81f21da4efdd37d2c828b1d; frames 1–2825; every re-rendered frame watched + 4 fps pass; nothing sent to the client).)
