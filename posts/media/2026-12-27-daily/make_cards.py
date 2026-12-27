"""Sun 12/27 TikTok 9 AM card (Sunday slot). SLATE palette (week of 12/21). Chart printing + hook at frame 0.
Concept: ES reopens Sun 6 PM ET (this week the break ran from the Thu 12/24 early close, Fri 12/25 closed); the first print
can land away from the last close before the break (a gap). No "49 hours"/"Friday close": not true this holiday week.
Number-first hook. Usage: python3 make_cards.py -> reopen.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
A = walk(7, 1227, 0.0, 0.1)
fc = A[-1][3]
G = walk(5, 4401, fc + 2.6, 0.15)   # Sunday candles open above Friday's close
SEQ = A + G
lo = min(c[2] for c in SEQ); hi = max(c[1] for c in SEQ); mid = (lo + hi) / 2
SEQ = [tuple(v - mid for v in c) for c in SEQ]; fc -= mid
Y0 = 1230; U = 520 / (hi - lo)
FC = (fc, "LAST CLOSE", "muted")
def gapmark(d, k):
    # vertical bracket between Friday close and the first Sunday open, in the empty slot after candle 7
    x = 110 + 7 * 66 - 6
    y1 = int(Y0 - fc * U); y2 = int(Y0 - SEQ[7][0] * U)
    d.line([x, y1, x, y2], fill=P["accent"], width=6)
    d.line([x - 14, y2, x + 14, y2], fill=P["accent"], width=6); d.line([x - 14, y1, x + 14, y1], fill=P["accent"], width=6)
    d.text((x - 60, y2 - 60), "GAP", font=font(B, 40), fill=P["accent"])
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, lines=(), gap=False, hs=74):
    n = int(dur * FPS); end = upto or len(SEQ); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        for v, lab, col in lines: dashed(d, int(Y0 - v * U), lab, P[col])
        # skip one slot between Friday and Sunday candles (the weekend)
        draw_candles(d, P, SEQ[:7], min(prog, 7), Y0, U)
        if prog > 7: draw_candles(d, P, SEQ[7:], prog - 7, Y0, U, x0=110 + 8 * 66)
        if gap: gapmark(d, k)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("reopen.mp4", [
    sc(3.6, "6 PM ET tonight: ES reopens.", "Where will the first print land?", None, start=3.0, upto=7, hs=80),
    sc(3.2, "Mark the last close before the break.", None, "STEP 1", start=7, upto=7, lines=[FC]),
    sc(3.6, "The first print can open away from it.", "That space is a gap.", "6 PM ET", start=7, upto=10, lines=[FC], gap=True),
    sc(3.6, "Above, below, or right on it.", "Know where it opened before you trade it.", "STEP 2", start=10, upto=12, lines=[FC], gap=True),
    sc(3.4, "Then I wait for my setup.", "Stop 3.5 to 4 points from entry.", "MY RULE", start=12, upto=12, lines=[FC], gap=True)])
