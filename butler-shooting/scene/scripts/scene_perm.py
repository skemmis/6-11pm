# Permanent scene from lidar + OSM: buildings and trees, in local ENU metres (origin lat0/lon0), saved as JSON prims
import json, numpy as np
from shapely.geometry import Polygon
osm=json.load(open('/tmp/claude-0/work/lidar/osm_buildings.json'))
lid=json.load(open('/tmp/claude-0/work/lidar/buildings.json'))['buildings']
trees=json.load(open('/tmp/claude-0/work/lidar/trees.json'))
bl=[]
polys=[]
for b in osm:
    P=Polygon(b['poly'])
    if not P.is_valid or P.area<8: continue
    if b['peak']>25: continue
    bl.append(dict(src='osm:%d'%b['osm'],name=b['tags'].get('name') or b['tags'].get('ref') or '',kind=b['tags'].get('building',''),poly=b['poly'],ground=b['ground'],eave=b['eave'],peak=b['peak'],colour=b['tags'].get('building:colour')))
    polys.append(P)
for b in lid:
    P=Polygon(b['poly'])
    if not P.is_valid or b['peak']>25: continue
    if any(P.intersection(Q).area>0.3*min(P.area,Q.area) for Q in polys): continue
    bl.append(dict(src='lidar:%d'%b['id'],name='',kind='lidar',poly=b['poly'],ground=b['ground'],eave=b['eave'],peak=b['peak'],colour=None))
    polys.append(P)
json.dump(dict(buildings=bl,trees=trees),open('/tmp/claude-0/work/lidar/perm_scene.json','w'))
print(len(bl),'buildings',len(trees),'trees')
