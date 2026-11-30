import pandas as pd, io, re, sys, datetime as dt
M={m:i for i,m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'],1)}
def pdates(s):
    s=str(s).replace('–','-').replace('—','-')
    yrs=re.findall(r'(20\d\d)',s); y=int(yrs[-1]) if yrs else None
    parts=[p.strip() for p in re.sub(r',\s*20\d\d','',s).split('-')]
    try:
        a=parts[0].split(); mo=M[a[0]]; d1=int(a[1])
        if len(parts)>1:
            b=parts[1].split()
            if len(b)==2: mo2,d2=M[b[0]],int(b[1])
            else: mo2,d2=mo,int(b[0])
        else: mo2,d2=mo,d1
        y1=y-1 if mo2<mo else y
        return dt.date(y1,mo,d1),dt.date(y,mo2,d2)
    except Exception: return None,None
def pct(x):
    m=re.match(r'\s*(\d+(\.\d+)?)',str(x)); return float(m.group(1)) if m else None
def main():
  html=open(sys.argv[1]).read(); ts=pd.read_html(io.StringIO(html))
  rows=[]
  for ti,kind in [(13,'h2h'),(18,'multi'),(19,'multi')]:
    t=ts[ti].copy(); t.columns=[str(c) for c in t.columns]
    bc=[c for c in t.columns if c.startswith('Joe Biden')][0]; tc=[c for c in t.columns if c.startswith('Donald Trump')][0]
    for _,r in t.iterrows():
        s,e=pdates(r['Date']); b,tr=pct(r[bc]),pct(r[tc])
        if s is None or b is None or tr is None: continue
        src=re.sub(r'\[.*?\]','',str(r['Poll source'])).strip()
        pop=re.search(r'\((LV|RV|A)\)',str(r['Sample size[c]'])); n=re.sub(r'[^\d]','',str(r['Sample size[c]']).split('(')[0])
        rows.append(dict(kind=kind,src=src,start=s,end=e,biden=b,trump=tr,margin=tr-b,pop=pop.group(1) if pop else None,n=int(n) if n else None))
  df=pd.DataFrame(rows); df.to_csv(sys.argv[2],index=False); print(len(df))
if __name__=="__main__": main()
