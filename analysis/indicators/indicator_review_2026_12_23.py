#!/usr/bin/env python3
"""Indicator review, 12/23/2026 (private; indicator names fine here, never in public copy).

New window since the 11/18 report: 11/19-12/23. Read-only exports of the sheets (no sheet edited):
  data/crt_pro_trades_2026-11-19_to_12-23.csv         CRT Trade Tracker / CRT Pro Trades (rows 823-1179)
  data/crt_pro_vmap_new_settings_2026-11-24_to_12-23.csv   CRT Pro VMap, new settings (Tim 11/18), closed rows
  data/forward_test_log_566_to_1134.txt                CRT Forward Test Log #566-#1134 (times Central)
Bars: data/es_bars_{1m,2m,5m}.csv.gz (merged from Yahoo 12/23). Scoring reuses indicator_analysis.py:
  entry = logged entry for tracker trades; Div from the label close (pivot + 5 1m bars); CRT tags at the
  close of the bar before the tag; fixed 4 pt (and 3.5 pt) stop from ENTRY, 8 pt target, 120 min cap.
  Ambiguous coarse bars count as losses (conservative), same as the 11/18 main tables.
Pooled season numbers add the 11/18 per-trade scores (data/bar_scores_2026-11-18.csv). Old VMap rows are
NOT pooled (settings changed 11/18).
Run: python3 indicator_review_2026_12_23.py  -> out/indicator-review-tables-2026-12-23.md
"""
import csv, os, math, datetime as dt
from collections import defaultdict, Counter
import indicator_analysis as ia

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, 'data')
MID = '2026-12-05'          # halves: 11/19-12/4 vs 12/7-12/23
TIM = ia.TIM
TYP = {'BuD': 'Bull Div', 'BeD': 'Bear Div', 'CBu': 'CRT Bull', 'CBe': 'CRT Bear', 'BUY': 'BUY', 'SELL': 'SELL'}
RES_R = {'STOPPED': -1, 'STOPPED_(BE)': 0, 'TP1_HIT': 1, 'TP2_HIT': 2, 'TP3_HIT': 3, 'STOPPED_(TRAIL)': 1}

def T(d, t): return ia.tparse(d, t)

def load_pro():
    out = []
    for r in csv.DictReader(open(os.path.join(DATA, 'crt_pro_trades_2026-11-19_to_12-23.csv'))):
        side = 'LONG' if r['side'] == 'L' else 'SHORT'; e = float(r['entry']); k = float(r['risk']); s = 1 if side == 'LONG' else -1
        x = dict(src='crtpro', date=r['date'], time=T(r['date'], r['time_et']), side=side, entry=e, risk=k,
                 sl=e - s*k, tp1=e + s*k, tp3=e + 3*s*k, tpr=int(r['tp_reached']), reason=r['exit_reason'],
                 R=float(r['R']), result=r['result'])
        x['xtime'] = T(r['date'], r['exit_time_et'])
        out.append(x)
    return out

def load_vmap():
    out = []
    for r in csv.DictReader(open(os.path.join(DATA, 'crt_pro_vmap_new_settings_2026-11-24_to_12-23.csv'))):
        side = 'LONG' if r['side'] == 'L' else 'SHORT'
        out.append(dict(src='vmap', date=r['date'], time=T(r['date'], r['time_et']), side=side, entry=float(r['entry']),
                        risk=4.0, R=float(r['R']), result=r['result'], setup=r['setup']))
    return out

def load_fwd():
    sig = []
    for line in open(os.path.join(DATA, 'forward_test_log_566_to_1134.txt')).read().splitlines()[1:]:
        p = line.split()
        n, d, t, ty = int(p[0]), p[1], p[2], TYP[p[3]]
        x = dict(n=n, date=d, typ=ty, time=T(d, t) + dt.timedelta(hours=1))   # Central -> ET
        if ty in ('BUY', 'SELL'):
            x.update(entry=float(p[4]), sl=float(p[5]), res=p[8] if p[8] != '-' else '')
        else:
            x['G'] = float(p[4])
        sig.append(x)
    return sig

def score(xs, key_entry_start):
    for x in xs:
        e, st = key_entry_start(x)
        x['entry'] = e
        for k, stop in (('b48', 4), ('b358', 3.5)):
            ia.br(x, k, x['side'], e, st, stop, 8) if st else x.update({k: None})

