#!/usr/bin/env python3
"""Pull per-map CS2 player stats from the free bo3.gg API.

Writes analysis/cs2/data/maps.csv (one row per player per map) and
analysis/cs2/data/matches.csv (one row per match, with pre-match odds if bo3.gg has them).
Incremental: matches already in matches.csv are skipped.

  python3 analysis/cs2/fetch_data.py --days 120 --tiers s,a
"""
import argparse, csv, json, os, sys, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

API = "https://api.bo3.gg/api/v1"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MAPS_CSV = os.path.join(DATA, "maps.csv")
MATCHES_CSV = os.path.join(DATA, "matches.csv")
MAP_COLS = ["date", "match_id", "game_id", "map_no", "map", "rounds", "player_id", "player",
            "team_id", "team", "opp_team_id", "win", "kills", "deaths", "headshots", "adr", "rating"]
MATCH_COLS = ["match_id", "slug", "date", "tier", "bo", "team1_id", "team1", "team2_id", "team2",
              "team1_rank", "team2_rank", "odds1", "odds2", "score1", "score2"]


def get(path, params=None, tries=3):
    url = f"{API}/{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:  # noqa
            if i == tries - 1:
                print(f"  fail {url}: {e}", file=sys.stderr)
                return None
            time.sleep(2 * (i + 1))


def list_matches(days, tiers):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    out, offset = [], 0
    while True:
        d = get("matches", {"page[limit]": 100, "page[offset]": offset, "sort": "-start_date",
                            "filter[matches.status][in]": "finished",
                            "filter[matches.tier][in]": tiers,
                            "filter[matches.discipline_id][eq]": 1})
        if not d or not d.get("results"):
            break
        stop = False
        for m in d["results"]:
            dt = datetime.fromisoformat(m["start_date"])
            if dt < cutoff:
                stop = True
                break
            if m.get("parsed_status") == "done":
                out.append(m)
        if stop:
            break
        offset += 100
        time.sleep(0.2)
    return out


def read_ids(path, col):
    if not os.path.exists(path):
        return set()
    with open(path) as f:
        return {r[col] for r in csv.DictReader(f)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=120)
    ap.add_argument("--tiers", default="s,a")
    a = ap.parse_args()
    os.makedirs(DATA, exist_ok=True)
    have = read_ids(MATCHES_CSV, "match_id")
    ms = [m for m in list_matches(a.days, a.tiers) if str(m["id"]) not in have]
    print(f"{len(ms)} new matches")
    new_maps = not os.path.exists(MAPS_CSV)
    new_match = not os.path.exists(MATCHES_CSV)
    fmap = open(MAPS_CSV, "a", newline="")
    fmatch = open(MATCHES_CSV, "a", newline="")
    wmap = csv.DictWriter(fmap, MAP_COLS)
    wmatch = csv.DictWriter(fmatch, MATCH_COLS)
    if new_maps:
        wmap.writeheader()
    if new_match:
        wmatch.writeheader()
    def one(m):
        det = get(f"matches/{m['slug']}", {"scope": "show-match", "with": "games,teams"}) or {}
        t1, t2 = det.get("team1") or {}, det.get("team2") or {}
        bu = m.get("bet_updates") or {}
        o1 = (bu.get("team_1") or {}).get("coeff")
        o2 = (bu.get("team_2") or {}).get("coeff")
        if (bu.get("team_1") or {}).get("team_id") == m["team2_id"]:  # bet feed order can differ
            o1, o2 = o2, o1
        games = get("games", {"filter[games.match_id][eq]": m["id"]}) or {}
        rows = []
        for g in games.get("results", []):
            if g.get("status") != "finished" or not g.get("rounds_count"):
                continue
            for p in get(f"games/{g['id']}/players_stats") or []:
                sp = p.get("steam_profile") or {}
                pl = sp.get("player") or {}
                tc = p.get("team_clan") or {}
                tid = tc.get("team_id")
                opp = m["team2_id"] if tid == m["team1_id"] else m["team1_id"]
                rows.append({"date": m["start_date"][:10], "match_id": m["id"], "game_id": g["id"],
                             "map_no": g.get("number"), "map": g.get("map_name"), "rounds": g["rounds_count"],
                             "player_id": pl.get("id") or f"s{sp.get('id')}",
                             "player": pl.get("nickname") or sp.get("nickname"),
                             "team_id": tid, "team": (tc.get("team") or {}).get("name") or p.get("clan_name"),
                             "opp_team_id": opp, "win": p.get("win"), "kills": p.get("kills"),
                             "deaths": p.get("death"), "headshots": p.get("headshots"),
                             "adr": round(p.get("adr") or 0, 1), "rating": round(p.get("player_rating") or 0, 3)})
        mrow = {"match_id": m["id"], "slug": m["slug"], "date": m["start_date"][:10], "tier": m["tier"],
                "bo": m["bo_type"], "team1_id": m["team1_id"], "team1": t1.get("name"),
                "team2_id": m["team2_id"], "team2": t2.get("name"), "team1_rank": t1.get("rank"),
                "team2_rank": t2.get("rank"), "odds1": o1, "odds2": o2,
                "score1": m["team1_score"], "score2": m["team2_score"]}
        return mrow, rows

    with ThreadPoolExecutor(max_workers=6) as ex:
        for i, (mrow, rows) in enumerate(ex.map(one, ms)):
            wmap.writerows(rows)
            wmatch.writerow(mrow)
            if i % 20 == 0:
                fmap.flush(); fmatch.flush()
                print(f"  {i+1}/{len(ms)} {mrow['slug']}", flush=True)
    fmap.close(); fmatch.close()


if __name__ == "__main__":
    main()
