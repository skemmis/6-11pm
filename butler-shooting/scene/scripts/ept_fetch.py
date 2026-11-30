import json, sys, os, requests, numpy as np, laspy, io
from concurrent.futures import ThreadPoolExecutor
from pyproj import Transformer
base = sys.argv[1]; out = sys.argv[2]
lat0, lon0, half = 40.8575, -79.9705, 450.0
t = Transformer.from_crs(4326, 3857, always_xy=True)
cx, cy = t.transform(lon0, lat0)
# web mercator scale at this latitude
k = 1/np.cos(np.radians(lat0))
bx = (cx-half*k, cy-half*k, cx+half*k, cy+half*k)
S = requests.Session()
ept = S.get(base+"/ept.json").json()
B = ept['bounds']
def nb(key):
    d,x,y,z = key
    n = 2**d
    sx=(B[3]-B[0])/n; sy=(B[4]-B[1])/n; sz=(B[5]-B[2])/n
    return (B[0]+x*sx, B[1]+y*sy, B[2]+z*sz, B[0]+(x+1)*sx, B[1]+(y+1)*sy, B[2]+(z+1)*sz)
def inter(b):
    return not (b[3]<bx[0] or b[0]>bx[2] or b[4]<bx[1] or b[1]>bx[3])
hier = {}
def load_h(key):
    h = S.get(f"{base}/ept-hierarchy/{'-'.join(map(str,key))}.json").json()
    hier.update(h)
load_h((0,0,0,0))
nodes=[]
stack=[(0,0,0,0)]
while stack:
    k=stack.pop()
    ks='-'.join(map(str,k))
    if ks not in hier: continue
    if not inter(nb(k)): continue
    c=hier[ks]
    if c==-1:
        load_h(k); c=hier[ks]
    if c>0: nodes.append(k)
    d,x,y,z=k
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                stack.append((d+1,2*x+dx,2*y+dy,2*z+dz))
print(len(nodes),"nodes")
def get(k):
    r=S.get(f"{base}/ept-data/{'-'.join(map(str,k))}.laz")
    las=laspy.read(io.BytesIO(r.content))
    x=np.asarray(las.x); y=np.asarray(las.y); z=np.asarray(las.z); c=np.asarray(las.classification)
    m=(x>=bx[0])&(x<=bx[2])&(y>=bx[1])&(y<=bx[3])
    return np.c_[x[m],y[m],z[m],c[m]]
with ThreadPoolExecutor(16) as ex:
    arr=list(ex.map(get,nodes))
P=np.vstack(arr)
print(P.shape, np.unique(P[:,3],return_counts=True))
np.save(out,P)
