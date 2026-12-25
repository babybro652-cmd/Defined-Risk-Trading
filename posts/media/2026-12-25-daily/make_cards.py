"""Fri 12/25 TikTok 7 AM card. SLATE palette (week of 12/21). Chart printing + hook at frame 0, then a CLOSED marker.
Concept: ES futures closed for Christmas; 0 trades is the plan; same rules when it reopens. Number-first hook.
Usage: python3 make_cards.py -> closed.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
s = [(0.0, 0.6, -0.5, 0.4), (0.4, 0.9, -0.2, 0.7), (0.7, 1.2, 0.3, 0.5), (0.5, 0.8, -0.4, -0.2), (-0.2, 0.5, -0.6, 0.4),
     (0.4, 1.1, 0.2, 0.9), (0.9, 1.4, 0.6, 1.2), (1.2, 1.5, 0.7, 0.9), (0.9, 1.3, 0.5, 1.1), (1.1, 1.6, 0.9, 1.4),
     (1.4, 1.7, 1.0, 1.2), (1.2, 1.5, 0.9, 1.3), (1.3, 1.6, 1.1, 1.5)]
Y0, UNIT = 1300, 150
XC = 110 + len(s) * 66 - 10
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, hs=74, closed=False):
    n = int(dur * FPS); end = upto or len(s); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, s, prog, Y0, UNIT)
        if closed:
            for y in range(860, 1620, 40): d.line([XC, y, XC, y + 22], fill=P["accent"], width=5)
            f = font(B, 36); d.text((XC - d.textlength("CLOSED", font=f) - 14, 1640), "CLOSED", font=f, fill=P["accent"])
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("closed.mp4", [
    sc(3.6, "0 trades today.", "ES futures are closed for Christmas.", None, start=4.5, upto=13, hs=86),
    sc(3.2, "No setup to wait for.", "No stop to size.", "NO CHART", start=13, upto=13, closed=True),
    sc(3.2, "Rest is part of the process.", None, "THE PLAN", start=13, upto=13, closed=True),
    sc(3.6, "Same rules when it reopens.", "Wait for the setup. Stop 3.5 to 4 points from entry.", "NEXT SESSION", start=13, upto=13, closed=True),
    sc(3.2, "Merry Christmas from Defined Risk Trading.", None, None, start=13, upto=13, closed=True, hs=80)])
