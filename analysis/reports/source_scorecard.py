"""Source scorecard (11/12/26, through 11/13): ours vs StarTool vs @NBAFirstBasket vs Tip-off Projections.

Graded NBA dates 11/4 to 11/12 with external sources logged. Results come from
analysis/nba/data/games_2026-27.json (tip winner, game first points) and opening_2026-27.json
(each team's first points, FT included). Our picks come from the last fb_candidates.json /
shortlist.md committed for each date (after lineup reruns). External picks are transcribed from
the logged cards (out/startool/*.md, star_bomb.txt, out/cheatsheet/*.md and the fb-card images,
tipproj_log.csv). A pick who did not play is dropped and the next name moves up.
Run: python3 analysis/reports/source_scorecard.py
"""
import sys, csv, json, re, subprocess, collections, unicodedata

R = '/home/user/Defined-Risk-Trading'
COMMITS = {'2026-11-04': 'ea0de84', '2026-11-05': 'a3b7043', '2026-11-06': '9799f9f', '2026-11-07': '08379c3',
           '2026-11-08': 'eceed10', '2026-11-09': '3a8cef7', '2026-11-11': '5810317', '2026-11-12': 'f2dbf81', '2026-11-13': '2b2ac63', '2026-11-14': 'd5fc33e', '2026-11-15': 'ae974ef', '2026-11-16': 'e332b63', '2026-11-17': '5ac9192', '2026-11-18': '92b0ac4', '2026-11-19': '835095d', '2026-11-20': '53e3069', '2026-11-21': 'fb634e3', '2026-11-22': '9a9019e', '2026-11-23': 'b8bf3ed', '2026-11-25': 'e1f8cbb', '2026-11-27': '8824f4e', '2026-11-28': '7ab3848', '2026-11-29': 'dde18b7', '2026-11-30': '2ae531b', '2026-12-02': '2e189dc', '2026-12-03': '6e85dfc', '2026-12-04': '5e8bf99', '2026-12-05': 'f84d2d0', '2026-12-06': 'bb410d4', '2026-12-07': 'a8f3198', '2026-12-10': '0488941', '2026-12-11': 'c9907e8', '2026-12-12': '3085b1d', '2026-12-13': '666b775', '2026-12-16': 'a861093', '2026-12-17': '78383e6', '2026-12-18': 'a48224c', '2026-12-19': 'ae3e4d3', '2026-12-23': '538d001', '2026-12-25': 'd331d8f', '2026-12-26': '6c6d9f8', '2026-12-27': 'd16637f', '2026-12-28': '4d7f572', '2026-12-29': '28a93c1', '2026-12-30': '0124231', '2026-12-31': '8b534e4'}


def norm(n):
    n = unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode().lower()
    n = re.sub(r'\b(jr|sr|iii|ii)\b\.?', '', n)
    return re.sub(r'[^a-z ]', '', n).split()[-1] + ':' + n.strip()[0]


def show(c, p):
    return subprocess.run(['git', '-C', R, 'show', f'{c}:{p}'], capture_output=True, text=True).stdout


games = json.load(open(R + '/analysis/nba/data/games_2026-27.json'))
games = list(games.values()) if isinstance(games, dict) else games
opening = json.load(open(R + '/analysis/nba/data/opening_2026-27.json'))
sys.path.insert(0, R + '/analysis/nba')
import fb_overrides  # noqa: E402
_FBO = fb_overrides.load()
G = {}
for g in games:
    if isinstance(g, dict) and g.get('date') in COMMITS:
        played = {norm(g['nm'][p[0]]) for p in g['pl'] if p[0] in g['nm']}
        tp = {t: norm(g['nm'].get(p, '?')) for t, p in opening.get(g['id'], {}).get('tp', {}).items()}
        G[(g['date'], g['away'], g['home'])] = dict(tipw=(g['tip'] or {}).get('w'), fp=norm(g['nm'][g['fp'][0]]),
                                                    fpteam=g['fp'][1], tp=tp, played=played)
        _ov = _FBO.get((g['date'], f"{g['away']} @ {g['home']}"))   # FanDuel settlement override (12/27/26)
        if _ov:
            G[(g['date'], g['away'], g['home'])].update(fp=norm(_ov['name']), fpteam=_ov['team'])


def gkey(d, a, h):
    k = (d, a, h)
    if k not in G:
        raise KeyError(k)
    return k


# ---------- ours ----------
OURS_TIP, OURS = {}, {}   # (d,a,h) -> team ; (d,team) -> [(name, p)]
for d, c in COMMITS.items():
    for m in re.finditer(r'- (\S+) @ (\S+) [\d:]+ ET: .*?away wins tip (\d+)%', show(c, 'analysis/nba/out/shortlist.md')):
        a, h, p = m.group(1), m.group(2), int(m.group(3))
        if p != 50:
            OURS_TIP[(d, a, h)] = a if p > 50 else h
    for r in json.loads(show(c, 'analysis/nba/out/fb_candidates.json')):
        if r.get('inj') == 'Out':
            continue
        OURS.setdefault((d, r['tm']), []).append((r['player'], r['p_v2'], r['p_v2']))

