"""Sat 1/2 TikTok 9 AM card. FOREST palette (week of 12/28: deep green chart, sky-blue accent, no gold dash).
Concept: the dollar math of a stop on ES before you click (1 pt = $50 a contract, 2 ES x 4 pts = $400).
Number-first hook. Chart printing + hook at frame 0. Usage: python3 make_cards.py -> math.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(14, 44, 36), bg_bot=(6, 24, 20), grid=(30, 66, 56), text=(238, 248, 242), muted=(150, 190, 176),
         accent=(96, 175, 250), up=(74, 222, 128), down=(248, 113, 113), panel=(8, 30, 24, 215))
A = walk(14, 20270102, 0.0, 0.05)
lo = min(c[2] for c in A); hi = max(c[1] for c in A); mid = (lo + hi) / 2
A = [tuple(v - mid for v in c) for c in A]
Y0 = 1230; U = 500 / (hi - lo)
E = A[9][3]  # entry level = close of candle 10 (units); stop drawn a fixed 4 pts below it
ppu = (hi - lo) / 500 * U  # 1 unit on chart
STOPGAP = 110 / U          # fixed visual distance for "4 pts"
EN = (E, "ENTRY", "accent"); ST = (E - STOPGAP, "STOP: 4 PTS FROM ENTRY", "down")
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, lines=(), hs=74):
    n = int(dur * FPS); end = upto or len(A); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        for v, lab, col in lines: dashed(d, int(Y0 - v * U), lab, P[col])
        draw_candles(d, P, A, prog, Y0, U)
        for v, lab, col in lines:  # label box drawn over the candles so it stays readable
            f = font(B, 32); y = int(Y0 - v * U); tw = d.textlength(lab, font=f); x1 = W - 60
            d.rectangle([x1 - tw - 14, y + 6, x1 + 6, y + 52], fill=P["bg_bot"]); d.text((x1 - tw, y + 12), lab, font=f, fill=P[col])
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("math.mp4", [
    sc(3.6, "1 point on ES = $50 per contract.", "1 tick = 0.25 point = $12.50.", None, start=3.0, upto=8, hs=80),
    sc(3.4, "Entry goes in. The stop sits 4 points away.", None, "THE TRADE", start=8, upto=10, lines=[EN, ST]),
    sc(3.4, "2 contracts x 4 points x $50 = $400.", "That's the loss if the stop hits.", "THE MATH", start=10, upto=10, lines=[EN, ST]),
    sc(3.4, "I know that number before I click.", "My stop: 3.5 to 4 points from entry.", "MY RULE", start=10, upto=13, lines=[EN, ST]),
    sc(3.6, "2 of those losses = $800.", "Still under my $1,000 max for the day.", "THE DAY", start=13, upto=14, lines=[EN, ST]),
    sc(3.4, "Smaller account? MES is $5 a point.", "Same math, 1/10 the size.", "NEW TRADERS", start=14, upto=14, lines=[EN, ST])])
