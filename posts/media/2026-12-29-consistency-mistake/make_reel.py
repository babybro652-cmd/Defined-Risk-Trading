"""Consistency rule, real example from Tim's 50K eval (Tue 12/29). Companion to prop stages Part 3.
EMBER palette (dark plum + amber), progress-to-target diagram (not the day bars of Part 3).
No firm name, no account number, no dashboard. Usage: python3 make_reel.py -> reel.mp4"""
exec(open("_base.py").read())
P = dict(bg_top=(38, 24, 46), bg_bot=(16, 10, 22), grid=(60, 42, 70), text=(250, 244, 236), muted=(196, 176, 190),
         accent=(250, 176, 64), up=(86, 214, 140), down=(244, 104, 104), panel=(22, 12, 28, 220))
MAXV = 5553.0
X0, X1 = 110, 900
def money(v): return ("-" if v < 0 else "") + "${:,.0f}".format(abs(v))
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def diagram(d, s, k):
    """s: dict profit, target, old (show $3,000 marker), big (show biggest-day bar), loss (red slice), pulse."""
    f_lab, f_num, f_small = font(B, 36), font(B, 52), font(B, 32)
    sx = lambda v: X0 + (X1 - X0) * max(0.0, v) / MAXV
    # profit track
    y = 960
    d.text((X0, y - 70), "PROFIT", font=f_lab, fill=P["muted"])
    d.rounded_rectangle([X0, y, X1, y + 70], radius=18, fill=(64, 48, 74))
    fill_col = P["up"]
    if s["profit"] > 1: d.rounded_rectangle([X0, y, max(X0 + 36, sx(s["profit"])), y + 70], radius=18, fill=fill_col)
    if s.get("loss"):
        a, b = sx(s["profit"]), sx(s["profit"] + s["loss"])
        if b - a > 2: d.rectangle([a, y + 8, b, y + 62], outline=P["down"], width=5)
    # target marker
    tx = sx(s["target"]); pul = 6 * np.sin(k / 6.0) if s.get("pulse") else 0
    d.line([tx, y - 30 - pul, tx, y + 100 + pul], fill=P["accent"], width=7)
    tl = "TARGET " + money(s.get("shown", (0, s["target"]))[1]); tw = d.textlength(tl, font=f_small)
    d.text((min(tx - tw / 2, X1 + 60 - tw), y + 112), tl, font=f_small, fill=P["accent"])
    if s.get("old"):
        ox = sx(3000)
        for yy in range(y - 20, y + 92, 18): d.line([ox, yy, ox, yy + 9], fill=P["muted"], width=4)
        d.text((ox - 60, y - 66), "$3,000", font=f_small, fill=P["muted"])
    if not s.get("nonum"):
        sp, st = s.get("shown", (s["profit"], s["target"]))
        d.text((X0, y + 112), money(sp) + " made", font=font(B, 40), fill=P["text"])
        togo = st - sp
        d.text((X0, y + 190), money(togo) + " to go", font=f_num, fill=P["down"] if s.get("worse") else P["text"])
    # biggest day bar
    if s.get("big"):
        yb = 1330
        d.text((X0, yb - 62), "BIGGEST DAY (MONDAY)", font=f_lab, fill=P["muted"])
        d.rounded_rectangle([X0, yb, sx(2221 * s["big"]), yb + 56], radius=14, fill=P["accent"])
        d.text((X0, yb + 76), "$2,221 / 0.40 = $5,553 target", font=font(B, 40), fill=P["text"])
    if s.get("even"):
        yb = 1330; n = 4
        d.text((X0, yb - 62), "SMALLER GREEN DAYS", font=f_lab, fill=P["muted"])
        for i in range(n):
            w = sx(700) - X0; x = X0 + i * (w + 20); g = ease(s["even"] * n - i)
            if g > 0: d.rounded_rectangle([x, yb + 56 - int(56 * g), x + w, yb + 56], radius=10, fill=P["up"])
        d.text((X0, yb + 76), "About $600-800 a day, then stop", font=font(B, 40), fill=P["text"])

def card(dur, label, head, sub, a, b, hs=70):
    """Animate state a -> b over the first 65% of the card; numbers interpolate."""
    n = int(dur * FPS); base = background(P)
    for k in range(n):
        t = ease(k / (n * 0.65) + (0.12 if k == 0 else 0))
        s = dict(b)
        for key in ("profit", "target", "big", "even"):
            if key in a or key in b:
                s[key] = a.get(key, 0) + (b.get(key, 0) - a.get(key, 0)) * t
        # numbers on screen are never in-between values: show the real start state, then the real end state
        src = a if t < 0.5 else b
        s["shown"] = (src.get("profit", 0), src.get("target", 0))
        im = base.copy(); d = ImageDraw.Draw(im)
        diagram(d, s, k)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)

S0 = dict(profit=3791, target=5553)
S1 = dict(profit=2571, target=5553, loss=1220, worse=True)
cards = [
    card(3.0, "MY 50K EVAL, THIS MORNING", "I tried to fix a prop rule by losing money.", "It made things worse. Here's the math.",
         dict(S0), dict(S1, pulse=True), hs=74),
    card(2.8, "EVAL = THE TEST", "An eval is a prop firm's test account.", "Profit target = what you must make to pass. Mine started at $3,000.",
         dict(profit=600, target=3000, nonum=True), dict(profit=1500, target=3000, nonum=True)),
    card(2.8, "CONSISTENCY RULE", "No single day can be more than 40% of your total profit.", "Go over it and the target goes up.",
         dict(profit=1500, target=3000, nonum=True), dict(profit=1500, target=3000, nonum=True, pulse=True), hs=66),
    card(3.2, "MONDAY", "I made $2,221 in one day.", "That pushed my target from $3,000 to $5,553.",
         dict(profit=1570, target=3000, big=0), dict(profit=3791, target=5553, old=True, big=1, pulse=True)),
    card(2.8, "BEFORE TODAY", "$3,791 made. $1,762 to go.", "But Monday was 59% of it. Over the 40% line.",
         dict(S0, big=1), dict(S0, big=1), hs=74),
    card(3.4, "THIS MORNING", "I thought losing some would fix it. I traded to my daily loss limit.", "Daily loss limit = the most you can lose in 1 day. About -$1,220.",
         dict(S0), dict(S1), hs=62),
    card(3.0, "THE RESULT", "$2,571 made. Target still $5,553.", "$2,982 to go. Further away, not closer.",
         dict(S1, big=1), dict(S1, big=1, pulse=True), hs=72),
    card(3.0, "WHY", "The target comes from my biggest day. Losses don't lower it.", "Losing on purpose only adds distance.",
         dict(S1, big=1), dict(S1, big=1), hs=64),
    card(3.2, "THE FIX", "Smaller green days, each under the biggest day.", "Stop for the day around there.",
         dict(S1, even=0), dict(S1, even=1), hs=68),
    card(3.0, "LESSON", "I made this mistake so you don't have to.", "The account is still active. The fix from here: small, even days.",
         dict(S1, even=1), dict(S1, even=1, pulse=True), hs=70),
]
render("reel.mp4", cards)
print("rendered reel.mp4")
