"""Sat 12/12 daily reel. PLUM palette (week of 12/7). Chart printing + hook at frame 0.
Usage: python3 make_cards.py -> fridayline.mp4 (TikTok 7 AM)"""
exec(open("_base.py").read())
P = dict(bg_top=(44, 26, 62), bg_bot=(20, 12, 32), grid=(70, 50, 92), text=(250, 246, 252), muted=(196, 182, 212),
         accent=(110, 196, 255), up=(120, 222, 172), down=(255, 118, 140), panel=(24, 14, 38, 215))

s = walk(14, 1212, 0.0, 0.02)
s = [(o * 0.7, h * 0.7, l * 0.7, c * 0.7) for o, h, l, c in s]
last = s[-1][3]
L = (last, "FRIDAY LAST PRICE")
render("fridayline.mp4", [
    scene(P, 3.4, s, None, "1 line to mark before Sunday's ES open.", "Takes about 1 minute", start=4.0, hs=84),
    scene(P, 3.4, s, "STEP 1", "Find where ES last traded Friday.", "Trading stops Friday 5:00 PM ET", start=14.0),
    scene(P, 3.2, s, "STEP 2", "Draw a line at that price.", line=L, start=14.0),
    scene(P, 3.4, s, "SUNDAY 6:00 PM ET", "ES reopens. Asia trades first.", line=L, start=14.0),
    scene(P, 3.4, s, "THEN WATCH", "Does it open above, below, or right on the line?", line=L, start=14.0),
    scene(P, 3.2, s, None, "Know where Friday left off before Sunday starts.", line=L, start=14.0, hs=80)])
