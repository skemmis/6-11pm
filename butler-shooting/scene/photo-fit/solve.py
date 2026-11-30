import numpy as np, cv2, json
P3=np.array([[-29.3,24.2,81.3],[29.9,26.4,77.4],[0.7,-6,119.3],[-88.1,44.4,-11.1],[-83.6,-28.6,1.8],[-25,-50,89.3],[25,-50,89.3]],float)
P2=np.array([[470,233],[503,238],[492,245],[433,253],[436,277],[476.7,270],[498.3,268.3]],float)
W,H=976,549
for f in (2000,4000,8000):
  K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1]],float)
  # three.js head frame: x left(his), y up, z face. OpenCV camera: x right, y down, z forward. Model coords used directly.
  ok,r,t=cv2.solvePnP(P3,P2,K,None,flags=cv2.SOLVEPNP_SQPNP)
  ok,r,t=cv2.solvePnP(P3,P2,K,None,r,t,True,cv2.SOLVEPNP_ITERATIVE)
  pr,_=cv2.projectPoints(P3,r,t,K,None); err=np.linalg.norm(pr[:,0]-P2,axis=1)
  R,_=cv2.Rodrigues(r)
  # camera position in head frame
  C=(-R.T@t).ravel()
  print(f, err.round(1), 'cam in head frame', C.round(0), 'dist', np.linalg.norm(C).round(0))
  json.dump(dict(f=f,R=R.tolist(),t=t.ravel().tolist(),W=W,H=H),open(f'pose_{f}.json','w'))
