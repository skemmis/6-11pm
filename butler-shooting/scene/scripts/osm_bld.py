import json, numpy as np, math
from matplotlib.path import Path
g=np.load('/tmp/claude-0/work/lidar/grids.npz'); dsm=g['dsm']; dtm=g['dtm']; res=float(g['res']); half=float(g['half'])
lat0,lon0=float(g['lat0']),float(g['lon0']); R=6378137.0
def en(lat,lon): return ((lon-lon0)*math.radians(1)*R*math.cos(math.radians(lat0)), (lat-lat0)*math.radians(1)*R)
d=json.load(open('/tmp/claude-0/work/osm.json'))
out=[]
for e in d['elements']:
    t=e.get('tags',{})
    if 'building' not in t and t.get('man_made') not in ('water_tower','tower','silo'): continue
    pts=np.array([en(p['lat'],p['lon']) for p in e['geometry']])
    if np.abs(pts).max()>420: continue
    # sample lidar inside (shrink 1 m)
    c=pts.mean(0); inner=c+(pts-c)*0.85
    mn=inner.min(0); mx=inner.max(0)
    cs=np.arange(int((mn[0]+half)/res),int((mx[0]+half)/res)+1); rs=np.arange(int((half-mx[1])/res),int((half-mn[1])/res)+1)
    CC,RR=np.meshgrid(cs,rs); EE=-half+(CC+0.5)*res; NN=half-(RR+0.5)*res
    inside=Path(inner).contains_points(np.c_[EE.ravel(),NN.ravel()]).reshape(EE.shape)
    ground=float(np.median(dtm[RR,CC][inside])) if inside.any() else None
    h=(dsm[RR,CC]-dtm[RR,CC])[inside] if inside.any() else np.array([])
    lidar_ok = h.size>20 and np.median(h)>1.8
    if lidar_ok:
        eave=float(np.percentile(h,8)); peak=float(np.percentile(h,97))
    else:
        eave=float(t.get('height',4.5)); peak=eave+(1.5 if t.get('roof:shape')=='gabled' else 0)
    out.append(dict(osm=e['id'],tags=t,poly=pts.round(2).tolist(),ground=ground,eave=round(eave,2),peak=round(peak,2),lidar=bool(lidar_ok)))
json.dump(out,open('/tmp/claude-0/work/lidar/osm_buildings.json','w'),indent=0)
print(len(out), sum(o['lidar'] for o in out))
