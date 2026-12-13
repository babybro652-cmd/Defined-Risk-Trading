"""Sun 12/13 daily reel. PLUM palette (week of 12/7). Chart printing + hook at frame 0.
Usage: python3 make_cards.py -> rules.mp4 (FB 5 PM)"""
exec(open("_base.py").read())
P = dict(bg_top=(44, 26, 62), bg_bot=(20, 12, 32), grid=(70, 50, 92), text=(250, 246, 252), muted=(196, 182, 212),
         accent=(110, 196, 255), up=(120, 222, 172), down=(255, 118, 140), panel=(24, 14, 38, 215))
s = walk(14, 1213, 0.0, 0.0)
s = [(o * 0.6, h * 0.6, l * 0.6, c * 0.6) for o, h, l, c in s]
render("rules.mp4", [
    scene(P, 3.4, s, None, "New ES week. Same 5 rules.", "ES reopens Sunday 6:00 PM ET", start=4.0, hs=88),
    scene(P, 3.2, s, "RULE 1", "Primarily the New York session.", "Always looking for my setup", start=5.5),
    scene(P, 3.2, s, "RULE 2", "No early entry.", "In only after the setup confirms", start=7.0),
    scene(P, 3.4, s, "RULE 3", "Hard stop 3.5 to 4 points.", "Measured from entry, every trade", start=8.5),
    scene(P, 3.2, s, "RULE 4", "1 or 2 good trades.", start=10.0),
    scene(P, 3.2, s, "RULE 5", "Max $1,000 of risk in a day.", start=11.5),
    scene(P, 3.2, s, None, "Define your risk. Wait for your setup.", start=13.0, hs=80)])
