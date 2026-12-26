import csv, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
D='2026-12-26'; OUT=f'analysis/nba/out/charts/plan_{D}.png'
mc={r['pick']:r for r in csv.DictReader(open('analysis/odds/out/market_check.csv')) if r['date']==D and r['log']=='top3_log'}
top=[r for r in csv.DictReader(open('analysis/nba/out/top3_log.csv')) if r['date']==D]
ORDER=['POR @ WSH','CHA @ ATL','IND @ UTAH','NO @ BKN','TOR @ ORL','DET @ CHI','PHX @ DAL','MEM @ LAC']
TIME=dict(zip(ORDER,['1:00','3:30','5:00','6:00','7:00','8:00','8:00','10:30']))
TIPF={'POR @ WSH':'POR 50%','CHA @ ATL':'CHA 51%','IND @ UTAH':'UTAH 57%','NO @ BKN':'BKN 56%','TOR @ ORL':'ORL 54%','DET @ CHI':'CHI 63%','PHX @ DAL':'PHX 57%','MEM @ LAC':'LAC 54%'}
by={}
for r in top: by.setdefault(r['game'],[]).append(r)
for v in by.values(): v.sort(key=lambda r:int(r['rank']))
h=10.5; n=len(ORDER); H=40+n*(h+1.2)+16
fig=plt.figure(figsize=(7.2,7.2*H/150),dpi=170); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,H); ax.axis('off')
y=H-5
ax.text(5,y,'NBA PLAN  •  SAT 12/26 (PRELIM, 12 PM)',color=TXT,fontsize=16,weight='bold',va='center'); y-=5
ax.text(5,y,'Play list (tip 60%+ cal, #1 16%+): NONE tonight.',color=GOLD,fontsize=8.6,va='center'); y-=4
ax.text(5,y,'Only CHI 63% tip; Powell 14.9% under 16%. Rerun after official fives.',color=MUTED,fontsize=8.3,va='center'); y-=6
for g in ORDER:
    rs=by.get(g,[]); on=False
    ax.add_patch(FancyBboxPatch((4,y-h),92,h,boxstyle='round,pad=0.3,rounding_size=1.2',fc=CARD,ec=GOLD if on else '#2c3850',lw=1.6 if on else 1))
    ax.text(7,y-2.8,g,color=TXT,fontsize=11,weight='bold',va='center')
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
ax.text(5,y-1,'Only TAKE straight: John Collins (DET #3) FD +900 vs take +891. Team FB: all 32 SHORT.',color=TXT,fontsize=8,va='center')
ax.text(5,y-5,'Q: Davis, Nurkic, Poeltl (all jumpers), Markkanen, K. George, G. Allen. OUT: Barnes, Kyrie, Cade, Duren.',color=MUTED,fontsize=7.6,va='center')
ax.text(5,y-9,'Bettable at any FD price except -300 or shorter. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8,va='center')
fig.savefig(OUT,facecolor=BG); print(OUT)
