"""CBB tracking (Tim 12/13/26): every side / total / moneyline pick in out/cbb_track.csv (format: analysis/reports/model_track.py)
with BPI win %, fair line, gap, the listed line, model cover chance, real price when Tim placed it, result and $1 P&L.

  python3 analysis/ncaab/cbb_track.py backfill      # parse every picks-YYYY-MM-DD.md (picks + graded lines); safe to rerun
  python3 analysis/reports/model_track.py add --sport NCAAB --model cbb_spread --date D --game "A @ H" --market Spread \
      --pick "Radford +19.5" --line 19.5 --p 0.62 --inputs "bpi=91.7; fair_line=RAD +15.2; gap=4.3"     # at pick time
  python3 analysis/reports/model_track.py grade --sport NCAAB --date D "Radford +19.5=W:lost 70-85"     # next morning
  python3 analysis/reports/model_track.py report --sport NCAAB

Model cover chance for a spread = Phi(gap / 11) (the README's BPI fair-spread method, sd 11). It is the method's own number,
not a calibrated one: the live record (season 36-25, 59%) is the honest hit rate until 100 graded picks; the scorecard
compares the two. Moneyline chance = BPI win % (or Phi(fair spread / 11) when only a fair spread was logged).
"""
import glob, os, re, sys
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'reports'))
import model_track as mt   # noqa: E402

N = NormalDist()
BOLD = re.compile(r'\*\*([^*]+?)\*\*')
PICK = re.compile(r"^([A-Z][A-Za-z.&' ]*?(?: St| State)?\.?)\s+([+-]\d+(?:\.\d)?)$|^((?:Over|Under)\s+\d+(?:\.\d)?)$")
RES = re.compile(r"([A-Z][A-Za-z.&' ]*?|Over|Under|[A-Za-z@ ]+? (?:under|over))\s+([+-]?\d+(?:\.\d)?)(?:\s+[a-z ]+?)?:?\s*\*{0,2}(W|L)\*{0,2}(?=[\s(,.;]|$)")


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def _gap(pick, fair):
    """Gap from the pick line and a fair line like 'FUR -12.3' (team abbreviation + its fair spread)."""
    m = re.match(r"([A-Za-z.&' -]+?)\s+([+-]\d+(?:\.\d)?)$", pick)
    f = re.match(r'([A-Za-z]+)\s+([+-]\d+(?:\.\d)?)', fair)
    if not m or not f:
        return None
    team, ab = m.group(1).lower().replace(' ', ''), f.group(1).lower()
    it = iter(team)
    same = team[0] == ab[0] or all(c in it for c in ab)
    fv = float(f.group(2)) if same else -float(f.group(2))
    return round(float(m.group(2)) - fv, 1)


def parse_picks(path):
    date = re.search(r'(\d{4}-\d{2}-\d{2})', path).group(1)
    out, header = [], None
    for line in open(path):
        if not line.startswith('|'):
            header = None; continue
        c = cells(line)
        if set(''.join(c)) <= set('-: '):
            continue
        if header is None:
            header = [h.lower() for h in c]; continue
        row = dict(zip(header, c))
        pick = None
        if 'pick' in row and not BOLD.search(row.get('call', '')):
            pick = BOLD.sub(r'\1', row['pick'])
        elif BOLD.search(row.get('call', '')):
            pick = BOLD.search(row['call']).group(1)
        if not pick:
            continue
        pick = re.split(r' (?:at|vs|@) ', pick)[0].strip()
        price = re.search(r'\(([+-]\d{3})\)', pick)
        pick = re.split(r'\s*[,(]', pick)[0].strip()
        if not re.match(r"^([A-Z][A-Za-z.&' -]*?\s+[+-]\d+(?:\.\d)?|(?:Over|Under)\s+\d+(?:\.\d)?)$", pick):
            continue
        bpi = re.search(r'(\d{1,2}(?:\.\d)?)%', row.get('bpi', '') + ' ' + row.get('fair', ''))
        gk = next((k for k in header if k.startswith('gap')), None)
        gap = re.search(r'(\d+(?:\.\d)?)', row.get(gk, '')) if gk else None
        gap = float(gap.group(1)) if gap else None
        fair = BOLD.sub(r'\1', row.get('fair', row.get('bpi fair', '')))
        if gap is None:
            gap = _gap(pick, fair)
        game = row.get('game (et)', row.get('game', row.get('tip', '')))
        mk = 'Total' if re.match(r'(Over|Under)', pick) else 'Spread'
        p = N.cdf(gap / 11) if gap is not None else None
        ln = re.search(r'([+-]?\d+(?:\.\d)?)$', pick)
        out.append(dict(date=date, game=re.sub(r'\s+', ' ', game)[:80], pick=pick, market=mk, p=p,
                        line=ln.group(1) if ln else '', inputs=f"bpi={bpi.group(1) if bpi else ''}; fair_line={fair}; gap={gap}"
                               + (f"; listed={price.group(1)}" if price else '')))
    return out


