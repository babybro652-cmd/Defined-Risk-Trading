"""Wed 12/30 TikTok commentary: how ES futures and the broader market connect. FOREST palette (week of 12/28).
Chart printing + hook at frame 0. Facts only from the routine's VERIFIED MARKET FACTS plus CME contract basics.
Usage: python3 make_esspx.py -> esspx.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(14, 44, 36), bg_bot=(6, 24, 20), grid=(30, 66, 56), text=(238, 248, 242), muted=(150, 190, 176),
         accent=(96, 175, 250), up=(74, 222, 128), down=(248, 113, 113), panel=(8, 30, 24, 215))
s = walk(14, 1230, 0.0, 0.05); s = [(o * 0.55, h * 0.55, l * 0.55, c * 0.55) for o, h, l, c in s]
Y0, UNIT = 1230, 55
def xof(i): return 110 + i * 66 - 11
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, band=None, hs=74):
    n = int(dur * FPS); end = upto or len(s); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im); f = font(B, 30)
        if band:  # stock market regular hours vs ES nearly all day
            d.rounded_rectangle([60, 1540, W - 60, 1580], radius=10, outline=P["accent"], width=3)
            t = "ES: ABOUT 23 HOURS"; d.text((80, 1544), t, font=f, fill=P["accent"])
            d.rounded_rectangle([W - 400, 1595, W - 60, 1635], radius=10, fill=P["accent"])
            t2 = "STOCKS: 9:30-4 ET"; d.text((W - 380, 1599), t2, font=f, fill=P["bg_bot"])
        draw_candles(d, P, s, prog, Y0, UNIT)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("esspx.mp4", [
    sc(3.6, "1 point on ES = $50. So what is ES tracking?", None, start=3.0, upto=5, hs=72),
    sc(3.6, "ES is the E-mini S&P 500 future from CME Group.", None, "WHAT IT IS", start=5.0, upto=7),
    sc(3.6, "The S&P 500: 500 large U.S. companies in 1 number.", None, "WHAT IT FOLLOWS", start=7.0, upto=9),
    sc(4.0, "Stocks trade 9:30 AM to 4 PM ET. ES trades about 23 hours a day.", "So ES can move while stocks are closed", "THE LINK", start=9.0, upto=12, band=True, hs=68),
    sc(3.6, "1 tick (0.25) = $12.50. Micro (MES) = $5 a point.", None, "THE MATH", start=12.0, upto=14),
    sc(3.0, "Define your risk. Wait for your setup.", None, None, start=14, upto=14, hs=80)])
