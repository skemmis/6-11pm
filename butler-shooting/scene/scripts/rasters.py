import numpy as np
from pyproj import Transformer
from scipy import ndimage
P=np.load('/tmp/claude-0/work/lidar/wpa2.npy')
t=Transformer.from_crs(3857,4326,always_xy=True)
lon,lat=t.transform(P[:,0],P[:,1])
lat0,lon0=40.8575,-79.9705
R=6378137.0
E=(lon-lon0)*np.radians(1)*R*np.cos(np.radians(lat0))
N=(lat-lat0)*np.radians(1)*R
z=P[:,2]; c=P[:,3]
print('z range',np.percentile(z,[1,50,99]))
res=0.5; half=440
nx=int(2*half/res)
ix=((E+half)/res).astype(int); iy=((half-N)/res).astype(int)
ok=(ix>=0)&(ix<nx)&(iy>=0)&(iy<nx)
def grid(mask,fn,fill):
    g=np.full((nx,nx),np.nan)
    m=ok&mask
    flat=iy[m]*nx+ix[m]
    if fn=='max':
        a=np.full(nx*nx,-1e9); np.maximum.at(a,flat,z[m]); a[a==-1e9]=np.nan
    else:
        a=np.full(nx*nx,1e9); np.minimum.at(a,flat,z[m]); a[a==1e9]=np.nan
    return a.reshape(nx,nx)
dsm=grid(c!=7,'max',0)
dtm=grid(c==2,'min',0)
# fill holes nearest
def fill(g):
    m=np.isnan(g)
    idx=ndimage.distance_transform_edt(m,return_distances=False,return_indices=True)
    return g[tuple(idx)]
dsm=fill(dsm); dtm=fill(dtm)
dtm=ndimage.median_filter(dtm,5)
np.savez_compressed('/tmp/claude-0/work/lidar/grids.npz',dsm=dsm,dtm=dtm,res=res,half=half,lat0=lat0,lon0=lon0)
ndsm=dsm-dtm
import cv2
hs=np.gradient(dsm)
shade=np.clip(0.5+ (-hs[1]+hs[0])*0.8,0,1)
img=(shade*200).astype(np.uint8)
col=cv2.applyColorMap(np.clip(ndsm*15,0,255).astype(np.uint8),cv2.COLORMAP_JET)
out=(0.5*cv2.cvtColor(img,cv2.COLOR_GRAY2BGR)+0.5*col).astype(np.uint8)
cv2.imwrite('/tmp/claude-0/work/lidar/ndsm.png',out)
print(dsm.shape, np.nanpercentile(dtm,[1,50,99]))
