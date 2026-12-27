"""Sun 12/27 IG 12:30 PM + FB 5 PM reel. SLATE palette (week of 12/21). Chart printing + hook at frame 0.
Concept: the week ahead around a full-time job (DAY JOB FACTS + HOW TIM TRADES only).
Usage: python3 make_reels.py -> week.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
A = walk(14, 2713, 0.0, 0.04)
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
render("week.mp4", [
    sc(3.4, "ES reopens tonight at 6 PM ET.", "I trade around a full-time job.", "THE WEEK AHEAD", start=3.0, upto=5, hs=80),
    sc(3.2, "Full-time job, 6:00 AM to 4:30 PM.", "Monday to Friday.", "THE JOB", start=5, upto=7),
    sc(3.4, "Some days: a chart check on lunch, about 10 AM ET.", None, "LUNCH", start=7, upto=9),
    sc(3.2, "Break ends, phone goes away.", "No phones on the floor.", "HARD STOP", start=9, upto=10),
    sc(3.6, "Stop 3.5 to 4 points from entry.", "1 or 2 good trades. $1,000 max risk a day.", "THE RULES", start=10, upto=12),
    sc(3.6, "Night review after my son's bedtime.", "Then do it again.", "THE NIGHT", start=12, upto=14)])
