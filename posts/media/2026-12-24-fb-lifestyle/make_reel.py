"""Thu 12/24 FB lifestyle reel: I still have a W-2 and that's fine, dusk palette.
Usage: python3 make_reel.py"""
exec(open(__file__.replace("make_reel.py", "_base.py")).read())
DUSK = dict(bg_top=(44, 28, 40), bg_bot=(18, 12, 20), grid=(74, 52, 68), text=(246, 236, 228), muted=(206, 182, 176),
            accent=(232, 160, 96), up=(150, 200, 170), down=(226, 112, 104), panel=(26, 16, 24, 215))
P = DUSK; s = walk(13, 1224, 0.0, 0.03); s2 = walk(11, 1225, 0.0, 0.05)
fb = [scene(P, 4.4, s, None, "I still clock in 5 days a week. I'm good with that.", start=5.0, hs=70),
      scene(P, 4.6, s, "THE JOB", "A steady paycheck.", "No single trade has to carry my bills.", start=6.0),
      scene(P, 4.6, s, "LUNCH BREAK", "Sometimes a look at the chart.", "Break ends, phone goes away.", start=7.5),
      scene(P, 4.6, s, "AFTER MY SON'S BEDTIME", "Review the day.", "Get ready for the next one.", start=9.0),
      scene(P, 4.4, s2, None, "Hard stop 3.5 to 4 points. Keep showing up.", start=6.0, hs=76),
      scene(P, 4.0, s2, None, "Define your risk. Wait for your setup.", start=8.0, hs=76)]
render("w2.mp4", fb)
