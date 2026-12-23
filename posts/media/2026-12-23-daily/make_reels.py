"""Wed 12/23 IG 12:30 PM + FB 5 PM reels. SLATE palette (week of 12/21). Chart printing + hook at frame 0.
IG: widening a stop mid-trade changes the risk you planned (ES $50/pt; Tim's fixed 3.5-4 pt stop from entry).
FB: twice this month the losing trade was the one outside Tim's strategy (12/11 and 12/17, his words), back to the plan.
Usage: python3 make_reels.py -> widen.mp4, outside.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
A = [(0.0, 0.6, -0.3, 0.4), (0.4, 0.9, 0.2, 0.7), (0.7, 0.8, 0.1, 0.3), (0.3, 0.5, -0.4, -0.2), (-0.2, 0.1, -0.9, -0.7),
     (-0.7, -0.4, -1.3, -1.1), (-1.1, -0.6, -1.4, -0.8), (-0.8, -0.5, -1.7, -1.5), (-1.5, -1.0, -1.9, -1.2),
     (-1.2, -0.9, -2.1, -1.9), (-1.9, -1.3, -2.2, -1.5), (-1.5, -0.8, -1.7, -1.0), (-1.0, -0.2, -1.2, -0.4), (-0.4, 0.3, -0.6, 0.1)]
Bq = [(0.0, 0.5, -0.4, 0.3), (0.3, 0.7, 0.0, 0.5), (0.5, 0.6, -0.3, -0.1), (-0.1, 0.4, -0.5, 0.2), (0.2, 1.1, 0.1, 0.9),
      (0.9, 1.0, -0.6, -0.4), (-0.4, 0.2, -0.9, -0.7), (-0.7, -0.2, -1.0, -0.3), (-0.3, 0.6, -0.4, 0.4), (0.4, 1.2, 0.3, 1.0),
      (1.0, 1.6, 0.8, 1.4), (1.4, 1.5, 0.9, 1.1), (1.1, 1.9, 1.0, 1.7), (1.7, 2.3, 1.5, 2.1)]
Y0 = 1240
def sc(seq, unit, dur, head, sub=None, label=None, start=4.0, upto=None, lines=(), hs=74):
    n = int(dur * FPS); end = upto or len(seq); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, seq, prog, Y0, unit)
        for v, lab, col in lines: dashed(d, int(Y0 - v * unit), lab, P[col])  # lines on top so labels stay readable
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
U = 130
E = [(0.3, "ENTRY", "muted")]; S4 = E + [(-0.9, "4 PT STOP", "accent")]; S8 = E + [(-2.1, "WIDENED TO 8", "down")]
render("widen.mp4", [
    sc(A, U, 3.6, "ES traders: widen your stop mid-trade and the risk doubles.", None, start=3.0, upto=5, lines=E, hs=70),
    sc(A, U, 3.4, "Planned: 4 points on 1 ES.", "4 x $50 = $200 at risk.", "THE PLAN", start=5, upto=6, lines=S4),
    sc(A, U, 3.6, "Price comes for the stop. You slide it to 8.", "Now the same trade risks $400.", "THE DRIFT", start=6, upto=10, lines=S4 + S8[1:]),
    sc(A, U, 3.4, "My stop is fixed: 3.5 to 4 points from entry.", "Same distance, every trade.", "MY RULE", start=10, upto=14, lines=S4),
    sc(A, U, 3.0, "Pick the number before you click.", None, None, start=14, upto=14, lines=S4, hs=80),
    sc(A, U, 3.0, "Define your risk. Wait for your setup.", None, None, start=14, upto=14, hs=80)])
render("outside.mp4", [
    sc(Bq, 150, 3.8, "Twice this month, my losing trade was the one outside my strategy.", None, start=3.0, upto=5, hs=66),
    sc(Bq, 150, 3.4, "No setup, no trade.", "My setup has to confirm first.", "RULE 1", start=5, upto=8),
    sc(Bq, 150, 3.4, "Hard stop: 3.5 to 4 points from entry.", "Fixed distance, set by the rule.", "RULE 2", start=8, upto=10),
    sc(Bq, 150, 3.4, "1 or 2 good trades.", "Max $1,000 risk in a day.", "RULE 3", start=10, upto=12),
    sc(Bq, 150, 3.4, "At night I review every trade.", "Did it follow the plan or not?", "REVIEW", start=12, upto=14),
    sc(Bq, 150, 3.0, "Define your risk. Wait for your setup.", None, None, start=14, upto=14, hs=80)])
