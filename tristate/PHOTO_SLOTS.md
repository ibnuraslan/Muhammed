# Tri-State: person-card photo slots (REAL photos only)

Every person card is a post overlay (`tristate/graphics/ov.py`, template `person`). The 3D never stands in for a
photo and no AI image of a real person is ever used. I could not source licensed real photos from this environment,
so every slot below renders as an **empty, hatched box labelled "PHOTO NEEDED"** until the hub/user supplies one.
Drop the file at `tristate/graphics/photos/<slot>.jpg` and set `photo=` in the shot's overlay.

| Slot | Shot | Person | Card text | Notes |
|---|---|---|---|---|
| gerald_cook | P1-13 | Gerald Cook | GERALD COOK · PROPANE DELIVERYMAN | Source: GPB / Shaun Raviv interview, if a licensable still exists |
| rusty_cash | P2-05 | Rusty Cash | RUSTY CASH · SON | AP Feb 2002 |
| norma_hutton | P2-07 | Norma Hutton | NORMA HUTTON · MOTHER OF RUSTY CASH | Victim: family-released photo only, or leave empty |
| rondal_akers_iii | P3-02 | Rondal Douglas Akers III | DIED NOV 2001, AGE 34 | Victim: family-released photo only, or leave empty |
| akers_parents | P3-09 | Rondal & Lucinda Akers | PARENTS | Court/press photo if licensable |
| ray_brent_marsh | P3-14 | Ray Brent Marsh | OPERATOR, AGE 28 | Booking photo (public record) is the usual source |
| hugh_berryman | P6-02 | Dr Hugh Berryman | FORENSIC ANTHROPOLOGIST | University/press photo if licensable |

Place cards (`place`) are text-only by default (no photo box), so they need nothing.
