# Head turn over the whole speech in the RSBN broadcast, at 10 frames per second.
# For each frame: find the purple podium sign, look for Trump's face just above it with the S3FD face detector,
# crop his head and run 6DRepNet360 on three jittered crops. Frames with no podium sign (crowd shots, cuts) are skipped.
# Usage: long_pose.py video t_start t_end fps out.csv
import os,sys,subprocess,csv,time,cv2,numpy as np,torch,torchvision
sys.path.insert(0,'/usr/local/lib/python3.13/dist-packages/sixdrepnet'); import utils
from torchvision import transforms; from PIL import Image
from face_alignment.detection.sfd.sfd_detector import SFDDetector
torch.set_num_threads(4); torch.set_flush_denormal(True)   # the checkpoint holds denormal weights that slow CPU inference 12-fold
net=torchvision.models.resnet50(); net.fc=torch.nn.Identity()
class M(torch.nn.Module):
  def __init__(s): super().__init__(); s.b=net; s.linear_reg=torch.nn.Linear(2048,6)
  def forward(s,x): return utils.compute_rotation_matrix_from_ortho6d(s.linear_reg(s.b(x)))
m=M(); sd=torch.load('tools/rep360.pth',map_location='cpu'); sd=sd.get('model_state_dict',sd)
m.b.load_state_dict({k:v for k,v in sd.items() if not k.startswith('linear_reg')},strict=False); m.linear_reg.load_state_dict({'weight':sd['linear_reg.weight'],'bias':sd['linear_reg.bias']}); m.eval()
tf=transforms.Compose([transforms.Resize(224),transforms.CenterCrop(224),transforms.ToTensor(),transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])])
det=SFDDetector(device='cpu')
video,t0,t1,fps,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
dbg=int(sys.argv[6]) if len(sys.argv)>6 else 0
SZ=float(os.environ.get("SZ","3.0")); CY=float(os.environ.get("CY","0.45")); dbgdir=out+'_crops'
import os; os.makedirs(dbgdir,exist_ok=True)
W,H=1920,1080
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-i',video,'-t',str(t1-t0),'-vf',f'fps={fps}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
def sign(fr):
  s=cv2.resize(fr,(480,270)); h=cv2.cvtColor(s,cv2.COLOR_BGR2HSV)
  mk=((h[:,:,0]>=122)&(h[:,:,0]<=138)&(h[:,:,1]>70)&(h[:,:,2]>100)).astype(np.uint8)
  n,lab,st,cen=cv2.connectedComponentsWithStats(mk)
  if n<2: return None
  i=1+np.argmax(st[1:,4]); x,y,w,h_,a=st[i]
  if w<0.15*480 or a<0.02*480*270: return None
  return np.array([x,y,w,h_])*4   # full-res
def jit_crops(fr,cx,cy,S):
  ims=[]
  for js,jx in ((1.0,0),(0.85,0),(1.15,0)):
    s=S*js; x0,y0=int(cx+jx*S-s/2),int(cy-s/2)
    pad=cv2.copyMakeBorder(fr,400,400,400,400,cv2.BORDER_REPLICATE)
    c=pad[y0+400:y0+400+int(s),x0+400:x0+400+int(s)]
    ims.append(tf(Image.fromarray(cv2.cvtColor(c,cv2.COLOR_BGR2RGB))))
  return torch.stack(ims)
f=open(out,'w',newline=''); wr=csv.writer(f)
wr.writerow(['t_video_s','sign_x','sign_y','sign_w','face_x0','face_y0','face_x1','face_y1','face_score','box_source','turn_deg','turn_sd_deg','elev_deg'])
k=0; last=None; last_t=-99; tic=time.time()
while True:
  raw=p.stdout.read(W*H*3)
  if len(raw)<W*H*3: break
  fr=np.frombuffer(raw,np.uint8).reshape(H,W,3); t=t0+k/fps; k+=1
  sg=sign(fr)
  if sg is None:
    wr.writerow([round(t,3)]+['']*12); continue
  sx,sy,sw,sh=sg
  rx0,rx1=int(max(0,sx-0.15*sw)),int(min(W,sx+1.15*sw)); ry0,ry1=int(max(0,sy-1.1*sw)),int(sy)
  roi=fr[ry0:ry1,rx0:rx1]; src='none'; box=None; sc=0
  if roi.shape[0]>40 and roi.shape[1]>40:
    sm=cv2.resize(roi,None,fx=0.5,fy=0.5)
    b=[x for x in det.detect_from_image(sm[:,:,::-1].copy()) if x[4]>0.8]
    if b:
      b=np.array(b); b[:,:4]=b[:,:4]*2+[rx0,ry0,rx0,ry0]
      area=(b[:,2]-b[:,0])*(b[:,3]-b[:,1])
      if last is not None and t-last_t<1.0:   # prefer continuity, then size
        d=np.hypot((b[:,0]+b[:,2])/2-(last[0]+last[2])/2,(b[:,1]+b[:,3])/2-(last[1]+last[3])/2)
        score=area/area.max()-d/(last[2]-last[0])/3
      else: score=area
      j=int(np.argmax(score)); box=b[j,:4]; sc=float(b[j,4]); src='detected'
  if box is None and last is not None and t-last_t<1.0: box=last; src='held'
  if box is None:
    wr.writerow([round(t,3),sx,sy,sw]+['']*8+['none',]); continue
  if src=='detected': last=box; last_t=t
  fw=box[2]-box[0]; cx=(box[0]+box[2])/2; cy=(box[1]+box[3])/2-CY*fw
  if dbg and k%dbg==0:
    S=SZ*fw; c=fr[max(0,int(cy-S/2)):int(cy+S/2),max(0,int(cx-S/2)):int(cx+S/2)]
    if c.size: cv2.imwrite(f'{dbgdir}/{t:07.2f}.jpg',cv2.resize(c,(160,160)))
  with torch.no_grad(): R=m(jit_crops(fr,cx,cy,SZ*fw)).numpy()
  v=R[:,:,2]; turn=np.degrees(np.arctan2(v[:,0],v[:,2])); elev=np.degrees(np.arcsin(np.clip(v[:,1],-1,1)))
  # circular median-ish: unwrap around the first crop
  turn=(turn-turn[0]+180)%360-180+turn[0]
  wr.writerow([round(t,3),sx,sy,sw]+[round(float(x),1) for x in box]+[round(sc,3),src,round(float(np.median(turn)),2),round(float(turn.std()),2),round(float(np.median(elev)),1)])
  if k%50==0: f.flush(); print(f'{t:.1f}s  {src}  turn {np.median(turn):.0f}  {(time.time()-tic)/k:.2f}s/frame',flush=True)
f.close()
