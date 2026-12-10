import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
DATE='THU 12/10 (6:00 PRELIM)'; OUT='analysis/nba/out/charts/plan_2026-12-10.png'
fb=[('CHI @ ORL','7:00','ORL 83%',[('Wendell Carter Jr.  $0.25','+523 / +647'),('Desmond Bane','+616 / +760'),('Franz Wagner','+648 / +798')],'Carter vs Jalen Smith (TipProj names Bitadze; co-start rule says Carter)'),
    ('NO @ BKN','7:30','BKN 74%',[("Day'Ron Sharpe  backup",'+524 / +649'),('Julius Randle','+598 / +738'),('Michael Porter Jr.','+626 / +771')],'Sharpe vs Missi. NO: Mathurin, D. Jordan, Matkovic Q'),
    ('DEN @ GS','10:00','DEN 77%',[('Nikola Jokic  $0.25','+399 / +499'),('Jamal Murray','+580 / +716'),('Cameron Johnson','+760 / +932')],'Jokic vs Draymond. GS: Butler, Porzingis, Moody out; Payton Q'),
    ('MIN @ SAC','10:00','MIN 71%',[('Jaden McDaniels  backup','+610 / +752'),('Domantas Sabonis','+686 / +843'),('Terrence Shannon Jr.','+702 / +862')],'Gobert vs Sabonis. MIN: Edwards, Ball, DiVincenzo out')]
meth=[('Nikola Jokic - Other','track','+1,006','+1,228'),('Jaden McDaniels - Other','track','+1,324','+1,609'),('Julius Randle - Other','track','+1,348','+1,638'),('Desmond Bane - Three Point FG','track','+1,458','+1,770')]
fig=plt.figure(figsize=(7.2,11.4),dpi=200); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(36,200); ax.axis('off')
def card(x,y,w,h): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',fc=CARD,ec='#2c3850',lw=1))
ax.text(5,195,'NBA PLAN  •  '+DATE,color=TXT,fontsize=17,weight='bold',va='center')
ax.text(5,190.5,'NBA cap $1: FB $0.50 (Carter, Jokic) + DD $0.50 (Embiid, Zubac)  •  backups fill a skipped slot',color=MUTED,fontsize=8.6,va='center')
ax.text(5,186.8,'Tip 70%+ only. Off: POR 69, PHX 70 (69.7), the rest under. Prelim: place only off the rerun.',color=MUTED,fontsize=8.4,va='center')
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
ax.text(5,y-1,'FIRST BASKET METHOD  (tracking only, $0)',color=GOLD,fontsize=11,weight='bold',va='center')
y-=5; h=len(meth)*4.3+3; card(4,y-h,92,h)
for i,(n,st,f,t) in enumerate(meth):
    yy=y-3.8-i*4.3
    ax.text(9,yy,n,color=TXT,fontsize=9.6,va='center'); ax.text(66,yy,st,color=GREEN,fontsize=9.2,va='center',ha='right')
    ax.text(93,yy,'fair '+f+' / take '+t,color=MUTED,fontsize=8.6,va='center',ha='right')
y=y-h-3.5
ax.text(5,y,'FanDuel Method of First Basket = player + method. Other = jumper, floater, hook, tip.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-4,'Prelim on RotoWire expected fives. Rerun on official fives ~30 min before tip.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-8,'Bet only at take-at or longer. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8.2,va='center')
fig.savefig(OUT,facecolor=BG)
