# High-quality pipeline plan (Batch 3 Part 2 onward), client brief Dec 15 2026

Status: PLANNED, not started. Discuss details with the client before building.

## Batch split
- Batch 3 Part 1: C01–C20, done in the current animated style (20/20 delivered).
- Batch 3 Part 2: C21–C33, the first films in the new high-quality pipeline (Zack D Films look).

## Characters
- Main source: Tripo AI Studio (Max plan, 25,000 credits/month) through the official Tripo Studio MCP
  (https://msapi.tripo3d.ai/mcp, a custom connector on claude.ai; uses the same Studio credits).
- Budget: about 500 credits per 12–15 min video, hard cap 1,000. A main character costs about 60–70.
  Write each prompt from the character bible and get it approved before generating. No paid regenerations.
- Generate one main character and reuse it for the whole video. Make new characters only when needed.
- Export GLB with textures: about 40k faces for characters, 10–30k for props.
- In Blender: full body + face rig (lip-sync, expressions), painted cel shading + ink lines,
  costume variants for extras (1 guard -> many guards, 2 citizens -> a crowd).
- Backup/free: MPFB + MakeHuman CC0 assets. Environments and simple props are procedural (no credits).

## Motion
- CMU Graphics Lab Motion Capture Database (2,426 clips, ~10.5 h), GLB conversion on Hugging Face:
  codepawl/cmu-mocap-glb.
- Licence: free for commercial videos. The raw data may not be resold.
- Required credit in descriptions: "The data used in this project was obtained from mocap.cs.cmu.edu.
  The database was created with funding from NSF EIA-0196217."
- Retargeting tool: maps mocap onto our rigs, with foot locking, stride scaling and clip blending
  (walk -> stop -> pick up). Tested on Aldric.
- On top: facial animation + lip-sync from the ElevenLabs VO, hand animation (CMU has no finger data),
  cloth simulation for capes, and hand-keyed polish on key acting moments.

## Client rule on asset sourcing (Dec 16 2026, after the C32 pilot)
- **Free first, always.** Animals, vehicles, buildings, furniture and props come from free sources: Poly Haven (CC0),
  Sketchfab CC0/CC-BY via Objaverse, Kenney and similar, or procedural Blender. Credit CC-BY models.
- **Tripo only for characters**, and only where no suitable free model exists.
- **Reuse a main character across videos** where the story allows. Generate one only when a film truly needs a new person.
- The C32 pilot broke this rule: the hen, house, truck, excavator and car were generated in Tripo when free versions
  existed. Do not repeat it.

## Production pace (client, Dec 16 2026)
- Finals: **1080×1920, 60 fps**.
- Each final is split across **~10 parallel render sessions** by frame range, aiming for about 1 day per video.
- Once the style is approved, run **about 5 videos in parallel** through the pipeline.
- About one finished video a day is the target. The client has 90+ finished videos left to schedule, so quality comes before speed.
