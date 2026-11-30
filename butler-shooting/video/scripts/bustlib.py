import numpy as np, trimesh, cv2
def load(path='bust/bust.glb'):
    s=trimesh.load(path); parts={}
    for node in s.graph.nodes_geometry:
        T,gname=s.graph[node]; g=s.geometry[gname].copy(); g.apply_transform(T); parts[gname]=g
    return parts['Layer.002_4'], parts
def splat(V,N,R,s,t,W,H,col=None,light=(0.3,0.5,1.0),img=None,zbuf=None,rad=1):
    """Orthographic splat: image = s*(R@V)[:2] (x right, y up) + t. Returns BGR image and z-buffer."""
    P=(R@V.T).T; Nn=(R@N.T).T
    u=(s*P[:,0]+t[0]).astype(int); v=(-s*P[:,1]+t[1]).astype(int); z=P[:,2]
    L=np.array(light,float); L/=np.linalg.norm(L)
    sh=np.clip(Nn@L,0,1)*0.75+0.2
    if img is None: img=np.full((H,W,3),255,np.uint8)
    if zbuf is None: zbuf=np.full((H,W),-np.inf)
    o=np.argsort(z)   # far to near, later overwrite
    base=np.array([150,170,210],float) if col is None else np.asarray(col,float)
    for du in range(-rad+1,rad):
      for dv in range(-rad+1,rad):
        uu,vv=u[o]+du,v[o]+dv; ok=(uu>=0)&(uu<W)&(vv>=0)&(vv<H)&(Nn[o,2]>-0.05)
        c=(base[None,:]*sh[o][ok,None]).clip(0,255).astype(np.uint8) if base.ndim==1 else (base[o][ok]*sh[o][ok,None]).clip(0,255).astype(np.uint8)
        img[vv[ok],uu[ok]]=c; zbuf[vv[ok],uu[ok]]=z[o][ok]
    return img,zbuf
def rot(yaw=0,pitch=0,roll=0):
    """Head-frame rotation: yaw>0 turns face toward head's LEFT? -> see convention in caller."""
    y,p,r=np.radians([yaw,pitch,roll])
    Ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]])
    Rx=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])
    Rz=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]])
    return Rz@Rx@Ry
def paint(meshes,R,s,t,W,H,img=None,light=(0.3,0.5,1.0),ss=2):
    """Painter's-algorithm orthographic rasterizer. meshes: list of (trimesh, bgr). Image x right, y up in camera."""
    L=np.array(light,float); L/=np.linalg.norm(L)
    if img is None: img=np.full((H,W,3),255,np.uint8)
    big=cv2.resize(img,(W*ss,H*ss),interpolation=cv2.INTER_NEAREST)
    tris=[]; cols=[]; zs=[]
    for m,bgr in meshes:
        P=(R@m.vertices.T).T; Fn=(R@m.face_normals.T).T
        F=m.faces; vis=Fn[:,2]>0
        F=F[vis]; Fn=Fn[vis]
        sh=np.clip(Fn@L,0,1)*0.75+0.22
        uv=np.stack([s*P[:,0]+t[0],-s*P[:,1]+t[1]],1)*ss
        tris.append(uv[F]); zs.append(P[F][:,:,2].mean(1)); cols.append((np.asarray(bgr,float)[None,:]*sh[:,None]).clip(0,255))
    tris=np.concatenate(tris); zs=np.concatenate(zs); cols=np.concatenate(cols)
    for i in np.argsort(zs):
        cv2.fillConvexPoly(big,np.round(tris[i]*16).astype(np.int32),tuple(int(c) for c in cols[i]),lineType=cv2.LINE_AA,shift=4)
    return cv2.resize(big,(W,H),interpolation=cv2.INTER_AREA)
