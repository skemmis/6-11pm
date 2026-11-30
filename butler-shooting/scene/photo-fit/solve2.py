import numpy as np, cv2, json
pts=[ # name, bust head frame (mm), photo px (976 wide), weight
 ('R eye',[-29.3,24.2,81.3],[470.6,234.4],1),
 ('L eye',[29.9,26.4,77.4],[502.8,238.9],1),
 ('R eye outer',[-46,22,78],[462.8,235.0],1),
 ('L eye outer',[46,22,77],[509.4,241.7],1),
 ('nose tip',[0.7,-6,119.3],[491.1,241.1],1),
 ('upper lip',[0,-38,103.5],[490.6,258.9],1),
 ('R mouth',[-25,-50,89.3],[476.1,269.4],0.5),
 ('L mouth',[25,-50,89.3],[498.3,263.9],0.5),
 ('R earlobe',[-83.6,-28.6,1.8],[437.2,275.6],1),
]
P3=np.array([p[1] for p in pts],float); P2=np.array([p[2] for p in pts],float); w=np.array([p[3] for p in pts])
W,H,f=976,549,4000
K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1]],float)
ok,r,t=cv2.solvePnP(P3,P2,K,None,flags=cv2.SOLVEPNP_SQPNP)
ok,r,t=cv2.solvePnP(P3,P2,K,None,r,t,True,cv2.SOLVEPNP_ITERATIVE)
pr,_=cv2.projectPoints(P3,r,t,K,None); err=np.linalg.norm(pr[:,0]-P2,axis=1)
for p,e,q in zip(pts,err,pr[:,0]): print(f'{p[0]:12s} err {e:4.1f}  proj {q.round(1)}')
R,_=cv2.Rodrigues(r); json.dump(dict(f=f,R=R.tolist(),t=t.ravel().tolist(),W=W,H=H),open('pose2.json','w'))
old=json.load(open('pose.json')); Ro=np.array(old['R'])
dR=R@Ro.T; ang=np.degrees(np.arccos((np.trace(dR)-1)/2)); print('rotation change deg',ang.round(1))
# euler-ish: camera direction in head frame
for nm,RR,tt in (('old',Ro,np.array(old['t'])),('new',R,t.ravel())):
  C=-RR.T@tt; C/=np.linalg.norm(C); print(nm,'camera dir in head frame',C.round(3), 'yaw',np.degrees(np.arctan2(C[0],C[2])).round(1),'elev',np.degrees(np.arcsin(C[1])).round(1))