# ---------- StarTool ----------
# tip: (away %, home %) team last-8 rates (11/11 matchup-based); equal = no call
ST_TIP = {
 '2026-11-04': {('PHI','DET'):(63,38),('ATL','WSH'):(38,75),('MIL','BOS'):(25,63),('CHA','BKN'):(13,50),('CHI','NY'):(38,63),
                ('IND','MEM'):(38,50),('UTAH','NO'):(13,13),('CLE','OKC'):(63,63),('MIN','HOU'):(38,63),('TOR','DEN'):(63,50),
                ('POR','PHX'):(88,63),('DAL','SA'):(25,100),('LAL','SAC'):(63,50),('MIA','LAC'):(100,13)},
 '2026-11-05': {('ORL','PHX'):(75,50),('MIA','GS'):(100,25)},
 '2026-11-06': {('WSH','ATL'):(63,50),('BOS','CHA'):(63,25),('PHI','CLE'):(63,75),('UTAH','DAL'):(25,38),('OKC','MEM'):(50,50),
                ('TOR','MIL'):(63,38),('MIN','NO'):(50,13),('POR','LAL'):(88,63),('SA','SAC'):(88,50)},
 '2026-11-07': {('DEN','IND'):(38,25),('BKN','ATL'):(50,38),('NY','CLE'):(63,75),('WSH','OKC'):(75,50),('ORL','GS'):(75,25),
                ('HOU','PHX'):(50,50),('SA','POR'):(88,75)},
 '2026-11-08': {('PHI','CHI'):(63,25),('LAL','DET'):(63,25),('UTAH','MIN'):(25,50),('BKN','DAL'):(38,50),('BOS','MIL'):(50,25),
                ('NO','LAC'):(25,13),('MIA','SAC'):(100,38)},
 '2026-11-09': {('LAL','ATL'):(50,50),('CLE','CHA'):(88,38),('WSH','DET'):(63,38),('MEM','TOR'):(50,63),('IND','DAL'):(25,50),
                ('DEN','HOU'):(38,63),('SA','PHX'):(88,50),('NO','GS'):(25,25)},
 '2026-11-11': {('WSH','IND'):(46,54),('CLE','NY'):(77,23),('BOS','TOR'):(39,61),('SA','CHI'):(76,24),('DEN','MEM'):(46,54),
                ('LAL','MIL'):(58,42),('BKN','NO'):(59,41),('ORL','UTAH'):(79,21),('GS','HOU'):(36,64),('OKC','POR'):(34,66)},
 '2026-11-12': {('TOR','PHI'):(67,33),('DAL','MIN'):(36,64),('CHA','PHX'):(59,41)},   # DET @ WSH card did not load
 '2026-11-17': {('NY','TOR'):(40,60),('POR','MIN'):(53,47),('DET','SA'):(25,75),('CHA','LAL'):(28,72)},   # UTAH @ LAC tip 'loading'
 '2026-11-19': {('GS','MEM'):(37,63),('POR','MIL'):(61,39),('NY','MIN'):(44,56),('LAC','SA'):(11,89)},
 '2026-11-20': {('CHA','ATL'):(36,64),('TOR','DET'):(52,48),('IND','CLE'):(39,61),('ORL','BKN'):(64,36),('NO','OKC'):(34,66),
                ('WSH','CHI'):(73,27),('PHX','UTAH'):(51,49),('HOU','DEN'):(47,53),('SAC','LAL'):(36,64)},
 '2026-11-22': {('DET','ATL'):(55,45),('OKC','MIA'):(33,67),('ORL','WSH'):(48,52),('DEN','CHI'):(69,31),('DAL','UTAH'):(46,54),
                ('IND','NY'):(65,35),('BOS','GS'):(65,35)},
 '2026-11-23': {('MEM','CHA'):(52,48),('POR','PHI'):(53,47),('OKC','IND'):(33,67),('MIL','TOR'):(36,64),('BKN','MIN'):(53,47),
                ('CLE','CHI'):(75,25),('PHX','NO'):(60,40),('LAC','HOU'):(51,49),('UTAH','LAL'):(34,66),('SA','SAC'):(82,18)},
 '2026-11-29': {('MIA','CLE'):(52,48),('LAL','MEM'):(70,30),('BOS','SA'):(20,80),('PHX','UTAH'):(39,61),('ORL','DET'):(65,35),
                ('ATL','NY'):(42,58),('DEN','TOR'):(37,63),('NO','POR'):(23,77),('LAC','GS'):(67,33),('MIN','SAC'):(62,38)},   # StarTool tips from 11/29 play list
 '2026-11-28': {('ORL','WSH'):(50,50),('BKN','CHA'):(58,42),('OKC','MIL'):(44,56),('PHI','HOU'):(57,43)},   # StarTool tips; IND@CHI n/a
 '2026-11-27': {('MIA','NY'):(70,30),('NO','LAC'):(33,67),('GS','POR'):(27,73),('LAL','SA'):(38,62)},   # from play list comparison line (StarTool tips)
 '2026-11-21': {('MIL','PHI'):(47,53),('POR','NY'):(65,35),('LAC','DAL'):(69,31),('NO','SA'):(10,90),('BOS','SAC'):(51,49)},   # MEM @ MIN tip 'loading'
 '2026-11-18': {('MEM','CLE'):(32,68),('HOU','IND'):(32,68),('MIL','MIA'):(32,68),('PHI','ORL'):(31,69),('CHI','BKN'):(30,70),('WSH','TOR'):(51,49),
                ('DET','NO'):(69,31),('ATL','OKC'):(48,52),('GS','DAL'):(48,52),('BOS','DEN'):(50,50),('PHX','SAC'):(33,67)},   # UTAH @ LAL tip 'loading'
 '2026-11-16': {('ORL','BOS'):(66,34),('MEM','WSH'):(33,67),('PHI','BKN'):(51,49),('HOU','MIA'):(30,70),
                ('POR','MIN'):(53,47),('GS','NO'):(48,52),('PHX','DEN'):(28,72)},   # CHI @ CLE tip 'loading'
 '2026-11-15': {('IND','PHI'):(65,35),('LAL','PHX'):(71,29),('CHA','LAC'):(54,46),('SA','UTAH'):(83,17),('DAL','BOS'):(37,63),
                ('NY','TOR'):(32,68),('HOU','WSH'):(44,56),('ATL','MIL'):(47,53),('OKC','SAC'):(43,57)},
 '2026-11-14': {('DEN','NO'):(55,45),('DAL','CLE'):(19,81),('BKN','MEM'):(46,54),('CHI','MIN'):(31,69)},   # DET @ MIA tip still loading
 '2026-11-13': {('NY','IND'):(32,68),('MIL','ORL'):(25,75),('CLE','MIA'):(54,46),('ATL','CHI'):(60,40),('MEM','NO'):(57,43),
                ('UTAH','HOU'):(37,63),('GS','SA'):(13,87),('POR','SAC'):(53,47),('OKC','LAC'):(61,39)},
}
# team top 2 = star, bomb (star_bomb.txt), no % -> p None; 11/9 and 11/11 with printed model %
ST = {}
for line in open(R + '/analysis/nba/out/startool/star_bomb.txt'):
    d, game, stars, bombs = line.rstrip('\n').split('|')[:4]
    if d not in COMMITS or d in ('2026-11-11', '2026-11-12', '2026-11-13', '2026-11-14', '2026-11-15', '2026-11-16', '2026-11-17', '2026-11-18', '2026-11-19'):
        continue
    a, h = [x.strip() for x in game.split('@')]
    s, b = stars.split(','), (bombs.split(',') if bombs else ['', ''])
    for tm, i in ((a, 0), (h, 1)):
        ST[(d, tm)] = [(n, None, None) for n in (s[i], b[i]) if n]
ST_PCT_0911 = {'LAL': [('Austin Reaves',18),('Walker Kessler',11)], 'ATL': [('Nickeil Alexander-Walker',14),('Jalen Johnson',14)],
    'CLE': [('Donovan Mitchell',13),('James Harden',12)], 'CHA': [('Brandon Miller',14),('Grayson Allen',11)],
    'WSH': [('Anthony Davis',13),('Trae Young',10)], 'DET': [('Cade Cunningham',17),('Duncan Robinson',10)],
    'MEM': [('Ty Jerome',16),('Cameron Boozer',10)], 'TOR': [('RJ Barrett',13),('Immanuel Quickley',12)],
    'IND': [('Pascal Siakam',16),('Andrew Nembhard',12)], 'DAL': [('Kyrie Irving',14),('Cooper Flagg',14)],
    'DEN': [('Nikola Jokic',15),('Jamal Murray',14)], 'HOU': [('Kevin Durant',13),('Alperen Sengun',11)],
    'SA': [('Victor Wembanyama',15),("De'Aaron Fox",10)], 'PHX': [('Devin Booker',14),('Dillon Brooks',11)],
    'NO': [('Trey Murphy III',14),('Zion Williamson',13)], 'GS': [('Stephen Curry',17),('Yaxel Lendeborg',13)]}
ST_PCT_1111 = {'WSH': [('Anthony Davis',8),('AJ Dybantsa',6),('Trae Young',6),('Alex Sarr',5),('Kyshawn George',5)],
    'IND': [('Pascal Siakam',23),('Andrew Nembhard',16),('Aaron Nesmith',13),('Ivica Zubac',13),('Ben Smith',4)],
    'CLE': [('Donovan Mitchell',15),('James Harden',13),('Evan Mobley',10),('Jarrett Allen',9),('Peyton Watson',9)],
    'NY': [('Jalen Brunson',13),('Karl-Anthony Towns',10),('OG Anunoby',9),('Mikal Bridges',7),('Landry Shamet',5)],
    'BOS': [('Jayson Tatum',19),('Paul George',14),('Derrick White',12),('Neemias Queta',8),('Mike Conley',3)],
    'TOR': [('RJ Barrett',17),('Jakob Poeltl',9),("Ja'Kobe Walter",8),('Jamal Shead',6),('Kyle Anderson',5)],
    'SA': [('Victor Wembanyama',19),("De'Aaron Fox",12),('Stephon Castle',12),('Devin Vassell',10),('Dylan Harper',10)],
    'CHI': [('Caleb Wilson',9),('Norman Powell',9),('Josh Giddey',7),('Matas Buzelis',7),('Nic Claxton',5)],
    'DEN': [('Nikola Jokic',16),('Jamal Murray',15),('Aaron Gordon',8),('Cameron Johnson',7),('Christian Braun',7)],
    'MEM': [('Ty Jerome',15),('Cameron Boozer',10),('Cedric Coward',8),('Jaylen Wells',8),('Zach Edey',5)],
    'LAL': [('Luka Doncic',18),('Austin Reaves',12),('Walker Kessler',8),('Quentin Grimes',6),('Matisse Thybulle',3)],
    'MIL': [('Ryan Rollins',13),('Jaime Jaquez Jr.',12),('Kyle Kuzma',10),('Myles Turner',9),('Brayden Burries',8)],
    'BKN': [('Michael Porter Jr.',15),('Julius Randle',13),('Nolan Traore',7),('Ziaire Wolf',6),("Day'Ron Sharpe",6)],
    'NO': [('Saddiq Bey',16),('Jeremiah Fears',13),('Dejounte Murray',12),('Herbert Jones',7),('Karlo Matkovic',6)],
    'ORL': [('Desmond Bane',14),('Franz Wagner',14),('Anthony Black',11),('Wendell Carter Jr.',8),('Jase Richardson',3)],
    'UTAH': [('Darryn Peterson',17),('Ace Bailey',16),('Jaxson Hayes',9),('Jalen Green',4),('Kevin Okogie',4)],
    'GS': [('Stephen Curry',15),('Yaxel Lendeborg',12),('Brandin Podziemski',8),('Gui Santos',5),('Draymond Green',4)],
    'HOU': [('Kevin Durant',15),('Alperen Sengun',12),('Amen Thompson',11),('Jabari Smith Jr.',10)],
    'OKC': [('Shai Gilgeous-Alexander',23),('Ajay Mitchell',10),('Jared McCain',7),('Isaiah Hartenstein',6),('Kenrich Williams',5)],
    'POR': [('Deni Avdija',14),('Damian Lillard',12),('Donovan Clingan',8),('Scoot Henderson',8),('Toumani Camara',8)]}
