"""Sat 12/19 IG 12:30 (ticks.mp4) and FB 5 PM (checks.mp4) reels. CREAM palette. Chart printing + hook at frame 0."""
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))
def norm(s):
    s = [(o * 0.8, h * 0.8, l * 0.8, c * 0.8) for o, h, l, c in s]; mid = (max(c[1] for c in s) + min(c[2] for c in s)) / 2
    return [(o - mid, h - mid, l - mid, c - mid) for o, h, l, c in s]
a = norm(walk(14, 1219, 0.0, -0.1)); b = norm(walk(14, 1912, 0.0, 0.12))
render("ticks.mp4", [
    scene(P, 3.4, a, None, "ES traders: a 4 point stop is 16 ticks.", "Learn the count once.", start=4.0, hs=80),
    scene(P, 3.4, a, "1 TICK", "0.25 points = $12.50 on 1 ES.", None, start=6.0),
    scene(P, 3.4, a, "4 TICKS", "1 point = $50 on 1 ES.", None, start=8.0),
    scene(P, 3.6, a, "16 TICKS", "4 points = $200 per contract.", "Same 16 ticks on MES: $20.", start=10.0),
    scene(P, 3.4, a, "MY STOP", "3.5 to 4 points from entry.", "14 to 16 ticks. No math mid-trade.", start=12.0),
    scene(P, 3.0, a, None, "Define your risk. Wait for your setup.", None, start=13.5, hs=80)])
render("checks.mp4", [
    scene(P, 3.4, b, None, "5 checks. About 10 seconds. Before every ES trade.", None, start=4.0, hs=78),
    scene(P, 3.0, b, "CHECK 1", "Has my setup confirmed?", None, start=5.5),
    scene(P, 3.0, b, "CHECK 2", "Is the stop 3.5 to 4 points from entry?", None, start=7.0),
    scene(P, 3.2, b, "CHECK 3", "Before 10 AM ET? Then it's a small trade.", None, start=8.5),
    scene(P, 3.0, b, "CHECK 4", "1 or 2 good trades already? Usually done.", None, start=10.0),
    scene(P, 3.2, b, "CHECK 5", "Does a full stop keep today under $1,000?", None, start=11.5),
    scene(P, 3.0, b, "ONE WRONG ANSWER", "No click.", None, start=13.0),
    scene(P, 3.0, b, None, "Define your risk. Wait for your setup.", None, start=14, hs=80)])
