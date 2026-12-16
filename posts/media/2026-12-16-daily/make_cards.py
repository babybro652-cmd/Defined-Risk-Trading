"""Wed 12/16 daily reels. CREAM palette (new, week of 12/14): warm cream chart, deep teal text, burnt-orange accent.
Chart printing + hook at frame 0. Usage: python3 make_cards.py -> timeline.mp4 (IG 12:30), lunch.mp4 (FB 5 PM)"""
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))
s = walk(14, 1216, 0.0, 0.15); s = [(o * 0.6, h * 0.6, l * 0.6, c * 0.6) for o, h, l, c in s]
render("timeline.mp4", [
    scene(P, 3.4, s, "MY TRADING TIMELINE", "8 months learning everything.", start=4.0, hs=84),
    scene(P, 3.0, s, "THEN", "6 months practicing all of it.", start=5.5),
    scene(P, 3.4, s, "THEN", "1 month realizing most of it was a waste of time.", start=7.0),
    scene(P, 3.4, s, "THEN", "3 months dumbing it down.", "Building one strategy", start=8.5),
    scene(P, 3.2, s, "THEN", "2 months paper trading.", "Locking it in", start=10.0),
    scene(P, 3.6, s, "NOW", "Every day is still practice.", "Control the emotions. Stick to the strategy.", start=11.5)])
s2 = walk(14, 1617, 0.0, -0.05); s2 = [(o * 0.6, h * 0.6, l * 0.6, c * 0.6) for o, h, l, c in s2]
render("lunch.mp4", [
    scene(P, 3.4, s2, "FULL-TIME JOB + ES", "6:00 AM to 4:30 PM at a distribution center.", start=4.0, hs=78),
    scene(P, 3.2, s2, "LUNCH, ABOUT 10 AM ET", "Some days I trade it.", "Only if my setup shows", start=5.5),
    scene(P, 3.2, s2, "BREAK ENDS", "The phone goes away.", "No phones on the floor", start=7.0),
    scene(P, 3.0, s2, None, "A hard stop on screen time.", start=8.5, hs=84),
    scene(P, 3.2, s2, "AT NIGHT", "I review the chart.", "After my son's bedtime", start=10.0),
    scene(P, 3.2, s2, None, "Define your risk. Wait for your setup.", start=11.5, hs=80)])
