# Smoothed head-turn track: robust local-quadratic fit (Gaussian kernel, sigma 0.07 s) over frames whose crop spread is under 20 degrees,
# weighted by 1/spread^2 and down-weighting frames more than 6 degrees off the curve. Bridges gaps of up to 0.12 s.
import csv,numpy as np
def load(path,cam):
  r=[a for a in csv.DictReader(open(path)) if a['camera']==cam]
  return [(float(a['t_rel_arrival_s']),float(a['turn_from_camera_deg']),float(a['jitter_sd_deg'])) for a in r]
def smooth(rows,ts,sig=0.07,gap=0.12):
  t=np.array([x[0] for x in rows]); y=np.array([x[1] for x in rows]); sd=np.array([x[2] for x in rows])
  keep=sd<=20; t,y,sd=t[keep],y[keep],sd[keep]; w0=1/np.maximum(sd,3)**2
  out=[]
  for q in ts:
    if np.min(abs(t-q))>gap: out.append((np.nan,np.nan)); continue
    w=w0*np.exp(-0.5*((t-q)/sig)**2); rob=np.ones_like(w)
    for _ in range(4):
      X=np.stack([np.ones_like(t),t-q,(t-q)**2],1); W=w*rob
      if (W>1e-6*W.max()).sum()<3: X=X[:,:2]
      b=np.linalg.lstsq(X*np.sqrt(W)[:,None],y*np.sqrt(W),rcond=None)[0]
      res=y-X@b; rob=1/(1+(res/6.0)**2)
    W=w*rob; neff=W.sum()**2/(W**2).sum(); se=np.sqrt((W*res**2).sum()/W.sum()/max(neff-1,1))
    out.append((b[0],se))
  return np.array(out)
if __name__=='__main__':
  P='/mnt/project-files/butler-shooting/video/head_pose_series.csv'
  for cam in ('rsbn','pool'):
    rows=load(P,cam); ts=np.round(np.arange(-0.2,0.21,1/30),3); s=smooth(rows,ts)
    print(cam,' '.join('%.2f:%.1f'%(a,b) for a,(b,_) in zip(ts,s)))
