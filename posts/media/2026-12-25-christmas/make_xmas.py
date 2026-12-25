"""Fri 12/25 Merry Christmas reel (IG/FB/TikTok). Candle 'tree' builds row by row with snow falling, gold star at the end.
No dates, prices, P&L, people or photos. Usage: python3 make_xmas.py -> xmas.mp4"""
exec(open("_base.py").read())
import math
P = dict(bg_top=(14, 40, 34), bg_bot=(6, 18, 16), grid=(30, 62, 54), text=(246, 242, 232), muted=(196, 206, 196),
         accent=(232, 186, 74), up=(64, 200, 120), down=(226, 76, 76), panel=(8, 26, 22, 215))
rng = np.random.default_rng(1225)
SNOW = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 6), rng.uniform(40, 110), rng.uniform(0, 6.28)) for _ in range(140)]
# tree: rows from top (1 candle) to bottom (7 candles); each row a list of (x, body_top, body_bot, wick_top, wick_bot, up)
ROWS = []
top_y, row_h, cw, gap = 830, 96, 40, 18
for r in range(7):
    n = r + 1; y = top_y + r * row_h; x0 = W / 2 - (n * cw + (n - 1) * gap) / 2; row = []
    for i in range(n):
        x = x0 + i * (cw + gap); up = (r + i) % 3 != 1
        bt = y + 14 + rng.uniform(0, 10); bb = y + row_h - 22 - rng.uniform(0, 10)
        row.append((x, bt, bb, y + rng.uniform(0, 8), y + row_h - rng.uniform(0, 8), up))
    ROWS.append(row)
TRUNK = (W / 2 - 22, top_y + 7 * row_h, W / 2 + 22, top_y + 7 * row_h + 90)
def star(d, cx, cy, R, col):
    pts = [(cx + (R if k % 2 == 0 else R * 0.42) * math.sin(k * math.pi / 5), cy - (R if k % 2 == 0 else R * 0.42) * math.cos(k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=col)
def frame(t, rows_shown, star_a, base):
    im = base.copy(); d = ImageDraw.Draw(im)
    full = int(rows_shown); frac = rows_shown - full
    for r, row in enumerate(ROWS):
        if r > full or (r == full and frac <= 0): break
        g = 1.0 if r < full else frac
        for (x, bt, bb, wt, wb, up) in row:
            col = P["up"] if up else P["down"]; cx = x + cw / 2; mid = (bt + bb) / 2
            d.line([cx, mid - (mid - wt) * g, cx, mid + (wb - mid) * g], fill=col, width=4)
            d.rectangle([x, mid - (mid - bt) * g, x + cw, mid + (bb - mid) * g], fill=col)
    if rows_shown >= 7: d.rectangle(TRUNK, fill=(120, 84, 50))
    if star_a > 0:
        a = min(1.0, star_a); R = 46 * a; star(d, W / 2, top_y - 40, R, P["accent"])
    for (sx, sy, sr, sp, ph) in SNOW:
        y = (sy + sp * t) % H; x = sx + 18 * math.sin(t * 0.8 + ph)
        d.ellipse([x - sr, y - sr, x + sr, y + sr], fill=(236, 240, 244))
    return im
T = [0.0]
def sc(dur, head, sub=None, label=None, r0=2.0, r1=None, s0=0.0, s1=0.0, hs=74):
    n = int(dur * FPS); r1 = r0 if r1 is None else r1; base = background(P)
    for k in range(n):
        u = min(1.0, k / (n * 0.8)); t = T[0] + k / FPS
        im = frame(t, r0 + (r1 - r0) * u, s0 + (s1 - s0) * u, base)
        text_panel(im, P, label, head, sub, hs, 40); handle(ImageDraw.Draw(im), P)
        yield np.asarray(im)
    T[0] += dur
render("xmas.mp4", [
    sc(3.6, "Merry Christmas from Defined Risk Trading.", None, None, r0=2.4, r1=3.2, hs=80),
    sc(3.4, "Thank you for being here this year.", "Every view, save and question helped.", "THANK YOU", r0=3.2, r1=4.4),
    sc(3.2, "The market's closed. So is the chart.", "Today is for family and rest.", "DAY OFF", r0=4.4, r1=5.6),
    sc(3.6, "New year, same first step.", "Define your risk before you take the trade.", "NEXT YEAR", r0=5.6, r1=7.0),
    sc(3.4, "Merry Christmas.", "See you when the market opens.", None, r0=7.0, r1=7.0, s0=0.0, s1=1.0, hs=90)])
