# Sign and bias check: render the bust at known turn/pitch/roll (fitpose.Rcam convention) and run 6DRepNet360 on the renders.
import sys,json,cv2,numpy as np,torch,torchvision,trimesh
sys.argv=[sys.argv[0]]
sys.path.insert(0,'scripts'); import bustlib as B; from fitpose import Rcam
sys.path.insert(0,'/usr/local/lib/python3.13/dist-packages/sixdrepnet'); import utils
from torchvision import transforms; from PIL import Image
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
def meas(R):
  fz=R[:,2]; up=R[:,1]; lat=np.cross([0,1.,0],fz); lat/=np.linalg.norm(lat)
  return np.degrees(np.arctan2(fz[0],fz[2])),np.degrees(np.arcsin(fz[1])),np.degrees(np.arcsin(up@lat))
rows=[]; tiles=[]
for turn in (0,60,75):
  for pitch in (-15,0,15):
    for roll in (-15,0,15):
      W=300; s=0.9; im=B.paint(ms,Rcam(turn,pitch,roll),s,(W/2,W/2+s*470),W,W,img=np.full((W,W,3),140,np.uint8))
      with torch.no_grad(): R=m(tf(Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)))[None]).numpy()[0]
      mt,me,mr=meas(R); rows.append((turn,pitch,roll,mt,me,mr)); print('true turn %3d pitch %3d roll %3d -> turn %6.1f elev %6.1f roll %6.1f'%(turn,pitch,roll,mt,me,mr),flush=True)
      if roll==0: tiles.append(im)
cv2.imwrite('signcheck.png',np.vstack([np.hstack(tiles[i*3:i*3+3]) for i in range(3)]))
json.dump([[float(x) for x in r] for r in rows],open('signcheck.json','w'))
