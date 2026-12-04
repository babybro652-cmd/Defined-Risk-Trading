"""Fri 12/4 daily cards. Forest palette (week of 11/30, new vs graphite/navy/light). Chart printing + hook at frame 0.
Usage: python3 make_cards.py  -> levels.mp4 (TikTok 7 AM), risk-math.mp4 (IG 12:30 PM)"""
exec(open("_base.py").read())
FOREST = dict(bg_top=(14, 44, 36), bg_bot=(6, 24, 20), grid=(30, 70, 58), text=(248, 244, 232), muted=(186, 204, 190),
              accent=(255, 138, 92), up=(120, 220, 160), down=(240, 110, 110), panel=(8, 30, 24, 215))
P = FOREST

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

s = walk(14, 1204, 0.0, 0.0)
hi = max(c[1] for c in s[:8]); lo = min(c[2] for c in s[:8])
HI, LO = (hi, "YESTERDAY'S HIGH"), (lo, "YESTERDAY'S LOW")
render("levels.mp4", [
    scene_lines(P, 3.4, s, None, "2 lines on ES before 9:30 AM.", "2 minutes. Every morning.", start=4.0, hs=84),
    scene_lines(P, 3.4, s, "LINE 1", "Yesterday's high.", "The top of the last full session.", [HI], start=6.0),
    scene_lines(P, 3.4, s, "LINE 2", "Yesterday's low.", "The bottom of the same session.", [HI, LO], start=8.0),
    scene_lines(P, 3.8, s, "WHY", "Price tends to come back and test them.", "Know where they sit before the open.", [HI, LO], start=10.0),
    scene_lines(P, 3.4, s, None, "Define your risk. Wait for your setup.", None, [HI, LO], start=12.0, hs=80)])

r = walk(14, 412, 0.0, 0.1)
render("risk-math.mp4", [
    scene_lines(P, 3.4, r, None, "2 ES. 4 point stop. $400.", "I know that number before I click.", start=4.0, hs=84),
    scene_lines(P, 3.4, r, "THE MATH", "ES moves $50 per point, per contract.", None, start=6.0),
    scene_lines(P, 3.6, r, "4 POINTS", "4 x $50 x 2 contracts = $400 at risk.", None, start=8.0),
    scene_lines(P, 3.6, r, "3.5 POINTS", "3.5 x $50 x 2 contracts = $350 at risk.", None, start=10.0),
    scene_lines(P, 3.6, r, "MY DAY", "Max risk for the whole day: $1,000.", None, start=12.0),
    scene_lines(P, 3.2, r, None, "Define your risk. Wait for your setup.", None, start=13.5, hs=80)])
