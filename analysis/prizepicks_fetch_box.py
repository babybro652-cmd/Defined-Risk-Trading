import json,urllib.request,datetime as dt,concurrent.futures as cf
T={'ORL','WSH','BKN','CHA','IND','CHI','OKC','MIL','PHI','HOU'}
def get(u): return json.load(urllib.request.urlopen(u,timeout=30))
ids=[]
d0=dt.date(2026,10,20)
for i in range(39):
    d=(d0+dt.timedelta(i)).strftime('%Y%m%d')
    s=get(f'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={d}')
    for e in s['events']:
        c=e['competitions'][0]
        ab={x['team']['abbreviation'] for x in c['competitors']}
        if ab&T and c['status']['type']['completed']: ids.append((e['id'],d))
def summ(x):
    eid,d=x
    s=get(f'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={eid}')
    rows=[]
    for tb in s['boxscore'].get('players',[]):
        t=tb['team']['abbreviation']
        st=tb['statistics'][0];keys=st['keys']
        for a in st['athletes']:
            if not a.get('stats'): rows.append(dict(team=t,name=a['athlete']['displayName'],minutes='DNP'));continue
            r=dict(zip(keys,a['stats']));r.update(team=t,name=a['athlete']['displayName'],starter=a.get('starter'))
            rows.append(r)
    sc={c['team']['abbreviation']:int(c.get('score',0)) for c in s['header']['competitions'][0]['competitors']}
    return eid,dict(date=d,rows=rows,score=sc)
with cf.ThreadPoolExecutor(8) as ex: G=dict(ex.map(summ,ids))
json.dump({'games':G},open('nba_box.json','w'))
print(len(G)); print(list(G.values())[0]['rows'][0])
