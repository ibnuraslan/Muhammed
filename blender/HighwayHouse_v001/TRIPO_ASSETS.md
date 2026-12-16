# C32 HighwayHouse: Tripo assets (personal Studio account; export with tripo_export_model by model_id)
Style: photorealistic, AAA game-cinematic (client-approved Dec 16 2026, after rejecting the stylised "toy" v1).

| Asset | Task id | Model id | Notes |
|---|---|---|---|
| Old man v1 (REJECTED, toy look, do not use) | 01a27e61-1683-7ca0-b362-30a739e2cfac | 01a27e62-21a5-70bc-9334-a5f40c5c587c | stylised prompt |
| **Old man (hero)** | 01a27e69-b933-7ba7-beb0-4a1d86394ac8 | 01a27e6c-f5b9-7a21-92b0-592fd5f2d768 | APPROVED by client; HD v3.5 detailed |
| Road official | 01a27e70-d206-726e-b08a-643224700fbd | 01a27e73-bf7b-752c-a8ac-861349a736fd | OK realistic |
| Brown hen | 01a27e70-d5ff-7251-8329-78093dc56d47 | 01a27e72-b33a-759d-838f-871204ca2464 | OK realistic |
| House | 01a27e70-ee0d-7a73-8fd5-f56a36a10fdd | 01a27e74-4508-7662-8b1c-99149fe6214d | OK realistic |
| Truck cab | 01a27e73-f0f1-77cc-ad9f-a16f1ee0f212 | 01a27e75-9f63-7726-aff2-ff01950ef569 | OK realistic |
| Excavator | 01a27e74-5ecf-7093-835c-159a31912146 | 01a27e76-16f0-77d5-b6f6-c09255d67c36 | OK realistic |
| Hatchback | 01a27e76-da2e-7262-b21b-c0700823e446 | 01a27e78-aa16-7424-9031-a850af37830f | |

## Rigs (mixamo convention, biped)
| Rig of | Task id | Rigged model id |
|---|---|---|
| Old man | 01a27e77-647e-7b3f-a29a-63a38ae9faf4 | (pending) |
| Official | 01a27e77-6714-75f9-977d-6c9d84f995cd | (pending) |

## Build-session notes (Dec 16 2026)
- Both Tripo rig tasks ended with status "fail" (~11:05 UTC). Nothing was resubmitted.
- The models were exported as GLB (2048 textures) and rigged in Blender instead:
  - `scripts/rig_char.py`: decimates the mesh (old man to 150k faces, official to 110k), builds a mixamo-named armature from mesh slices, weights it through a voxel proxy and adds face shape keys.
  - `scripts/rig_hen.py`: builds a 12-bone hen rig.
- Export ids used: house 01a27e7d-6c15…, hen 01a27e7d-2e4e…, truck 01a27e7d-7b30…, excavator 01a27e7d-6f67…, hatchback 01a27e7d-8544…, old man 01a27e8b-d6ca…, official 01a27e8b-187c….
