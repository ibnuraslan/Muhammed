# C20 self-QC, round 2 (estimate timeline, SFX bed, no VO)

Watched on all pages, and every round-1 fault was re-checked.

## Fixed
- The arrest is filmed from the front-left, with no guard in the lens.
- The guards let go and walk beside him on the lead-away (no hands in his back).
- The footprint glows and reads: f1150–1440, and the boot lands in it at f1700–1720.
- The hourglass rises out of the snow.
- The camera follows him in for the return (no empty frames).
- No crotch-height frame.
- Swim: the recovery arm path is wider, the cap is yellow, the line runs under the water, and the camera keeps the planet's up.
- The Caspian water swaps to a matching globe patch from orbit.
- The globe sits on a saturated blue sky. The ocean has no hard glint.
- The camera arcs round him in Europe.

## Automated checks
`limb_check`, every 4th frame:
- **WalkA and WalkB:** "arm inside own torso" hits are 2-point hits at the shoulder, the known false positive.
- **Guard1, f945–1045:** the near arm crosses his own chest to reach the walker's shoulder. In the full-res crop (`hands_grab_f990_swim_f2150_fullres.jpg`) it reads as a grab with no sinking.
- **WalkS:** hits on the stroke (the arm under the rolling body) and ARMBACK at the exit (the hand by the hip). These are natural for a front crawl.
- **PROPHEAD Goggle.L/R:** an intended contact (goggles on the face).

`clip_scan` was not completed (the worker restarted during it). It is re-run on the VO build.

## Final round-2 preview (this push)
- The sky ramp is now saturated blue, with no grey void behind the globe.
- On the pull-back out of the Caspian, the boat, the swimmer and the sea patch are hidden once the camera is about 9 m up, so no giant boat sits on dry land. f2551–2701 were re-rendered from the exact build and spliced in.

## Known minor issues
- **f2586:** the swimmer, the boat and the sea patch switch to the globe patch in one frame during the fast pull-back. It is small in frame and motion-blurred, but it is a visible swap.
- **f606–611:** foliage passes near the lens with motion blur as the camera leaves the jungle (about 0.1 s).
- **f1451 and f1501–1546:** the barrier post sits at the frame edge.
- **f2891–2896:** the route line makes a Z where it enters the Europe site.
- **f1200–1440:** a slow orbit on the hourglass and print during the time-lapse. The shadows race and the snow comes and goes, but it is the calmest stretch of the film.