def st(xs, key='b48'):
    v = [x[key] for x in xs if x.get(key)]
    if not v: return dict(n=0, win=0, R=0, net=0, per=0, se=0)
    R = [p/s for p, o, r, b, k, s in v]; pts = [p for p, *_ in v]
    n = len(R); m = sum(R)/n
    sd = math.sqrt(sum((r-m)**2 for r in R)/(n-1)) if n > 1 else 0
    return dict(n=n, win=100*sum(1 for p, o, *_ in v if o == 'W')/n, R=sum(R), net=sum(p*50-5 for p in pts),
                per=m, se=sd/math.sqrt(n) if n else 0)

def fmt(s, thin=30):
    if not s['n']: return '0 | | | |'
    t = ' (thin)' if s['n'] < thin else ''
    return f"{s['n']}{t} | {s['win']:.0f}% | {s['R']:+.1f}R ({s['per']:+.2f}/tr, {s['per']/s['se'] if s['se'] else 0:+.1f} SE) | ${s['net']:,.0f}"

def actual(xs):
    v = [x['R'] for x in xs if x.get('R') is not None]
    if not v: return '0 | |'
    return f"{len(v)} | {100*sum(1 for x in xs if x.get('result') == 'Win' or (x.get('R') or 0) > 0)/len(v):.0f}% | {sum(v):+.1f}R"

def sim(xs, key='b48', maxn=2):
    by = defaultdict(list)
    for x in sorted([x for x in xs if x['sess'] in TIM and x.get(key)], key=lambda x: x.get('lt', x['time'])):
        by[x.get('lt', x['time']).date().isoformat()].append(x)
    took = []; dayp = {}
    for d, ys in sorted(by.items()):
        free = None; pnl = 0.0; n = 0
        for y in ys:
            t0 = y.get('lt', y['time'])
            if free and t0 < free: continue
            if maxn and n >= maxn: break
            if pnl - (y[key][5]*50 + 5) < -1000: break
            took.append(y); n += 1; pnl += y[key][0]*50 - 5
            free = y[key][4] + dt.timedelta(minutes=y[key][2])
        dayp[d] = pnl
    return took, dayp

def old_scores():
    """Per-trade 4/8 scores from the 11/18 run (ambiguous = loss)."""
    out = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(DATA, 'bar_scores_2026-11-18.csv'))):
        if not r['b48_pts']: continue
        p = float(r['b48_pts'])
        out[r['source']].append(dict(sess=r['session'], side=r['side'], date=r['date'],
                                     b48=(p, r['b48_out'], 0, False, None, 4.0)))
    return out

