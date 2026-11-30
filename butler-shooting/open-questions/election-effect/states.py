import sys, io, re, glob, datetime as dt, pandas as pd
sys.path.insert(0, sys.argv[2]); from polls import pdates, pct
rows=[]
for f in glob.glob(f'{sys.argv[1]}/st_*.html'):
    st=f.split('st_')[1][:-5].replace('_',' ')
    for t in pd.read_html(io.StringIO(open(f).read())):
        cols=[' '.join(map(str,c)) if isinstance(c,tuple) else str(c) for c in t.columns]; t.columns=cols
        bc=[c for c in cols if 'Biden' in c]; tc=[c for c in cols if 'Trump' in c]; dc=[c for c in cols if 'Date' in c]; sc=[c for c in cols if 'Poll source' in c]
        if not(bc and tc and dc and sc): continue
        extra=[c for c in cols if any(k in c for k in ['Kennedy','West','Stein','Oliver'])]
        for _,r in t.iterrows():
            s,e=pdates(r[dc[0]]); b,tr=pct(r[bc[0]]),pct(r[tc[0]])
            if s is None or b is None or tr is None: continue
            if not(dt.date(2024,6,1)<=e<=dt.date(2024,7,21)): continue
            rows.append(dict(state=st,src=re.sub(r'\[.*?\]','',str(r[sc[0]])).strip(),start=s,end=e,biden=b,trump=tr,margin=tr-b,multi=bool(extra)))
df=pd.DataFrame(rows).drop_duplicates(); df.to_csv(sys.argv[3],index=False)
h=df[~df.multi]
pre=h[(h.end>=dt.date(2024,6,28))&(h.end<=dt.date(2024,7,12))]; post=h[(h.start>=dt.date(2024,7,12))]
print('h2h pre',len(pre),'post',len(post))
print(post.sort_values(['state','end']).to_string(index=False))
out=[]
for _,r in post.iterrows():
    q=pre[(pre.src==r.src)&(pre.state==r.state)].sort_values('end')
    if len(q): a=q.iloc[-1]; out.append(dict(state=r.state,pollster=r.src,pre=f"{a.start:%b %d}-{a.end:%b %d}",pre_margin=a.margin,post=f"{r.start:%b %d}-{r.end:%b %d}",post_margin=r.margin,shift=r.margin-a.margin))
o=pd.DataFrame(out); print(o.to_string(index=False)); 
if len(o): print('mean shift',round(o['shift'].mean(),2),'n',len(o)); o.to_csv(sys.argv[4],index=False)
