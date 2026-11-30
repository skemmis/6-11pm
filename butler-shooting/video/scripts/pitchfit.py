# Chin-up at shot 1 from the RSBN frame and the solved camera: project the project's head model through the camera solve
# (scene/camera_solve.json, scene/scripts/fit.py geometry) at a range of nods and compare its outline with the frame.
import json,subprocess,numpy as np,cv2,trimesh
s=trimesh.load('/mnt/project-files/butler-shooting/assets/dashboard/head_model.glb'); G=s.geometry
SK=G['skin']; EL=G['ear_left']
F=json.load(open('/mnt/project-files/butler-shooting/scene/scripts/fit0.json'))
H=np.array(F['H']); rb=F['rifle_bearing']; cam=F['fits']['3.8']; C=np.array(cam['C'])
def look(yaw,pitch):
  f=np.array([np.sin(yaw)*np.cos(pitch),np.sin(pitch),-np.cos(yaw)*np.cos(pitch)]); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); return f,r,np.cross(r,f)
fv,rv,uv=look(cam['yaw'],cam['pitch']); fpx=cam['f']
def proj(P):
  d=P-C; return np.stack([960+fpx*(d@rv)/(d@fv),540-fpx*(d@uv)/(d@fv)],1)
PIV=np.array([0,-30,-15.])
def place(V,rel,pitch,roll=0):
  p,r=np.radians(pitch),np.radians(roll)
  Rx=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])   # chin up: +z face tips toward +y
  Rz=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]])
  V=(Rz@Rx@(V-PIV).T).T+PIV
  b=np.radians(rb-rel); th=np.pi-b
  R=np.array([[np.cos(th),0,np.sin(th)],[0,1,0],[-np.sin(th),0,np.cos(th)]])
  return H+(R@(V*0.001).T).T
def mask(rel,pitch,roll=0,geo=(SK,EL)):
  m=np.zeros((1080,1920),np.uint8)
  for g in geo:
    q=proj(place(g.vertices,rel,pitch,roll)); tri=np.round(q[g.faces]*4).astype(np.int32)
    cv2.fillPoly(m,list(tri),1,shift=2)
  return m
if __name__=='__main__':
  import sys
  fr=subprocess.run(['ffmpeg','-v','error','-ss','501.317','-i','ia/rsbn_main_vDxod.webm','-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
  fr=np.frombuffer(fr,np.uint8).reshape(1080,1920,3).copy(); cv2.imwrite('nod/f15039.png',fr)
  tiles=[]
  for pitch in (-10,0,10,20):
    m=mask(9.6,pitch); c=fr.copy()
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(c,cs,-1,(0,255,0),1)
    me=mask(9.6,pitch,geo=(EL,)); cs,_=cv2.findContours(me,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(c,cs,-1,(255,255,0),1)
    t=cv2.resize(c[180:400,880:1100],(440,440),interpolation=cv2.INTER_CUBIC); cv2.putText(t,f'chin {pitch:+d}',(8,24),0,0.7,(0,255,255),2); tiles.append(t)
  cv2.imwrite('nod/pitch_overlay.png',np.hstack(tiles))
