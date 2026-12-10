"""Thu 12/10 daily reels. PLUM palette (week of 12/7). Chart printing + hook at frame 0.
Usage: python3 make_cards.py -> ticks.mp4 (TikTok 7 AM), checks.mp4 (IG 12:30 PM)"""
exec(open("_base.py").read())
P = dict(bg_top=(44, 26, 62), bg_bot=(20, 12, 32), grid=(70, 50, 92), text=(250, 246, 252), muted=(196, 182, 212),
         accent=(110, 196, 255), up=(120, 222, 172), down=(255, 118, 140), panel=(24, 14, 38, 215))

s1 = walk(14, 1210, 0.0, 0.05)
render("ticks.mp4", [
    scene(P, 3.4, s1, None, "16 ticks = $200.", "A 4 point stop on 1 ES contract.", start=4.0, hs=96),
    scene(P, 3.2, s1, "1 TICK", "0.25 points = $12.50", start=6.0),
    scene(P, 3.2, s1, "1 POINT", "4 ticks = $50", start=8.0),
    scene(P, 3.4, s1, "4 POINTS", "16 ticks = $200", "per contract", start=10.0),
    scene(P, 3.4, s1, "3.5 POINTS", "14 ticks = $175", "per contract", start=12.0),
    scene(P, 3.2, s1, None, "Know the number before you click.", start=13.5, hs=80)])

s2 = walk(14, 1012, 0.0, 0.0)
s2 = [(o * 0.7, h * 0.7, l * 0.7, c * 0.7) for o, h, l, c in s2]
render("checks.mp4", [
    scene(P, 3.4, s2, None, "3 checks before I click on ES.", start=4.0, hs=84),
    scene(P, 3.4, s2, "CHECK 1", "Did the setup confirm?", "No early entry.", start=6.0),
    scene(P, 3.4, s2, "CHECK 2", "Is the stop 3.5 to 4 points from entry?", "Fixed distance, every trade.", start=8.5),
    scene(P, 3.4, s2, "CHECK 3", "How much risk is left today?", "Max $1,000 for the day.", start=11.0),
    scene(P, 3.2, s2, None, "Define your risk. Wait for your setup.", start=13.0, hs=80)])