ST_PCT_1112 = {  # DET @ WSH card did not load
    'TOR': [('RJ Barrett',13),('Immanuel Quickley',12),('Jakob Poeltl',7),('Collin Murray-Boyles',6),("Ja'Kobe Walter",6)],
    'PHI': [('Jaylen Brown',13),('Joel Embiid',13),('Tyrese Maxey',13),('LeBron James',10),('VJ Edgecombe',8)],
    'DAL': [('Cooper Flagg',14),('Kyrie Irving',14),('P.J. Washington',8),('Daniel Gafford',6),('Caleb Martin',2)],
    'MIN': [('LaMelo Ball',15),('Ayo Dosunmu',12),('Jaden McDaniels',11),('Jonathan Kuminga',9),('Rudy Gobert',8)],
    'CHA': [('Coby White',16),('Grayson Allen',16),('Naz Reid',15),('Ryan Kalkbrenner',7),('Sion James',5)],
    'PHX': [('Devin Booker',12),('Dillon Brooks',9),('Jalen Green',8),('Miles Bridges',8),('Oso Ighodaro',3)]}
ST_PCT_1113 = {  # Curry, Mobley, Edey, C. Wilson listed but Out (dropped by alive())
    'NY': [('Jalen Brunson',13),('Karl-Anthony Towns',10),('OG Anunoby',9),('Mikal Bridges',7),('Josh Hart',6)],
    'IND': [('Pascal Siakam',16),('Andrew Nembhard',12),('Ivica Zubac',10),('Aaron Nesmith',9),('Kelly Oubre Jr.',9)],
    'MIL': [('Tyler Herro',18),('Jaime Jaquez Jr.',13),('Kyle Kuzma',11),('Myles Turner',10),('Brayden Burries',8)],
    'ORL': [('Franz Wagner',12),('Desmond Bane',12),('Anthony Black',9),('Wendell Carter Jr.',7),('Alex Morales',1)],
    'CLE': [('Donovan Mitchell',12),('James Harden',10),('Evan Mobley',8),('Jarrett Allen',7),('Peyton Watson',7)],
    'MIA': [('Giannis Antetokounmpo',18),('Bam Adebayo',14),('Klay Thompson',9),('Pelle Larsson',8),('Davion Mitchell',7)],
    'ATL': [('Jalen Johnson',17),('Nickeil Alexander-Walker',16),('Onyeka Okongwu',12),('Dyson Daniels',9),('Kingston Flemings',7)],
    'CHI': [('Caleb Wilson',11),('Matas Buzelis',9),('Josh Giddey',8),('Jalen Smith',6),('Isaac Okoro',5)],
    'MEM': [('Ty Jerome',14),('Cameron Boozer',9),('Cedric Coward',8),('Jaylen Wells',8),('Zach Edey',5)],
    'NO': [('Zion Williamson',19),('Jeremiah Fears',13),('Dejounte Murray',12),('Herbert Jones',7),('Karlo Matkovic',6)],
    'UTAH': [('Keyonte George',16),('Darryn Peterson',11),('Ace Bailey',10),('Jaxson Hayes',6),('Josh Green',3)],
    'HOU': [('Kevin Durant',15),('Alperen Sengun',12),('Amen Thompson',11),('Jabari Smith Jr.',10),('Fred VanVleet',8)],
    'GS': [('Stephen Curry',13),('Yaxel Lendeborg',10),('Brandin Podziemski',7),('Al Horford',4),('Draymond Green',4)],
    'SA': [('Victor Wembanyama',19),("De'Aaron Fox",12),('Stephon Castle',12),('Devin Vassell',10),('Dylan Harper',10)],
    'POR': [('Deni Avdija',17),('Damian Lillard',15),('Toumani Camara',10),('Donovan Clingan',9),('Sidy Cissoko',4)],
    'SAC': [('Darius Acuff Jr.',14),('Zach LaVine',10),('Domantas Sabonis',8),("De'Andre Hunter",7),('Keegan Murray',7)],
    'OKC': [('Shai Gilgeous-Alexander',27),('Jared McCain',8),('Aday Mara',7),('Isaiah Hartenstein',7),('Alex Caruso',6)],
    'LAC': [('Darius Garland',16),('Rui Hachimura',9),('Derrick Jones Jr.',8),('Isaiah Jackson',6),('Kris Dunn',6)]}
ST_PCT_1114 = {  # DET @ MIA card: no star/bomb, tip loading, baseline estimates
    'DEN': [('Nikola Jokic',14),('Jamal Murray',13),('Aaron Gordon',7),('Cameron Johnson',6),('Christian Braun',6)],
    'NO': [('Zion Williamson',17),('Saddiq Bey',15),('Jeremiah Fears',12),('Herbert Jones',6),('DeAndre Jordan',3)],
    'DAL': [('Cooper Flagg',13),('Kyrie Irving',13),('P.J. Washington',8),('Daniel Gafford',5),('Caleb Martin',2)],
    'CLE': [('Donovan Mitchell',16),('James Harden',13),('Evan Mobley',11),('Jarrett Allen',9),('Peyton Watson',9)],
    'DET': [('Cade Cunningham',17),('Duncan Robinson',10),('John Collins',10),('Ausar Thompson',7),('Daniss Jenkins',7)],
    'MIA': [('Giannis Antetokounmpo',16),('Bam Adebayo',12),('Klay Thompson',8),('Pelle Larsson',7),('Davion Mitchell',6)],
    'BKN': [('Michael Porter Jr.',16),('Julius Randle',14),('Egor Demin',7),('Nolan Traore',7),("Day'Ron Sharpe",6)],
    'MEM': [('Ty Jerome',16),('Cameron Boozer',10),('Cedric Coward',9),('Jaylen Wells',9),('Zach Edey',5)],
    'CHI': [('Norman Powell',12),('Josh Giddey',9),('Matas Buzelis',9),('Jalen Smith',6),('Isaac Okoro',5)],
    'MIN': [('LaMelo Ball',16),('Ayo Dosunmu',13),('Jaden McDaniels',12),('Jonathan Kuminga',9),('Rudy Gobert',9)]}
