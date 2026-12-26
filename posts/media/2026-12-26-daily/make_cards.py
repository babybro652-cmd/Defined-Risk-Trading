"""Sat 12/26 TikTok 9 AM card (Saturday slot). SLATE palette (week of 12/21). Chart printing + hook at frame 0.
Concept: weekend prep, mark last week's high and low on ES before the Sunday 6 PM ET reopen. Speed how-to hook.
Usage: python3 make_cards.py -> weeklines.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
A = walk(14, 1226, 0.0, 0.02)[:11]
lo = min(c[2] for c in A); hi = max(c[1] for c in A); mid = (lo + hi) / 2
A = [tuple(v - mid for v in c) for c in A]
hi -= mid; lo -= mid
Y0 = 1200; U = 560 / (hi - lo)
HI = (hi, "LAST WEEK HIGH", "down"); LO = (lo, "LAST WEEK LOW", "up")
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, lines=(), hs=74):
    n = int(dur * FPS); end = upto or len(A); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, A, prog, Y0, U)
        for v, lab, col in lines: dashed(d, int(Y0 - v * U), lab, P[col])
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("weeklines.mp4", [
    sc(3.6, "2 lines, 2 minutes, this weekend.", "Last week's high and low on ES.", None, start=3.0, upto=7, hs=82),
    sc(3.2, "Line 1: last week's high.", None, "LINE 1", start=7, upto=9, lines=[HI]),
    sc(3.2, "Line 2: last week's low.", None, "LINE 2", start=9, upto=11, lines=[HI, LO]),
    sc(3.6, "ES reopens Sunday, 6 PM ET.", "The lines are on the chart before it does.", "BEFORE THE OPEN", start=11, upto=11, lines=[HI, LO]),
    sc(3.6, "Then I wait for my setup.", "Stop 3.5 to 4 points from entry.", "MY RULE", start=11, upto=11, lines=[HI, LO])])
