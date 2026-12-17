# Tripo credit policy (Max plan, 25,000 credits, one month)

- **Budget per video: 500 credits target, 1,000 hard cap.**
  - Main characters (4–5): ~60–70 credits each ≈ 300.
  - Key props / hero set pieces that can't be built well in Blender: ≈ 200.
  - Everything else is built in Blender by us (architecture, ground, fog, rain, simple props, crowds, lighting).
- **No paid regenerations.** Generate once. Free retries/previews only if available.
- **Prompt review before spending:** every prompt is written from the design spec with a fixed style block,
  checked against the checklist below, and approved by the user before generation.
- **Reuse:** recurring characters and sets are generated once per world and reused in every episode.
- Studio MCP uses the same credit pool as the web app (no separate API subscription needed).

## Prompt checklist
1. Fixed style block present (same art style wording for every asset).
2. Characters: "neutral A-pose, front view, full body, nothing in hands, plain background".
3. Proportions stated explicitly (e.g. "realistic adult proportions, 8 heads tall, NOT chibi").
4. Every costume layer named inside → out, with colours.
5. Face details: age, shape, eyes, brows, nose, hair, facial hair, scars/marks, expression neutral.
6. Props: real-world size, materials, wear, orientation; no characters in frame.
7. Nothing ambiguous or contradictory; one subject per prompt.
8. Export: reduce to 30–60k faces (characters) / 10–30k (props), GLB with textures.

## Asset sourcing rules (studio-wide)
- Volume: 20–30 videos produced per month (8–10 posted). Build a reusable library; reuse everything.
- **Characters:** Tripo only, one generation each, no regenerations — fix small issues in Blender.
  Prompts as close to the studio style as possible. After generation, extract everything: full body rig
  (clean deformation, no twisting), face rig (jaw, lips, lids, eyes, brows), expression/viseme shapes, hand rigs.
- **Non-character assets:** free first (Sketchfab CC0 / CC BY only, Poly Haven, Quaternius; record creator +
  licence for credits) → built in Blender → Tripo only when nothing else works (specific creature, unique design).
- Never use other users' public Tripo models in published videos (Tripo terms: personal, non-commercial only).
