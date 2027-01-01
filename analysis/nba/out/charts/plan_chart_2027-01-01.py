import csv, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
D='2027-01-01'; OUT=f'analysis/nba/out/charts/plan_{D}.png'
top=[r for r in csv.DictReader(open('analysis/nba/out/top3_log.csv')) if r['date']==D]
ORDER=['SA @ WSH','ORL @ DET','LAC @ TOR','PHI @ MIL','DAL @ HOU','BOS @ UTAH']
TIME=dict(zip(ORDER,['5:00','7:30','7:30','8:00','8:30','9:30']))
TIPF={'SA @ WSH':'SA 74%','ORL @ DET':'ORL 61%','LAC @ TOR':'TOR 52%','PHI @ MIL':'MIL 51%','DAL @ HOU':'HOU 51%','BOS @ UTAH':'BOS 50%'}
PLAY={'SA @ WSH'}
by={}
for r in top: by.setdefault(r['game'],[]).append(r)
for v in by.values(): v.sort(key=lambda r:int(r['rank']))
def am(p):
    dec=1/p; return '+%d'%round((dec-1)*100)
h=11.6; n=len(ORDER); H=46+n*(h+1.2)+14
fig=plt.figure(figsize=(7.2,7.2*H/150),dpi=170); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,H); ax.axis('off')
y=H-5
ax.text(5,y,'NBA PLAN  •  FRI 1/1 (STEP 1, 4 PM)',color=TXT,fontsize=16,weight='bold',va='center'); y-=5
ax.text(5,y,'Play list (tip 60%+ cal, #1 16%+): SA@WSH only',color=GOLD,fontsize=9,va='center'); y-=4
ax.text(5,y,'Placed: Wemby $10 +300, Vassell $5 +650. Grids: early, late, combo.',color=TXT,fontsize=8.4,va='center'); y-=4
ax.text(5,y,'2x2x2 pools = our top 2 per game. 68 combos x $0.10 (grid file).',color=MUTED,fontsize=8.3,va='center'); y-=6
for g in ORDER:
    rs=by.get(g,[]); on=g in PLAY
    ax.add_patch(FancyBboxPatch((4,y-h),92,h,boxstyle='round,pad=0.3,rounding_size=1.2',fc=CARD,ec=GOLD if on else '#2c3850',lw=1.6 if on else 1))
    ax.text(7,y-2.8,g,color=TXT,fontsize=11,weight='bold',va='center')
    ax.text(40,y-2.8,TIME[g]+' PM',color=MUTED,fontsize=9,va='center')
    ax.text(93,y-2.8,'Tip '+TIPF[g],color=GREEN if on else MUTED,fontsize=9.5,weight='bold',va='center',ha='right')
    for i,r in enumerate(rs[:2]):
        p=float(r['p']) if r.get('p') else None
        yy=y-6.3-i*3.4
        ax.text(9,yy,f'#{i+1}',color=GOLD if i==0 else BLUE,fontsize=9,weight='bold',va='center')
        ax.text(15,yy,r['player'],color=TXT,fontsize=9.2,va='center')
        if p: ax.text(93,yy,f"{p*100:.1f}%  fair {am(p)}",color=MUTED,fontsize=8.6,va='center',ha='right')
    y-=h+1.2
ax.text(5,y-1,'Recheck fives at tip minus 30 min. Q: Sarr, Riley, Poeltl, Quickley, Rollins.',color=TXT,fontsize=8,va='center')
ax.text(5,y-5,'OUR MODEL only. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8,va='center')
fig.savefig(OUT,facecolor=BG); print(OUT)
