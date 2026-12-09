"""Wed 12/9 daily reels. PLUM palette (week of 12/7). Chart printing + hook at frame 0.
Usage: python3 make_cards.py -> wait.mp4 (IG 12:30 PM), before10.mp4 (FB 5 PM)"""
exec(open("_base.py").read())
P = dict(bg_top=(44, 26, 62), bg_bot=(20, 12, 32), grid=(70, 50, 92), text=(250, 246, 252), muted=(196, 182, 212),
         accent=(110, 196, 255), up=(120, 222, 172), down=(255, 118, 140), panel=(24, 14, 38, 215))
T = lambda P: P["accent"]

s1 = walk(14, 1209, 0.0, 0.08)
render("wait.mp4", [
    scene(P, 3.4, s1, None, "ES traders: clicking before your setup confirms is guessing.", start=4.0, hs=78),
    scene(P, 3.4, s1, "THE PULL", "Price looks ready.", "The candle is still printing.", start=6.0),
    scene(P, 3.4, s1, "THE RULE", "Wait for the setup to confirm.", "No early entry.", start=8.5),
    scene(P, 3.4, s1, "THE STOP", "Hard stop 3.5 to 4 points from entry.", "Same distance, every trade.", start=11.0),
    scene(P, 3.2, s1, None, "Define your risk. Wait for your setup.", start=13.0, hs=80)])

s2 = walk(14, 912, 0.0, 0.0)
s2 = [(o * 0.6, h * 0.6, l * 0.6, c * 0.6) for o, h, l, c in s2]
render("before10.mp4", [
    scene(P, 3.6, s2, None, "Before 10 AM ET, 90% of the time I'm watching.", start=4.0, hs=80),
    scene(P, 3.4, s2, "BEFORE 10", "If my setup shows, I take a small trade.", start=6.0),
    scene(P, 3.4, s2, "MISSED IT", "If the move happens before 10, I let it go.", start=8.5),
    scene(P, 3.4, s2, "NEXT", "Then I wait for the next setup.", "No chasing a move I didn't plan.", start=11.0),
    scene(P, 3.2, s2, None, "Define your risk. Wait for your setup.", start=13.0, hs=80)])
