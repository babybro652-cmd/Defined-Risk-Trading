"""Fri 12/25 IG 12:30 PM reel. SLATE palette (week of 12/21). Chart printing + hook at frame 0.
Concept: daily risk math on ES (market closed for Christmas). $50/pt, 3.5-4 pt stop from entry, $1,000 daily max.
Usage: python3 make_reels.py -> riskmath.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
A = walk(14, 1225, 0.0, 0.08)
lo = min(c[2] for c in A); hi = max(c[1] for c in A); mid = (lo + hi) / 2
A = [tuple(v - mid for v in c) for c in A]
Y0 = 1180; U = 520 / (hi - lo)  # chart fits 920..1440, stop line below it
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, lines=(), hs=74):
    n = int(dur * FPS); end = upto or len(A); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, A, prog, Y0, U)
        for v, lab, col in lines: dashed(d, int(Y0 - v * U), lab, P[col])
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
STOP = [(-330 / U, "STOP 4 PTS FROM ENTRY", "down")]
render("riskmath.mp4", [
    sc(3.6, "ES traders: the market's closed.", "Good day to run your risk math.", None, start=3.0, upto=5),
    sc(3.4, "1 ES = $50 a point.", "A 4 point stop = $200.", "1 CONTRACT", start=5, upto=7, lines=STOP),
    sc(3.2, "2 ES, 4 point stop = $400.", None, "2 CONTRACTS", start=7, upto=9, lines=STOP),
    sc(3.6, "My daily max risk: $1,000.", "2 full stops on 2 ES = $800.", "THE LINE", start=9, upto=11, lines=STOP),
    sc(3.4, "A 3rd full stop = $1,200.", "Over the line.", "THE MATH", start=11, upto=13, lines=STOP),
    sc(3.2, "Work out the number before the open.", None, "MY RULE", start=13, upto=14),
    sc(3.0, "Merry Christmas. Define your risk.", None, None, start=14, upto=14, hs=80)])
