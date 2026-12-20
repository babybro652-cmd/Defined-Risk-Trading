"""Sun 12/20 TikTok 9 AM card. CREAM palette (week of 12/14, last day). Chart printing + hook at frame 0.
Concept: the ES weekly clock (Sun 6 PM ET reopen, Asia, London 3 AM, New York 9:30 AM, daily 5-6 PM break, Fri 5 PM close).
Usage: python3 make_cards.py -> clock.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))
s = [(0.0, 0.6, -0.5, 0.3), (0.3, 0.9, 0.1, 0.7), (0.7, 0.8, -0.2, 0.0), (0.0, 0.4, -0.6, -0.3), (-0.3, 0.2, -0.5, 0.1),
     (0.1, 1.2, 0.0, 1.0), (1.0, 1.9, 0.8, 1.7), (1.7, 1.8, 0.6, 0.9), (0.9, 1.1, -0.4, -0.2), (-0.2, 0.3, -1.6, -1.3),
     (-1.3, -0.1, -1.5, -0.3), (-0.3, 1.4, -0.4, 1.2), (1.2, 2.6, 1.0, 2.3), (2.3, 2.5, 0.9, 1.1)]
Y0, UNIT = 1240, 105
DIV = [(0, "ASIA"), (5, "LONDON"), (9, "NEW YORK")]
def xof(i): return 110 + i * 66 - 11
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, divs=0, hs=74):
    n = int(dur * FPS); end = upto or len(s); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im); f = font(B, 30)
        for i, name in DIV[:divs]:
            x = xof(i)
            for yy in range(840, 1640, 36): d.line([x, yy, x, yy + 18], fill=P["muted"], width=3)
            d.text((x + 10, 1650), name, font=f, fill=P["accent"])
        draw_candles(d, P, s, prog, Y0, UNIT)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("clock.mp4", [
    sc(3.4, "ES reopens tonight at 6:00 PM ET.", "The weekly clock in 20 seconds.", start=3.0, upto=5, divs=1, hs=78),
    sc(3.4, "6:00 PM ET Sunday: Asia trades first.", None, "STEP 1", start=5.0, upto=5, divs=1),
    sc(3.4, "About 3:00 AM ET: London takes over.", None, "STEP 2", start=5.0, upto=9, divs=2),
    sc(3.6, "9:30 AM ET: the New York open.", "Regular trading hours run to 4:00 PM.", "STEP 3", start=9.0, upto=14, divs=3),
    sc(3.6, "Every weekday, a 1 hour break from 5 to 6 PM ET.", "The week ends Friday at 5:00 PM ET.", "STEP 4", start=14, upto=14, divs=3),
    sc(3.0, "Define your risk. Wait for your setup.", None, None, start=14, upto=14, divs=3, hs=80)])
