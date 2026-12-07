"""Mon 12/7 daily card. PLUM palette (week of 12/7, new after forest). Chart printing + hook at frame 0.
Usage: python3 make_cards.py  -> overnight.mp4 (TikTok 7 AM)"""
exec(open("_base.py").read())
PLUM = dict(bg_top=(44, 26, 62), bg_bot=(20, 12, 32), grid=(70, 50, 92), text=(250, 246, 252), muted=(196, 182, 212),
            accent=(110, 196, 255), up=(120, 222, 172), down=(255, 118, 140), panel=(24, 14, 38, 215))
P = PLUM

def scene_lines(P, dur, seq, label, head, sub=None, lines=(), start=4.0, y_mid=1230, unit=55, hs=74, ls=40):
    n = int(dur * FPS); end = len(seq); base = background(P)
    for k in range(n):
        prog = min(end, start + (end - start) * min(1.0, k / (n * 0.8)) + 0.35)
        im = base.copy(); d = ImageDraw.Draw(im)
        draw_candles(d, P, seq, prog, y_mid, unit)
        for v, lab in lines:
            y = int(y_mid - v * unit); f = font(B, 32); tw = d.textlength(lab, font=f)
            dashed(d, y, "", P["accent"]); d.rounded_rectangle([W - 70 - tw - 16, y + 6, W - 54, y + 52], radius=8, fill=P["bg_bot"])
            d.text((W - 62 - tw, y + 12), lab, font=f, fill=P["accent"])
        text_panel(im, P, label, head, sub, hs, ls); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)

s = walk(14, 1207, 0.0, 0.0)
hi = max(c[1] for c in s); lo = min(c[2] for c in s)
HI, LO = (hi, "OVERNIGHT HIGH"), (lo, "OVERNIGHT LOW")
render("overnight.mp4", [
    scene_lines(P, 3.4, s, None, "2 numbers on ES before the 9:30 AM ET open.", "The overnight high and low.", start=4.0, hs=80),
    scene_lines(P, 3.6, s, "OVERNIGHT", "6 PM ET reopen to 9:30 AM ET.", "Asia, then London, before New York.", start=6.5),
    scene_lines(P, 3.2, s, "MARK 1", "The overnight high.", None, [HI], start=9.0),
    scene_lines(P, 3.2, s, "MARK 2", "The overnight low.", None, [HI, LO], start=11.0),
    scene_lines(P, 3.6, s, "THEN", "Watch what price does when New York gets there.", None, [HI, LO], start=12.5),
    scene_lines(P, 3.2, s, None, "Define your risk. Wait for your setup.", None, [HI, LO], start=13.5, hs=80)])
