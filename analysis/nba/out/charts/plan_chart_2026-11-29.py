import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
DATE='SUN 11/29 (2:30 PM, preliminary)'; OUT='analysis/nba/out/charts/plan_2026-11-29.png'
fb=[('LAL @ MEM','4:00','LAL 89%',[('Luka Doncic  $0.50','+304 / +385'),('Austin Reaves','+581 / +717'),('Walker Kessler','+676 / +832')],'Kessler vs Stewart (Q, hip). Edey OUT. If Stewart sits, recheck MEM jumper'),
 ('BOS @ SA','4:00','SA 91%',[('Victor Wembanyama  $0.50','+301 / +381'),('Devin Vassell','+741 / +909'),("De'Aaron Fox",'+745 / +914')],'Queta vs Wembanyama'),
 ('PHX @ UTAH','5:00','UTAH 80%',[('Ace Bailey  $0.50','+570 / +704'),('Jusuf Nurkic','+587 / +725'),('Keyonte George','+641 / +789')],'Ighodaro vs Nurkic'),
 ('ORL @ DET','6:00','ORL 78%',[('Wendell Carter Jr.  $0.50','+535 / +661'),('Franz Wagner','+676 / +831'),('Desmond Bane','+726 / +892')],'Carter vs J. Collins. Cunningham OUT. A. Black Q (in ORL five)'),
 ('NO @ POR','6:00','POR 83%',[('Jrue Holiday  $0.50','+574 / +709'),('Donovan Clingan  $0.50','+578 / +713'),('Deni Avdija','+615 / +758')],'Missi vs Clingan. Lillard OUT')]
meth=[('Luka Doncic - Other','$0.25','+699','+859'),('Victor Wembanyama - Dunk','$0.20','+1,033','+1,260'),('Walker Kessler - Dunk','$0.15','+1,411','+1,713'),('Jrue Holiday - Three Point Field Goal','$0.10','+1,413','+1,715')]
fig=plt.figure(figsize=(7.2,14.4),dpi=200); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(8,200); ax.axis('off')
def card(x,y,w,h): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',fc=CARD,ec='#2c3850',lw=1))
ax.text(5,195,'NBA PLAN  •  '+DATE,color=TXT,fontsize=17,weight='bold',va='center')
ax.text(5,190.5,'Plan $3.70 of $4  •  6 straights $0.50  •  Method $0.70',color=MUTED,fontsize=8.6,va='center')
ax.text(5,186.8,'Tip 70%+ only. Skip MIN 69, GS 67, TOR 60, NY 54, MIA 52.',color=MUTED,fontsize=8.4,va='center')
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
ax.text(5,y-1,'FIRST BASKET METHOD  (longshots, take-at or longer)',color=GOLD,fontsize=11,weight='bold',va='center')
y-=5; h=len(meth)*4.3+3; card(4,y-h,92,h)
for i,(n,st,f,t) in enumerate(meth):
    yy=y-3.8-i*4.3
    ax.text(9,yy,n,color=TXT,fontsize=9.6,va='center'); ax.text(66,yy,st,color=GREEN,fontsize=9.2,va='center',ha='right')
    ax.text(93,yy,'fair '+f+' / take '+t,color=MUTED,fontsize=8.6,va='center',ha='right')
y=y-h-3.5
ax.text(5,y,'FanDuel Method of First Basket = player + method. Other = jumper, floater, hook, tip.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-4,'Preliminary, final after official lineups. Place off the rerun.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-8,'Bet only at take-at or longer. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8.2,va='center')
fig.savefig(OUT,facecolor=BG)