ST_PCT_1115 = {  # Out players listed (Embiid, Reaves, Nembhard, VanVleet, Flemings, Hayes) are dropped by alive()
    'IND': [('Pascal Siakam',16),('Andrew Nembhard',12),('Ivica Zubac',10),('Aaron Nesmith',9),('Kelly Oubre Jr.',9)],
    'PHI': [('Jaylen Brown',12),('Joel Embiid',12),('Tyrese Maxey',12),('VJ Edgecombe',7),('Dean Wade',2)],
    'LAL': [('Luka Doncic',22),('Austin Reaves',15),('Walker Kessler',10),('Jake LaRavia',5),('Matisse Thybulle',5)],
    'PHX': [('Devin Booker',13),('Dillon Brooks',10),('Jalen Green',9),('Miles Bridges',8),('Oso Ighodaro',4)],
    'CHA': [('Brandon Miller',13),('Coby White',10),('Grayson Allen',9),('Naz Reid',9),('Moussa Diabate',5)],
    'LAC': [('Darius Garland',20),('Rui Hachimura',11),('Derrick Jones Jr.',10),('Isaiah Jackson',7),('Kris Dunn',7)],
    'SA': [('Victor Wembanyama',19),('Stephon Castle',13),("De'Aaron Fox",12),('Devin Vassell',10),('Dylan Harper',10)],
    'UTAH': [('Keyonte George',12),('Darryn Peterson',9),('Ace Bailey',8),('Jaxson Hayes',4),('Josh Okogie',2)],
    'DAL': [('Cooper Flagg',12),('Kyrie Irving',12),('P.J. Washington',7),('Daniel Gafford',5),('Caleb Martin',2)],
    'BOS': [('Jayson Tatum',21),('Paul George',15),('Derrick White',13),('Neemias Queta',8),('Baylor Scheierman',5)],
    'NY': [('Jalen Brunson',15),('Karl-Anthony Towns',12),('OG Anunoby',10),('Mikal Bridges',8),('Josh Hart',7)],
    'TOR': [('RJ Barrett',15),('Immanuel Quickley',13),('Collin Murray-Boyles',7),("Ja'Kobe Walter",7),('Jakob Poeltl',7)],
    'HOU': [('Kevin Durant',17),('Alperen Sengun',14),('Amen Thompson',13),('Jabari Smith Jr.',11),('Fred VanVleet',10)],
    'WSH': [('Anthony Davis',9),('Trae Young',8),('AJ Dybantsa',6),('Alex Sarr',6),('Kyshawn George',6)],
    'ATL': [('Jalen Johnson',14),('Nickeil Alexander-Walker',13),('Onyeka Okongwu',9),('Dyson Daniels',8),('Kingston Flemings',5)],
    'MIL': [('Tyler Herro',15),('Jaime Jaquez Jr.',11),('Kyle Kuzma',9),('Myles Turner',8),('Brayden Burries',7)],
    'OKC': [('Shai Gilgeous-Alexander',23),('Ajay Mitchell',10),('Jared McCain',7),('Aday Mara',6),('Isaiah Hartenstein',6)],
    'SAC': [('Darius Acuff Jr.',15),('Zach LaVine',11),('Domantas Sabonis',8),("De'Andre Hunter",7),('Precious Achiuwa',6)]}
ST_PCT_1116 = {  # CLE card is stale (11/14 rest five: M. Thomas, Tyson, Hezonja, Bryant, Proctor); Allen/Mitchell/Harden play
    'ORL': [('Franz Wagner',11),('Desmond Bane',10),('Anthony Black',8),('Jalen Suggs',7),('Wendell Carter Jr.',6)],
    'BOS': [('Jayson Tatum',20),('Paul George',14),('Derrick White',12),('Neemias Queta',8),('Baylor Scheierman',5)],
    'CHI': [('Norman Powell',14),('Matas Buzelis',11),('Josh Giddey',10),('Jalen Smith',8),('Isaac Okoro',6)],
    'CLE': [('Meleek Thomas',14),('Jaylon Tyson',13),('Mario Hezonja',9),('Thomas Bryant',7),('Tyrese Proctor',7)],
    'MEM': [('Cameron Boozer',13),('Cedric Coward',12),('Jaylen Wells',11),('Cam Spencer',10),('Isaiah Stewart',9)],
    'WSH': [('Anthony Davis',12),('Trae Young',10),('AJ Dybantsa',8),('Alex Sarr',8),('Kyshawn George',8)],
    'PHI': [('Jaylen Brown',13),('Joel Embiid',12),('Tyrese Maxey',12),('LeBron James',9),('VJ Edgecombe',7)],
    'BKN': [('Michael Porter Jr.',15),('Julius Randle',13),('Egor Demin',7),('Danny Wolf',6),("Day'Ron Sharpe",6)],
    'HOU': [('Kevin Durant',12),('Alperen Sengun',9),('Amen Thompson',9),('Jabari Smith Jr.',8),('Steven Adams',3)],
    'MIA': [('Giannis Antetokounmpo',20),('Bam Adebayo',15),('Klay Thompson',9),('Pelle Larsson',9),('Davion Mitchell',8)],
    'POR': [('Deni Avdija',16),('Damian Lillard',14),('Donovan Clingan',9),('Toumani Camara',9),('Sidy Cissoko',4)],
    'MIN': [('LaMelo Ball',13),('Ayo Dosunmu',10),('Jaden McDaniels',10),('Jonathan Kuminga',8),('Rudy Gobert',7)],
    'GS': [('Yaxel Lendeborg',14),('Brandin Podziemski',10),("De'Anthony Melton",9),('Draymond Green',5),('Will Richard',4)],
    'NO': [('Zion Williamson',18),('Saddiq Bey',16),('Jeremiah Fears',12),('Herbert Jones',7),('Yves Missi',5)],
    'PHX': [('Devin Booker',13),('Dillon Brooks',10),('Jalen Green',9),('Miles Bridges',8),('Oso Ighodaro',4)],
    'DEN': [('Nikola Jokic',17),('Jamal Murray',16),('Aaron Gordon',8),('Cameron Johnson',8),('Christian Braun',8)]}
ST_PCT_1117 = {  # DET card lists D. Robinson (OUT); CHA@LAL card lists Kessler (OUT) and Sion James; MIN card has Kuminga, Dosunmu
    'NY': [('Jalen Brunson',15),('Karl-Anthony Towns',12),('OG Anunoby',10),('Mikal Bridges',8),('Josh Hart',7)],
    'TOR': [('RJ Barrett',13),('Scottie Barnes',12),('Immanuel Quickley',11),('Collin Murray-Boyles',6),("Ja'Kobe Walter",6)],
    'POR': [('Deni Avdija',16),('Damian Lillard',14),('Donovan Clingan',9),('Toumani Camara',9),('Sidy Cissoko',4)],
    'MIN': [('LaMelo Ball',13),('Ayo Dosunmu',10),('Jaden McDaniels',10),('Jonathan Kuminga',8),('Rudy Gobert',7)],
    'DET': [('Cade Cunningham',14),('Duncan Robinson',8),('John Collins',8),('Ausar Thompson',6),('Daniss Jenkins',6)],
    'SA': [('Victor Wembanyama',18),("De'Aaron Fox",11),('Stephon Castle',11),('Devin Vassell',9),('Dylan Harper',9)],
    'UTAH': [('Keyonte George',17),('Darryn Peterson',13),('Ace Bailey',11),('Mo Bamba',7),('Josh Green',3)],
    'LAC': [('Darius Garland',18),('Rui Hachimura',10),('Derrick Jones Jr.',9),('Kris Dunn',7),('Isaiah Jackson',6)],
    'CHA': [('Brandon Miller',14),('Coby White',11),('Naz Reid',10),('Moussa Diabate',5),('Sion James',3)],
    'LAL': [('Luka Doncic',26),('Walker Kessler',11),('Quentin Grimes',9),('Jake LaRavia',6),('Matisse Thybulle',5)]}
ST_PCT_1119 = {  # GS card lists Bassey, Green (OUT), Cryer; MEM card lists Edey (OUT); SA card lists Harper over Champagnie
    'GS': [('Yaxel Lendeborg',16),('Brandin Podziemski',11),('Charles Bassey',6),('Draymond Green',6),('LJ Cryer',6)],
    'MEM': [('Cameron Boozer',14),('Cedric Coward',12),('Jaylen Wells',11),('Cam Spencer',10),('Zach Edey',8)],
    'LAC': [('Darius Garland',14),('Rui Hachimura',8),('Derrick Jones Jr.',7),('Isaiah Jackson',5),('Kris Dunn',5)],
    'SA': [('Victor Wembanyama',19),("De'Aaron Fox",12),('Stephon Castle',12),('Devin Vassell',10),('Dylan Harper',10)],
    'NY': [('Jalen Brunson',14),('Karl-Anthony Towns',11),('OG Anunoby',9),('Mikal Bridges',7),('Josh Hart',6)],
    'MIN': [('LaMelo Ball',14),('Ayo Dosunmu',11),('Jaden McDaniels',11),('Jonathan Kuminga',9),('Rudy Gobert',8)],
    'POR': [('Deni Avdija',14),('Damian Lillard',12),('Donovan Clingan',8),('Toumani Camara',8),('Sidy Cissoko',3)],
    'MIL': [('Tyler Herro',16),('Jaime Jaquez Jr.',12),('Kyle Kuzma',10),('Myles Turner',9),('Brayden Burries',8)]}
