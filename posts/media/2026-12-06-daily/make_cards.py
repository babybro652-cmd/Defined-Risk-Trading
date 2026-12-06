"""Sun 12/6 daily cards. Forest palette (week of 11/30, last day). Chart printing + hook at frame 0.
Usage: python3 make_cards.py  -> sunday-prep.mp4 (IG 12:30 PM), lunch-clock.mp4 (FB 5 PM)"""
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

s = walk(14, 1206, 0.0, 0.0)
hi = max(c[1] for c in s); lo = min(c[2] for c in s)
HI, LO = (hi, "LAST WEEK'S HIGH"), (lo, "LAST WEEK'S LOW")
render("sunday-prep.mp4", [
    scene_lines(P, 3.4, s, None, "3 marks on ES before Sunday 6 PM ET.", "Done before the first candle prints.", start=4.0, hs=80),
    scene_lines(P, 3.4, s, "MARK 1", "Last week's high.", None, [HI], start=7.0),
    scene_lines(P, 3.4, s, "MARK 2", "Last week's low.", None, [HI, LO], start=9.0),
    scene_lines(P, 3.8, s, "MARK 3", "Your max loss for Monday.", "Write the number down before the open.", [HI, LO], start=11.0),
    scene_lines(P, 3.6, s, "WHY", "2 lines show where price has been.", "1 number tells you when you're done.", [HI, LO], start=12.5),
    scene_lines(P, 3.2, s, None, "Define your risk. Wait for your setup.", None, [HI, LO], start=13.5, hs=80)])

r = walk(14, 1606, 0.0, 0.05)
render("lunch-clock.mp4", [
    scene_lines(P, 3.4, r, None, "6:00 AM to 4:30 PM, Monday to Friday.", "My trading fits around a full-time job.", start=4.0, hs=80),
    scene_lines(P, 3.6, r, "LUNCH", "About 10 AM, I check the ES chart.", "Sometimes I take a trade.", start=6.0),
    scene_lines(P, 3.6, r, "BREAK ENDS", "The phone goes away.", "Phones aren't allowed on the floor.", start=8.0),
    scene_lines(P, 3.6, r, "THE UPSIDE", "The clock is a hard stop on screen time.", None, start=10.0),
    scene_lines(P, 3.6, r, "NIGHT", "Trade review after my son is asleep.", None, start=12.0),
    scene_lines(P, 3.2, r, None, "Define your risk. Wait for your setup.", None, start=13.5, hs=80)])