def graded_lines(path):
    txt = open(path).read()
    parts = re.split(r'\n## ', txt)
    return '\n'.join(p for p in parts if re.match(r'(Latest graded|Graded|Results)', p))


def backfill():
    files = sorted(glob.glob(os.path.join(HERE, 'picks-2026-*.md')))
    grades = {f: graded_lines(f) for f in files}
    rows, matched = [], 0
    for i, f in enumerate(files):
        seen = set()
        for pk in parse_picks(f):
            if pk['line'] in seen:          # same pick in the picks table and the screen table
                continue
            seen.add(pk['line'])
            res = act = ''
            for g in files[i + 1:i + 4] + [f]:
                m = re.search(r'(?i)' + re.escape(pk['pick'].split(' ')[0]) + r"[^\n,;]*?\b([WL])\b(?:\s*\(([^)]*)\))?", grades[g])
                if m:
                    res, act = m.group(1), (m.group(2) or '')
                    break
            matched += bool(res)
            rows.append(mt.make_row(date=pk['date'], sport='NCAAB', model='cbb_total' if pk['market'] == 'Total' else 'cbb_spread',
                                    game=pk['game'], market=pk['market'], pick=pk['pick'], line=pk['line'], model_p=pk['p'],
                                    inputs=pk['inputs'], placed='Pick', result=res, actual=act, source='backfill:picks-md'))
    path = mt.LOGS['NCAAB']
    keep = [r for r in mt.read(path) if r['source'] != 'backfill:picks-md']
    mt.write(path, keep)
    n = mt.upsert('NCAAB', rows, replace_ungraded=False)
    # merge Bet Tracker spread / total rows (they carry Tim's placed price) into the picks-file rows; drop the duplicates
    allr = mt.read(path)
    md = [r for r in allr if r['source'] == 'backfill:picks-md']
    out, merged = [], 0
    for r in allr:
        if r['source'] == 'backfill:tracker' and r['model'] in ('cbb_spread', 'cbb_total'):
            w = r['pick'].split(' ')[0].lower()
            hit = [m for m in md if m['date'] == r['date'] and m['pick'].lower().startswith(w)]
            if hit:
                for m in hit:
                    if r['placed'] == 'Yes':
                        m['book_price'], m['stake'], m['placed'] = r['book_price'], r['stake'], 'Yes'
                    m['result'] = m['result'] or r['result']
                    m['pnl_1'] = mt.pnl(m['result'], m['book_price'])
                merged += 1
                continue
        out.append(r)
    mt.write(path, out)
    print(f'merged {merged} Bet Tracker rows into picks-file rows')
    print(f'{len(rows)} picks parsed from {len(files)} files, {matched} graded from the files; {n} added -> {path}')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'backfill':
        backfill()
    else:
        print(__doc__)