ST_PCT_1118 = {  # PHI card lists Jaylen Brown (OUT); MIL card lists Jaquez and Turner (RotoWire: Sims, no Jaquez); UTAH@LAL no labels, baseline
    'MEM': [('Cameron Boozer',11),('Cedric Coward',9),('Jaylen Wells',8),('Cam Spencer',7),('Zach Edey',6)],
    'CLE': [('Donovan Mitchell',18),('James Harden',15),('Peyton Watson',11),('Jarrett Allen',10),('Tyrese Proctor',5)],
    'HOU': [('Kevin Durant',12),('Alperen Sengun',10),('Amen Thompson',9),('Jabari Smith Jr.',8),('Fred VanVleet',7)],
    'IND': [('Pascal Siakam',16),('Andrew Nembhard',12),('Aaron Nesmith',9),('Ivica Zubac',9),('Kelly Oubre Jr.',9)],
    'MIL': [('Tyler Herro',13),('Jaime Jaquez Jr.',10),('Kyle Kuzma',8),('Myles Turner',7),('Brayden Burries',6)],
    'MIA': [('Giannis Antetokounmpo',18),('Bam Adebayo',14),('Klay Thompson',9),('Pelle Larsson',8),('Davion Mitchell',7)],
    'PHI': [('Jaylen Brown',15),('Joel Embiid',15),('Tyrese Maxey',15),('VJ Edgecombe',9),('Dean Wade',3)],
    'ORL': [('Desmond Bane',11),('Franz Wagner',11),('Anthony Black',8),('Jalen Suggs',7),('Wendell Carter Jr.',6)],
    'CHI': [('Norman Powell',11),('Matas Buzelis',9),('Josh Giddey',8),('Jalen Smith',6),('Isaac Okoro',5)],
    'BKN': [('Michael Porter Jr.',20),('Julius Randle',17),('Egor Demin',9),('Nolan Traore',9),("Day'Ron Sharpe",7)],
    'WSH': [('Anthony Davis',10),('Trae Young',8),('AJ Dybantsa',7),('Kyshawn George',7),('Alex Sarr',6)],
    'TOR': [('RJ Barrett',17),('Scottie Barnes',15),('Immanuel Quickley',14),('Collin Murray-Boyles',8),("Ja'Kobe Walter",8)],
    'DET': [('Cade Cunningham',17),('John Collins',10),('Ausar Thompson',7),('Daniss Jenkins',7),('Kevin Huerter',7)],
    'NO': [('Zion Williamson',16),('Saddiq Bey',14),('Jeremiah Fears',11),('Herbert Jones',6),('Yves Missi',4)],
    'ATL': [('Jalen Johnson',13),('Nickeil Alexander-Walker',12),('CJ McCollum',11),('Onyeka Okongwu',9),('Dyson Daniels',7)],
    'OKC': [('Shai Gilgeous-Alexander',22),('Ajay Mitchell',10),('Jared McCain',7),('Isaiah Hartenstein',6),('Kenrich Williams',5)],
    'GS': [('Yaxel Lendeborg',19),('Brandin Podziemski',13),('Al Horford',7),('Draymond Green',7),('LJ Cryer',7)],
    'DAL': [('Cooper Flagg',15),('Kyrie Irving',15),('P.J. Washington',9),('Daniel Gafford',6),('Caleb Martin',3)],
    'BOS': [('Jayson Tatum',20),('Paul George',15),('Derrick White',13),('Neemias Queta',8),('Jordan Walsh',4)],
    'DEN': [('Nikola Jokic',12),('Jamal Murray',11),('Aaron Gordon',6),('Cameron Johnson',6),('Christian Braun',6)],
    'UTAH': [('Keyonte George',17),('Darryn Peterson',12),('Ace Bailey',11),('Mo Bamba',7),('Josh Green',3)],
    'LAL': [('Luka Doncic',27),('Quentin Grimes',10),('Jake LaRavia',6),('Matisse Thybulle',6),('Kevon Looney',2)],
    'PHX': [('Devin Booker',14),('Dillon Brooks',10),('Jalen Green',10),('Miles Bridges',9),('Oso Ighodaro',4)],
    'SAC': [('Darius Acuff Jr.',17),('Zach LaVine',12),('Domantas Sabonis',9),("De'Andre Hunter",8),('Keegan Murray',8)],
}
ST_PCT_1123 = {  # matchup cards 11/23 (data/sources/2026-11-23); Embiid, LeBron, Nesmith, Sims, Traore, Hayes, Wembanyama, Fox, Mashack listed but DNP (dropped by alive())
    'MEM': [('Ty Jerome',19),('Cedric Coward',11),('Jaylen Wells',10),('Zach Edey',7),('Jahmai Mashack',5)],
    'CHA': [('Brandon Miller',15),('Coby White',12),('Naz Reid',11),('Moussa Diabate',6),('Sion James',4)],
    'POR': [('Deni Avdija',15),('Damian Lillard',13),('Donovan Clingan',8),('Toumani Camara',8),('Sidy Cissoko',4)],
    'PHI': [('Jaylen Brown',12),('Joel Embiid',12),('Tyrese Maxey',12),('LeBron James',9),('VJ Edgecombe',7)],
    'OKC': [('Ajay Mitchell',14),('Jared McCain',11),('Isaiah Hartenstein',8),('Kenrich Williams',7),('Micah Peavy',5)],
    'IND': [('Pascal Siakam',16),('Andrew Nembhard',12),('Aaron Nesmith',9),('Ivica Zubac',9),('Kelly Oubre Jr.',9)],
    'MIL': [('Tyler Herro',19),('Kyle Kuzma',12),('Brayden Burries',10),('Myles Turner',10),('Jericho Sims',5)],
    'TOR': [('Scottie Barnes',14),('Immanuel Quickley',13),("Ja'Kobe Walter",7),('Jakob Poeltl',7),('Allen Graves',4)],
    'BKN': [('Michael Porter Jr.',13),('Julius Randle',11),('Nolan Traore',6),('Danny Wolf',5),("Day'Ron Sharpe",5)],
    'MIN': [('LaMelo Ball',16),('Ayo Dosunmu',13),('Jaden McDaniels',12),('Jonathan Kuminga',10),('Rudy Gobert',8)],
    'CLE': [('Donovan Mitchell',18),('James Harden',15),('Peyton Watson',11),('Jarrett Allen',10),('Tyrese Proctor',5)],
    'CHI': [('Matas Buzelis',11),('Josh Giddey',10),('Jalen Smith',8),('Buddy Hield',6),('Isaac Okoro',6)],
    'PHX': [('Devin Booker',15),('Dillon Brooks',12),('Jalen Green',11),('Miles Bridges',10),('Oso Ighodaro',4)],
    'NO': [('Saddiq Bey',15),('Jeremiah Fears',12),('Derik Queen',10),('Herbert Jones',7),('Yves Missi',5)],
    'LAC': [('Darius Garland',18),('Rui Hachimura',10),('Brook Lopez',9),('Derrick Jones Jr.',9),('Max Strus',8)],
    'HOU': [('Kevin Durant',12),('Alperen Sengun',10),('Amen Thompson',9),('Jabari Smith Jr.',8),('Fred VanVleet',7)],
    'UTAH': [('Keyonte George',14),('Darryn Peterson',10),('Ace Bailey',9),('Jaxson Hayes',5),('Josh Green',3)],
    'LAL': [('Luka Doncic',25),('Walker Kessler',11),('Quentin Grimes',9),('Ziaire Williams',8),('Matisse Thybulle',6)],
    'SA': [('Victor Wembanyama',23),('Stephon Castle',14),("De'Aaron Fox",13),('Devin Vassell',12),('Julian Champagnie',9)],
    'SAC': [('Darius Acuff Jr.',9),('Zach LaVine',7),('Domantas Sabonis',5),("De'Andre Hunter",4),('Keegan Murray',4)]}
