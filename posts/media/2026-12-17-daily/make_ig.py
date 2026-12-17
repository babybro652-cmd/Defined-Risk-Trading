"""Thu 12/17 IG 12:30 reel: stop math in dollars. CREAM palette. Chart printing + hook at frame 0.
Usage: python3 make_ig.py -> stopmath.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))
s = walk(14, 1712, 0.0, 0.1); s = [(o * 0.6, h * 0.6, l * 0.6, c * 0.6) for o, h, l, c in s]
render("stopmath.mp4", [
    scene(P, 3.4, s, "ES TRADERS", "Work out the stop in dollars before you click.", start=4.0, hs=78),
    scene(P, 3.2, s, "1 ES CONTRACT", "4 point stop = $200 of risk.", "$50 a point", start=5.5),
    scene(P, 3.2, s, "2 ES CONTRACTS", "4 point stop = $400 of risk.", start=7.0),
    scene(P, 3.4, s, "MY RULES", "Stop 3.5 to 4 points from entry.", "Max $1,000 of risk in a day", start=8.5),
    scene(P, 3.6, s, "ON 2 ES", "2 full stops = $800.", "A third would be $1,200, over the cap", start=10.0),
    scene(P, 3.2, s, None, "Define your risk. Wait for your setup.", start=11.5, hs=80)])
