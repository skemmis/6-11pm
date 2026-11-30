# Can 6DRepNet360 read nod (pitch) and tilt (roll) near profile? Render the bust at known turn/pitch/roll and compare.
import sys,json,cv2,numpy as np,torch,torchvision,trimesh
sys.path.insert(0,'scripts'); import bustlib as B; from fitpose import Rcam
sys.path.insert(0,'/usr/local/lib/python3.13/dist-packages/sixdrepnet'); import utils
from torchvision import transforms; from PIL import Image
torch.set_flush_denormal(True)
net=torchvision.models.resnet50(); net.fc=torch.nn.Identity()
class M(torch.nn.Module):
  def __init__(s): super().__init__(); s.b=net; s.linear_reg=torch.nn.Linear(2048,6)
  def forward(s,x): return utils.compute_rotation_matrix_from_ortho6d(s.linear_reg(s.b(x)))
m=M(); sd=torch.load('tools/rep360.pth',map_location='cpu'); sd=sd.get('model_state_dict',sd)
m.b.load_state_dict({k:v for k,v in sd.items() if not k.startswith('linear_reg')},strict=False); m.linear_reg.load_state_dict({'weight':sd['linear_reg.weight'],'bias':sd['linear_reg.bias']}); m.eval()
tf=transforms.Compose([transforms.Resize(224),transforms.CenterCrop(224),transforms.ToTensor(),transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])])
h,p=B.load(); hair=p['Layer.002_4']; idx=np.random.default_rng(0).choice(len(hair.faces),120000,replace=False)
hs=trimesh.Trimesh(hair.vertices,hair.faces[idx],process=False)
ms=[(p['Layer.002_3'],(80,45,30)),(p['Layer.002'],(150,170,215)),(p['Layer.002_1'],(235,235,235)),(hs,(120,185,225))]
def dec(R):
  # head-frame angles: face direction fz, up direction; pitch = elevation of fz, roll = up vector's sideways lean about fz
  fz=R[:,2]; up=R[:,1]; turn=np.degrees(np.arctan2(fz[0],fz[2])); pitch=np.degrees(np.arcsin(np.clip(fz[1],-1,1)))
  lat=np.cross([0,1.,0],fz); lat/=np.linalg.norm(lat); roll=np.degrees(np.arcsin(np.clip(up@lat,-1,1)))
  return float(turn),float(pitch),float(roll)
rows=[]
for turn in (0,45,70,80,90):
  for pitch in (-20,-10,0,10,20):
    for roll in (-20,-10,0,10,20):
      Rt=Rcam(turn,pitch,roll); W=300; s=0.9
      im=B.paint(ms,Rt,s,(W/2,W/2+s*470),W,W,img=np.full((W,W,3),140,np.uint8))
      with torch.no_grad(): R=m(tf(Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)))[None]).numpy()[0]
      rows.append(dict(turn=turn,pitch=pitch,roll=roll,true=dec(Rt),net=dec(R)))
json.dump(rows,open('nodcheck.json','w'))
for turn in (0,45,70,80,90):
  T=[r for r in rows if r['turn']==turn]
  tp=np.array([r['true'][1] for r in T]); npi=np.array([r['net'][1] for r in T])
  tr=np.array([r['true'][2] for r in T]); nr=np.array([r['net'][2] for r in T])
  sl=lambda a,b:np.polyfit(a,b,1)[0]
  print(f"turn {turn:2d}: pitch slope {sl(tp,npi):5.2f} r {np.corrcoef(tp,npi)[0,1]:5.2f} rms {np.sqrt(np.mean((npi-tp)**2)):5.1f} | roll slope {sl(tr,nr):5.2f} r {np.corrcoef(tr,nr)[0,1]:5.2f} rms {np.sqrt(np.mean((nr-tr)**2)):5.1f}")
