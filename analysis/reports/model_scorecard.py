"""Weekly model scorecard (Tim 12/13/26): one line per model with bets, hit vs expected, ROI at real prices and a
"recheck at N" flag. Run every Monday with the bankroll recheck (and any time Tim asks).

    python3 analysis/reports/model_scorecard.py               # all time + last 7 days
    python3 analysis/reports/model_scorecard.py --since 2026-12-01
    python3 analysis/reports/model_scorecard.py --refresh-tracker   # first refresh reports/data/bets_snapshot.csv
                                                                    # (Sheets get_values Bets!A1:I3000 -> csv), then re-import it

Sources (per-pick logs):
  analysis/<sport>/out/*_track.csv   shared format, analysis/reports/model_track.py (NFL, NBA props, NHL, CBB, CFB,
                                     soccer, Underdog streaks); NFL from nfl_track.py, CBB from cbb_track.py
  analysis/nba/out/top3_log.csv      NBA first basket #1-#3 (top3_track.py), ROI at fd_odds
  analysis/nba/out/dd_log.csv        NBA double-doubles (dd_model.py)
  analysis/nba/out/guard_track.csv   NBA top-guard first basket tracking
  analysis/nba/out/q1_log.csv        NBA first quarter (tracking, no model %)
  analysis/cs2/ledger.csv            CS2 Underdog kills / HS (grade.py), streak position
  analysis/ucl/picks_log.csv         UCL calibrated picks (review.py)
Expected = sum of model chances over graded picks with a chance. ROI "real" = $1 flat at the price Tim actually got,
placed rows only. "RECHECK NOW" = the model has reached its sample size: rerun its backtest / calibration.
"""
import argparse, csv, datetime, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_track as mt   # noqa: E402

A = mt.A


def rd(path):
    return list(csv.DictReader(open(path))) if os.path.exists(path) else []


def res(s):
    m = re.match(r'\s*(W|L|Void|void|Push)\b', str(s or ''))
    return {'void': 'Void'}.get(m.group(1), m.group(1)) if m else ''


def line(label, rows, recheck, extra=''):
    s = mt.summarize(rows)
    t = mt.fmt(label, s, recheck)
    return (t + extra) if t else None


def top3(since):
    rows = [r for r in rd(os.path.join(A, 'nba', 'out', 'top3_log.csv')) if r['date'] >= since]
    out = []
    for rk in ('1', '2', '3'):
        rr = [dict(model_p=r['p'], result=r['result'], book_price=r.get('fd_odds') or r.get('odds'),
                   placed='Yes' if (r.get('fd_odds') or r.get('odds')) else 'Pick') for r in rows if r['rank'] == rk]
        out.append(line(f'NBA first basket #{rk} (top3_log; ROI = $1 at FanDuel price when logged)', rr, 300))
    rule = [dict(model_p=r['p'], result=r['result'], book_price=r.get('fd_odds'), placed='Yes' if r.get('fd_odds') else 'Pick')
            for r in rows if r['rank'] == '1' and r.get('rule_pass') == 'Y' and r['date'] >= '2026-12-13']
    out.append(line('NBA first basket play list (#1, rule pass, since 12/13)', rule, 100))
    return out


def others(since):
    out = []
    dd = [dict(model_p=float(r['dd_pct']) / 100 if r['dd_pct'] else '', result=res(r['result'])) for r in
          rd(os.path.join(A, 'nba', 'out', 'dd_log.csv')) if r['date'] >= since]
    out.append(line('NBA double-doubles (dd_log; model %, no prices logged)', dd, 100))
    gt = [dict(model_p=float(r['model_pct']) / 100 if r['model_pct'] else '', result=res(r['result']), book_price=r.get('fd_price'),
               placed='Pick') for r in rd(os.path.join(A, 'nba', 'out', 'guard_track.csv')) if r['date'] >= since and r['scope'] == 'game']
    out.append(line('NBA top-guard first basket (tracking)', gt, 100))
    q1 = [dict(result=res(r['result'])) for r in rd(os.path.join(A, 'nba', 'out', 'q1_log.csv')) if r['date'] >= since]
    out.append(line('NBA first quarter (tracking, $0)', q1, 50))
    led = [r for r in rd(os.path.join(A, 'cs2', 'ledger.csv')) if r['date'] >= since]
    cs = [dict(model_p=r['prob'], result=res(r['result']), placed='Yes' if r['played_by_tim'] == 'Y' else 'Pick')
          for r in led if r['rank'] != 'Tim']
    st = {}
    for r in led:
        if r.get('streak'):
            st.setdefault(r['streak'], []).append(r)
    sx = '; streaks: ' + ', '.join(f"{k} {sum(x['result'] == 'W' for x in v)}-{sum(x['result'] == 'L' for x in v)}"
                                   for k, v in sorted(st.items())) if st else ''
    out.append(line('CS2 Underdog kills / HS (ledger)', cs, 60, sx))
    uc = [dict(model_p=r['pred'], result=res(r['result'])) for r in rd(os.path.join(A, 'ucl', 'picks_log.csv')) if r['date'] >= since]
    out.append(line('UCL calibrated picks (picks_log)', uc, 100))
    return out


def tracks(since):
    out = []
    for sp, path in mt.LOGS.items():
        rows = [r for r in mt.read(path) if r['date'] >= since]
        by = {}
        for r in rows:
            by.setdefault(r['model'], []).append(r)
        for m in sorted(by):
            lab, rc = mt.MODELS.get(m, (m, 100))
            out.append(line(f'{sp} {lab}', by[m], rc))
        le = mt.leg_edges(rows)
        if le:
            out.append(f'{sp} parlay legs Tim placed: {le[0]} legs, avg edge at the real price {le[1] * 100:+.0f}% '
                       f'({le[2]} of {le[0]} at or better than our fair)')
    return out


def nfl_backtest():
    p = os.path.join(A, 'nfl', 'out', 'td_model_test.json')
    if not os.path.exists(p):
        return []
    import json
    j = json.load(open(p))
    t = j.get('first_td_tops', {}).get('All_1', {})
    e = j.get('either', {}).get('All', {})
    a = j.get('anytime_tops', {}).get('All_RB/QB 40%+', {})
    return [f"NFL backtest (td_model_test.py): first TD #1 {t.get('hit')}/{t.get('n')} vs exp {t.get('exp', 0):.0f}; "
            f"either top-2 {e.get('hit')}/{e.get('n')} vs exp {e.get('exp', 0):.0f}; anytime RB/QB 40%+ {a.get('hit')}/{a.get('n')} "
            f"vs exp {a.get('exp', 0):.0f}"]


def card(since, title):
    L = [f'== {title} ==']
    for part in (top3(since), others(since), tracks(since)):
        L += [x for x in part if x]
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', default=None)
    ap.add_argument('--refresh-tracker', action='store_true', help='re-import reports/data/bets_snapshot.csv into the track logs')
    a = ap.parse_args()
    if a.refresh_tracker:
        mt.import_tracker()
        try:
            sys.path.insert(0, os.path.join(A, 'ncaab'))
            import cbb_track
            cbb_track.backfill()
        except Exception as ex:   # noqa: BLE001
            print('cbb merge skipped:', ex)
    L = []
    if a.since:
        L += card(a.since, f'Since {a.since}')
    else:
        L += card('0000', 'All time')
        wk = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
        L += [''] + card(wk, f'Last 7 days (since {wk})')
    L += [''] + nfl_backtest()
    print('\n'.join(L))


if __name__ == '__main__':
    main()
