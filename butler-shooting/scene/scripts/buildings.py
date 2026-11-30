# Extract buildings and trees from the lidar grids into simple meshes (local ENU metres, origin lat0/lon0)
import numpy as np, cv2, json, trimesh
from scipy import ndimage
g=np.load('/tmp/claude-0/work/lidar/grids.npz'); dsm=g['dsm']; dtm=g['dtm']; res=float(g['res']); half=float(g['half'])
nd=dsm-dtm
# roughness: std of dsm in 5x5
m1=ndimage.uniform_filter(dsm,5); m2=ndimage.uniform_filter(dsm**2,5)
rough=np.sqrt(np.maximum(m2-m1**2,0))
# restrict to region of interest
E0,E1,N0,N1=-300,300,-320,280
def rc(E,N): return int((half-N)/res), int((E+half)/res)
r0,c0=rc(E0,N1); r1,c1=rc(E1,N0)
nd=nd[r0:r1,c0:c1]; rough=rough[r0:r1,c0:c1]; D=dsm[r0:r1,c0:c1]; T=dtm[r0:r1,c0:c1]
bmask=(nd>2.2)&(rough<0.35)
bmask=ndimage.binary_opening(bmask,iterations=2); bmask=ndimage.binary_closing(bmask,iterations=2)
lab,n=ndimage.label(bmask)
meshes=[]; info=[]
def toEN(r,c): return E0+(c+0.5)*res, N1-(r+0.5)*res
for i in range(1,n+1):
    m=(lab==i)
    if m.sum()*res*res<40: continue
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    cnt=max(cs,key=cv2.contourArea)
    # minimum-area rectangle if rectangular enough, else simplified polygon
    rect=cv2.minAreaRect(cnt); box=cv2.boxPoints(rect)
    fill=cv2.contourArea(cnt)/max(rect[1][0]*rect[1][1],1)
    poly=box if fill>0.85 else cv2.approxPolyDP(cnt,2.0,True)[:,0,:].astype(float)
    pts=np.array([toEN(p[1],p[0]) for p in poly])
    ground=float(np.median(T[m]))
    hs=D[m]-ground
    eave=float(np.percentile(hs,10)); peak=float(np.percentile(hs,98))
    info.append(dict(id=int(i),poly=pts.round(2).tolist(),ground=ground,eave=eave,peak=peak,area=float(m.sum()*res*res),fill=float(fill)))
json.dump(dict(origin=[float(g['lat0']),float(g['lon0'])],buildings=info),open('/tmp/claude-0/work/lidar/buildings.json','w'))
# trees
tmask=(nd>2.5)&(rough>=0.35)
tmask=ndimage.binary_opening(tmask,iterations=1)
tmask=ndimage.binary_closing(tmask,iterations=2)
# split by local maxima
H=np.where(tmask,nd,0)
mx=(ndimage.maximum_filter(ndimage.gaussian_filter(H,3),size=13)==ndimage.gaussian_filter(H,3))&(H>4)
pk=np.argwhere(mx)
dist,idx=ndimage.distance_transform_edt(~mx,return_indices=True)
trees=[]
lab2=np.zeros(H.shape,int); 
markers=np.zeros(H.shape,np.int32)
for k,(r,c) in enumerate(pk): markers[r,c]=k+1
ws=cv2.watershed(cv2.cvtColor(np.clip(255-H*10,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR),markers.copy())
for k,(r,c) in enumerate(pk):
    m=(ws==k+1)&tmask
    a=m.sum()*res*res
    if a<6: continue
    E,N=toEN(r,c); 
    trees.append(dict(E=round(E,2),N=round(N,2),ground=float(T[r,c]),top=float(nd[m].max()),radius=float(np.sqrt(a/np.pi))))
json.dump(trees,open('/tmp/claude-0/work/lidar/trees.json','w'))
print(len(info),'buildings',len(trees),'trees')
