import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
DATE='WED 12/2 (6 PM, PRELIM)'; OUT='analysis/nba/out/charts/plan_2026-12-02.png'
fb=[('ORL @ DAL','8:00','ORL 79%',[('Wendell Carter Jr.','+533 / +659'),('Franz Wagner','+655 / +806'),('Desmond Bane','+658 / +810')],'Carter vs Gafford (co-start rule; TipProj has Bitadze). No money'),
 ('LAL @ NO','8:00','LAL 90%',[('Luka Doncic  $0.50','+302 / +382'),('Austin Reaves','+590 / +728'),('Walker Kessler','+689 / +846')],'Kessler vs Missi (probable, knee). Murphy probable'),
 ('TOR @ SA','8:00','SA 85%',[('Victor Wembanyama  $0.50','+298 / +378'),('Scottie Barnes (Q)','+693 / +852'),("De'Aaron Fox",'+759 / +931')],'Wembanyama vs Poeltl. Barnes questionable (knee)')]
meth=[('Luka Doncic - Other','track','+700','+860'),('Victor Wembanyama - Dunk','track','+1,073','+1,307'),('Scottie Barnes - Other','track','+1,320','+1,604'),('Walker Kessler - Dunk','track','+1,551','+1,882')]
fig=plt.figure(figsize=(7.2,11.2),dpi=200); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(47,200); ax.axis('off')
def card(x,y,w,h): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',fc=CARD,ec='#2c3850',lw=1))
ax.text(5,195,'NBA PLAN  •  '+DATE,color=TXT,fontsize=17,weight='bold',va='center')
ax.text(5,190.5,'Plan $1.00 (NBA cap $1)  •  2 straights $0.50 (best two fair prices)',color=MUTED,fontsize=8.6,va='center')
ax.text(5,186.8,'Tip 70%+ only. Skip IND 61, DEN 60, MEM 58, MIL 55, LAC 55, PHX 54, BOS 51, BKN 51.',color=MUTED,fontsize=8.4,va='center')
ax.text(5,182,'FIRST BASKET  (top 3; fair / take-at; $ = play)',color=GOLD,fontsize=11,weight='bold',va='center')
y=178
for g,t,tip,picks,note in fb:
    h=22; card(4,y-h,92,h)
    ax.text(7,y-3.5,g,color=TXT,fontsize=12,weight='bold',va='center')
    ax.text(40,y-3.5,t+' PM',color=MUTED,fontsize=9.5,va='center')
    ax.text(93,y-3.5,'Tip '+tip,color=GREEN,fontsize=10,weight='bold',va='center',ha='right')
    for i,(n,o) in enumerate(picks):
        yy=y-9.5-i*3.6
        ax.text(9,yy,f'#{i+1}',color=GOLD if i==0 else BLUE,fontsize=9.5,weight='bold',va='center')
        ax.text(16,yy,n,color=TXT,fontsize=10,va='center')
        ax.text(93,yy,o,color=MUTED,fontsize=9.5,va='center',ha='right')
    ax.text(9,y-h+2.3,note,color=RED,fontsize=8.2,va='center',style='italic')
    y-=h+3
ax.text(5,y-1,'FIRST BASKET METHOD  (tracking only today, no money)',color=GOLD,fontsize=11,weight='bold',va='center')
y-=5; h=len(meth)*4.3+3; card(4,y-h,92,h)
for i,(n,st,f,t) in enumerate(meth):
    yy=y-3.8-i*4.3
    ax.text(9,yy,n,color=TXT,fontsize=9.6,va='center'); ax.text(66,yy,st,color=GREEN,fontsize=9.2,va='center',ha='right')
    ax.text(93,yy,'fair '+f+' / take '+t,color=MUTED,fontsize=8.6,va='center',ha='right')
y=y-h-3.5
ax.text(5,y,'FanDuel Method of First Basket = player + method. Other = jumper, floater, hook, tip.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-4,'Prelim on expected fives (NBA feed). Rerun on official fives ~30 min before tip.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-8,'Bet only at take-at or longer. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8.2,va='center')
fig.savefig(OUT,facecolor=BG)
