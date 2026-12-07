"""Build data/games_<season>.json for a past regular season (same format as build_nba_tab.py), then the
double-double box cache (dd_data.py). Added 12/7/26 for the 2024-25 DD backtest (2023-24 = prior rates only).

    python3 analysis/nba/build_past_season.py --season 2024-25
"""
import argparse, datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_nba_tab as bnt  # noqa: E402
import dd_data  # noqa: E402

RANGES = {'2023-24': (dt.date(2023, 10, 24), dt.date(2024, 4, 14)),
          '2024-25': (dt.date(2024, 10, 22), dt.date(2025, 4, 13))}

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--season', required=True, choices=sorted(RANGES))
    ap.add_argument('--no-box', action='store_true')
    a = ap.parse_args()
    s = a.season
    bnt.SEASONS[s] = RANGES[s]
    bnt.LAST = s          # refresh() keeps regular season only for LAST
    sched = bnt.schedule(s, RANGES[s][1], print)
    games = bnt.refresh(s, sched, dt.date.today(), print)
    print(s, 'games file:', len(games), 'regular season:', sum(g['type'] == 2 for g in games.values()))
    if not a.no_box:
        dd_data.update(s)
