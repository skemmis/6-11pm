import json, sys, io, re, datetime as dt
import pandas as pd, numpy as np
from scipy.stats import norm
D=sys.argv[1]; OUT=sys.argv[2]
U=dt.timezone.utc
def pm(n,res):
    h=json.load(open(f'{D}/pm_{n}_{res}.json'))['history']
    s=pd.Series([x['p'] for x in h],index=pd.to_datetime([x['t'] for x in h],unit='s',utc=True)); return s
T=pm('T','10m'); B=pm('B','10m'); H=pm('H','10m')
def at(s,t): return float(s[:pd.Timestamp(t,tz='UTC')].iloc[-1])
shot=pd.Timestamp('2024-07-13 22:11:33',tz='UTC')
print('== Polymarket Trump-win price (last trade before time, UTC)')
marks={'before debate (Jun 27 12:00)':'2024-06-27 12:00','day before shooting (Jul 12 22:00)':'2024-07-12 22:00','shot (Jul 13 22:11)':'2024-07-13 22:11','+1h':'2024-07-13 23:11','+5h (Jul 14 03:11)':'2024-07-14 03:11','+24h':'2024-07-14 22:11','Jul 15 RNC opens 16:00':'2024-07-15 16:00','Jul 16 peak 12:00':'2024-07-16 12:00','Jul 18 Trump speech 23:00':'2024-07-18 23:00','Jul 21 Biden exits 17:45':'2024-07-21 17:45','Jul 21 23:00':'2024-07-21 23:00','Aug 1':'2024-08-01 12:00','Election eve Nov 4':'2024-11-04 12:00'}
for k,v in marks.items(): print(f'  {k:40s} T={at(T,v):.3f} B={at(B,v):.3f} H={at(H,v):.3f}')
pre=T[shot-pd.Timedelta('24h'):shot]; print('  24h pre-shot range',pre.min(),pre.max(),'std',round(pre.std(),4))
# volatility baseline: distribution of 5h changes over Jun 20-Jul 12
base=T['2024-06-29':'2024-07-12 23:59'].resample('1h').last().ffill()
ch=(base.shift(-5)-base).dropna(); print('  5h change baseline (Jun 29-Jul 12): sd',round(ch.std(),4),'max abs',round(ch.abs().max(),3))
jump=at(T,'2024-07-14 03:11')-at(T,'2024-07-13 22:11'); print('  5h jump',round(jump,3),'= z',round(jump/ch.std(),1))
print('== Market-implied margin shift, assuming win prob = Phi(mu/sigma)')
p0,p1=at(T,'2024-07-13 22:11'),at(T,'2024-07-14 03:11')
for sg in [2.5,3.5,5.0]: print(f'  sigma={sg}: {sg*(norm.ppf(p1)-norm.ppf(p0)):+.2f} pts')
# Polls
P=pd.read_csv(f'{D}/biden_trump_polls.csv',parse_dates=['start','end'])
P=P[P.kind=='h2h'].drop_duplicates(['src','start','end'])
P['src']=P.src.str.replace('Survey USA','SurveyUSA').str.replace('Activote','ActiVote')
pre=P[(P.end>='2024-06-28')&(P.end<='2024-07-12')]; post=P[(P.start>='2024-07-12')&(P.end<='2024-07-21')]
print('== Biden-Trump h2h national polls (Wikipedia)'); print('  pre n',len(pre),'mean Trump margin',round(pre.margin.mean(),2),' post n',len(post),'mean',round(post.margin.mean(),2))
rows=[]
for _,r in post.iterrows():
    q=pre[pre.src==r.src].sort_values('end')
    if len(q): a=q.iloc[-1]; rows.append(dict(pollster=r.src,pre_dates=f"{a.start:%b %d}-{a.end:%b %d}",pre=a.margin,post_dates=f"{r.start:%b %d}-{r.end:%b %d}",post=r.margin,shift=r.margin-a.margin))
pr=pd.DataFrame(rows); print(pr.to_string(index=False)); print('  mean same-pollster shift',round(pr['shift'].mean(),2),'sd',round(pr['shift'].std(),2),'n',len(pr))
# pre-trend: margin vs time Jun 28-Jul 12 with pollster FE
pt=pre.copy(); pt['d']=(pt.end-pd.Timestamp('2024-07-13')).dt.days
X=pd.get_dummies(pt.src,drop_first=False).astype(float); X['d']=pt.d
beta=np.linalg.lstsq(X.values,pt.margin.values,rcond=None)[0]; print('  pre-trend (pollster FE) pts/day',round(beta[-1],3))
pr.to_csv(f'{OUT}/same_pollster_shifts.csv',index=False)
# Harris hypothetical
ts=pd.read_html(io.StringIO(open(f'{D}/wiki.html').read())); t=ts[3]; t.columns=[str(c) for c in t.columns]
sys.path.insert(0,sys.argv[3]); from polls import pdates, pct
hr=[]
for _,r in t.iterrows():
    s,e=pdates(r['Date']); h,tr=pct(r[[c for c in t.columns if c.startswith('Kamala')][0]]),pct(r[[c for c in t.columns if c.startswith('Donald')][0]])
    if s and h and tr and e<=dt.date(2024,7,21) and e>=dt.date(2024,6,28): hr.append(dict(src=re.sub(r'\[.*?\]','',str(r['Poll source'])).strip(),start=s,end=e,margin=tr-h))
hr=pd.DataFrame(hr); hr['start']=pd.to_datetime(hr.start); hr['end']=pd.to_datetime(hr.end)
print('== Harris-Trump hypothetical (pre Jul 21)'); print(hr.sort_values('end').to_string(index=False))
hr.to_csv(f'{OUT}/harris_hypothetical_polls.csv',index=False)
P.to_csv(f'{OUT}/biden_trump_h2h_polls.csv',index=False)
for n,s in [('trump',T),('biden',B),('harris',H)]:
    s['2024-06-20':'2024-08-15'].rename('price').to_csv(f'{OUT}/polymarket_{n}_10min.csv',index_label='utc')
