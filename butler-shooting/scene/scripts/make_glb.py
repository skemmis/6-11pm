# Build scene.glb: permanent buildings and trees plus temporary rally structures (from layout.json)
# World frame (three.js): metres, x = east, y = up, z = south, origin = ground below the podium.
import json, sys, numpy as np, trimesh
from shapely.geometry import Polygon
from trimesh.creation import triangulate_polygon
perm=json.load(open('/tmp/claude-0/work/lidar/perm_scene.json'))
lay=json.load(open(sys.argv[1]))
out=sys.argv[2]
oE,oN,oZ=lay['origin_EN_elev']   # podium ground in lidar-local ENU and elevation (m)
def W(E,N,h): return [E-oE, h, -(N-oN)]
def col(hexs,a=255):
    hexs=hexs.lstrip('#'); return [int(hexs[i:i+2],16) for i in (0,2,4)]+[a]
scene=trimesh.Scene()
def add(mesh,name,rgba):
    mesh.visual=trimesh.visual.ColorVisuals(mesh,face_colors=np.tile(rgba,(len(mesh.faces),1)))
    scene.add_geometry(mesh,node_name=name,geom_name=name)
def prism(poly2,base,top,gable=None):
    """poly2: list of (E,N); extrude from base to top elevation (relative heights in world y)"""
    P=Polygon(poly2).buffer(0)
    if P.geom_type!='Polygon': P=max(P.geoms,key=lambda g:g.area)
    P=P.simplify(0.3)
    m=trimesh.creation.extrude_polygon(P,top-base)
    m.apply_translation([0,0,base])
    # map (E,N,h)->(x,y,z)
    v=m.vertices.copy(); m.vertices=np.c_[v[:,0]-oE, v[:,2], -(v[:,1]-oN)]
    m.fix_normals()
    return m
def gable_roof(poly2,eave,peak):
    P=Polygon(poly2).minimum_rotated_rectangle
    c=np.array(P.exterior.coords)[:4]
    e0=c[1]-c[0]; e1=c[2]-c[1]
    if np.linalg.norm(e0)<np.linalg.norm(e1): c=np.roll(c,-1,axis=0); e0,e1=e1,e0
    # long axis along e0; ridge from mid of short edges
    a,b,cc,d=c
    r1=(a+d)/2; r2=(b+cc)/2
    V=[(*a,eave),(*b,eave),(*cc,eave),(*d,eave),(*r1,peak),(*r2,peak)]
    F=[[0,1,5],[0,5,4],[2,3,4],[2,4,5],[3,0,4],[1,2,5]]
    V=np.array(V); m=trimesh.Trimesh(np.c_[V[:,0]-oE,V[:,2],-(V[:,1]-oN)],F,process=True)
    m.fix_normals(); return m
bl_meshes={'agr':[],'barns':[],'other':[]}
for b in perm['buildings']:
    p=np.array(b['poly']); c=p.mean(0)
    if abs(c[0]-oE)>380 or abs(c[1]-oN)>380: continue
    g=(b['ground'] or oZ)-oZ
    if b['eave']<2.2 and b['peak']<3.0: continue   # flat lidar artefacts
    eave=max(b['eave'],2.0); peak=max(b['peak'],eave)
    parts=[]
    if peak-eave>0.8 and Polygon(p).area/Polygon(p).minimum_rotated_rectangle.area>0.85:
        parts=[prism(p,g,g+eave),gable_roof(p,g+eave,g+peak)]
    else:
        parts=[prism(p,g,g+(eave+peak)/2)]
    key='barns' if (b.get('colour') or '').lower()=='#722e2d' else ('agr' if b['src'] in lay.get('agr_ids',[]) else 'other')
    bl_meshes[key]+=parts
for k,rgba in [('agr',col(lay['colours']['agr'])),('barns',col(lay['colours']['barns'])),('other',col(lay['colours']['buildings']))]:
    if bl_meshes[k]: add(trimesh.util.concatenate(bl_meshes[k]),'bld_'+k,rgba)
# trees: each crown is a cluster of lumpy blobs over a trunk, in varied greens
rng=np.random.default_rng(3); T=[]; TC=[]
_g=np.load('/tmp/claude-0/work/lidar/grids.npz'); _chm=_g['dsm']-_g['dtm']; _res=float(_g['res']); _half=float(_g['half'])
def canopy(E,N,r):   # robust crown height from the lidar grids (the point tops include birds and noise)
    i0=int((_half-N)/_res); j0=int((E+_half)/_res); k=max(1,int(r/_res))
    w=_chm[max(0,i0-k):i0+k+1, max(0,j0-k):j0+k+1]; w=w[np.isfinite(w)]
    return float(np.percentile(w,95)) if w.size else 0.0
