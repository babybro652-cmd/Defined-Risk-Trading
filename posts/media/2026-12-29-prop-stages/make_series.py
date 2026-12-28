"""Prop firm stages series, 4 parts (Tue 12/29 to Fri 1/1). FOREST palette (week of 12/28).
Generic education, no firm names. Chart or bars moving at frame 0, hook text at frame 0.
Usage: python3 make_series.py [1|2|3|4] -> part1.mp4 ... part4.mp4"""
import sys
exec(open("_base.py").read())
P = dict(bg_top=(14, 44, 36), bg_bot=(6, 24, 20), grid=(30, 66, 56), text=(238, 248, 242), muted=(150, 190, 176),
         accent=(96, 175, 250), up=(74, 222, 128), down=(248, 113, 113), panel=(8, 30, 24, 215))
WARN = (250, 204, 90)

def path(closes, seed):
    rng = np.random.default_rng(seed); out = []; p = closes[0] - 0.6
    for c in closes:
        h = max(p, c) + abs(rng.normal(0, 0.3)); l = min(p, c) - abs(rng.normal(0, 0.3)); out.append((p, h, l, c)); p = c
    return out
UPPATH = [0.5, 1.4, 1.0, 2.2, 3.1, 2.6, 3.6, 4.4, 3.9, 3.2, 3.8, 4.9, 5.6, 6.2]
def prep(seed, drift, n=14, span=480, closes=None):
    A = path(closes, seed) if closes else walk(n, seed, 0.0, drift)
    lo = min(c[2] for c in A); hi = max(c[1] for c in A); mid = (lo + hi) / 2
    return [tuple(v - mid for v in c) for c in A], span / (hi - lo)

def sc(A, U, dur, head, sub=None, label=None, start=4.0, upto=None, hs=72, lines=None, Y0=1230):
    """lines: function(prog) -> list of (value, label, color)"""
    n = int(dur * FPS); end = upto or len(A); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        if lines:
            for v, lab, col in lines(prog): dashed(d, int(Y0 - v * U), lab, col)
        draw_candles(d, P, A, prog, Y0, U)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)

def part1():
    A, U = prep(2912, 0, closes=UPPATH)
    return [
        sc(A, U, 3.6, "Most prop firms run in 3 stages.", "Here's what changes at each one.", "PART 1 OF 4", start=3.0, upto=5, hs=82),
        sc(A, U, 3.8, "You start with a fixed profit target to pass.", "Example: $3,000 on a 50K. Simulated, no payouts yet.", "STAGE 1: EVALUATION", start=5, upto=6),
        sc(A, U, 3.8, "Daily loss limit, max drawdown, minimum days, consistency.", "Break one and the eval ends or resets.", "STAGE 1 RULES", start=6, upto=8, hs=66),
        sc(A, U, 3.8, "One day too big and the consistency rule raises your target.", "Part 3 shows the math.", "THE CATCH", start=8, upto=9, hs=66),
        sc(A, U, 3.8, "Pass and you get a funded account. Payouts start here.", "At many firms it's still simulated.", "STAGE 2: FUNDED", start=9, upto=11),
        sc(A, U, 3.6, "Payouts follow their own rules.", "Buffers, minimum days, consistency, caps.", "STAGE 2: PAYOUTS", start=11, upto=13),
        sc(A, U, 3.8, "Some firms move steady traders to live capital or bigger accounts.", "Each firm sets its own path.", "STAGE 3: LIVE OR SCALING", start=12, upto=14, hs=66),
        sc(A, U, 3.6, "Rules vary by firm. Read yours first.", "Next: the 2 drawdown types.", "BEFORE DAY 1", start=14, upto=14)]

def part2():
    A, U = prep(3012, 0, closes=UPPATH, span=420)
    start_floor = A[0][0] - (max(c[1] for c in A) - A[0][0]) * 0.75
    def static(prog): return [(start_floor, "FLOOR", P["down"])]
    def eod(prog):
        # floor steps up only from closes at day breaks (every 5 candles here)
        i = int(prog); closes = [A[j][3] for j in range(0, min(i, len(A))) if (j + 1) % 5 == 0]
        best = max([A[0][0]] + closes)
        return [(min(start_floor + max(0, best - A[0][0]), A[0][0]), "FLOOR (END OF DAY)", P["down"])]
    def intra(prog):
        i = max(1, int(prog)); peak = max(c[1] for c in A[:i])
        return [(min(start_floor + max(0, peak - A[0][0]), A[0][0]), "FLOOR (INTRADAY)", WARN)]
    S = lambda *x, **k: sc(*x, Y0=1080, **k)
    return [
        S(A, U, 3.6, "Same drawdown size. Two different rules.", "Know which one you have.", "PART 2 OF 4: DRAWDOWN", start=3.0, upto=5, hs=80, lines=static),
        S(A, U, 3.6, "Every account has a floor. Touch it and it's done.", "That floor is your max loss.", "MAX LOSS", start=5, upto=7, lines=static),
        S(A, U, 4.0, "End of day trailing: the floor moves up from your closing balance.", "Open profit during the day doesn't move it.", "TYPE 1", start=2, upto=14, hs=64, lines=eod),
        S(A, U, 4.0, "Intraday trailing: the floor follows your highest open profit.", "Even in the middle of a trade.", "TYPE 2", start=2, upto=14, hs=64, lines=intra),
        S(A, U, 4.0, "Up $800 open, then the trade closes flat.", "Intraday: your room shrank $800. End of day: no change.", "EXAMPLE", start=14, upto=14, hs=70, lines=intra),
        S(A, U, 3.6, "Many firms stop the trail at a set level.", "Next: the consistency rule.", "RULES VARY BY FIRM", start=14, upto=14, lines=intra)]

