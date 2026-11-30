# Orthographic model-based pose fit of the bust landmarks to annotated 2D image points.
# Pose: turn = rotation to HIS RIGHT relative to the camera ray (deg), pitch = chin up (+), roll = head tilt toward his right shoulder (+, as seen by camera: top goes image-left).
import json,sys,numpy as np
from scipy.optimize import least_squares
LM=json.load(open('bust/landmarks_raw.json'))
def Rcam(turn,pitch,roll):
  a,p,r=np.radians([turn,pitch,roll])
  Ry=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])  # turn right: face z -> image-left (-x)
  Rx=np.array([[1,0,0],[0,np.cos(p),np.sin(p)],[0,-np.sin(p),np.cos(p)]])  # chin up: face z -> +y
  Rz=np.array([[np.cos(r),np.sin(r),0],[-np.sin(r),np.cos(r),0],[0,0,1]])
  return Rz@Ry@Rx
def project(X,turn,pitch,roll,s,tx,ty):
  P=(Rcam(turn,pitch,roll)@X.T).T; return np.stack([s*P[:,0]+tx,-s*P[:,1]+ty],1)
def fit(pts,init_turn=60,mc=400,sigma=4.0,seed=0,fix=None):
  names=list(pts); X=np.array([LM[n] for n in names]); U=np.array([pts[n] for n in names],float)
  # weak priors keep roll near 0 (sd 12 deg) and pitch near +10 (sd 20 deg); each counts like one sigma-sized point error
  def res(q,U):
    return np.concatenate([(project(X,*q)-U).ravel(),[sigma*q[2]/12.0, sigma*(q[1]-10)/20.0]])
  best=None
  for t0 in (init_turn-30,init_turn,init_turn+30):
    q0=[t0,0,0,1.0,U[:,0].mean()-0,U[:,1].mean()+430]
    r=least_squares(res,q0,args=(U,))
    if best is None or r.cost<best.cost: best=r
  q=best.x; rms=np.sqrt(np.mean(res(q,U)**2))
  rng=np.random.default_rng(seed); Q=[]
  for i in range(mc):
    Un=U+rng.normal(0,sigma,U.shape); Q.append(least_squares(res,q,args=(Un,)).x)
  Q=np.array(Q)
  return q,rms,Q
if __name__=='__main__':
  pts=json.load(open(sys.argv[1]))
  for key,p in pts.items():
    q,rms,Q=fit(p['points'],init_turn=p.get('init',60))
    print(key,'turn %.1f pitch %.1f roll %.1f scale %.3f px/mm  rms %.1f px | MC sd turn %.1f pitch %.1f roll %.1f'%(q[0],q[1],q[2],q[3],rms,Q[:,0].std(),Q[:,1].std(),Q[:,2].std()))
