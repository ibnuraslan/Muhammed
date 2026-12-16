# C24 SurpriseExecution v101: beat table (no VO yet)

Timing rule (HQ v2 brief): 2.5 words per second of narration + 0.5 s per sentence break. 60 fps, frame = round(t × 60) + 1.
Film length 68.0 s = frames 1–4080 (66.5 s narration + 1.5 s logo tail). Retime later with `blender/pipeline/retime_to_vo.py`
using these sentence anchors (start frames) once the client's VO arrives.

| # | Sentence | Words | Start s | End s | Start f | End f |
|---|---|---|---|---|---|---|
| 1 | The judge told him he would be executed sometime the following week, but there was one condition. | 17 | 0.0 | 6.8 | 1 | 409 |
| 2 | The day had to be a complete surprise. | 8 | 7.3 | 10.5 | 439 | 631 |
| 3 | So the prisoner started thinking. | 5 | 11.0 | 13.0 | 661 | 781 |
| 4 | If he survived until Thursday night, then Friday would be the only day left, which meant he would know the execution was coming. | 23 | 13.5 | 22.7 | 811 | 1363 |
| 5 | So Friday couldn't be the day. | 6 | 23.2 | 25.6 | 1393 | 1537 |
| 6 | But once Friday was impossible, surviving until Wednesday night would mean Thursday was the only option. | 16 | 26.1 | 32.5 | 1567 | 1951 |
| 7 | That meant Thursday was impossible too. | 6 | 33.0 | 35.4 | 1981 | 2125 |
| 8 | Using the same logic, he worked backward through the entire week until there were no possible days left. | 18 | 35.9 | 43.1 | 2155 | 2587 |
| 9 | He became completely convinced that the execution couldn't happen. | 9 | 43.6 | 47.2 | 2617 | 2833 |
| 10 | Then on Wednesday morning, guards suddenly entered his cell and took him away. | 13 | 47.7 | 52.9 | 2863 | 3175 |
| 11 | He was genuinely shocked. | 4 | 53.4 | 55.0 | 3205 | 3301 |
| 12 | And that was exactly why the judge's condition still worked. | 10 | 55.5 | 59.5 | 3331 | 3571 |
| 13 | By proving to himself that the execution was impossible... he had made it surprising again. | 15 | 60.0 | 66.5 | 3601 | 3991 |
| – | Logo tail | – | 66.5 | 68.0 | 3991 | 4080 |

## Key picture events (seconds)
| t | Event |
|---|---|
| 0.40 | Gavel strikes the block (camera shake) |
| 0.8–1.3 | Whip pan to Leo at the dock rail |
| 3.6–4.6 | MON–FRI cards pop in above the bench |
| 5.8 | Judge taps the gavel ("one condition") |
| 9.6–10.5 | Cards flicker, WED longest ("surprise") |
| 10.8–11.6 | Cards fly to the cell wall; camera whip-follows across the sky gradient |
| 10.95 | Leo moved to the cell bunk (off camera, during the whip) |
| 14.4–15.0 | Window to night blue, THU dims (Thursday night survived) |
| 17.0 | FRI glows amber |
| 20.5–21.6 | Leo stands up |
| 23.3–24.5 | FRI burns away |
| 26.2–28.5 | Leo walks toward the cards |
| 30.4 / 33.2 | THU glows / burns; Leo nods 33.6 |
| 37.0 / 39.0 / 40.6 | WED / TUE / MON burn (cascade) |
| 42.0–43.6 | Leo walks back to the bunk |
| 43.6–45.6 | Sits, lies back (content) |
| 47.7–48.4 | Window turns to warm dawn |
| 49.0 | Benny bangs the barred door open; Leo jolts upright 49.35 |
| 49.3–50.9 | Benny walks in; Leo swings to the bunk edge |
| 51.2 | Benny's right hand takes Leo's left upper arm |
| 51.3–51.9 | Leo stands; 52.0–54.0 they walk out through the door |
| 53.4 | Leo looks back over his shoulder at the empty wall |
| 55.8–58.0 | WED card re-forms |
| 59.2 | Red SURPRISE stamp slams onto WED |
| 66.5–68.0 | DA KRAS FILMS logo on the wall |
