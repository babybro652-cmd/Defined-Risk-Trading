"""Fri 12/18 IG 12:30 reel. CREAM palette. Chart printing + hook at frame 0. Usage: python3 make_ig.py -> review3.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))
s = walk(14, 1218, 0.0, 0.15); s = [(o * 0.8, h * 0.8, l * 0.8, c * 0.8) for o, h, l, c in s]
mid = (max(c[1] for c in s) + min(c[2] for c in s)) / 2
s = [(o - mid, h - mid, l - mid, c - mid) for o, h, l, c in s]
render("review3.mp4", [
    scene(P, 3.4, s, None, "3 questions for your ES week.", "Run every trade through them before the weekend.", start=4.0, hs=80),
    scene(P, 3.6, s, "QUESTION 1", "Was every stop 3.5 to 4 points from entry?", None, start=6.0),
    scene(P, 3.6, s, "QUESTION 2", "Did each trade wait for the setup to confirm?", None, start=8.0),
    scene(P, 3.4, s, "QUESTION 3", "Did any day go past your max loss?", None, start=10.0),
    scene(P, 3.6, s, "PASS ALL 3", "That was a good week.", "Whatever the P&L says.", start=12.0),
    scene(P, 3.0, s, None, "Define your risk. Wait for your setup.", None, start=13.5, hs=80)])
