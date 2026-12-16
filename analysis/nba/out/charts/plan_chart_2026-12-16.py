import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['text.parse_math']=False
from matplotlib.patches import FancyBboxPatch
BG='#0f1420'; CARD='#1a2233'; TXT='#e8ecf3'; MUTED='#9aa4b5'; GOLD='#f5c542'; BLUE='#5aa9ff'; GREEN='#4cd38a'; RED='#ff6b6b'
DATE='WED 12/16 (6:15 PM, prelim)'; OUT='analysis/nba/out/charts/plan_2026-12-16.png'
fb=[('MIA @ MEM','8:00','MIA 61%',[('Bam Adebayo  $0.50  FD +550 TAKE','+351 / +441'),('Giannis Antetokounmpo','+623 / +767'),('Zach Edey','+657 / +808')],'Bam vs Edey on the tip. Market DISAGREE (books lower on Bam)'),
('NY @ NO','8:00','NY 63%',[('Karl-Anthony Towns  FD +550 SHORT','+446 / +556'),('Jalen Brunson','+532 / +658'),('Michael Porter Jr.','+862 / +1054')],'Towns 1 tick short of take-at: bet only at +556 or longer'),
('SA @ TOR','7:30','SA 70%',[('Victor Wembanyama (Q)  FD +430 SHORT','+355 / +445'),('Scottie Barnes','+606 / +747'),('Devin Vassell','+812 / +995')],'Wemby Q (glute), Harper Q. Bet only at +445 or longer'),
('GS @ IND','7:00','IND 63%',[('Ivica Zubac  FD +500 SHORT','+485 / +602'),('Andrew Nembhard','+764 / +936'),('Pascal Siakam','+817 / +1001')],'Draymond Q (GS jumper). Bet only at +602 or longer')]
meth=[('Bam Adebayo - Other','track','+799','+979'),('Luka Doncic (Q) - Other','track','+877','+1,073'),('Jalen Brunson - Other','track','+1,116','+1,359'),('Scottie Barnes - Other','track','+1,160','+1,412')]
fig=plt.figure(figsize=(7.2,9.95),dpi=200); fig.patch.set_facecolor(BG)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(32,200); ax.axis('off')
def card(x,y,w,h): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',fc=CARD,ec='#2c3850',lw=1))
ax.text(5,195,'NBA PLAN  •  '+DATE,color=TXT,fontsize=17,weight='bold',va='center')
ax.text(5,190.5,'Day budget $20 all sports. FB $0.50 Bam (only TAKE now). DD Kessler $0.25 at -106+.',color=MUTED,fontsize=8.6,va='center')
ax.text(5,186.8,'13 games, tip 60%+ calibrated + #1 16%+: 4 games. Combos $0.10. Place off the rerun.',color=MUTED,fontsize=8.4,va='center')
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
ax.text(5,y-4,'Q: Doncic, Sengun, Hartenstein, Draymond, Wemby, Harper. Fives are expected, not official.',color=MUTED,fontsize=8.2,va='center')
ax.text(5,y-8,'Bet only at take-at or longer. First basket is mostly noise; small stakes.',color=MUTED,fontsize=8.2,va='center')
fig.savefig(OUT,facecolor=BG)