for d, tab in (('2026-11-09', ST_PCT_0911), ('2026-11-11', ST_PCT_1111), ('2026-11-12', ST_PCT_1112), ('2026-11-13', ST_PCT_1113), ('2026-11-14', ST_PCT_1114), ('2026-11-15', ST_PCT_1115), ('2026-11-16', ST_PCT_1116), ('2026-11-17', ST_PCT_1117), ('2026-11-18', ST_PCT_1118), ('2026-11-19', ST_PCT_1119), ('2026-11-23', ST_PCT_1123)):
    for tm, v in tab.items():
        ST[(d, tm)] = [(n, p, p) for n, p in v]   # StarTool prints game first basket %; same number ranks team and game

# ---------- @NBAFirstBasket ----------
SH_TIP = {  # normalized favorite; None = even
 '2026-11-05': {('ORL','PHX'):None,('MIA','GS'):'MIA'},
 '2026-11-06': {('WSH','ATL'):'WSH',('BOS','CHA'):'BOS',('PHI','CLE'):'CLE',('UTAH','DAL'):'UTAH',('OKC','MEM'):'MEM',
                ('TOR','MIL'):'TOR',('MIN','NO'):'MIN',('POR','LAL'):'LAL',('SA','SAC'):'SA'},
 '2026-11-07': {('DEN','IND'):'DEN',('BKN','ATL'):'ATL',('NY','CLE'):'CLE',('WSH','OKC'):None,('ORL','GS'):'ORL',
                ('HOU','PHX'):'PHX',('SA','POR'):'SA'},
 '2026-11-08': {('PHI','CHI'):'PHI',('LAL','DET'):'LAL',('UTAH','MIN'):'MIN',('BKN','DAL'):'DAL',('BOS','MIL'):'BOS',
                ('NO','LAC'):'LAC',('MIA','SAC'):'MIA'},
 '2026-11-09': {('IND','DAL'):'IND',('DEN','HOU'):'DEN',('SA','PHX'):'SA',('NO','GS'):None},
 '2026-11-11': {('WSH','IND'):'WSH',('CLE','NY'):'CLE',('BOS','TOR'):'TOR',('SA','CHI'):'SA',('DEN','MEM'):'MEM',
                ('LAL','MIL'):'LAL',('BKN','NO'):'BKN',('ORL','UTAH'):'ORL',('GS','HOU'):'HOU',('OKC','POR'):'POR'},
 '2026-11-12': {('TOR','PHI'):'TOR',('DET','WSH'):'WSH',('DAL','MIN'):'MIN',('CHA','PHX'):'PHX'},
 '2026-11-23': {('MEM','CHA'):'MEM',('POR','PHI'):'PHI',('OKC','IND'):'OKC',('BKN','MIN'):'MIN',('MIL','TOR'):'TOR',('PHX','NO'):'PHX',
                ('CLE','CHI'):'CLE',('LAC','HOU'):'LAC',('UTAH','LAL'):'LAL',('SA','SAC'):'SA'},   # tip sheet jumper tip win %; PHI jumper Embiid (OUT), UTAH Hayes (OUT), SA Wembanyama (OUT)
 '2026-11-18': {('MEM','CLE'):'CLE',('HOU','IND'):'IND',('MIL','MIA'):'MIA',('PHI','ORL'):'ORL',('CHI','BKN'):'BKN',('WSH','TOR'):'WSH',
                ('DET','NO'):'DET',('GS','DAL'):'GS',('ATL','OKC'):'OKC',('BOS','DEN'):'DEN',('UTAH','LAL'):'LAL',('PHX','SAC'):'PHX'},   # tip sheet normalized (log5); MIL jumper Turner on the sheet; Hayes, Kessler, Horford tagged
 '2026-11-17': {('NY','TOR'):'NY',('POR','MIN'):None,('DET','SA'):'SA',('UTAH','LAC'):'LAC',('CHA','LAL'):None},   # tip sheet normalized; LAL jumper Mamukelashvili 0% (no sample) = no call
 '2026-11-16': {('ORL','BOS'):'ORL',('CHI','CLE'):'CLE',('MEM','WSH'):'MEM',('HOU','MIA'):'MIA',('PHI','BKN'):'PHI',
                ('GS','NO'):'GS',('POR','MIN'):None,('PHX','DEN'):'DEN'},   # tip sheet normalized (log5 of jumper tip %); POR/MIN 54 vs 54 = no call
 '2026-11-15': {('IND','PHI'):None,('LAL','PHX'):'LAL',('CHA','LAC'):'LAC',('SA','UTAH'):'SA',('DAL','BOS'):'BOS',
                ('NY','TOR'):'TOR',('HOU','WSH'):'WSH',('ATL','MIL'):'ATL',('OKC','SAC'):'OKC'},   # tip sheet normalized; PHI jumper Wade 0% = no call
 '2026-11-14': {('DEN','NO'):'DEN',('DAL','CLE'):'CLE',('DET','MIA'):'MIA',('BKN','MEM'):'MEM',('CHI','MIN'):'MIN'},   # tip sheet normalized
 '2026-11-13': {('NY','IND'):'NY',('MIL','ORL'):'ORL',('CLE','MIA'):'MIA',('ATL','CHI'):'ATL',('MEM','NO'):'MEM',
                ('UTAH','HOU'):'HOU',('GS','SA'):'SA',('POR','SAC'):'POR',('OKC','LAC'):'LAC'},   # tip sheet only, normalized
}
# fb cards: team -> "Name bsk/gm; ..." (1st Bsk = share of team's first baskets, 1st Gm = game first basket)
SH_RAW = {
 '2026-11-05': {'ORL': "Wendell Carter Jr. 24/-; Desmond Bane 23/-; Franz Wagner 22/-; Anthony Black 14/-",
                'PHX': "Jalen Green 28/-; Devin Booker 27/-; Dillon Brooks 22/-; Khaman Maluach 14/-",
                'MIA': "Giannis Antetokounmpo 34/-; Bam Adebayo 32/-; Andrew Wiggins 14/-; Klay Thompson 13/-",
                'GS': "Stephen Curry 22/-; Brandin Podziemski 22/-; Draymond Green 20/-; Yaxel Lendeborg 13/-"},
 '2026-11-06': {
  'WSH': "Trae Young 9/5; Kyshawn George 16/7; AJ Dybantsa 67/33; Anthony Davis 22/11; Alex Sarr 20/11",
  'ATL': "Nickeil Alexander-Walker 22/11; Dyson Daniels 13/7; Luguentz Dort 25/12; Onyeka Okongwu 22/10",
  'BOS': "Derrick White 19/8; Paul George 27/18; Jayson Tatum 21/10",
  'CHA': "Coby White 19/11; Sion James 4/0; Brandon Miller 33/16; Naz Reid 18/9",
  'PHI': "Tyrese Maxey 21/13; VJ Edgecombe 13/4; Jaylen Brown 28/15; LeBron James 22/14; Joel Embiid 37/22",
  'CLE': "James Harden 14/8; Donovan Mitchell 20/9; Peyton Watson 13/2; Evan Mobley 31/19; Jarrett Allen 35/27",
  'MIN': "LaMelo Ball 25/13; Ayo Dosunmu 4/0; Jonathan Kuminga 5/0; Jaden McDaniels 16/12; Rudy Gobert 22/9",
  'NO': "Dejounte Murray 22/11; Jeremiah Fears 20/12; Trey Murphy III 19/10; Zion Williamson 21/13; Karlo Matkovic 0/0",
  'UTAH': "Keyonte George 26/13; Darryn Peterson 14/0; Ace Bailey 21/12; Lauri Markkanen 27/19; Jaxson Hayes 15/8",
  'DAL': "Kyrie Irving 0/0; Max Christie 23/9; Cooper Flagg 24/8; P.J. Washington 20/10; Daniel Gafford 22/16",
  'TOR': "Immanuel Quickley 19/6; RJ Barrett 20/13; Ja'Kobe Walter 10/7; Scottie Barnes 17/10; Jakob Poeltl 16/5",
  'MIL': "Tyler Herro 19/14; Jaime Jaquez Jr. 50/25; Kyle Kuzma 14/8; Myles Turner 15/4",
  'OKC': "Shai Gilgeous-Alexander 14/7; Ajay Mitchell 22/7; Kenrich Williams 0/0; Isaiah Hartenstein 22/7",
  'MEM': "Ty Jerome 29/10; Cedric Coward 21/9; Jaylen Wells 20/7; Cameron Boozer 29/0; Zach Edey 18/18",
  'POR': "Damian Lillard 17/17; Scoot Henderson 22/11; Toumani Camara 13/5; Deni Avdija 31/12; Donovan Clingan 18/9",
  'LAL': "Luka Doncic 35/15; Austin Reaves 21/16; Ziaire Williams 12/0; Matisse Thybulle 25/12; Walker Kessler 15/15",
  'SA': "De'Aaron Fox 19/14; Stephon Castle 20/11; Dylan Harper 8/0; Devin Vassell 23/14; Victor Wembanyama 42/29",
  'SAC': "Darius Acuff Jr. 14/0; Zach LaVine 25/11; De'Andre Hunter 28/25; Precious Achiuwa 15/8; Domantas Sabonis 32/14"},
 '2026-11-07': {
  'DEN': "Jamal Murray 31/23; Christian Braun 0/0; Cameron Johnson 17/11; Aaron Gordon 21/12; Nikola Jokic 31/14",
  'IND': "Andrew Nembhard 22/9; Kelly Oubre Jr. 19/16; Aaron Nesmith 19/6; Pascal Siakam 27/14; Ivica Zubac 35/10",
  'BKN': "Nolan Traore 19/8; Michael Porter Jr. 38/20; Chaney Johnson 0/0; Julius Randle 19/11; Day'Ron Sharpe 33/13",
  'ATL': "Kingston Flemings 50/50; Nickeil Alexander-Walker 23/11; Dyson Daniels 13/7; Jalen Johnson 18/7; Onyeka Okongwu 22/10",
  'NY': "Jalen Brunson 28/21; Mikal Bridges 19/8; Landry Shamet 23/15; OG Anunoby 17/8; Karl-Anthony Towns 20/13",
  'CLE': "James Harden 13/8; Donovan Mitchell 21/9; Peyton Watson 13/2; Evan Mobley 30/19; Jarrett Allen 34/27",
  'WSH': "Trae Young 8/4; Kyshawn George 16/7; AJ Dybantsa 40/20; Anthony Davis 25/11; Alex Sarr 21/11",
  'OKC': "Shai Gilgeous-Alexander 14/7; Ajay Mitchell 21/7; Kenrich Williams 13/13; Isaiah Hartenstein 21/7",
  'ORL': "Jase Richardson 0/0; Anthony Black 14/5; Desmond Bane 23/10; Franz Wagner 24/13; Wendell Carter Jr. 24/16",
  'GS': "Stephen Curry 22/10; Brandin Podziemski 21/12; Yaxel Lendeborg 11/0; Gui Santos 6/6; Draymond Green 19/10",
  'HOU': "Fred VanVleet 29/14; Amen Thompson 20/7; Kevin Durant 19/10; Jabari Smith Jr. 13/7; Alperen Sengun 26/14",
  'PHX': "Devin Booker 28/14; Jalen Green 28/13; Dillon Brooks 22/9; Miles Bridges 9/6; Khaman Maluach 14/14",
  'SA': "De'Aaron Fox 19/15; Stephon Castle 20/11; Dylan Harper 7/0; Devin Vassell 22/13; Victor Wembanyama 42/29",
  'POR': "Damian Lillard 25/25; Scoot Henderson 20/10; Toumani Camara 13/5; Deni Avdija 31/11; Donovan Clingan 18/9"},
 '2026-11-08': {
  'PHI': "Tyrese Maxey 21/13; VJ Edgecombe 14/5; Jaylen Brown 29/15; LeBron James 22/14; Joel Embiid 36/21",
  'CHI': "Josh Giddey 17/3; Norman Powell 22/10; Matas Buzelis 25/7; Caleb Wilson 38/0; Jalen Smith 34/7",
  'LAL': "Luka Doncic 36/16; Austin Reaves 20/15; Ziaire Williams 12/0; Matisse Thybulle 20/10; Walker Kessler 13/13",
  'DET': "Cade Cunningham 16/8; Duncan Robinson 14/7; Ausar Thompson 14/5; John Collins 28/14; Paul Reed 35/18",
  'UTAH': "Keyonte George 25/13; Darryn Peterson 11/0; Ace Bailey 20/12; Lauri Markkanen 30/22; Jaxson Hayes 13/7",
  'MIN': "LaMelo Ball 26/14; Ayo Dosunmu 7/0; Jonathan Kuminga 4/0; Jaden McDaniels 16/12; Rudy Gobert 22/9",
  'BKN': "Nolan Traore 22/11; Michael Porter Jr. 38/20; Chaney Johnson 0/0; Julius Randle 19/11; Day'Ron Sharpe 31/13",
  'DAL': "Kyrie Irving 14/0; Max Christie 23/9; Cooper Flagg 23/8; P.J. Washington 21/10; Daniel Gafford 21/15",
  'BOS': "Derrick White 18/8; Hugo Gonzalez 17/0; Jayson Tatum 23/13; Paul George 26/18; Neemias Queta 29/18",
  'MIL': "Brayden Burries 0/0; Tyler Herro 18/13; Jaime Jaquez Jr. 60/30; Kyle Kuzma 13/8; Myles Turner 15/4",
  'MIA': "Davion Mitchell 15/4; Klay Thompson 12/6; Andrew Wiggins 15/12; Giannis Antetokounmpo 33/16; Bam Adebayo 31/24",
  'SAC': "Darius Acuff Jr. 11/0; Zach LaVine 24/11; De'Andre Hunter 27/24; Keegan Murray 17/4; Domantas Sabonis 38/13",
  'NO': "Dejounte Murray 20/10; Jeremiah Fears 21/12; Trey Murphy III 19/9; Zion Williamson 20/13; Karlo Matkovic 14/14",
  'LAC': "Darius Garland 12/12; Kris Dunn 9/5; Derrick Jones Jr. 23/17; Rui Hachimura 25/12; Brook Lopez 26/7"},
 '2026-11-09': {
  'LAL': "Luka Doncic 36/16; Austin Reaves 21/16; Matisse Thybulle 18/9; Jake LaRavia 10/8; Walker Kessler 13/13",
  'ATL': "Kingston Flemings 33/33; Nickeil Alexander-Walker 23/11; Dyson Daniels 13/6; Jalen Johnson 19/7; Onyeka Okongwu 21/10",
  'WSH': "Trae Young 8/4; Kyshawn George 17/7; AJ Dybantsa 33/17; Anthony Davis 25/11; Alex Sarr 21/11",
  'DET': "Cade Cunningham 16/8; Duncan Robinson 13/7; Ausar Thompson 15/5; John Collins 28/14; Paul Reed 33/17",
  'CLE': "James Harden 13/8; Donovan Mitchell 20/9; Peyton Watson 13/2; Evan Mobley 31/20; Jarrett Allen 34/27",
  'CHA': "Coby White 21/10; Grayson Allen 32/18; Sion James 4/0; Naz Reid 15/8; Ryan Kalkbrenner 22/6",
  'MEM': "Ty Jerome 26/9; Cedric Coward 20/9; Jaylen Wells 19/6; Cameron Boozer 33/0; Zach Edey 21/16",
  'TOR': "Immanuel Quickley 19/6; RJ Barrett 19/12; Ja'Kobe Walter 13/6; Scottie Barnes 17/9; Jakob Poeltl 16/5",
  'IND': "Andrew Nembhard 22/9; Kelly Oubre Jr. 19/16; Aaron Nesmith 18/6; Pascal Siakam 28/15; Ivica Zubac 35/10",
  'DAL': "Kyrie Irving 13/0; Caleb Martin 20/7; Cooper Flagg 23/8; P.J. Washington 20/9; Daniel Gafford 20/15",
  'DEN': "Jamal Murray 30/22; Christian Braun 0/0; Cameron Johnson 17/11; Aaron Gordon 23/11; Nikola Jokic 30/14",
  'HOU': "Fred VanVleet 25/13; Amen Thompson 20/7; Kevin Durant 19/10; Jabari Smith Jr. 13/6; Alperen Sengun 27/15",
  'SA': "De'Aaron Fox 19/14; Stephon Castle 20/11; Dylan Harper 6/0; Devin Vassell 22/13; Victor Wembanyama 43/30",
  'PHX': "Devin Booker 28/14; Jalen Green 29/12; Dillon Brooks 22/9; Miles Bridges 9/6; Oso Ighodaro 3/3",
  'NO': "Dejounte Murray 19/10; Jeremiah Fears 20/12; Trey Murphy III 20/11; Zion Williamson 20/12; Karlo Matkovic 13/13",
  'GS': "Stephen Curry 24/12; Brandin Podziemski 21/11; Yaxel Lendeborg 10/0; Gui Santos 5/5; Draymond Green 19/10"},
}
# 11/12 on: the fbsheet (First Basket Cheat Sheet) logged per starter in fbsheet_log.csv
HAND = set(SH_RAW)
for r in csv.DictReader(open(R + '/analysis/nba/out/cheatsheet/fbsheet_log.csv')):
    if r['date'] in COMMITS and r['date'] not in HAND:
        t = SH_RAW.setdefault(r['date'], {})
        t[r['team']] = (t[r['team']] + '; ' if r['team'] in t else '') + f"{r['player']} {r['first_bsk_pct']}/{r['first_gm_pct']}"