base=np.array(col(lay['colours']['trees'])[:3],float)
for t in perm['trees']:
    if abs(t['E']-oE)>380 or abs(t['N']-oN)>380: continue
    r=max(t['radius'],1.5); h=min(t['top'],canopy(t['E'],t['N'],r),34)
    if t['radius']<2.2 and h>7: continue          # poles and wires, not trees
    if h<3: continue
    g=t['ground']-oZ; c=np.array(W(t['E'],t['N'],g),float)
    shade=np.clip(base*(0.8+0.35*rng.random()),0,255); r=max(r,h*0.17); cy=h-min(h*0.26,r*0.8)
    trunk=trimesh.creation.cylinder(radius=max(0.15,r*0.07),height=cy,sections=6); trunk.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0])); trunk.apply_translation(c+[0,cy/2,0])   # the trunk runs up into the crown
    T.append(trunk); TC.append(np.tile([84,70,56,255],(len(trunk.faces),1)))
    for k in range(4):
        s=trimesh.creation.icosphere(subdivisions=1,radius=1.0)
        s.vertices*= (1+0.22*(rng.random((len(s.vertices),1))-0.5))
        rr=r*(0.62 if k else 0.78); ry=min(h*0.26,rr*0.95)
        off=np.array([np.clip(rng.normal(),-1.5,1.5)*r*0.25, (rng.random()-0.5)*ry*0.5, np.clip(rng.normal(),-1.5,1.5)*r*0.25]) if k else np.zeros(3)
        s.apply_scale([rr,ry,rr]); s.apply_translation(c+[0,cy,0]+off)
        T.append(s); TC.append(np.tile(list(np.clip(shade*(0.9+0.2*rng.random()),0,255).astype(int))+[255],(len(s.faces),1)))
tm=trimesh.util.concatenate(T); tm.visual=trimesh.visual.ColorVisuals(tm,face_colors=np.vstack(TC)); scene.add_geometry(tm,node_name='trees',geom_name='trees')
# temporary structures: boxes given in world coords directly
for s in lay.get('boxes',[]):
    m=trimesh.creation.box(extents=s['size'])
    R=trimesh.transformations.rotation_matrix(np.radians(s.get('yaw',0)),[0,1,0])
    m.apply_transform(R); m.apply_translation(s['pos'])
    add(m,s['name'],col(s['colour'],s.get('alpha',255)))
# bleachers: rows of steps inside each polygon traced on the drone photograph; corners 0-1 are the open front,
# 3 and 2 the back corners behind them. Also writes the rows for the page's crowd (page/rows.json).
AG=np.array([42.1,55.29])   # the site agent's ENU frame = this lidar frame + AG
rows_out=[]
for b in lay.get('bleachers',[]):
    P=np.array(b['poly_agent'],float)-AG; n=b['rows']; H=b['height']; steps=[]
    for k in range(n):
        f0,f1=k/n,(k+1)/n
        q=[P[0]+(P[3]-P[0])*f0, P[1]+(P[2]-P[1])*f0, P[1]+(P[2]-P[1])*f1, P[0]+(P[3]-P[0])*f1]
        steps.append(prism([tuple(x) for x in q],0,H*(k+1)/n))
        a=(q[0]+q[3])/2; c=(q[1]+q[2])/2; mid=(a+c)/2; lat=c-a; back=((P[3]+P[2])/2-(P[0]+P[1])/2)
        w=float(np.linalg.norm(lat)); face=-back/np.linalg.norm(back)
        W3=W(mid[0],mid[1],H*(k+1)/n)
        rows_out.append({"c":[round(W3[0],3),round(W3[1],3),round(W3[2],3)],"w":round(w,2),"h":round(H*(k+1)/n,3),
                         "face":[round(float(face[0]),4),round(float(-face[1]),4)],"lat":[round(float(lat[0]/w),4),round(float(-lat[1]/w),4)],"stand":b['name']})
    add(trimesh.util.concatenate(steps),'bleacher_'+b['name'],col('#b9bcc0'))
json.dump(rows_out,open('/tmp/claude-0/work/page/rows.json','w'))
scene.export(out)
print('wrote',out)
