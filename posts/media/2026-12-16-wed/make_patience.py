"""Wed 12/16 TikTok commentary: patience. CREAM palette (week of 12/14). Chart printing + hook at frame 0.
Usage: python3 make_patience.py -> patience.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))
s = walk(14, 1612, 0.0, 0.02); s = [(o * 0.6, h * 0.6, l * 0.6, c * 0.6) for o, h, l, c in s]
render("patience.mp4", [
    scene(P, 3.4, s, "PATIENCE ON ES", "1-2 good trades. Then I'm done.", start=4.0, hs=84),
    scene(P, 3.2, s, "NO SETUP", "No trade.", "Waiting is part of the plan", start=5.5),
    scene(P, 3.2, s, "WAIT FOR IT", "My setup has to confirm first.", "No early entries", start=7.0),
    scene(P, 3.2, s, "WHEN IT SHOWS", "Hard stop 3.5-4 pts from entry.", start=8.5),
    scene(P, 3.2, s, "AFTER 1-2 GOOD ONES", "I'm done for the day.", start=10.0),
    scene(P, 3.2, s, None, "Define your risk. Wait for your setup.", start=11.5, hs=80)])
