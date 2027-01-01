"""Thu 12/31 FB lifestyle reel: nobody sees the work (night review), New Year's Eve, harbor palette.
Usage: python3 make_reel.py"""
exec(open(__file__.replace("make_reel.py", "_base.py")).read())
HARBOR = dict(bg_top=(16, 38, 46), bg_bot=(8, 18, 24), grid=(40, 70, 78), text=(240, 244, 238), muted=(170, 196, 194),
              accent=(240, 196, 110), up=(120, 208, 178), down=(232, 118, 104), panel=(10, 26, 32, 215))
P = HARBOR; s = walk(13, 1231, 0.0, 0.03); s2 = walk(11, 1232, 0.0, 0.05)
fb = [scene(P, 4.4, s, None, "New Year's Eve. The part of trading nobody sees.", start=5.0, hs=70),
      scene(P, 4.6, s, "AFTER THE SHIFT", "Son asleep. House quiet.", "I go back over every entry.", start=6.0),
      scene(P, 5.0, s, "3 QUESTIONS", "Did I wait for my setup?", "Stop 3.5 to 4 pts from entry? Day under $1,000 of risk?", start=7.5),
      scene(P, 4.6, s2, "THIS WEEK", "One day I got greedy.", "That's the day I studied the longest.", start=6.0),
      scene(P, 4.4, s2, None, "No long list of resolutions. Keep the habit.", start=7.0, hs=72),
      scene(P, 4.0, s2, None, "Define your risk. Wait for your setup.", start=8.5, hs=76)]
render("nightwork.mp4", fb)
