import csv, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
D='2026-12-31'; OUT=f'analysis/nba/out/charts/plan_{D}.png'
top=[r for r in csv.DictReader(open('analysis/nba/out/top3_log.csv')) if r['date']==D]
ORDER=['SA @ CHA','MIL @ ATL','LAC @ CLE','ORL @ IND','DEN @ MIN','BKN @ SAC','LAL @ NO','MIA @ OKC','NY @ PHX']
TIME=dict(zip(ORDER,['1:00','3:00','3:00','3:00','4:00','6:00','8:00','8:00','9:00']))
TIPF={'SA @ CHA':'SA 72%','MIL @ ATL':'MIL 57%','LAC @ CLE':'CLE 54%','ORL @ IND':'ORL 55%','DEN @ MIN':'EVEN 50%',
      'BKN @ SAC':'BKN 58%','LAL @ NO':'LAL 57%','MIA @ OKC':'MIA 69%','NY @ PHX':'NY 51%'}
PLAY={'SA @ CHA','MIA @ OKC'}
by={}
for r in top: by.setdefault(r['game'],[]).append(r)
for v in by.values(): v.sort(key=lambda r:int(r['rank']))
def am(p):
    dec=1/p; return '+%d'%round((dec-1)*100)
h=11.6; n=len(ORDER); H=46+n*(h+1.2)+14
fig=plt.figure(figsize=(7.2,7.2*H/150),dpi=170); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,H); ax.axis('off')
y=H-5
ax.text(5,y,'NBA PLAN  •  THU 12/31 (STEP 1, 12 PM)',color=TXT,fontsize=16,weight='bold',va='center'); y-=5
ax.text(5,y,'Play list (tip 60%+ cal, #1 16%+): SA@CHA, MIA@OKC',color=GOLD,fontsize=9,va='center'); y-=4
ax.text(5,y,'Straights Wemby $2, Bam $2, Vassell $1, Giannis $1. 2-legs 4 x $1.',color=TXT,fontsize=8.4,va='center'); y-=4
ax.text(5,y,'Optional 3-legs (LAL Luka leg, under 60% tip) 2 x $0.50. Total $11.',color=MUTED,fontsize=8.3,va='center'); y-=6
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
ax.text(5,y-1,'Recheck fives at tip minus 30 min. LAL: Missi jumping = LAL 67%.',color=TXT,fontsize=8,va='center')
ax.text(5,y-5,'OUR MODEL only. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8,va='center')
fig.savefig(OUT,facecolor=BG); print(OUT)
