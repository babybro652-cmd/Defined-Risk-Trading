"""Fri 12/11 daily reels. PLUM palette (week of 12/7). Chart printing + hook at frame 0.
Usage: python3 make_cards.py -> sessions.mp4 (TikTok 7 AM), notrade.mp4 (IG 12:30 PM)"""
exec(open("_base.py").read())
P = dict(bg_top=(44, 26, 62), bg_bot=(20, 12, 32), grid=(70, 50, 92), text=(250, 246, 252), muted=(196, 182, 212),
         accent=(110, 196, 255), up=(120, 222, 172), down=(255, 118, 140), panel=(24, 14, 38, 215))

s1 = walk(14, 1211, 0.0, 0.03)
render("sessions.mp4", [
    scene(P, 3.4, s1, None, "1 ES trading day. 3 sessions.", "Approximate times, ET", start=4.0, hs=88),
    scene(P, 3.2, s1, "ASIA", "6:00 PM to 3:00 AM", start=6.0),
    scene(P, 3.2, s1, "LONDON", "3:00 AM to 9:30 AM", start=8.0),
    scene(P, 3.4, s1, "NEW YORK", "9:30 AM to 4:00 PM", "Regular trading hours", start=10.0),
    scene(P, 3.2, s1, "DAILY BREAK", "5:00 PM to 6:00 PM", start=12.0),
    scene(P, 3.2, s1, None, "Know which session you're trading.", start=13.5, hs=80)])

s2 = walk(14, 1112, 0.0, 0.0)
s2 = [(o * 0.6, h * 0.6, l * 0.6, c * 0.6) for o, h, l, c in s2]
render("notrade.mp4", [
    scene(P, 3.4, s2, None, "0 trades on ES can be a good day.", start=4.0, hs=84),
    scene(P, 3.4, s2, "THE RULE", "Wait for the setup to confirm.", "No early entry.", start=6.0),
    scene(P, 3.4, s2, "NO SETUP", "No trade.", "Nothing forced.", start=8.5),
    scene(P, 3.6, s2, "A FORCED TRADE", "Still risks 3.5 to 4 points.", "And it counts against the $1,000 daily cap.", start=11.0),
    scene(P, 3.2, s2, None, "Define your risk. Wait for your setup.", start=13.0, hs=80)])
