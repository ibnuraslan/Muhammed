# EarringBuried v001: timing (60 fps, film frames)

RETIMED to the client VO (vo/EarringBuried_VO.mp3, 24.11 s) with retime_to_vo.py and vo/anchors.json (caption-chunk starts ->
spoken word starts from vo/EarringBuried_VO.words.json). The tables below are the ORIGINAL (pre-VO) timeline; the retimed
outline frames are in the last table. Originally timed to the competitor reel's caption on-times, using the client's
verbatim script. When the VO arrives: transcribe it, write `anchors.json` mapping each caption start below to the VO word time,
then run `blender/pipeline/retime_to_vo.py -- anchors.json VO.mp3 out.blend` and update the frame range in SETTINGS.md.
Everything is keyframe-driven (rig empties, object properties, camera, hair phase), so a retime moves it all;
there are no Scene Time / particle / Build-modifier clocks (fix_scene_time.py has nothing to fix).

Frame range after the VO retime: **1-1448 (24.11 s)**.

## Sentences
| # | Sentence | start s | end s | frames |
|---|---|---|---|---|
| 1 | The back of your earring can get buried inside your earlobe, | 0.00 | 3.25 | 1-196 |
| 2 | even though it's much wider than the hole. | 3.25 | 5.50 | 196-331 |
| 3 | You see, if you slide it too far up the post, | 5.50 | 8.25 | 331-496 |
| 4 | it pinches your earlobe between the back and the stud. | 8.25 | 11.00 | 496-661 |
| 5 | And over time, that pressure can break the skin, letting the back sink in. | 11.00 | 15.75 | 661-946 |
| 6 | As your earlobe swells, it can cover the two gold loops on the back. | 15.75 | 19.50 | 946-1171 |
| 7 | And when you take the stud out, the whole back can stay buried under your skin. | 19.50 | 23.55 | 1171-1414 |

## Caption chunks (burned in the preview only; fixed caption style)
| chunk | on s | frame |
|---|---|---|
| the back | 0.00 | 1 |
| of your earring | 0.50 | 31 |
| can get | 1.00 | 61 |
| buried inside | 1.50 | 91 |
| your earlobe | 2.25 | 136 |
| even though it's | 3.25 | 196 |
| much wider | 3.75 | 226 |
| than the hole | 4.25 | 256 |
| you see | 5.50 | 331 |
| if you | 6.00 | 361 |
| slide it | 6.25 | 376 |
| too far | 6.75 | 406 |
| up the post | 7.25 | 436 |
| it pinches | 8.25 | 496 |
| your earlobe | 8.75 | 526 |
| between the back | 9.25 | 556 |
| and the stud | 10.00 | 601 |
| and over time | 11.00 | 661 |
| that pressure | 12.00 | 721 |
| can break | 12.50 | 751 |
| the skin | 13.00 | 781 |
| letting the back | 14.00 | 841 |
| sink in | 14.50 | 871 |
| as your | 15.75 | 946 |
| earlobe swells | 16.00 | 961 |
| it can cover | 17.00 | 1021 |
| the two | 17.50 | 1051 |
| gold loops | 18.00 | 1081 |
| on the back | 18.50 | 1111 |
| and when you | 19.50 | 1171 |
| take the | 19.75 | 1186 |
| stud out | 20.00 | 1201 |
| the whole back | 21.00 | 1261 |
| can stay buried | 21.75 | 1306 |
| under your skin | 22.50 | 1351 |

## Picture beats
| s | frame | beat |
|---|---|---|
| 0.00 | 1 | S1 side profile: stud + back, back outlined on 'the back' |
| 0.62 | 38 | whip to the rear macro |
| 0.95 | 58 | S2 rear macro: back sinks into a crater, the skin irises over the loops (post tip left by 3.05 s) |
| 3.10 | 187 | whip under the lobe to the stud side (back hidden): state resets to 'loose' at 3.38 s |
| 3.40 | 205 | S3 peel opens on the cross-section: back outlined ('much wider'), hole outlined ('than the hole') |
| 4.85 | 292 | peel closes |
| 5.25 | 316 | S4 rear 3/4: the back slides up the post, then presses: ripple rings; post outlined on 'up the post' |
| 7.75 | 466 | S5 wide side: the lobe squeezed; earlobe outlined, then the back |
| 10.00 | 601 | S6 push to the stud, stud outlined |
| 11.00 | 661 | S7 peel opens: pressure, inflamed halo, skin breaks at 13.0 s (earlobe outlined on 'the skin') |
| 14.00 | 841 | S8 back outlined and sinks INTO the dermis (section) |
| 15.30 | 919 | peel closes |
| 15.75 | 946 | S9 rear macro: the lobe swells; earlobe outlined; loops outlined at 17.95 s and covered one after the other (L 17.45-18.35, R 17.95-18.85) |
| 19.40 | 1165 | pull-out to the side, peel opens |
| 20.00 | 1201 | S10 stud outlined and pulled out (20.0-21.0 s): the back stays |
| 21.00 | 1261 | the whole back outlined, buried in its pocket |
| 23.55 | 1414 | last frame: section framing matching frame 1 (loop) |

## Outline events (0.5-0.9 s, 3-frame pop, 8-frame fade, never two at once)
| object | on s | off s | frames |
|---|---|---|---|
| back | 0.12 | 0.80 | 8-49 |
| lobe | 2.25 | 2.95 | 136-178 |
| back | 3.80 | 4.25 | 229-256 |
| hole | 4.30 | 4.95 | 259-298 |
| post | 7.25 | 7.95 | 436-478 |
| lobe | 8.75 | 9.30 | 526-559 |
| back | 9.40 | 9.95 | 565-598 |
| stud | 10.00 | 10.75 | 601-646 |
| lobe | 13.00 | 13.65 | 781-820 |
| back | 14.05 | 14.75 | 844-886 |
| lobe | 16.00 | 16.60 | 961-997 |
| loops | 17.95 | 18.65 | 1078-1120 |
| stud | 20.00 | 20.75 | 1201-1246 |
| back | 21.00 | 21.80 | 1261-1309 |

## Outline events after the VO retime (film frames, 60 fps)
| object | word | start | end |
|---|---|---|---|
| back | | 6 (0.09 s) | 47 |
| lobe | | 144 (2.38 s) | 190 |
| back | | 240 (3.98 s) | 275 |
| hole | | 278 (4.61 s) | 314 |
| post | | 444 (7.38 s) | 482 |
| lobe | | 530 (8.82 s) | 579 |
| back | | 585 (9.73 s) | 617 |
| stud | | 620 (10.32 s) | 670 |
| lobe | | 807 (13.43 s) | 841 |
| back | | 862 (14.36 s) | 907 |
| lobe | | 980 (16.32 s) | 1020 |
| loops | | 1106 (18.42 s) | 1151 |
| stud | | 1239 (20.63 s) | 1278 |
| back | | 1291 (21.50 s) | 1337 |
