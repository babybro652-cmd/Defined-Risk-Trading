import csv, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
D='2026-12-19'; OUT=f'analysis/nba/out/charts/plan_{D}.png'
mc={r['pick']:r for r in csv.DictReader(open('analysis/odds/out/market_check.csv')) if r['date']==D and r['log']=='top3_log'}
top=[r for r in csv.DictReader(open('analysis/nba/out/top3_log.csv')) if r['date']==D]
TIME={'POR @ CHA':'6:00','ORL @ ATL':'7:00','CHI @ DAL':'8:00','LAL @ DEN':'9:00'}
NOTE={'POR @ CHA':'Tip POR 58%: off list. Lillard, Sharpe OUT; Miller Q','ORL @ ATL':'Tip ORL 61% but #1 only 13.2%: off list. Carter Q (Bitadze jumps if out)','CHI @ DAL':'Tip CHI 63% but Powell 15.6% (just under 16%). FD +750 past take: tracking','LAL @ DEN':'Tip LAL 59.9%, Reaves 15.7%: off list. Doncic OUT, Thybulle Q'}
ORDER=['POR @ CHA','ORL @ ATL','CHI @ DAL','LAL @ DEN']
TIPF={'POR @ CHA':'POR 58%','ORL @ ATL':'ORL 61%','CHI @ DAL':'CHI 63%','LAL @ DEN':'LAL 60%'}
top.sort(key=lambda r:(ORDER.index(r['game']),int(r['rank'])))
games=[]
for r in top:
    if r['game'] not in [g[0] for g in games]: games.append((r['game'],[]))
    [g for g in games if g[0]==r['game']][0][1].append(r)
fig=plt.figure(figsize=(7.2,7.8),dpi=170); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(258,410); ax.axis('off')
def card(x,y,w,h,ec='#2c3850',lw=1): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',fc=CARD,ec=ec,lw=lw))
ax.text(5,405,'NBA PLAN  •  SAT 12/19 (PRELIM, 5:30 PM)',color=TXT,fontsize=16,weight='bold',va='center')
ax.text(5,400.5,'Play list (tip 60%+ calibrated, #1 16%+): NONE tonight. No game\'s #1 reaches 16%.',color=MUTED,fontsize=8.3,va='center')
ax.text(5,396.8,'FB straights $0. Powell FD +750 past take +671: off list, tracking. Rerun after official fives.',color=MUTED,fontsize=8.3,va='center')
ax.text(5,392,'FIRST BASKET  (top 3; chance  fair / take-at  FD price)',color=GOLD,fontsize=11,weight='bold',va='center')
y=388
for g,rs in games:
    h=26; on=False; card(4,y-h,92,h,GOLD if on else '#2c3850',1.6 if on else 1)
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
ax.text(5,y,'DD bet (big, $0.25): Clingan DD FD +158 (take +155) TAKE, bet chance 43%.',color=TXT,fontsize=8.2,va='center')
ax.text(5,y-4,'OUT: Doncic, Lillard, Sharpe, Kyrie, Lively, PJ Washington, Banchero, F. Wagner. Q: Miller, Carter, Thybulle, Powell.',color=MUTED,fontsize=7.6,va='center')
ax.text(5,y-8,'Bet only at take-at or longer. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8,va='center')
fig.savefig(OUT,facecolor=BG); print(OUT)
