"""Wed 12/23 TikTok commentary: overnight vs RTH, what changes and what doesn't. SLATE palette (week of 12/21).
Chart printing + hook at frame 0. Facts only from the routine's VERIFIED MARKET FACTS (sessions ET, ES specs).
Usage: python3 make_sessions.py -> sessions.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
s = walk(14, 2312, 0.0, 0.03); s = [(o * 0.55, h * 0.55, l * 0.55, c * 0.55) for o, h, l, c in s]
Y0, UNIT = 1230, 55
BANDS = [(0, 5, "ASIA"), (5, 9, "LONDON"), (9, 14, "NEW YORK")]
def xof(i): return 110 + i * 66 - 11
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, hi=None, hs=74):
    n = int(dur * FPS); end = upto or len(s); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im); f = font(B, 30)
        for j, (a, b, name) in enumerate(BANDS):
            x0, x1 = xof(a) + 4, min(xof(b) - 4, W - 60)
            on = (j == hi)
            col = P["accent"] if on else P["grid"]
            d.rounded_rectangle([x0, 1660, x1, 1700], radius=10, outline=col, width=3, fill=(P["accent"] if on else None))
            tw = d.textlength(name, font=f)
            d.text(((x0 + x1 - tw) / 2, 1664), name, font=f, fill=(P["bg_bot"] if on else P["muted"]))
            if j:
                for yy in range(840, 1640, 36): d.line([xof(a), yy, xof(a), yy + 18], fill=P["grid"], width=3)
        draw_candles(d, P, s, prog, Y0, UNIT)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("sessions.mp4", [
    sc(3.6, "ES trades about 23 hours a day. New York is 6.5 of them.", None, start=3.0, upto=5, hs=72),
    sc(3.4, "6 PM to 3 AM ET: Asia.", "Sunday 6 PM ET opens the week", "WHAT CHANGES", start=5.0, upto=6, hi=0),
    sc(3.4, "3 AM to 9:30 AM ET: London.", None, "WHAT CHANGES", start=6.0, upto=9, hi=1),
    sc(3.6, "9:30 AM to 4 PM ET: New York, regular hours.", "Outside that is overnight trading", "WHAT CHANGES", start=9.0, upto=12, hi=2),
    sc(3.6, "1 point = $50. 1 tick (0.25) = $12.50.", "Same in every session", "WHAT DOESN'T", start=12.0, upto=14),
    sc(3.4, "My hard stop stays 3.5 to 4 points from entry.", None, "WHAT DOESN'T", start=14, upto=14),
    sc(3.0, "Define your risk. Wait for your setup.", None, None, start=14, upto=14, hs=80)])
