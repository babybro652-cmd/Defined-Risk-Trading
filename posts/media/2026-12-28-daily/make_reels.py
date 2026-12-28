"""Mon 12/28 IG 12:30 PM + FB 5 PM reel. FOREST palette (week of 12/28). Chart printing + hook at frame 0.
Concept: the checks before a click (HOW TIM TRADES only); no setup = 0 trades, and that's a fine day.
Usage: python3 make_reels.py -> checks.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(14, 44, 36), bg_bot=(6, 24, 20), grid=(30, 66, 56), text=(238, 248, 242), muted=(150, 190, 176),
         accent=(96, 175, 250), up=(74, 222, 128), down=(248, 113, 113), panel=(8, 30, 24, 215))
A = walk(14, 2812, 0.0, -0.03)
lo = min(c[2] for c in A); hi = max(c[1] for c in A); mid = (lo + hi) / 2
A = [tuple(v - mid for v in c) for c in A]
Y0 = 1180; U = 460 / (hi - lo)
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, hs=74):
    n = int(dur * FPS); end = upto or len(A); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, A, prog, Y0, U)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("checks.mp4", [
    sc(3.4, "0 trades can be a good day.", "3 checks before I click.", None, start=3.0, upto=5, hs=84),
    sc(3.2, "Has my setup confirmed?", "No early entries.", "CHECK 1", start=5, upto=7),
    sc(3.2, "Is my stop 3.5 to 4 points from entry?", None, "CHECK 2", start=7, upto=9),
    sc(3.4, "Is the day still under $1,000 of risk?", None, "CHECK 3", start=9, upto=11),
    sc(3.6, "Any no: no trade.", "A 0-trade day still followed the plan.", "THE RESULT", start=11, upto=14)])