SH = {}
for d, tab in SH_RAW.items():
    for tm, s in tab.items():
        v = []
        for part in s.split('; '):
            name, nums = part.rsplit(' ', 1)
            b, g = nums.split('/')
            v.append((name, int(b), None if g == '-' else int(g)))
        SH[(d, tm)] = v

TP_TIP = {}
for r in csv.DictReader(open(R + '/analysis/nba/out/cheatsheet/tipproj_log.csv')):
    if r['tipproj_pick'] not in ('', 'EVEN'):   # 50/50 = no call; graded on G's tip winner (12/31)
        a, h = [x.strip() for x in r['game'].split('@')]
        TP_TIP[(r['date'], a, h)] = r['tipproj_pick']

# PickList (12/31/26 NEW source: Tim's picks list with odds, 2 names per game): g1 = first name, g2 = either name.
PL = {}
for r in csv.DictReader(open(R + '/analysis/nba/out/cheatsheet/picklist_log.csv')):
    a, h = [x.strip() for x in r['game'].split('@')]
    PL[(r['date'], a, h)] = [r['pick1'], r['pick2']]

# ---------- scoring ----------
def alive(lst, k):
    return [x for x in lst if norm(x[0]) in G[k]['played']]


def records():
    """One row per (source, metric, item): item = game for tip / game #1, (game, team) for team top 2."""
    rows = []
    for k, g in sorted(G.items()):
        d, a, h = k
        tips = {'Ours': OURS_TIP.get(k), 'TipProj': TP_TIP.get(k)}
        st = ST_TIP.get(d, {}).get((a, h))
        tips['StarTool'] = None if not st or st[0] == st[1] else (a if st[0] > st[1] else h)
        tips['@NBAFirstBasket'] = SH_TIP.get(d, {}).get((a, h))
        for s, t in tips.items():
            if t and g['tipw']:
                rows.append((s, 'tip', k, t == g['tipw']))
        for s, P in (('Ours', OURS), ('StarTool', ST), ('@NBAFirstBasket', SH)):
            if (d, a) not in P or (d, h) not in P:
                continue
            both = alive(P[(d, a)], k) + alive(P[(d, h)], k)
            # game #1 needs a printed game chance; a tie at the top = no call
            ranked = sorted([x for x in both if x[2] is not None], key=lambda x: (-x[2], -(x[1] or 0)))
            if ranked and (len(ranked) < 2 or ranked[0][2] != ranked[1][2] or ranked[0][1] != ranked[1][1]):
                rows.append((s, 'g1', k, norm(ranked[0][0]) == g['fp']))
            for tm in (a, h):
                lst = alive(P[(d, tm)], k)
                if not (s == 'StarTool' and P[(d, tm)][0][1] is None):   # star/bomb order kept as printed
                    lst = sorted(lst, key=lambda x: (-x[1], -(x[2] or 0)))
                top2 = [norm(x[0]) for x in lst[:2]]
                if not top2 or tm not in g['tp']:
                    continue
                hit = g['tp'][tm] in top2
                rows.append((s, 't2', (k, tm), hit))
                if tm == g['fpteam']:
                    rows.append((s, 'win2', k, hit))
        if k in PL:   # PickList vs our top 2 overall in the same games
            pl = [n for n in PL[k] if norm(n) in g['played']]
            if pl:
                rows.append(('PickList', 'g1', k, norm(pl[0]) == g['fp']))
                rows.append(('PickList', 'g2', k, g['fp'] in [norm(n) for n in pl]))
            ours2 = sorted(alive(OURS.get((d, a), []), k) + alive(OURS.get((d, h), []), k), key=lambda x: -x[2])[:2]
            if ours2:
                rows.append(('Ours', 'g2', k, g['fp'] in [norm(x[0]) for x in ours2]))
    return rows


