"""Thu 12/24 TikTok 7 AM card. SLATE palette (week of 12/21): dark slate chart, magenta accent, mint/rose candles.
Chart printing + hook at frame 0. Concept: Tim's learning timeline (confirmed Tim 12/13), confession hook.
Usage: python3 make_cards.py -> timeline.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
s = [(0.0, 0.6, -0.5, 0.4), (0.4, 0.9, -0.8, -0.6), (-0.6, 1.2, -0.9, 0.9), (0.9, 1.3, -1.1, -0.9), (-0.9, 0.8, -1.4, 0.5),
     (0.5, 1.1, -1.2, -1.0), (-1.0, 0.2, -1.3, -0.1), (-0.1, 0.4, -0.4, 0.2), (0.2, 0.5, -0.1, 0.4),
     (0.4, 0.9, 0.3, 0.8), (0.8, 1.3, 0.6, 1.2), (1.2, 1.7, 1.0, 1.6), (1.6, 2.1, 1.4, 2.0), (2.0, 2.4, 1.8, 2.3)]
Y0, UNIT = 1260, 120
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, hs=74):
    n = int(dur * FPS); end = upto or len(s); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, s, prog, Y0, UNIT)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("timeline.mp4", [
    sc(3.6, "I spent 8 months learning everything about trading.", None, start=2.5, upto=4, hs=72),
    sc(3.0, "Learning everything.", None, "8 MONTHS", start=4.0, upto=5),
    sc(3.0, "Practicing all of it.", None, "6 MONTHS", start=5.0, upto=6),
    sc(3.4, "Realizing most of it was a waste of time.", None, "1 MONTH", start=6.0, upto=7),
    sc(3.4, "Dumbing it down.", "Building one strategy.", "3 MONTHS", start=7.0, upto=10),
    sc(3.2, "Paper trading to lock it in.", None, "2 MONTHS", start=10.0, upto=12),
    sc(3.4, "Every day is still practice.", "Control the emotions. Stick to the strategy.", None, start=12, upto=14, hs=80)])
