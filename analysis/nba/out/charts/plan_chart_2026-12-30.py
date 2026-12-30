import csv, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
D='2026-12-30'; OUT=f'analysis/nba/out/charts/plan_{D}.png'
mc={r['pick']:r for r in csv.DictReader(open('analysis/odds/out/market_check.csv')) if r['date']==D and r['log']=='top3_log'}
top=[r for r in csv.DictReader(open('analysis/nba/out/top3_log.csv')) if r['date']==D]
ORDER=['BOS @ CHI','NO @ DET','WSH @ TOR','PHI @ PHX','NY @ UTAH','HOU @ GS']
TIME=dict(zip(ORDER,['8:00','7:00','7:30','9:00','9:00','10:00']))
TIPF={'BOS @ CHI':'CHI 62%','NO @ DET':'NO 53%','WSH @ TOR':'TOR 57%','PHI @ PHX':'PHX 50%','NY @ UTAH':'NY 55%','HOU @ GS':'GS 54%'}
PLAY={'BOS @ CHI'}; FOCUS=set()
by={}
for r in top: by.setdefault(r['game'],[]).append(r)
for v in by.values(): v.sort(key=lambda r:int(r['rank']))
h=11.6; n=len(ORDER); H=40+n*(h+1.2)+16
fig=plt.figure(figsize=(7.2,7.2*H/150),dpi=170); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,H); ax.axis('off')
y=H-5
ax.text(5,y,'NBA PLAN  •  WED 12/30 (STEP 1, 6 PM)',color=TXT,fontsize=16,weight='bold',va='center'); y-=5
ax.text(5,y,'Only BOS@CHI reaches 60% tip (CHI 62%). #1 Powell 15.1%: under 16%.',color=GOLD,fontsize=8.6,va='center'); y-=4
ax.text(5,y,'No play-list straight tonight. Preliminary, rerun on official fives.',color=MUTED,fontsize=8.3,va='center'); y-=6
for g in ORDER:
    rs=by.get(g,[]); on=g in PLAY
    ax.add_patch(FancyBboxPatch((4,y-h),92,h,boxstyle='round,pad=0.3,rounding_size=1.2',fc=CARD,ec=GOLD if on else '#2c3850',lw=1.6 if on else 1))
    ax.text(7,y-2.8,g+('  *' if g in FOCUS else ''),color=TXT,fontsize=11,weight='bold',va='center')
    ax.text(38,y-2.8,TIME[g]+' PM',color=MUTED,fontsize=9,va='center')
    ax.text(93,y-2.8,'Tip '+TIPF[g],color=GREEN,fontsize=9.5,weight='bold',va='center',ha='right')
    for i,r in enumerate(rs[:2]):
        m=mc.get(r['player'],{}); yy=y-6.3-i*3.4
        fd=m.get('fd_price') or 'n/a'; tag=m.get('fd_vs_take','')
        ax.text(9,yy,f'#{i+1}',color=GOLD if i==0 else BLUE,fontsize=9,weight='bold',va='center')
        ax.text(15,yy,r['player'],color=TXT,fontsize=9.2,va='center')
        ax.text(55,yy,f"{float(m.get('our_p') or 0)*100:.1f}%  {m.get('fair','')} / {m.get('take_at','')}",color=MUTED,fontsize=8.5,va='center')
        ax.text(93,yy,f"FD {fd} {tag}",color=GREEN if tag=='TAKE' else RED,fontsize=8.5,va='center',ha='right')
    y-=h+1.2
ax.text(5,y-1,'Only TAKE: Duren +650 (take +614), off the list (tip 53%).',color=TXT,fontsize=8,va='center')
ax.text(5,y-5,'Q: Sengun, Eason, W. Richard, T. Smith. OUT: Durant, Curry, Embiid, Quickley, Cunningham. Claxton prob.',color=MUTED,fontsize=7.6,va='center')
ax.text(5,y-9,'Bettable at any FD price except -300 or shorter. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8,va='center')
fig.savefig(OUT,facecolor=BG); print(OUT)
