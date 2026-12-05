"""Sat 12/5 daily card. Forest palette (week of 11/30). Chart printing + hook at frame 0.
Usage: python3 make_cards.py  -> weekend.mp4 (TikTok 7 AM)"""
exec(open("_base.py").read())
FOREST = dict(bg_top=(14, 44, 36), bg_bot=(6, 24, 20), grid=(30, 70, 58), text=(248, 244, 232), muted=(186, 204, 190),
              accent=(255, 138, 92), up=(120, 220, 160), down=(240, 110, 110), panel=(8, 30, 24, 215))
P = FOREST

def scene_lines(P, dur, seq, label, head, sub=None, start=4.0, stop=None, y_mid=1230, unit=55, hs=74, ls=40):
    n = int(dur * FPS); end = len(seq) if stop is None else stop; base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, seq, prog, y_mid, unit)
        text_panel(im, P, label, head, sub, hs, ls); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)

s = walk(14, 1205, 0.0, 0.05)
render("weekend.mp4", [
    scene_lines(P, 3.4, s, None, "ES traders: the chart is frozen until Sunday.", "The market is closed for the weekend.", start=4.0, stop=9, hs=80),
    scene_lines(P, 3.4, s, "FRIDAY", "ES stopped trading at 5 PM ET.", None, start=8.0, stop=9),
    scene_lines(P, 3.6, s, "SUNDAY", "It reopens at 6 PM ET.", "The Asia session comes first.", start=9.0),
    scene_lines(P, 3.8, s, "THE WEEKEND", "0 trades. 0 risk.", "A good time to review the week's charts.", start=11.0),
    scene_lines(P, 3.4, s, None, "Define your risk. Wait for your setup.", None, start=13.0, hs=80)])
