import json, sys, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as md
D=sys.argv[1]; DATA=sys.argv[2]; FIG=sys.argv[3]
RED,BLUE,AQUA='#e34948','#2a78d6','#1baf7a'; INK,INK2,GRID,SURF='#0b0b0b','#52514e','#e4e3df','#fcfcfb'
plt.rcParams.update({'font.size':10,'axes.edgecolor':GRID,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'figure.facecolor':SURF,'axes.facecolor':SURF,'axes.spines.top':False,'axes.spines.right':False})
def pm(n):
    s=pd.read_csv(f'{DATA}/polymarket_{n}_10min.csv',parse_dates=['utc']).set_index('utc')['price']; return s.resample('1h').last().ffill()
T,B,H=pm('trump'),pm('biden'),pm('harris')
ev=[('2024-06-27 21:00','Debate'),('2024-07-13 22:11','Shooting'),('2024-07-15 16:00','RNC'),('2024-07-21 17:45','Biden exits')]
fig,(a1,a2)=plt.subplots(2,1,figsize=(10,7.2),sharex=True,gridspec_kw={'height_ratios':[3,2],'hspace':0.12})
for s,c,l in [(T,RED,'Trump'),(B,BLUE,'Biden'),(H,AQUA,'Harris')]:
    s=s['2024-06-20':'2024-08-10']; a1.plot(s.index,s*100,color=c,lw=2)
    a1.annotate(l,(s.index[-1],s.iloc[-1]*100),xytext=(6,0),textcoords='offset points',va='center',color=INK,fontsize=10)
for t,l in ev:
    for a in (a1,a2): a.axvline(pd.Timestamp(t,tz='UTC'),color=INK2,lw=0.8,ls=(0,(3,3)),zorder=0)
    a1.text(pd.Timestamp(t,tz='UTC'),101,l,ha={'Shooting':'right','RNC':'left'}.get(l,'center'),va='bottom',fontsize=9,color=INK2)
a1.annotate('+10 pts in 5 hours\n(59.5% → 69.5%)',(pd.Timestamp('2024-07-14 03:00',tz='UTC'),69.5),xytext=(-150,18),textcoords='offset points',fontsize=9,color=INK,arrowprops=dict(arrowstyle='-',color=INK2,lw=0.8))
a1.set_ylim(0,100); a1.set_ylabel('Polymarket chance of winning (%)'); a1.grid(axis='y',color=GRID,lw=0.6)
a1.set_title('Betting markets jumped after Butler; the polls barely moved',loc='left',fontsize=13,color=INK,pad=26)
P=pd.read_csv(f'{DATA}/biden_trump_h2h_polls.csv',parse_dates=['start','end']); P=P[(P.end>='2024-06-20')]
P['mid']=P.start+(P.end-P.start)/2; P['mid']=P.mid.dt.tz_localize('UTC')
pre=P[P.mid<'2024-07-13 22:00']; post=P[P.mid>='2024-07-13 22:00']
a2.scatter(pre.mid,pre.margin,s=36,color=RED,alpha=0.45,edgecolor=SURF,lw=1.5,label='Poll before the shooting')
a2.scatter(post.mid,post.margin,s=48,color=RED,edgecolor=SURF,lw=1.5,label='Poll after the shooting')
X=pd.read_csv(f'{DATA}/supplementary_polls.csv',parse_dates=['start','end']); X['mid']=(X.start+(X.end-X.start)/2).dt.tz_localize('UTC')
a2.scatter(X.mid,X.margin,s=48,marker='D',color=RED,edgecolor=SURF,lw=1.5,label='Post-shooting poll from pollster release')
a2.axhline(0,color=INK2,lw=0.8); a2.set_ylabel('Trump lead over Biden (pts)'); a2.grid(axis='y',color=GRID,lw=0.6)
a2.set_ylim(-4,10); a2.legend(loc='upper left',frameon=False,fontsize=8.5,labelcolor=INK2)
a2.xaxis.set_major_formatter(md.DateFormatter('%b %-d')); a2.set_xlim(pd.Timestamp('2024-06-20',tz='UTC'),pd.Timestamp('2024-08-13',tz='UTC'))
fig.text(0.01,0.005,'Sources: Polymarket CLOB price history (hourly last price); national Biden-Trump head-to-head polls from Wikipedia, plus CBS/YouGov and Economist/YouGov releases. Poll dots at fieldwork midpoint.',fontsize=7.5,color=INK2)
fig.savefig(f'{FIG}/election_effect_overview.png',dpi=170,bbox_inches='tight')
# zoom
h=json.load(open(f'{D}/pm_T_1m.json'))['history']; z=pd.Series([x['p'] for x in h],index=pd.to_datetime([x['t'] for x in h],unit='s',utc=True)).tz_convert('America/New_York')
z=z['2024-07-13 17:00':'2024-07-13 23:59']
fig,a=plt.subplots(figsize=(9,3.8)); a.plot(z.index,z*100,color=RED,lw=2)
for t,l in [('2024-07-13 18:11:33','Shot 1 (6:11 pm)'),('2024-07-13 18:36','Market starts moving (6:36 pm)')]:
    tt=pd.Timestamp(t,tz='America/New_York'); a.axvline(tt,color=INK2,lw=0.8,ls=(0,(3,3))); a.text(tt,73.5,' '+l+' ' ,fontsize=9,color=INK2,ha='right' if 'Shot' in l else 'left')
a.set_ylabel('Trump win chance (%)'); a.grid(axis='y',color=GRID,lw=0.6); a.set_ylim(55,75)
a.xaxis.set_major_formatter(md.DateFormatter('%-I:%M pm',tz='America/New_York'))
a.set_title('Polymarket, minute by minute, evening of July 13 (Eastern time)',loc='left',fontsize=12,color=INK,pad=22)
fig.savefig(f'{FIG}/polymarket_july13_minute.png',dpi=170,bbox_inches='tight')
