"""Fri 12/18 TikTok 7 AM card. CREAM palette (week of 12/14). Chart printing + hook at frame 0.
Concept: wick through a prior high vs the candle's close. Usage: python3 make_cards.py -> wickclose.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))

# hand-built candles (units): rally to a high (candle 5), pull back, push back up, last candle wicks above and closes under
s = [(-4.0, -3.2, -4.4, -3.4), (-3.4, -2.2, -3.6, -2.5), (-2.5, -1.0, -2.7, -1.3), (-1.3, 0.2, -1.5, -0.2),
     (-0.2, 1.0, -0.5, 0.6), (0.6, 0.8, -0.9, -0.7), (-0.7, -0.4, -2.0, -1.8), (-1.8, -1.2, -2.6, -1.5),
     (-1.5, -0.3, -1.8, -0.5), (-0.5, 0.4, -0.8, 0.2), (0.2, 2.1, 0.0, 0.4), (0.4, 0.6, -1.6, -1.4)]
HIGH = 1.0; Y0, UNIT = 1150, 110
def scene_l(dur, head, sub=None, label=None, start=4.0, upto=None, line=False, tag=None, hs=74):
    n = int(dur * FPS); end = upto or len(s); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        if line:
            y = int(Y0 - HIGH * UNIT); f = font(B, 32); lab = "PRIOR HIGH"; tw = d.textlength(lab, font=f)
            dashed(d, y, "", P["accent"]); d.rounded_rectangle([64, y - 58, 64 + tw + 24, y - 10], radius=8, fill=P["bg_bot"])
            d.text((76, y - 52), lab, font=f, fill=P["accent"])
        draw_candles(d, P, s, prog, Y0, UNIT)
        if tag and prog >= end - 0.05:
            f = font(B, 40); x = 110 + (len(s) - 1) * 66 + 22
            for txt, yy in tag:
                tw = d.textlength(txt, font=f); d.text((min(x - tw / 2, W - 70 - tw), yy), txt, font=f, fill=P["accent"])
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)

TAG = [("WICK ABOVE", 850), ("CLOSE BELOW", 1385)]
render("wickclose.mp4", [
    scene_l(3.4, "ES traders: price poked above the high.", "Did it hold? The close tells you.", start=5.0, upto=6, line=True, hs=80),
    scene_l(3.2, "Mark the prior high.", None, "STEP 1", start=6.0, upto=10, line=True),
    scene_l(3.4, "A wick trades through the line.", "That's a poke, not a hold.", "STEP 2", start=10.0, upto=11.6, line=True),
    scene_l(3.6, "The candle closes back under it.", "Buyers couldn't keep price above the high.", "STEP 3", start=11.6, upto=12, line=True, tag=TAG),
    scene_l(3.4, "Wait for the close before you decide.", None, "THE RULE", start=12, upto=12, line=True, tag=TAG),
    scene_l(3.0, "Define your risk. Wait for your setup.", None, None, start=12, upto=12, line=True, tag=TAG, hs=80)])
