# Track a template (Trump's hat) from an anchor frame forward and backward.
# Usage: track_hat.py video t_anchor x0 y0 x1 y1 t_start t_end out.json
import sys,json,cv2,numpy as np
vid=sys.argv[1]; ta=float(sys.argv[2]); box=list(map(int,sys.argv[3:7])); ts,te=float(sys.argv[7]),float(sys.argv[8]); out=sys.argv[9]
cap=cv2.VideoCapture(vid); fps=cap.get(cv2.CAP_PROP_FPS)
cap.set(cv2.CAP_PROP_POS_MSEC,max(0,ts-0.5)*1000)
frames={}
while True:
  ok,fr=cap.read()
  if not ok: break
  t=cap.get(cv2.CAP_PROP_POS_MSEC)/1000-1/fps
  if t>te: break
  if t>=ts-1e-3: frames[round(t,4)]=fr
keys=sorted(frames); ia=int(np.argmin([abs(k-ta) for k in keys]))
def run(order):
  x0,y0,x1,y1=box; tmpl0=cv2.cvtColor(frames[keys[ia]][y0:y1,x0:x1],cv2.COLOR_BGR2GRAY); tmpl=tmpl0; res={}
  cx,cy=(x0+x1)/2,(y0+y1)/2; w,h=x1-x0,y1-y0
  for i in order:
    g=cv2.cvtColor(frames[keys[i]],cv2.COLOR_BGR2GRAY); H,W=g.shape
    sx0,sy0=int(max(0,cx-w)),int(max(0,cy-h)); sx1,sy1=int(min(W,cx+w)),int(min(H,cy+h))
    m=cv2.matchTemplate(g[sy0:sy1,sx0:sx1],tmpl,cv2.TM_CCOEFF_NORMED); _,sc,_,loc=cv2.minMaxLoc(m)
    nx,ny=sx0+loc[0],sy0+loc[1]; cx,cy=nx+w/2,ny+h/2
    res[i]=(cx,cy,sc)
    if sc>0.6: tmpl=(0.7*tmpl.astype(float)+0.3*g[ny:ny+h,nx:nx+w].astype(float)).astype(np.uint8)
  return res
r=run(range(ia,len(keys))); r.update(run(range(ia,-1,-1)))
json.dump({'video':vid,'fps':fps,'box_wh':[box[2]-box[0],box[3]-box[1]],'track':[{'t':keys[i],'cx':r[i][0],'cy':r[i][1],'score':r[i][2]} for i in sorted(r)]},open(out,'w'))
print(len(r),'min score',min(v[2] for v in r.values()))
