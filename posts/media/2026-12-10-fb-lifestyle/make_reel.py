"""Thu 12/10 FB lifestyle reel: building something my son will inherit (ember palette).
Usage: python3 make_reel.py"""
exec(open(__file__.replace("make_reel.py", "_base.py")).read())
EMBER = dict(bg_top=(40, 24, 16), bg_bot=(14, 8, 6), grid=(78, 52, 38), text=(248, 238, 226), muted=(214, 184, 160),
             accent=(242, 164, 92), up=(120, 200, 150), down=(226, 104, 92), panel=(30, 18, 12, 215))
P = EMBER; s = walk(13, 1210, 0.0, 0.03)
fb = [scene(P, 4.4, s, None, "Everything I'm building, I'm building with my son in mind.", start=5.0, hs=70),
      scene(P, 4.6, s, "THE DAY", "A full-time shift first.", "ES trading fits around it.", start=6.0),
      scene(P, 4.6, s, "THE RULES", "Hard stop 3.5 to 4 points from entry.", "1 or 2 good trades.", start=7.5),
      scene(P, 4.6, s, "THE WHY", "Not exciting.", "It keeps me in the game.", start=9.0),
      scene(P, 4.4, walk(11, 1211, 0.0, 0.04), None, "A planned loss is a lesson I can explain to him.", start=6.0, hs=70),
      scene(P, 4.0, walk(11, 1211, 0.0, 0.04), None, "Define your risk. Wait for your setup.", start=8.0, hs=76)]
render("inherit.mp4", fb)
