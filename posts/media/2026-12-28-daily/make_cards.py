"""Mon 12/28 TikTok 7 AM card. FOREST palette (week of 12/28: deep green chart, sky-blue accent, no gold dash).
Concept: mark the overnight high and low (everything since the Sunday 6 PM ET reopen) before New York opens.
Speed how-to hook. Chart printing + hook at frame 0. Usage: python3 make_cards.py -> overnight.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(14, 44, 36), bg_bot=(6, 24, 20), grid=(30, 66, 56), text=(238, 248, 242), muted=(150, 190, 176),
         accent=(96, 175, 250), up=(74, 222, 128), down=(248, 113, 113), panel=(8, 30, 24, 215))
A = walk(14, 1228, 0.0, 0.02)
lo = min(c[2] for c in A); hi = max(c[1] for c in A); mid = (lo + hi) / 2
A = [tuple(v - mid for v in c) for c in A]
Y0 = 1230; U = 500 / (hi - lo)
H_ = max(c[1] for c in A[:11]); L_ = min(c[2] for c in A[:11])
HI = (H_, "OVERNIGHT HIGH", "accent"); LO = (L_, "OVERNIGHT LOW", "accent")
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, lines=(), hs=74):
    n = int(dur * FPS); end = upto or len(A); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        for v, lab, col in lines: dashed(d, int(Y0 - v * U), lab, P[col])
        draw_candles(d, P, A, prog, Y0, U)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("overnight.mp4", [
    sc(3.6, "2 lines on ES before 9:30 AM ET.", "The overnight high and low.", None, start=3.0, upto=7, hs=80),
    sc(3.4, "Overnight = every bar since the 6 PM ET reopen.", None, "WHAT COUNTS", start=7, upto=11),
    sc(3.2, "Line 1: the highest print.", None, "STEP 1", start=11, upto=11, lines=[HI]),
    sc(3.2, "Line 2: the lowest print.", None, "STEP 2", start=11, upto=11, lines=[HI, LO]),
    sc(3.8, "New York opens. Watch how price treats them.", "Then I wait for my setup.", "9:30 AM ET", start=11, upto=14, lines=[HI, LO]),
    sc(3.2, "Stop 3.5 to 4 points from entry.", "Same rule every trade.", "MY RULE", start=14, upto=14, lines=[HI, LO])])