DAYS = [420, 2456, 310, -180, 560, 460]
FIX = DAYS + [360] * 6
def bars(dur, head, sub, label, days, show, hs=72, line_pct=None, hi_best=False, grow=None):
    n = int(dur * FPS); base = background(P)
    y_mid, unit = 1500, 620 / 2600
    for k in range(n):
        im = base.copy(); d = ImageDraw.Draw(im)
        t = min(1.0, k / (n * 0.7))
        cnt = show if grow is None else grow[0] + (grow[1] - grow[0]) * t
        bw = 52 if len(days) > 6 else 90; gap = 18 if len(days) > 6 else 40
        x0 = 110
        for i, v in enumerate(days):
            if i >= cnt: break
            frac = min(1.0, cnt - i)
            vv = v * frac; x = x0 + i * (bw + gap)
            col = P["down"] if v < 0 else (WARN if (hi_best and v == max(days)) else P["up"])
            t1, b1 = sorted([int(y_mid - vv * unit), y_mid]); d.rectangle([x, t1, x + bw, max(b1, t1 + 3)], fill=col)
        d.line([90, y_mid, W - 90, y_mid], fill=P["muted"], width=3)
        if line_pct:
            tot = sum(days[:int(cnt)]) if grow else sum(days)
            dashed(d, int(y_mid - tot * line_pct * unit), "40% OF TOTAL", P["accent"])
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)

def part3():
    return [
        bars(3.8, "$3,000 target. $4,026 made. Eval still not passed.", "The consistency rule.", "PART 3 OF 4", DAYS, 0, hs=72, grow=(2.2, 6)),
        bars(3.6, "You start with a fixed profit target.", "This example: $3,000 on a 50K.", "THE TARGET", DAYS, 6, hs=72),
        bars(3.8, "Many evals cap your best day at a share of total profit.", "This example: 40%.", "THE RULE", DAYS, 6, hs=66, line_pct=0.40),
        bars(3.8, "Best day $2,456 of $4,026 total = 61%.", "Over the 40% line.", "THE MATH", DAYS, 6, line_pct=0.40, hi_best=True),
        bars(4.2, "$2,456 / 0.40 = $6,140. That's the new target.", "$2,114 left, with $3,000 already passed.", "THE TARGET MOVED", DAYS, 6, hs=68, line_pct=0.40, hi_best=True),
        bars(4.0, "Lose on purpose? Total drops, so the best day's share goes up.", "Lose $500: $2,456 / $3,526 = about 70%.", "WHY LOSING DOESN'T HELP", DAYS, 6, hs=62, line_pct=0.40, hi_best=True),
        bars(3.8, "Push a big day to catch up? That day becomes the new best day.", "And the daily loss limit still applies.", "THE OTHER TRAP", DAYS, 6, hs=62, line_pct=0.40, hi_best=True),
        bars(4.2, "The fix: smaller, even days.", "6 days near $360 gets to about $6,186. Best day = 39.7%.", "THE FIX", FIX, 6, line_pct=0.40, hi_best=True, grow=(6, 12)),
        bars(3.4, "Rules vary by firm. Check how yours measures it.", "Next: payouts.", "READ YOUR RULES", FIX, 12, hs=68, line_pct=0.40, hi_best=True)]

def part4():
    A, U = prep(3112, 0, closes=[0.4, 1.2, 0.8, 1.9, 2.7, 2.2, 3.3, 4.0, 3.5, 4.6, 4.1, 5.2, 5.9, 6.5])
    floor = min(c[2] for c in A) - 0.6; buf = floor + (max(c[1] for c in A) - floor) * 0.55
    def fl(prog): return [(floor, "FLOOR", P["down"])]
    def fb(prog): return [(floor, "FLOOR", P["down"]), (buf, "BUFFER", P["accent"])]
    return [
        sc(A, U, 3.6, "You passed the eval. Here's what changes.", "The funded stage.", "PART 4 OF 4: FUNDED", start=3.0, upto=5, hs=78, lines=fl),
        sc(A, U, 3.8, "Payouts start here, with their own rules.", "Minimum days, minimum profit, a request window.", "PAYOUT RULES", start=5, upto=7, lines=fl),
        sc(A, U, 3.8, "Many firms want a cushion above the floor before payout 1.", "That cushion is the buffer.", "BUFFER", start=7, upto=10, hs=66, lines=fb),
        sc(A, U, 3.6, "Some firms check consistency again before each payout.", None, "CONSISTENCY AGAIN", start=10, upto=12, hs=68, lines=fb),
        sc(A, U, 3.8, "Early payouts can be capped. You keep a split, the firm keeps the rest.", None, "CAPS AND SPLITS", start=12, upto=14, hs=62, lines=fb),
        sc(A, U, 3.8, "At many firms, funded is still simulated. You can still get paid.", "Live capital or bigger accounts can come later.", "STILL SIM", start=13, upto=14, hs=68, lines=fb),
        sc(A, U, 3.6, "Same job as day 1: define your risk first.", "Read your firm's payout rules.", "THE TAKEAWAY", start=14, upto=14, lines=fb)]

parts = {"1": part1, "2": part2, "3": part3, "4": part4}
for p in (sys.argv[1:] or list(parts)):
    render(f"part{p}.mp4", parts[p]())
    print("rendered", p)
