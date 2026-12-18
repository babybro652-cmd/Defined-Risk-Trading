"""Thu 12/17 FB lifestyle reel: what separates where I'm going (discipline and consistency), moss palette.
Usage: python3 make_reel.py"""
exec(open(__file__.replace("make_reel.py", "_base.py")).read())
MOSS = dict(bg_top=(20, 36, 28), bg_bot=(8, 16, 12), grid=(44, 70, 56), text=(238, 244, 232), muted=(178, 200, 176),
            accent=(214, 190, 110), up=(132, 204, 150), down=(222, 110, 96), panel=(12, 24, 18, 215))
P = MOSS; s = walk(13, 1217, 0.0, 0.03); s2 = walk(11, 1218, 0.0, 0.05)
fb = [scene(P, 4.4, s, None, "14 months learning and practicing. Most of it was wasted time.", start=5.0, hs=70),
      scene(P, 4.6, s, "THEN", "3 months down to one strategy.", "2 months on paper to lock it in.", start=6.0),
      scene(P, 4.6, s, "EVERY DAY", "Wait for my setup to confirm.", "Hard stop 3.5 to 4 points from entry.", start=7.5),
      scene(P, 4.6, s, "THE HARD PART", "Showing up for it every day.", "Reviewing it at night after my son's bedtime.", start=9.0),
      scene(P, 4.4, s2, None, "Every day is still practice.", start=6.0, hs=76),
      scene(P, 4.0, s2, None, "Define your risk. Wait for your setup.", start=8.0, hs=76)]
render("consistency.mp4", fb)
