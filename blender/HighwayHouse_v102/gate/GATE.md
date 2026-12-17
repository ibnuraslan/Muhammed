# C32 v102 character gate (new cast, Dec 17 2026)

Rigs: cast session claude/cast-v2-rigs (Mixamo skeleton, face v2). Motion: CMU mocap retargeted with rest-pose compensation, plus keyed gestures.

| File | What | Numbers |
|---|---|---|
| owner_face_sheet.jpg | Main character: neutral, stubborn, annoyed, sad, regret, surprised, happy, angry, blink, A/O/M; front + 3/4 | neutral is truly neutral |
| developer_face_sheet.jpg | Salesperson, same set, with the suit jacket (navy, open over the dark-red tee) | we don't use "surprised" on him (small brow mark) |
| owner_walk_strip.jpg / owner_walk_test_partial.mp4 | CMU 02_01 walk, front / 3/4 / side | 1.94 steps/s, 1.140 m/s, foot slide 0.0 mm at every contact (IK-pinned; 20.6 mm before pinning) |
| owner_refusal_strip.jpg, owner_armcross_closeup_f120.jpg | Head shake ×3 (±22°), brows down, then the arm cross (right arm leads) | per-frame arm/arm/torso overlap test f60–180: 0 hits; closest gap 10 mm |
| owner_look_back_strip.jpg, owner_carry_box_strip.jpg, owner_sad_walk_strip.jpg | Look back (eyes lead, head 55°, shoulders +6 f, hips +6 f), box carry (palms 41 cm apart), sad walk 1.6 steps/s | |
| developer_walk_strip_prelim.jpg | Salesperson CMU walk | 1.514 m/s (final slide number pending from the agent) |
| developer_offer_strip_prelim.jpg | Cheque offer: thumb-index pinch, chest height | |
| developer_suit_jacket.jpg | Suit jacket for the developer role (painted via vertex masks, no clipping) | |
