"""Wed 12/9 TikTok commentary: trading with the trend. PLUM palette (week of 12/7). Chart printing + hook at frame 0."""
exec(open("_base.py").read())
P = dict(bg_top=(44, 26, 62), bg_bot=(20, 12, 32), grid=(70, 50, 92), text=(250, 246, 252), muted=(196, 182, 212),
         accent=(110, 196, 255), up=(120, 222, 172), down=(255, 118, 140), panel=(24, 14, 38, 215))
s = walk(14, 4417, -3.6, 0.55)
render("trend.mp4", [
    scene(P, 3.6, s, None, "3 checks before you short an ES uptrend.", start=4.0, hs=80),
    scene(P, 3.6, s, "CHECK 1", "Higher highs and higher lows?", "That's an uptrend. Flip it for a downtrend.", start=6.0),
    scene(P, 3.6, s, "CHECK 2", "Selling every new high?", "That's betting against what price keeps showing.", start=8.5),
    scene(P, 3.6, s, "CHECK 3", "Is your stop defined before you click?", "If you're wrong, the loss stays small.", start=11.0),
    scene(P, 3.4, s, None, "Trade with the market. Define your risk.", start=13.0, hs=80)])
