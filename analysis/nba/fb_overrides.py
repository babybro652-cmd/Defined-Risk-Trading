"""FanDuel first basket settlement overrides (12/27/26).

ESPN play-by-play is our grading source. When FanDuel settles a game's first basket on a different player
(12/27 CHA@MIA: ESPN Larsson layup first, FanDuel paid Klay Thompson), add a row to
analysis/nba/data/fb_settlement_overrides.csv (date, game "AWAY @ HOME", espn_first_points, fanduel_winner, team, note).
Graders (first_events.py, source_scorecard.py, hotcold.py, top3_track.py) apply it so every log grades on
FanDuel's winner. The ESPN name stays in the CSV for the record.
"""
import csv, os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'fb_settlement_overrides.csv')


def load():
    """(date, 'AWAY @ HOME') -> dict(name, team, espn, note)."""
    out = {}
    if os.path.exists(PATH):
        for r in csv.DictReader(open(PATH)):
            out[(r['date'], r['game'].strip())] = dict(name=r['fanduel_winner'].strip(), team=r['team'].strip(),
                                                       espn=r['espn_first_points'].strip(), note=r.get('note', ''))
    return out


def get(date, away, home):
    return load().get((date, f'{away} @ {home}'))