def main():
    ia.load_cache()
    pro = load_pro(); vm = load_vmap(); sig = load_fwd()
    divs = [s for s in sig if s['typ'].endswith('Div')]
    crt = [s for s in sig if s['typ'].startswith('CRT')]
    bs = [s for s in sig if s['typ'] in ('BUY', 'SELL')]
    for x in pro + vm:
        x['sess'] = ia.session(x['time'])
    for s in divs:
        s['side'] = 'LONG' if s['typ'] == 'Bull Div' else 'SHORT'
        s['lt'] = s['time'] + dt.timedelta(minutes=5); s['sess'] = ia.session(s['lt'])
    for s in crt:
        s['side'] = 'LONG' if 'Bull' in s['typ'] else 'SHORT'; s['sess'] = ia.session(s['time'])
    for s in bs:
        s['side'] = 'LONG' if s['typ'] == 'BUY' else 'SHORT'; s['sess'] = ia.session(s['time'])
        s['R'] = RES_R.get(s['res']); s['result'] = 'Win' if (s['R'] or 0) > 0 else ''
    score(pro + vm, lambda x: (x['entry'], x['time']))
    score(bs, lambda x: (x['entry'], x['time']))
    score(divs, lambda x: ia.live_entry(x['lt'] + dt.timedelta(minutes=1)))
    score(crt, lambda x: ia.live_entry(x['time']))
    # exit rules (a)-(d) on bars for CRT Pro
    for x in pro: x['alt'] = ia.replay(x)

    L = ['# Indicator review tables, 12/23/2026 (window 11/19-12/23)\n',
         f"Bars: 1m to {max(ia.BARS[1])}; ambiguous coarse bars counted as losses: {dict(ia.AMB)}\n"]
    # --- counts
    L.append('## Counts\n\n| Source | Rows | NY 10-4 | Days | Scored at 4/8 | Bars 1m/2m/5m |\n|---|---|---|---|---|---|')
    for name, xs in (('CRT Pro', pro), ('VMap (new settings)', vm), ('Fwd BUY/SELL', bs), ('Div from label', divs), ('CRT tag', crt)):
        c = Counter(x['b48'][2] for x in xs if x.get('b48'))
        L.append(f"| {name} | {len(xs)} | {sum(1 for x in xs if x['sess'] in TIM)} | {len({x['date'] for x in xs})} | "
                 f"{sum(1 for x in xs if x.get('b48'))} | {c.get(1,0)}/{c.get(2,0)}/{c.get(5,0)} |")
    L.append(f"\nFwd BUY/SELL with a logged result: {sum(1 for s in bs if s['R'] is not None)} of {len(bs)}. "
             f"Column H filled: 0 of {len(divs)+len(crt)} Div/CRT rows.")
    # --- actual
    L.append('\n## Actual (indicator exits, logged R)\n\n| Group | n | Win | R |\n|---|---|---|---|')
    for name, xs in (('CRT Pro all', pro), ('CRT Pro NY 10-4', [x for x in pro if x['sess'] in TIM]),
                     ('VMap all', vm), ('VMap NY 10-4', [x for x in vm if x['sess'] in TIM]),
                     ('Fwd BUY/SELL (logged)', [s for s in bs if s['R'] is not None])):
        L.append(f"| {name} | {actual(xs)} |")
    # --- 4/8
    hdr = '| Group | n | Win | R (per trade, t) | $ net 1 ES |\n|---|---|---|---|---|'
    for key, lab in (('b48', '4 pt stop / 8 pt target'), ('b358', '3.5 pt stop / 8 pt target')):
        L.append(f'\n## {lab}, NY 10-4\n\n' + hdr)
        for name, xs in (('CRT Pro', pro), ('CRT Pro long', [x for x in pro if x['side'] == 'LONG']),
                         ('CRT Pro short', [x for x in pro if x['side'] == 'SHORT']),
                         ('VMap new', vm), ('VMap long', [x for x in vm if x['side'] == 'LONG']),
                         ('VMap short', [x for x in vm if x['side'] == 'SHORT']),
                         ('Fwd BUY/SELL', bs), ('Div from label', divs),
                         ('Div long (Bull)', [x for x in divs if x['side'] == 'LONG']),
                         ('Div short (Bear)', [x for x in divs if x['side'] == 'SHORT']), ('CRT tag', crt)):
            L.append(f"| {name} | {fmt(st([x for x in xs if x['sess'] in TIM], key))} |")
    # --- sessions
    L.append('\n## By session, 4/8 (all hours)\n\n| Session | CRT Pro | VMap | Div | CRT tag |\n|---|---|---|---|---|')
    for se in ia.SESS:
        row = [se]
        for xs in (pro, vm, divs, crt):
            s = st([x for x in xs if x['sess'] == se]); row.append(f"{s['n']}: {s['R']:+.1f}R" if s['n'] else '')
        L.append('| ' + ' | '.join(row) + ' |')
    # --- halves
    L.append('\n## Halves, 4/8, NY 10-4 (11/19-12/4 vs 12/7-12/23)\n\n| Group | First half | Second half |\n|---|---|---|')
    for name, xs in (('CRT Pro long', [x for x in pro if x['side'] == 'LONG']), ('CRT Pro short', [x for x in pro if x['side'] == 'SHORT']),
                     ('VMap', vm), ('Div', divs), ('CRT tag', crt)):
        a = st([x for x in xs if x['sess'] in TIM and x['date'] < MID]); b = st([x for x in xs if x['sess'] in TIM and x['date'] >= MID])
        L.append(f"| {name} | {a['n']}: {a['R']:+.1f}R, ${a['net']:,.0f} | {b['n']}: {b['R']:+.1f}R, ${b['net']:,.0f} |")
    # --- NY AM vs PM
    L.append('\n## NY AM vs PM, 4/8\n\n| Group | NY AM 10-12 | NY PM 12-4 |\n|---|---|---|')
    for name, xs in (('CRT Pro long', [x for x in pro if x['side'] == 'LONG']), ('CRT Pro short', [x for x in pro if x['side'] == 'SHORT']),
                     ('VMap', vm), ('Div', divs), ('Div long', [x for x in divs if x['side'] == 'LONG']),
                     ('Div short', [x for x in divs if x['side'] == 'SHORT']), ('CRT tag', crt)):
        a = st([x for x in xs if x['sess'] == 'NY AM 10-12']); b = st([x for x in xs if x['sess'] == 'NY PM 12-4'])
        L.append(f"| {name} | {a['n']}: {a['R']:+.1f}R ({a['win']:.0f}% win) | {b['n']}: {b['R']:+.1f}R ({b['win']:.0f}% win) |")
    # --- day sim
    L.append('\n## Tim day simulation (NY 10-4, 4/8, 1 ES, one position at a time, stop before -$1,000)\n\n'
             '| Indicator | Variant | Days | Trades | Win | R | $ net | Best day | Worst day | Red days |\n|---|---|---|---|---|---|---|---|---|---|')
    for name, xs in (('CRT Pro', pro), ('CRT Pro longs', [x for x in pro if x['side'] == 'LONG']), ('VMap', vm),
                     ('Div from label', divs), ('CRT tag', crt)):
        for mx, lab in ((0, 'every signal'), (2, '2 max')):
            took, dayp = sim(xs, maxn=mx)
            if not took: continue
            s = st(took); dv = list(dayp.values())
            L.append(f"| {name} | {lab} | {len(dayp)} | {s['n']} | {s['win']:.0f}% | {s['R']:+.1f}R | ${s['net']:,.0f} | "
                     f"${max(dv):,.0f} | ${min(dv):,.0f} | {sum(1 for v in dv if v < 0)} |")
    # --- exit rules
    L.append('\n## CRT Pro exit rules on bars (a) actual (b) BE after TP1 (c) half at TP1 + BE (d) full at TP1\n\n'
             '| Group | n | (a) | (b) | (c) | (d) |\n|---|---|---|---|---|---|')
    for name, xs in (('All', pro), ('Longs', [x for x in pro if x['side'] == 'LONG']), ('Shorts', [x for x in pro if x['side'] == 'SHORT'])):
        al = [x['alt'] for x in xs if x.get('alt')]
        L.append(f"| {name} | {len(al)} | " + ' | '.join(f"{sum(a[k] for a in al):+.1f}R" for k in 'abcd') + ' |')
    # --- CRT Pro own stop size
    L.append('\n## CRT Pro own stop size (actual R vs 4/8), NY 10-4\n\n| Own stop | n | Actual R | 4/8 R |\n|---|---|---|---|')
    bk = defaultdict(list)
    for x in pro:
        if x['sess'] in TIM: bk[ia.stop_bucket(x['risk'])].append(x)
    for k in sorted(bk):
        L.append(f"| {k} | {len(bk[k])} | {sum(x['R'] for x in bk[k]):+.1f}R | {st(bk[k])['R']:+.1f}R |")
    # --- pooled season
    old = old_scores()
    L.append('\n## Pooled season to date, 4/8, NY 10-4 (11/18 scores + this window; ambiguous = loss)\n\n' + hdr)
    for name, src, new, f in (('CRT Pro long', 'crtpro', pro, lambda x: x['side'] == 'LONG'),
                              ('CRT Pro short', 'crtpro', pro, lambda x: x['side'] == 'SHORT'),
                              ('Div from label', 'fwd_div', divs, lambda x: True),
                              ('CRT tag', 'fwd_crt', crt, lambda x: True)):
        xs = [x for x in old[src] if x['sess'] in TIM and f(x)] + [x for x in new if x['sess'] in TIM and f(x)]
        L.append(f"| {name} | {fmt(st(xs))} |")
    old_div = [x for x in old['fwd_div'] if x['sess'] in TIM]
    took_new, _ = sim(divs)
    L.append(f"\nDiv first 2 a day, this window: {len(took_new)} trades, {st(took_new)['R']:+.1f}R, ${st(took_new)['net']:,.0f}.")
    # --- logging gaps
    L.append('\n## Logging by day (rows per weekday)\n\n| Date | CRT Pro | VMap | Fwd (all rows, by Central date) |\n|---|---|---|---|')
    days = sorted({x['date'] for x in pro + vm + sig})
    for d in days:
        L.append(f"| {d} | {sum(1 for x in pro if x['date']==d)} | {sum(1 for x in vm if x['date']==d)} | {sum(1 for x in sig if x['date']==d)} |")
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    fn = os.path.join(HERE, 'out', 'indicator-review-tables-2026-12-23.md')
    open(fn, 'w').write('\n'.join(L) + '\n'); print(fn)

if __name__ == '__main__':
    main()
