import csv, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
D='2026-12-18'; OUT=f'analysis/nba/out/charts/plan_{D}.png'
mc={r['pick']:r for r in csv.DictReader(open('analysis/odds/out/market_check.csv')) if r['date']==D and r['log']=='top3_log'}
top=[r for r in csv.DictReader(open('analysis/nba/out/top3_log.csv')) if r['date']==D]
TIME={'OKC @ CHA':'7:00','NY @ WSH':'7:00','GS @ TOR':'7:00','UTAH @ BOS':'7:30','ORL @ BKN':'7:30','CLE @ DET':'7:30'}
NOTE={'CHI @ SA':'PLAY LIST game. Wemby FD +270 SHORT of +369: no straight yet','LAC @ MIA':'Tip 57%: off list. Bam FD +550 past take, tracking only',
 'SAC @ NO':'Tip 56%: off list. Sabonis FD +650 past take, tracking only','LAL @ MIN':'Doncic Q (calf). Tip 58%: off list',
 'GS @ TOR':'Curry Q, Draymond OUT. Coin-flip tip','NY @ WSH':'Davis OUT, Sarr jumps. Tip NY 52%. Towns FD +650 past take: tracking','UTAH @ BOS':'Tip 65% but #1 only 13.6%: off list',
 'ORL @ BKN':'Carter OUT, Bitadze jumps. Tip 56%: off list','CLE @ DET':'Tip 61% but #1 only 14.4%: off list','PHX @ MIL':'Herro Q. Coin-flip tip',
 'OKC @ CHA':'Mara 15.2%, tip 55%: off list. No FD price yet','HOU @ MEM':'Coin-flip tip: off list'}
ORDER=['OKC @ CHA','NY @ WSH','GS @ TOR','UTAH @ BOS','ORL @ BKN','CLE @ DET','LAC @ MIA','HOU @ MEM','PHX @ MIL','LAL @ MIN','SAC @ NO','CHI @ SA']
TIPF={'OKC @ CHA':'OKC 55%','NY @ WSH':'WSH 52%','GS @ TOR':'GS 53%','UTAH @ BOS':'UTAH 65%','ORL @ BKN':'ORL 61%','CLE @ DET':'CLE 61%','LAC @ MIA':'MIA 57%','HOU @ MEM':'HOU 51%','PHX @ MIL':'PHX 50%','LAL @ MIN':'LAL 58%','SAC @ NO':'SAC 56%','CHI @ SA':'SA 81%'}
top.sort(key=lambda r:(ORDER.index(r['game']),int(r['rank'])))
games=[]
for r in top:
    if r['game'] not in [g[0] for g in games]: games.append((r['game'],[]))
    [g for g in games if g[0]==r['game']][0][1].append(r)
fig=plt.figure(figsize=(7.2,20.5),dpi=170); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,410); ax.axis('off')
def card(x,y,w,h,ec='#2c3850',lw=1): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',fc=CARD,ec=ec,lw=lw))
ax.text(5,405,'NBA PLAN  •  FRI 12/18 (6:35 PM, STEP 2)',color=TXT,fontsize=16,weight='bold',va='center')
ax.text(5,400.5,'Play list (tip 60%+ calibrated, #1 16%+): CHI@SA Wembanyama only. FD +270 < take +369: SHORT.',color=MUTED,fontsize=8.3,va='center')
ax.text(5,396.8,'FB straights $0 unless Wemby reaches +369. Fives expected, rerun after official lineups.',color=MUTED,fontsize=8.3,va='center')
ax.text(5,392,'FIRST BASKET  (top 3; chance  fair / take-at  FD price)',color=GOLD,fontsize=11,weight='bold',va='center')
y=388
for g,rs in games:
    h=26; on=g=='CHI @ SA'; card(4,y-h,92,h,GOLD if on else '#2c3850',1.6 if on else 1)
    tip=f"Tip {rs[0]['tip_cal'] if False else ''}"
    tf=[x for x in rs][0]
    ax.text(7,y-3.5,g,color=TXT,fontsize=12,weight='bold',va='center')
    ax.text(40,y-3.5,TIME.get(g,'8:00')+' PM',color=MUTED,fontsize=9.5,va='center')
    try: tc=float(tf.get('tip_cal') or 0); tcs=f"{tc*100:.0f}%" if tc<=1 else f"{tc:.0f}%"
    except: tcs=''
    ax.text(93,y-3.5,'Tip '+TIPF[g],color=GREEN,fontsize=10,weight='bold',va='center',ha='right')
    for i,r in enumerate(rs[:3]):
        m=mc.get(r['player'],{}); yy=y-9-i*4
        fd=m.get('fd_price') or 'n/a'; tag=m.get('fd_vs_take','')
        ax.text(9,yy,f'#{i+1}',color=GOLD if i==0 else BLUE,fontsize=9.5,weight='bold',va='center')
        ax.text(15,yy,f"{r['player']}",color=TXT,fontsize=9.6,va='center')
        ax.text(57,yy,f"{float(m.get('our_p') or 0)*100:.1f}%  {m.get('fair','')} / {m.get('take_at','')}",color=MUTED,fontsize=8.8,va='center')
        ax.text(93,yy,f"FD {fd} {tag}",color=GREEN if tag=='TAKE' else RED,fontsize=8.8,va='center',ha='right')
    ax.text(9,y-h+2.6,NOTE.get(g,''),color=GOLD if on else RED,fontsize=8,va='center',style='italic')
    y-=h+3
ax.text(5,y,'DD bets (bigs, $0.25): Diabate DD FD +230 (take +142) TAKE; Kessler DD FD +120 (take +103) TAKE.',color=TXT,fontsize=8.2,va='center')
ax.text(5,y-4,'Q: Curry, Doncic, Herro. OUT: Draymond, A. Davis, W. Carter Jr. Kuminga starts (MIN). Murray-Boyles not in TOR five.',color=MUTED,fontsize=8,va='center')
ax.text(5,y-8,'Bet only at take-at or longer. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8,va='center')
fig.savefig(OUT,facecolor=BG); print(OUT)
