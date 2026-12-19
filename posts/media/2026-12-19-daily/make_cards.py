"""Sat 12/19 TikTok 9 AM card. CREAM palette (week of 12/14). Chart printing + hook at frame 0.
Concept: overnight (6 PM-9:30 AM ET) high and low as levels for the New York open. Usage: python3 make_cards.py -> overnight.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))
# 11 overnight candles (high at #4, low at #8), then 3 New York candles that test the high
s = [(0.0, 0.9, -0.4, 0.6), (0.6, 1.6, 0.4, 1.4), (1.4, 2.3, 1.1, 2.0), (2.0, 2.4, 1.2, 1.5), (1.5, 3.0, 1.3, 2.6),
     (2.6, 2.8, 1.4, 1.6), (1.6, 1.8, 0.2, 0.4), (0.4, 0.6, -1.4, -1.0), (-1.0, -0.6, -2.2, -1.6), (-1.6, -0.2, -1.8, -0.4),
     (-0.4, 0.8, -0.6, 0.5), (0.5, 1.9, 0.3, 1.7), (1.7, 2.7, 1.5, 2.4), (2.4, 3.3, 2.0, 2.2)]
ONH, ONL, Y0, UNIT, NON = 3.0, -2.2, 1240, 105, 11
XDIV = 110 + NON * 66 - 11
def lab(d, y, t, above=True):
    f = font(B, 32); tw = d.textlength(t, font=f); yy = y - 58 if above else y + 10
    d.rounded_rectangle([64, yy, 64 + tw + 24, yy + 48], radius=8, fill=P["bg_bot"]); d.text((76, yy + 6), t, font=f, fill=P["accent"])
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, hi=False, lo=False, div=False, hs=74):
    n = int(dur * FPS); end = upto or len(s); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        if hi: y = int(Y0 - ONH * UNIT); dashed(d, y, "", P["accent"]); lab(d, y, "OVERNIGHT HIGH")
        if lo: y = int(Y0 - ONL * UNIT); dashed(d, y, "", P["accent"]); lab(d, y, "OVERNIGHT LOW", above=False)
        if div:
            for yy in range(840, 1640, 36): d.line([XDIV, yy, XDIV, yy + 18], fill=P["muted"], width=3)
            f = font(B, 30); t = "9:30 AM ET"; d.text((XDIV - d.textlength(t, font=f) / 2, 1650), t, font=f, fill=P["muted"])
        draw_candles(d, P, s, prog, Y0, UNIT)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("overnight.mp4", [
    sc(3.4, "15.5 hours of ES trade before New York opens.", "Mark what they leave behind.", start=3.0, upto=5, hs=78),
    sc(3.4, "Overnight runs 6:00 PM to 9:30 AM ET.", "Asia first, then London.", "STEP 1", start=5.0, upto=11),
    sc(3.2, "Mark the overnight high.", None, "STEP 2", start=11, upto=11, hi=True),
    sc(3.2, "Mark the overnight low.", None, "STEP 3", start=11, upto=11, hi=True, lo=True),
    sc(3.8, "At the open, watch which line price tests first.", "2 lines. About a minute of work.", "STEP 4", start=11, upto=14, hi=True, lo=True, div=True),
    sc(3.0, "Define your risk. Wait for your setup.", None, None, start=14, upto=14, hi=True, lo=True, div=True, hs=80)])