SRC = ('Ours', 'StarTool', '@NBAFirstBasket', 'TipProj', 'PickList')


def tally(rows, metric, items=None):
    out = {}
    for s in SRC:
        v = [h for (x, m, it, h) in rows if x == s and m == metric and (items is None or it in items)]
        out[s] = (sum(v), len(v))
    return out


if __name__ == '__main__':
    rows = records()
    pct = lambda w, n: f"{w}/{n} ({100 * w / n:.0f}%)" if n else 'no data'
    print('ALL LOGGED')
    for m in ('tip', 'g1', 'g2', 'win2', 't2'):
        print(m, {s: pct(*v) for s, v in tally(rows, m).items()})
    print('HEAD TO HEAD (items every listed source called)')
    for m, srcs in (('tip', ('Ours', 'StarTool', '@NBAFirstBasket')), ('tip', SRC), ('g1', ('Ours', 'StarTool', '@NBAFirstBasket')),
                    ('g1', ('Ours', '@NBAFirstBasket')), ('t2', ('Ours', 'StarTool', '@NBAFirstBasket')),
                    ('win2', ('Ours', 'StarTool', '@NBAFirstBasket')), ('g2', ('Ours', 'PickList')),
                    ('tip', ('Ours', 'TipProj'))):
        sets = [{it for (x, mm, it, h) in rows if x == s and mm == m} for s in srcs]
        common = set.intersection(*sets)
        t = tally(rows, m, common)
        print(m, len(common), {s: pct(*t[s]) for s in srcs})
    print('BY DATE (tip / game #1 / team top 2)')
    for d in COMMITS:
        line = []
        for s in SRC:
            r = [(m, h) for (x, m, it, h) in rows if x == s and (it[0][0] if m == 't2' else it[0]) == d]
            f = lambda mm: (sum(h for m, h in r if m == mm), sum(1 for m, h in r if m == mm))
            line.append(f"{s} {'%d-%d' % (f('tip')[0], f('tip')[1] - f('tip')[0])} / {f('g1')[0]}of{f('g1')[1]} / {f('t2')[0]}of{f('t2')[1]}")
        print(d[5:], ' | '.join(line))
    print('TOP 3 COVERAGE (ours, game first basket; details: analysis/reports/top3_coverage.py)')
    import top3_coverage as t3
    trs = t3.rows()
    for d in COMMITS:
        dr = [r for r in trs if r['date'] == d]
        gms = {r['game'] for r in dr}
        print(d[5:], f"top 3 {len({r['game'] for r in dr if r['result'] == 'W'})} of {len(gms)}",
              ' '.join(f"#{k} {sum(1 for r in dr if r['rank'] == k and r['result'] == 'W')}" for k in (1, 2, 3)))
