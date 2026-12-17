"""Thu 12/17 TikTok 7 AM card. CREAM palette (week of 12/14). Chart printing + hook at frame 0.
Usage: python3 make_cards.py -> weekrange.mp4"""
import sys
exec(open("_base.py").read())
P = dict(bg_top=(250, 245, 236), bg_bot=(236, 226, 210), grid=(220, 208, 190), text=(12, 60, 66), muted=(92, 104, 102),
         accent=(206, 98, 40), up=(16, 128, 118), down=(200, 72, 60), panel=(255, 252, 246, 225))

def scene_lines(P, dur, seq, label, head, sub=None, lines=(), start=4.0, y_mid=1230, unit=55, hs=74, ls=40):
    n = int(dur * FPS); end = len(seq); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, seq, prog, y_mid, unit)
        for v, lab in lines:
            y = int(y_mid - v * unit); f = font(B, 32); tw = d.textlength(lab, font=f)
            dashed(d, y, "", P["accent"]); d.rounded_rectangle([W - 70 - tw - 16, y + 6, W - 54, y + 52], radius=8, fill=P["bg_bot"])
            d.text((W - 62 - tw, y + 12), lab, font=f, fill=P["accent"])
        text_panel(im, P, label, head, sub, hs, ls); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)

s = walk(14, 1217, 0.0, 0.0); s = [(o * 0.7, h * 0.7, l * 0.7, c * 0.7) for o, h, l, c in s]
hi = max(c[1] for c in s); lo = min(c[2] for c in s)
HI, LO = (hi, "WEEK HIGH SO FAR"), (lo, "WEEK LOW SO FAR")
render("weekrange.mp4", [
    scene_lines(P, 3.4, s, None, "2 lines, 1 minute: this week's ES high and low.", "Thursday is a good day to mark them.", start=4.0, hs=80),
    scene_lines(P, 3.6, s, "THE WEEK", "It started Sunday at the 6 PM ET reopen.", "Look back over every session since then.", start=6.0),
    scene_lines(P, 3.2, s, "LINE 1", "The highest price so far this week.", None, [HI], start=8.5),
    scene_lines(P, 3.2, s, "LINE 2", "The lowest price so far this week.", None, [HI, LO], start=10.5),
    scene_lines(P, 3.6, s, "THEN", "Watch where price sits against them into Friday.", None, [HI, LO], start=12.0),
    scene_lines(P, 3.2, s, None, "Define your risk. Wait for your setup.", None, [HI, LO], start=13.5, hs=80)])
