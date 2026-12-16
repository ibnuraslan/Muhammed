# C31 MimePolice v101: timing (synced to the client VO `blender/briefs/batch3/vo/C31_VO.mp3`, 44.43 s)

Built at 2.5 words/s (f1-3240), then retimed onto the VO with `blender/pipeline/retime_to_vo.py` + `scripts/retime_markers.py`
using `MimePolice_v101.retime_anchors.json` (old sentence-start frame -> 1 + round(VO second x 60)). Film: **f1-2796** (46.6 s: VO + 2.3 s bow/logo tail).

## Sentence starts in the VO
| # | VO s | Film frame |
|---|---|---|
| 1 | 0.00 | 1 |
| 2 | 6.22 | 374 |
| 3 | 11.54 | 693 |
| 4 | 15.30 | 919 |
| 5 | 18.20 | 1093 |
| 6 | 19.92 | 1196 |
| 7 | 26.02 | 1562 |
| 8 | 33.58 | 2016 |
| 9 | 39.60 | 2377 |

## Shots (camera markers after the retime)
| Shot | Start frame |
|---|---|
| S01 | 1 |
| S02 | 185 |
| S03 | 374 |
| S03b | 550 |
| S04 | 665 |
| S05 | 901 |
| S06 | 1196 |
| S07 | 1562 |
| S08 | 1777 |
| S09 | 2016 |
| S09b | 2154 |
| S10 | 2377 |
| S11 | 2659 |

## Pre-retime build timing (for reference)
Rule: 2.5 words/s + 0.5 s per sentence break, 60 fps, frame = round(t*60)+1. Film f1-3240 (54.0 s).
Retime to the client VO later with `blender/pipeline/retime_to_vo.py` using `MimePolice_v101.anchors.json` (sentence starts).

## Sentences
| # | Start s | End s | Frames | Text |
|---|---|---|---|---|
| 1 | 0.0 | 8.0 | 1-481 | Drivers in the city had learned that if they handed a traffic officer some money, they could often avoid punishment. |
| 2 | 8.5 | 13.7 | 511-823 | The corruption became so widespread that the mayor decided normal enforcement wasn't working. |
| 3 | 14.2 | 17.4 | 853-1045 | So he fired almost 2,000 traffic officers. |
| 4 | 17.9 | 20.3 | 1075-1219 | Then he tried something completely different. |
| 5 | 20.8 | 22.0 | 1249-1321 | He hired mimes. |
| 6 | 22.5 | 29.7 | 1351-1783 | Instead of giving tickets, the performers would stand in the street and publicly imitate dangerous drivers and jaywalkers. |
| 7 | 30.2 | 39.0 | 1813-2341 | If someone behaved badly, the mime would exaggerate the exact thing they had done and embarrass them in front of everyone nearby. |
| 8 | 39.5 | 45.5 | 2371-2731 | The mayor also gave residents thumbs-down signs so ordinary people could shame reckless drivers themselves. |
| 9 | 46.0 | 51.7 | 2761-3103 | And after the campaign began... traffic deaths reportedly dropped by more than half. |

## Shots (hard cuts; camera per shot bound by timeline markers)
| Shot | Frames | Action |
|---|---|---|
| S01 | 1-252 | Bribe at the car window: note passes from Harold's hand to the cop's hand |
| S02 | 253-510 | Crane up: cop pockets it, waves the red car on |
| S03 | 511-699 | High wide: three more bribes, gold glints |
| S03b | 700-822 | Mayor on the balcony from behind, shakes his head |
| S04 | 823-1056 | Officers toss their caps; caps rain down |
| S05 | 1057-1350 | DA KRAS FILMS banner unrolls; mimes leap in, ta-da |
| S06 | 1351-1812 | Invisible ticket torn up; Mia stops the taxi with an invisible wall; Adam directs traffic |
| S07 | 1813-2076 | Jaywalker Benny on his phone; Adam copies him at double size, freezes on one leg |
| S08 | 2077-2370 | Bystanders point and laugh; Benny hangs his head and walks back |
| S09 | 2371-2519 | Mayor flings thumbs-down cards from the balcony |
| S09b | 2520-2760 | Red car speeds, residents raise thumbs-down paddles, it brakes |
| S10 | 2761-3102 | Chart: traffic deaths bar drops to 45%; calm traffic, mimes direct it |
| S11 | 3103-3240 | Mimes bow; Mia tips an invisible hat |

## SFX list for the final mix (visible sources only)
paper slide f30, note grip f150; car pull-away f330; glint ticks f560/600/640; cap toss whoosh f905, cap landings f930-1040;
banner flap f1080; leap whooshes f1240/1248, landings f1290/1298; taxi creep f1500, brake f1560; glove swishes S06/S10;
shoe steps S07; crowd laugh (visible crowd) f2110-2260; card flutter f2428-2520; engine roar f2540, brake screech f2628.

