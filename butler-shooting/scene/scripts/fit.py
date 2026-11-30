import trimesh, numpy as np, json
from scipy.optimize import least_squares
s=trimesh.load('/mnt/project-files/butler-shooting/assets/dashboard/head_model.glb')
G=s.geometry
earL=G['ear_left'].vertices.mean(0)
sk=G['skin'].vertices
cand=sk[(sk[:,1]>-40)&(sk[:,1]<40)]
nose=cand[np.argmax(cand[:,2])]
print('earL',earL.round(1),'nose',nose.round(1))
# site geometry, agent frame (E,N) -> world (x=E-podE, z=-(N-podN))
pod=np.array([-3.5,1.1]); riser=np.array([-33.9,11.6]); crooks=np.array([41.5,133.0])
def W(EN,h): d=np.array(EN)-pod; return np.array([d[0],h,-d[1]])
EAR_H=3.30            # ear-canal height above podium ground (m), assumed: deck ~1.5 m + 1.80 m
H=W(pod,EAR_H)
M=W(crooks,412.0-407.21)
rb=np.degrees(np.arctan2(M[0]-H[0],-(M[2]-H[2])))%360
print('rifle bearing from head %.1f, dist %.1f m, drop %.2f deg'%(rb,np.linalg.norm(M-H),np.degrees(np.arctan2(M[1]-H[1],np.hypot(M[0]-H[0],M[2]-H[2])))))
def head_xf(rel):
    b=np.radians(rb-rel); th=np.pi-b
    R=np.array([[np.cos(th),0,np.sin(th)],[0,1,0],[-np.sin(th),0,np.cos(th)]])
    return lambda p: H+R@(np.asarray(p)*0.001)
def look(C,yaw,pitch):
    # camera forward from yaw (bearing) and pitch; roll 0
    f=np.array([np.sin(yaw)*np.cos(pitch),np.sin(pitch),-np.cos(yaw)*np.cos(pitch)])
    r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f)
    return f,r,u
def proj(P,C,yaw,pitch,fpx,W_=1920,H_=1080):
    f,r,u=look(C,yaw,pitch); d=P-C
    return np.array([W_/2+fpx*(d@r)/(d@f), H_/2-fpx*(d@u)/(d@f)])
obs={'earL':np.array([1053,287.]),'nose':np.array([945,278.])}
out={}
for camh in (3.3,3.8,4.3):
  C=W(riser,camh)
  for rel in (0.0,):
    X=head_xf(rel)
    pts={'earL':X(earL),'nose':X(nose)}
    def res(p):
        return np.concatenate([proj(pts[k],C,p[0],p[1],p[2])-obs[k] for k in obs])
    d=H-C; y0=np.arctan2(d[0],-d[2]); p0=[y0,np.arctan2(d[1],np.hypot(d[0],d[2])),30000]
    sol=least_squares(res,p0)
    bear_cam_from_head=(np.degrees(np.arctan2(C[0]-H[0],-(C[2]-H[2]))))%360
    print('camh',camh,'yaw %.3f pitch %.3f f %.0f'%(np.degrees(sol.x[0]),np.degrees(sol.x[1]),sol.x[2]),'resid',sol.fun.round(1),'cam bearing from head %.1f dist %.1f'%(bear_cam_from_head,np.linalg.norm(C-H)))
    out[camh]=dict(C=C.tolist(),yaw=float(sol.x[0]),pitch=float(sol.x[1]),f=float(sol.x[2]))
json.dump(dict(H=H.tolist(),M=M.tolist(),rifle_bearing=rb,fits=out),open('/tmp/claude-0/work/solve/fit0.json','w'),indent=1)
