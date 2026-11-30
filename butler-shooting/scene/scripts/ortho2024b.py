import math, requests, numpy as np, cv2, io
from concurrent.futures import ThreadPoolExecutor
lat0,lon0=40.8575,-79.9705; half=440; z=19
R=6378137.0
def ll(E,N): return lat0+N/R*180/math.pi, lon0+E/(R*math.cos(math.radians(lat0)))*180/math.pi
def tile(lat,lon):
    n=2**z; x=(lon+180)/360*n; y=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n; return x,y
la1,lo1=ll(-half,half); la2,lo2=ll(half,-half)
x1,y1=tile(la1,lo1); x2,y2=tile(la2,lo2)
tx=range(int(x1),int(x2)+1); ty=range(int(y1),int(y2)+1)
S=requests.Session()
import time
def jget(u):
    for k in range(10):
        try:
            r=S.get(u,timeout=30)
            if r.status_code==200: return r
        except Exception: pass
        time.sleep(2+2*k)
    return None
def get(a):
    x,y=a
    rel=25285
    r=jget(f"https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tilemap/{rel}/{z}/{y}/{x}/1/1")
    try:
        tm=r.json()
        if tm.get('select'): rel=tm['select'][0]
    except Exception: pass
    r=jget(f"https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/{rel}/{z}/{y}/{x}")
    if r is None: return a,None
    return a,cv2.imdecode(np.frombuffer(r.content,np.uint8),1)
big=np.zeros((len(ty)*256,len(tx)*256,3),np.uint8)
with ThreadPoolExecutor(2) as ex:
    for (x,y),im in ex.map(get,[(x,y) for x in tx for y in ty]):
        if im is not None and im.shape[:2]==(256,256): big[(y-ty[0])*256:(y-ty[0]+1)*256,(x-tx[0])*256:(x-tx[0]+1)*256]=im
# resample onto local E/N grid at 0.25 m
res=0.25; n=int(2*half/res)
E=-half+(np.arange(n)+0.5)*res; N=half-(np.arange(n)+0.5)*res
EE,NN=np.meshgrid(E,N)
lat=lat0+NN/R*180/math.pi; lon=lon0+EE/(R*math.cos(math.radians(lat0)))*180/math.pi
nz=2**z
px=((lon+180)/360*nz-tx[0])*256
py=((1-np.log(np.tan(np.radians(lat))+1/np.cos(np.radians(lat)))/math.pi)/2*nz-ty[0])*256
out=cv2.remap(big,px.astype(np.float32),py.astype(np.float32),cv2.INTER_LINEAR)
cv2.imwrite('/tmp/claude-0/work/ortho/ortho2024b_025.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,90])
cv2.imwrite('/tmp/claude-0/work/ortho/ortho2024b_small.jpg',cv2.resize(out,(1100,1100)))
print(out.shape)
