"""Thu 12/24 IG 12:30 PM reel. SLATE palette (week of 12/21). Chart printing + hook at frame 0.
Concept: equal lows on ES, where stops tend to stack; a poke under can run or snap back. Tim's stop stays fixed
3.5-4 pts from entry and he waits for his setup to confirm (no stop placement under the low).
Usage: python3 make_reels.py -> eqlows.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
L = -1.6  # the equal-low price
A = [(1.0, 1.4, 0.6, 0.8), (0.8, 1.0, 0.0, 0.2), (0.2, 0.4, -0.8, -0.6), (-0.6, -0.3, L, -1.2), (-1.2, -0.2, -1.3, -0.4),
     (-0.4, 0.5, -0.6, 0.3), (0.3, 0.6, -0.5, -0.3), (-0.3, -0.1, -1.2, -1.0), (-1.0, -0.6, L, -1.3), (-1.3, -0.5, -1.4, -0.7),
     (-0.7, -0.4, -1.5, -1.3), (-1.3, -1.0, -2.3, -1.4), (-1.4, -0.6, -1.5, -0.8), (-0.8, 0.0, -0.9, -0.2)]
Y0 = 1180
def sc(seq, unit, dur, head, sub=None, label=None, start=4.0, upto=None, lines=(), hs=74):
    n = int(dur * FPS); end = upto or len(seq); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, seq, prog, Y0, unit)
        for v, lab, col in lines: dashed(d, int(Y0 - v * unit), lab, P[col])
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
U = 150
EQ = [(L, "EQUAL LOWS", "accent")]
render("eqlows.mp4", [
    sc(A, U, 3.6, "2 lows on ES at the same price.", "That's where stops tend to stack.", None, start=3.0, upto=5, hs=74),
    sc(A, U, 3.6, "First low prints. Buyers step in.", "Many tuck a stop a few ticks under it.", "LOW 1", start=5, upto=8),
    sc(A, U, 3.6, "Second low at the same spot.", "Now those stops sit in one place.", "LOW 2", start=8, upto=10, lines=EQ),
    sc(A, U, 3.6, "Price can poke under before it picks a side.", "The poke can run, or snap back.", "THE POKE", start=10, upto=12, lines=EQ),
    sc(A, U, 3.6, "My stop doesn't move for it.", "3.5 to 4 points from entry. Setup confirms first.", "MY RULE", start=12, upto=14, lines=EQ),
    sc(A, U, 3.0, "Define your risk. Wait for your setup.", None, None, start=14, upto=14, lines=EQ, hs=80)])
