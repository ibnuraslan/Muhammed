# Da Kras cast (client-approved Dec 16 2026)

All images: ChatGPT from the studio's prompts. Style: semi-realistic game-cinematic 3D, sky-blue gradient backdrop.
The FACE and BODY of each character are fixed. Clothes change per film (see Wardrobe).
Status: images approved. Tripo models: Leo Hartley = 01a28009-2b2d-78c2-82d0-6e4248812dac (HD v3.5 detailed, textured, not rigged/split yet). The earlier red-shirt "DaKras" Tripo model is REJECTED.

| # | Name | Role | Look | Base outfit (image) |
|---|------|------|------|------|
| 01 | **Leo Hartley** | MAIN CHARACTER (all films) | American, mid-40s, tall and lean, long narrow face, hooked nose, hazel-green eyes, wavy light-brown hair greying at temples, stubble, sly lopsided grin | navy tee, beige chinos, brown leather sneakers |
| 02 | **Adam Shah** | Supporting | Late 20s, slim, light-brown skin, tousled dark hair, stubble, curious half-smile | grey tee, blue jeans, white sneakers |
| 03 | **Mia Chen** | Supporting | Early 30s, slim, shoulder-length black hair, bright smile | mustard tee, dark jeans, white sneakers |
| 04 | **Benny Walsh** | Supporting (e.g. salesman / agent) | American, mid-30s, chubby, curly dirty-blond hair, glasses, big excited smile | maroon tee, grey jeans, black sneakers |
| 05 | **Frank Doyle** | Supporting (neighbour, shop owner, dad/grandad roles) | American, early 60s, short and stocky, round belly, almost bald with white fringe, ruddy round face, wide nose, pale-blue eyes, warm grin | dark-green sweatshirt, light-blue jeans, grey sneakers |
| 06 | **Harold Pickett** | Supporting (grandpa / old-timer roles) | American, early 70s, short and skinny, slightly hunched, balding wispy white hair, big bulbous nose, large ears, bushy white moustache, blue eyes, mischievous grin | light-blue short-sleeve shirt, brown belt, khaki trousers, white sneakers |
| 07 | **Cole Maddox** | Supporting (tough guy: boxer, rival, soldier, cop, bouncer) | American, early 30s, athletic V-shape, bleached-blond buzz cut, square cleft jaw, scar through left eyebrow, ice-blue eyes, cocky smirk | black tee, dark-grey jeans, white sneakers |

Prompts: the full prompts are in the chat log of session_01XfwPSmLbHQF2WV66wM8mt5. Common tail used for all:
"semi-realistic real-time game-engine cinematic look ... neutral symmetrical pose, arms slightly away from body, five separated fingers,
soft bright studio lighting, crisp specular highlights, subtle bloom, vibrant clean colours, sky-blue gradient background, vertical 9:16".

## Wardrobe (how clothes change)
Tripo makes body + clothes as ONE fused mesh, so clothes cannot be swapped on a model.
1. Colour/print changes (same garment shape): recolour the texture in Blender. Free.
2. New garment shape (suit, uniform, jacket...): ChatGPT edit of the character's image
   ("same man, same face, same pose, now wearing X"), face-match check, then one Tripo image_to_model.
   Each outfit is built once, rigged once, stored here as <NN>_<NAME>_<outfit>, reused forever.
3. Never cloth-simulate or fit separate clothes onto these meshes (clipping).

## Tripo model ids (HD v3.5 detailed, textured; GLBs in models/)
- Leo 01a28009-2b2d-78c2-82d0-6e4248812dac · Benny suit 01a28012-6f1f-727a-9917-32f868ef1ac0 · Benny base 01a28034-80df-71cd-a0a0-c54559b48cbd
- Adam 01a28034-8335-7d88-b5df-b255c0552ab3 · Mia 01a28034-5b7f-7bc9-9296-9e547bdb854e · Harold 01a28034-f654-7698-b4a5-9af6b94f09c3
- 07 (red-bearded big man) REJECTED by client: 'not creative'. Do not use.
- Frank 01a2804b-3eaa-7ac1-a29a-ab6faa579110 · Cole 01a2804a-f293-741a-8bc0-63359fc6f849
