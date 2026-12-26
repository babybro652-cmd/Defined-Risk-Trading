"""Sat 12/26 IG 12:30 PM + FB 5 PM reel. SLATE palette (week of 12/21). Chart printing + hook at frame 0.
Concept: Tim's confirmed learning timeline (Tim 12/13): 8 mo learning, 6 practicing, 1 realizing most was a waste,
3 dumbing it down to one strategy, 2 paper trading. A month bar fills under the chart.
Usage: python3 make_reels.py -> timeline.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
A = walk(14, 2612, 0.0, 0.06)
lo = min(c[2] for c in A); hi = max(c[1] for c in A); mid = (lo + hi) / 2
A = [tuple(v - mid for v in c) for c in A]
Y0 = 1130; U = 420 / (hi - lo)
SEG = [(8, "LEARN", (120, 130, 150)), (6, "PRACTICE", (150, 160, 180)), (1, "WASTE", P["down"]), (3, "SIMPLIFY", P["accent"]), (2, "PAPER", P["up"])]
BX0, BX1, BY = 80, W - 80, 1450
def bar(d, nseg, frac):
    tot = sum(s[0] for s in SEG); x = BX0; f = font(B, 26)
    d.rounded_rectangle([BX0, BY, BX1, BY + 44], radius=10, outline=P["grid"], width=2)
    for i, (m, lab, col) in enumerate(SEG[:nseg]):
        w = (BX1 - BX0) * m / tot * (frac if i == nseg - 1 else 1.0)
        if w > 6: d.rectangle([x + 2, BY + 2, x + w - 2, BY + 42], fill=col)
        if i < nseg - 1 or frac >= 1.0:
            t = f"{m} MO"; d.text((x + (-30 if m == 1 else 6), BY + (96 if m == 1 else 56)), t, font=f, fill=P["muted"])
        x += (BX1 - BX0) * m / tot
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, nseg=0, hs=74):
    n = int(dur * FPS); end = upto or len(A); base = background(P)
    for k in range(n):
        t = min(1.0, k / (n * 0.7))
        prog = min(end, start + (end - start) * t + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, A, prog, Y0, U)
        if nseg: bar(d, nseg, t if k < n * 0.7 else 1.0)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("timeline.mp4", [
    sc(3.4, "8 months learning everything.", None, "MY TIMELINE", start=3.0, upto=5, nseg=1, hs=82),
    sc(3.0, "6 months practicing it.", None, "STEP 2", start=5, upto=7, nseg=2),
    sc(3.4, "1 month realizing most of it was a waste of time.", None, "STEP 3", start=7, upto=9, nseg=3),
    sc(3.4, "3 months dumbing it down.", "Building one strategy.", "STEP 4", start=9, upto=11, nseg=4),
    sc(3.4, "2 months paper trading to lock it in.", None, "STEP 5", start=11, upto=13, nseg=5),
    sc(4.0, "Every day is still practice.", "Control the emotions. Stick to the strategy.", "NOW", start=13, upto=14, nseg=5)])
