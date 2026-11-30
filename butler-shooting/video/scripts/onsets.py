import soundfile as sf, numpy as np, sys
x,sr=sf.read(sys.argv[1]); 
if x.ndim>1: x=x.mean(1)
# high-pass-ish: first difference
y=np.diff(x); w=int(0.004*sr)
e=np.sqrt(np.convolve(y**2,np.ones(w)/w,'same'))
bg=np.convolve(e,np.ones(int(0.5*sr))/(0.5*sr),'same')+1e-6
r=e/bg
thr=float(sys.argv[2]) if len(sys.argv)>2 else 6
cand=np.where(r>thr)[0]; ons=[]
for i in cand:
  t=i/sr
  if not ons or t-ons[-1][0]>0.08: ons.append([t,r[i],e[i]])
  elif r[i]>ons[-1][1]: pass
ons=np.array(ons)
# find 8-onset windows of <=6s with a gap pattern
for k in range(len(ons)):
  win=ons[(ons[:,0]>=ons[k,0])&(ons[:,0]<ons[k,0]+6)]
  if len(win)>=7: print(round(ons[k,0],3), len(win), np.round(win[:,0]-ons[k,0],3).tolist())
