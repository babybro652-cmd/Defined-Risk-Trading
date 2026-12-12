import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
DATE='SAT 12/12 (4 PM PRELIM)'; OUT='analysis/nba/out/charts/plan_2026-12-12.png'
fb=[('NY @ MIA','8:30','MIA 72%',[('Bam Adebayo  $0.25','+339 / +427'),('Giannis Antetokounmpo','+644 / +793'),('Karl-Anthony Towns','+691 / +849')],'Towns vs Adebayo. Anunoby DTD (expected to start). MIA: Larsson out'),
('Near misses (no money)','','<70%',[('CHA@WSH  WSH 69: Anthony Davis','+430 / +536'),('DEN@UTAH UTAH 68: Nikola Jokic','+578 / +714'),('ATL@POR POR 62: Deni Avdija','+630 / +776')],'Tip under 70%: tracking only. Nurkic (UTAH jumper) DTD')]
meth=[('Bam Adebayo - Other','track','+776','+951'),('Devin Booker - Other','track','+1,255','+1,526'),('Nikola Jokic - Other','track','+1,312','+1,594'),('Anthony Davis - Other','track','+1,328','+1,613')]
fig=plt.figure(figsize=(7.2,8.2),dpi=200); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(82,200); ax.axis('off')
def card(x,y,w,h): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',fc=CARD,ec='#2c3850',lw=1))
ax.text(5,195,'NBA PLAN  •  '+DATE,color=TXT,fontsize=17,weight='bold',va='center')
ax.text(5,190.5,'Day cap $2 already used by the $9 parlays. FB $0.25 Bam only at take-at. DD 2 x $0.25.',color=MUTED,fontsize=8.6,va='center')
ax.text(5,186.8,'8 games, tip 70%+: NY@MIA only. Combos on the combo charts ($0.10). Place only off the rerun.',color=MUTED,fontsize=8.4,va='center')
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
ax.text(5,y-4,'Prelim on NBA lineups feed expected fives. Rerun on official fives ~30 min before tip.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-8,'Bet only at take-at or longer. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8.2,va='center')
fig.savefig(OUT,facecolor=BG)
