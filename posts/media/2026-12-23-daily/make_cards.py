"""Wed 12/23 TikTok card (moved from 7 AM to 12 PM, run started late). SLATE palette (new, week of 12/21):
dark slate chart, magenta accent, mint/rose candles. Chart printing + hook at frame 0.
Concept: 9:30 to 10 AM ET on ES, mostly watching; small trade only if the setup shows (Tim, 11/13).
Usage: python3 make_cards.py -> open.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(40, 44, 54), bg_bot=(22, 25, 32), grid=(58, 63, 76), text=(240, 242, 246), muted=(160, 168, 182),
         accent=(236, 72, 153), up=(52, 211, 153), down=(251, 113, 133), panel=(30, 33, 42, 220))
s = [(0.0, 0.5, -0.4, 0.2), (0.2, 0.6, -0.1, 0.4), (0.4, 0.5, -0.2, 0.1), (0.1, 0.3, -0.3, -0.1),
     (-0.1, 1.6, -0.3, 1.3), (1.3, 1.5, -0.9, -0.6), (-0.6, 0.9, -1.4, 0.7), (0.7, 1.9, 0.2, 0.4), (0.4, 0.6, -1.5, -1.2),
     (-1.2, 0.3, -1.4, 0.1), (0.1, 0.9, -0.1, 0.7), (0.7, 1.4, 0.5, 1.2), (1.2, 1.9, 1.0, 1.7), (1.7, 2.2, 1.4, 2.0)]
Y0, UNIT = 1240, 110
DIV = [(4, "9:30"), (10, "10:00")]
def xof(i): return 110 + i * 66 - 11
def sc(dur, head, sub=None, label=None, start=4.0, upto=None, divs=0, hs=74):
    n = int(dur * FPS); end = upto or len(s); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im); f = font(B, 32)
        for i, name in DIV[:divs]:
            x = xof(i)
            for yy in range(840, 1640, 36): d.line([x, yy, x, yy + 18], fill=P["accent"], width=3)
            d.text((x + 10, 1650), name, font=f, fill=P["accent"])
        draw_candles(d, P, s, prog, Y0, UNIT)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
render("open.mp4", [
    sc(3.6, "The first 30 minutes after the ES open, I'm mostly watching.", None, start=2.5, upto=5, divs=1, hs=72),
    sc(3.4, "9:30 AM ET: New York opens.", "Price can swing hard both ways.", "STEP 1", start=5.0, upto=8, divs=1),
    sc(3.4, "Before 10 AM ET, I mostly watch.", "No setup, no trade.", "STEP 2", start=8.0, upto=10, divs=1),
    sc(3.6, "Setup shows before 10? Small trade only.", "It has to confirm first.", "STEP 3", start=10, upto=12, divs=2),
    sc(3.4, "Same hard stop every time.", "3.5 to 4 points from entry.", "STEP 4", start=12, upto=14, divs=2),
    sc(3.0, "Define your risk. Wait for your setup.", None, None, start=14, upto=14, divs=2, hs=80)])
