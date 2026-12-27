import csv, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
D='2026-12-27'; OUT=f'analysis/nba/out/charts/plan_{D}.png'
mc={r['pick']:r for r in csv.DictReader(open('analysis/odds/out/market_check.csv')) if r['date']==D and r['log']=='top3_log'}
top=[r for r in csv.DictReader(open('analysis/nba/out/top3_log.csv')) if r['date']==D]
ORDER=['OKC @ HOU','WSH @ CLE','CHA @ MIA','BKN @ NY','MIL @ ORL','UTAH @ SAC','POR @ DET','ATL @ SA','IND @ DEN','MIN @ GS','PHI @ LAC','MEM @ LAL']
TIME=dict(zip(ORDER,['3:30','6:00','6:00','6:00','6:00','6:00','7:00','7:00','8:00','8:30','9:00','9:00']))
TIPF={'OKC @ HOU':'50/50','WSH @ CLE':'CLE 54%','CHA @ MIA':'MIA 63%','BKN @ NY':'NY 53%','MIL @ ORL':'ORL 54%','UTAH @ SAC':'UTAH 57%','POR @ DET':'POR 57%','ATL @ SA':'SA 51%','IND @ DEN':'DEN 53%','MIN @ GS':'MIN 66%','PHI @ LAC':'LAC 66%','MEM @ LAL':'LAL 61%'}
by={}
for r in top: by.setdefault(r['game'],[]).append(r)
for v in by.values(): v.sort(key=lambda r:int(r['rank']))
h=10.5; n=len(ORDER); H=40+n*(h+1.2)+16
fig=plt.figure(figsize=(7.2,7.2*H/150),dpi=170); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,H); ax.axis('off')
y=H-5
ax.text(5,y,'NBA PLAN  •  SUN 12/27 (PRELIM, 2:40 PM)',color=TXT,fontsize=16,weight='bold',va='center'); y-=5
ax.text(5,y,'Play list: CHA@MIA Bam 22% (FD +500 TAKE), MEM@LAL Reaves 17%.',color=GOLD,fontsize=8.6,va='center'); y-=4
ax.text(5,y,'HIGH-STAKES 65%+ tip: MIN (LaMelo, Kuminga Q), LAC (Ingram, Garland Q).',color=MUTED,fontsize=8.3,va='center'); y-=6
for g in ORDER:
    rs=by.get(g,[]); on=g in ('CHA @ MIA','MEM @ LAL','MIN @ GS','PHI @ LAC')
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
ax.text(5,y-1,'TAKE straights: Bam +500, Davis +750, Sabonis +750, Kornet +900. Team FB: all 48 SHORT.',color=TXT,fontsize=8,va='center')
ax.text(5,y-5,'OKC rests SGA, Chet, Hartenstein, J. Williams. OUT Wemby, Fox, Cade, Duren, Collins. Q Kuminga, Garland.',color=MUTED,fontsize=7.6,va='center')
ax.text(5,y-9,'Bettable at any FD price except -300 or shorter. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8,va='center')
fig.savefig(OUT,facecolor=BG); print(OUT)
