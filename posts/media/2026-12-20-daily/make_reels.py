"""Sun 12/20 FB 5 PM reel. CREAM palette. Chart printing (sideways chop) + hook at frame 0.
Concept: a 0-trade day scored as a good day (Tim's rules: no setup, no trade; lunch break about 10 AM ET; phones off the floor).
Usage: python3 make_reels.py -> zero.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))
s = [(0.0, 0.7, -0.4, 0.5), (0.5, 0.9, -0.2, 0.0), (0.0, 0.6, -0.6, 0.4), (0.4, 0.8, -0.3, -0.1), (-0.1, 0.5, -0.7, 0.3),
     (0.3, 0.9, 0.0, 0.6), (0.6, 0.7, -0.5, -0.3), (-0.3, 0.4, -0.6, 0.2), (0.2, 0.8, -0.1, 0.5), (0.5, 0.6, -0.4, -0.2),
     (-0.2, 0.5, -0.5, 0.3), (0.3, 0.7, -0.2, 0.0), (0.0, 0.6, -0.5, 0.4), (0.4, 0.8, -0.1, 0.1)]
Y0, UNIT = 1240, 160
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, hs=74):
    n = int(dur * FPS); end = upto or len(s); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, s, prog, Y0, UNIT)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("zero.mp4", [
    sc(3.6, "A day with 0 trades can still be a good day.", "Here's how I score mine.", start=3.0, upto=5, hs=78),
    sc(3.4, "No setup, no trade.", "I wait for mine to confirm.", "RULE", start=5, upto=8),
    sc(3.6, "Lunch break, about 10 AM ET.", "If my setup doesn't show, I don't force one.", "MY DAY", start=8, upto=11),
    sc(3.6, "Break ends, phone goes away.", "No phones on the floor at work.", "HARD STOP", start=11, upto=14),
    sc(3.2, "0 trades. 0 rules broken.", "That's a good day.", None, start=14, upto=14, hs=80),
    sc(3.0, "Define your risk. Wait for your setup.", None, None, start=14, upto=14, hs=80)])
