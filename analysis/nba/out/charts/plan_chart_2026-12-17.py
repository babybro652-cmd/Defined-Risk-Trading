import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
DATE='THU 12/17 (6:15 PM, prelim)'; OUT='analysis/nba/out/charts/plan_2026-12-17.png'
fb=[('POR @ IND','7:00','POR 52%',[('Ivica Zubac  FD +650 SHORT','+553 / +684'),('Donovan Clingan  FD +600 SHORT','+673 / +827'),('Deni Avdija  FD +550 SHORT','+699 / +859')],'Tip a coin flip (Clingan vs Zubac). Haliburton, Holiday OUT. No play'),
('DAL @ PHI','7:00','PHI 58%',[('Cooper Flagg  FD +650 SHORT','+600 / +740'),('Jaylen Brown (Q)  FD +550 SHORT','+724 / +889'),('Joel Embiid  FD +550 SHORT','+770 / +944')],'Kyrie OUT. Tip under 60%. No play'),
('ATL @ DEN','9:00','DEN 57%',[('Nikola Jokic  FD +420 SHORT','+456 / +567'),('Jamal Murray  FD +450 SHORT','+687 / +845'),('Onyeka Okongwu  FD +850 SHORT','+749 / +919')],'Jokic 18% but DEN tip only 57%. No play')]
meth=[('Nikola Jokic - Other','track','+1,057','+1,289'),('Deni Avdija - Layup','track','+1,619','+1,962'),('Joel Embiid - Other','track','+1,624','+1,968'),('Ivica Zubac - Other','track','+1,628','+1,974')]
fig=plt.figure(figsize=(7.2,8.4),dpi=200); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(58,200); ax.axis('off')
def card(x,y,w,h): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',fc=CARD,ec='#2c3850',lw=1))
ax.text(5,195,'NBA PLAN  •  '+DATE,color=TXT,fontsize=17,weight='bold',va='center')
ax.text(5,190.5,'Day budget $20 all sports. NBA FB straights $0 tonight: no game passes the rule.',color=MUTED,fontsize=8.6,va='center')
ax.text(5,186.8,'3 games, none at tip 60%+ calibrated. DD: all SHORT at FD. Combos $0.10 optional.',color=MUTED,fontsize=8.4,va='center')
ax.text(5,182,'FIRST BASKET  (top 3; fair / take-at; $ = play)',color=GOLD,fontsize=11,weight='bold',va='center')
y=178
for g,t,tip,picks,note in fb:
    h=22; card(4,y-h,92,h)
    ax.text(7,y-3.5,g,color=TXT,fontsize=12,weight='bold',va='center')
    ax.text(40,y-3.5,(t+' PM') if t else '',color=MUTED,fontsize=9.5,va='center')
    ax.text(93,y-3.5,'Tip '+tip,color=GREEN,fontsize=10,weight='bold',va='center',ha='right')
    for i,(n,o) in enumerate(picks):
        yy=y-9.5-i*3.6
        ax.text(9,yy,f'#{i+1}',color=GOLD if i==0 else BLUE,fontsize=9.5,weight='bold',va='center')
        ax.text(16,yy,n,color=TXT,fontsize=10,va='center')
        ax.text(93,yy,o,color=MUTED,fontsize=9.5,va='center',ha='right')
    ax.text(9,y-h+2.3,note,color=RED,fontsize=8.2,va='center',style='italic')
    y-=h+3
ax.text(5,y-1,'FIRST BASKET METHOD  (tracking only, $0)',color=GOLD,fontsize=11,weight='bold',va='center')
y-=5; h=len(meth)*4.3+3; card(4,y-h,92,h)
for i,(n,st,f,t) in enumerate(meth):
    yy=y-3.8-i*4.3
    ax.text(9,yy,n,color=TXT,fontsize=9.6,va='center'); ax.text(66,yy,st,color=GREEN,fontsize=9.2,va='center',ha='right')
    ax.text(93,yy,'fair '+f+' / take '+t,color=MUTED,fontsize=8.6,va='center',ha='right')
y=y-h-3.5
ax.text(5,y,'FanDuel Method of First Basket = player + method. Other = jumper, floater, hook, tip.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-4,'Q: Jaylen Brown, Dean Wade. Fives are expected, not official. Rerun after lineups.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-8,'Bet only at take-at or longer. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8.2,va='center')
fig.savefig(OUT,facecolor=BG)
