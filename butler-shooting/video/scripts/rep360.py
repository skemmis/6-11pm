# 6DRepNet360 (Hempel et al. 2024; ResNet-50, trained on 300W-LP + CMU Panoptic, full 360-degree yaw) on tracked head crops with crop jitter.
# Usage: rep360.py clip hat_track.json dx dy size t0 t1 out.json   (dx,dy,size as fractions of the hat box width/height)
import sys,json,cv2,numpy as np,torch,torchvision
sys.path.insert(0,'/usr/local/lib/python3.13/dist-packages/sixdrepnet'); import utils
from torchvision import transforms; from PIL import Image
torch.set_num_threads(4)
net=torchvision.models.resnet50(); net.fc=torch.nn.Identity()
class M(torch.nn.Module):
  def __init__(s): super().__init__(); s.b=net; s.linear_reg=torch.nn.Linear(2048,6)
  def forward(s,x): return utils.compute_rotation_matrix_from_ortho6d(s.linear_reg(s.b(x)))
m=M(); sd=torch.load('tools/rep360.pth',map_location='cpu'); sd=sd.get('model_state_dict',sd)
m.b.load_state_dict({k:v for k,v in sd.items() if not k.startswith('linear_reg')},strict=False); m.linear_reg.load_state_dict({'weight':sd['linear_reg.weight'],'bias':sd['linear_reg.bias']}); m.eval()
tf=transforms.Compose([transforms.Resize(224),transforms.CenterCrop(224),transforms.ToTensor(),transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])])
clip,trk=sys.argv[1],json.load(open(sys.argv[2])); dxf,dyf,szf,t0,t1=map(float,sys.argv[3:8]); out=sys.argv[8]
w,h=trk['box_wh']; S=szf*w
jit=[(0,0,1.0),(0,0,0.85),(0,0,1.15),(0.08,0,1),(-0.08,0,1),(0,0.08,1),(0,-0.08,1),(0.06,0.06,0.92),(-0.06,-0.06,1.08)]
cap=cv2.VideoCapture(clip); fps=cap.get(cv2.CAP_PROP_FPS); cap.set(cv2.CAP_PROP_POS_MSEC,t0*1000); res=[]
while True:
  ok,fr=cap.read()
  if not ok: break
  t=cap.get(cv2.CAP_PROP_POS_MSEC)/1000-1/fps
  if t>t1: break
  r=min(trk['track'],key=lambda f:abs(f['t']-t)); cx,cy=r['cx']+dxf*w,r['cy']+dyf*h
  ims=[]
  for jx,jy,js in jit:
    s=S*js; x0,y0=int(cx+jx*S-s/2),int(cy+jy*S-s/2); c=fr[max(0,y0):y0+int(s),max(0,x0):x0+int(s)]
    ims.append(tf(Image.fromarray(cv2.cvtColor(c,cv2.COLOR_BGR2RGB))))
  with torch.no_grad(): R=m(torch.stack(ims)).numpy()
  e=utils.compute_euler_angles_from_rotation_matrices(torch.tensor(R)).numpy()*180/np.pi
  res.append({'t':t,'R':R.tolist(),'pitch':e[:,0].tolist(),'yaw':e[:,1].tolist(),'roll':e[:,2].tolist(),'box':[cx-S/2,cy-S/2,S]})
  print('%.3f yaw %6.1f med %6.1f sd %4.1f | pitch %6.1f roll %6.1f'%(t,e[0,1],np.median(e[:,1]),e[:,1].std(),np.median(e[:,0]),np.median(e[:,2])),flush=True)
json.dump({'clip':clip,'fps':fps,'model':'6DRepNet360','frames':res},open(out,'w'))
