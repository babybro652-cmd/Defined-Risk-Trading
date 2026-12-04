"""Thu 12/3 FB lifestyle reel: most people spend their nights on a show (midnight palette).
Usage: python3 make_reel.py"""
exec(open(__file__.replace("make_reel.py", "_base.py")).read())
MIDNIGHT = dict(bg_top=(18, 24, 48), bg_bot=(8, 10, 22), grid=(44, 54, 88), text=(236, 240, 250), muted=(170, 182, 214),
                accent=(140, 170, 255), up=(110, 206, 176), down=(232, 108, 120), panel=(14, 18, 38, 215))
P = MIDNIGHT; s = walk(13, 1203, 0.0, 0.02)
fb = [scene(P, 4.4, s, None, "My son's asleep. The chart comes back up.", start=5.0, hs=74),
      scene(P, 4.6, s, "THE DAY", "A full shift first.", "6:00 AM to 4:30 PM.", start=6.0),
      scene(P, 4.6, s, "THE NIGHT", "Every trade from today.", "Winners and losers both.", start=7.5),
      scene(P, 4.6, s, "THE QUESTIONS", "Did I wait for my setup?", "Was my stop 3.5 to 4 points from entry?", start=9.0),
      scene(P, 4.4, walk(11, 1204, 0.0, 0.04), None, "Nobody grades the night review but me.", start=6.0, hs=72),
      scene(P, 4.0, walk(11, 1204, 0.0, 0.04), None, "Define your risk. Wait for your setup.", start=8.0, hs=76)]
render("nights.mp4", fb)
