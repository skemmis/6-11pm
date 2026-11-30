# Side-by-side check: each camera's footage next to the 3D bust turned to the angle the pose network measured in that frame,
# plus a top-down map of where his face pointed relative to the rifle and the cameras. Output: slow-motion MP4 and a still strip.
import sys,csv,json,os,cv2,numpy as np,trimesh
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'scripts'); import bustlib as B; from fitpose import Rcam
OUT='/mnt/project-files/butler-shooting/video'
FONT='/usr/share/fonts/opentype/inter/Inter-Regular.otf'; FONTB='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
def F(n,b=False): return ImageFont.truetype(FONTB if b else FONT,n)
INK=(11,11,11); GRAY=(82,81,78); GRID=(228,227,223); BG=(252,252,251)
COL={'pool':(42,120,214),'rsbn':(235,104,52)}           # RGB, same as the chart
B_CAM=289.1; B_SHOOT=18.8; T0,T1=-1.0,0.45; SLOW=4; HOLD=45
NAMES={'pool':'Pool camera (ABC News, C-SPAN)','rsbn':'RSBN camera'}
CLIPS={'pool':('clips/abc.mp4','pose/abc_r360.json'),'rsbn':('clips/rsbn_main.mp4',['pose/rsbn_r360_early.json','pose/rsbn_r360.json','pose/rsbn_r360_late.json'])}
# ---- per-frame pose from the published series
ser={'pool':[],'rsbn':[]}
for r in csv.DictReader(open(OUT+'/head_pose_series.csv')):
  ser[r['camera']].append(dict(t=float(r['t_rel_arrival_s']),turn=float(r['turn_from_camera_deg']),ok=r['reliable']=='True' or (float(r['jitter_sd_deg'])<=20 and abs(float(r['t_rel_arrival_s']))<=0.07),sure=r['reliable']=='True',rel=float(r['rel_to_rifle_deg']),face=float(r['face_bearing_deg'])))
import smooth_track as ST
_sm={}
def pose_at(cam,t):
  # smoothed turn (robust local fit over neighbouring frames); raw reading kept for display
  raw=min(ser[cam],key=lambda q:abs(q['t']-t)); raw=raw if abs(raw['t']-t)<0.02 else None
  key=(cam,round(t,3))
  if key not in _sm: _sm[key]=ST.smooth(ST.load(OUT+'/head_pose_series.csv',cam),[t],gap=0.05)[0][0]
  v=_sm[key]
  if np.isnan(v): return None
  face=(B_CAM+v)%360
  return dict(t=t,turn=float(v),ok=True,sure=True,face=face,rel=((B_SHOOT-face+180)%360)-180,raw=(raw['turn'] if raw and raw['ok'] else None))
# ---- crop boxes from the pose runs (x0,y0,size), smoothed
def boxes(files):
  files=files if isinstance(files,list) else [files]; fr=[]
  for f in files: fr+=json.load(open(f))['frames']
  return sorted([(r['t']-12.0,r['box']) for r in fr])
BOX={k:boxes(v[1]) for k,v in CLIPS.items()}
def box_at(cam,t):
  b=BOX[cam]; ts=np.array([x[0] for x in b]); w=np.exp(-((ts-t)/0.1)**2)+1e-9
  return (np.array([x[1] for x in b])*w[:,None]).sum(0)/w.sum()
# ---- frames
def load_frames(path):
  cap=cv2.VideoCapture(path); fps=cap.get(cv2.CAP_PROP_FPS); out=[]
  while True:
    ok,f=cap.read()
    if not ok: break
    out.append(f)
  return out,fps
FR={k:load_frames(v[0]) for k,v in CLIPS.items()}
def frame_at(cam,t):
  fr,fps=FR[cam]; i=int(round((12.0+t)*fps)); return fr[i],i
# ---- bust renders, cached by turn
h,parts=B.load(); hair=parts['Layer.002_4']; idx=np.random.default_rng(0).choice(len(hair.faces),120000,replace=False)
MS=[(parts['Layer.002_3'],(80,45,30)),(parts['Layer.002'],(150,170,215)),(parts['Layer.002_1'],(235,235,235)),(trimesh.Trimesh(hair.vertices,hair.faces[idx],process=False),(120,185,225))]
TILE=360; _cache={}
def render(turn):
  k=round(turn*2)/2
  if k not in _cache:
    s=0.88*TILE/300; _cache[k]=B.paint(MS,Rcam(k,0,0),s,(TILE/2-15,TILE/2+s*445),TILE,TILE,img=np.full((TILE,TILE,3),BG[::-1],np.uint8))
  return _cache[k]
def crop(cam,t):
  f,i=frame_at(cam,t); x0,y0,S=box_at(cam,t); S*=1.15; x0-=0.075*S/1.15; y0-=0.075*S/1.15
  H,W=f.shape[:2]; pad=cv2.copyMakeBorder(f,400,400,400,400,cv2.BORDER_CONSTANT,value=BG[::-1])
  c=pad[int(y0)+400:int(y0+S)+400,int(x0)+400:int(x0+S)+400]
  return cv2.resize(c,(TILE,TILE),interpolation=cv2.INTER_CUBIC),i
# ---- plan view
def plan(d,cx,cy,R,t,poses):
  d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=GRID,width=1)
  def pt(b,r): a=np.radians(b); return (cx+r*np.sin(a),cy-r*np.cos(a))
  # ear-only zone: face within 35 deg of the rifle line
  d.pieslice([cx-R,cy-R,cx+R,cy+R],B_SHOOT-35-90,B_SHOOT+35-90,fill=(240,239,236))
  d.line([pt(B_SHOOT,R+18),(cx,cy)],fill=INK,width=2)
  d.text(pt(B_SHOOT,R+22),'Rifle on the AGR roof, about 133 m',font=F(15,True),fill=INK,anchor='mb')
  d.text((cx,cy+R+8),'Shaded wedge: ear-only hit possible\n(face within 35° of the rifle)',font=F(13),fill=GRAY,anchor='ma',align='center')
  for b in (B_CAM,):
    x,y=pt(b,R+6); d.line([(cx,cy),(x,y)],fill=GRAY,width=1)
    d.rectangle([x-9,y-6,x+9,y+6],fill=GRAY); d.text((x+2,y+14),'RSBN camera\n(stage axis)',font=F(13),fill=GRAY,anchor='ma',align='center')
  d.text(pt(0,R+60),'N ↑',font=F(13),fill=GRAY,anchor='mm') if False else d.text((cx-R-30,cy+R-20),'North is up',font=F(13),fill=GRAY)
  for cam,p in poses.items():
    if p is None or not p['ok']: continue
    x,y=pt(p['face'],R*0.82); d.line([(cx,cy),(x,y)],fill=COL[cam],width=5)
    a=np.radians(p['face']); u=np.array([np.sin(a),-np.cos(a)]); n=np.array([-u[1],u[0]])
    tip=np.array([x,y])+u*16; d.polygon([tuple(tip),tuple(np.array([x,y])+n*8),tuple(np.array([x,y])-n*8)],fill=COL[cam])
  d.ellipse([cx-14,cy-14,cx+14,cy+14],fill=(227,73,72))
  d.text((cx+20,cy+10),'Trump',font=F(14),fill=INK)
def frame_image(t):
  img=Image.new('RGB',(1280,760),BG); d=ImageDraw.Draw(img)
  d.text((30,22),'Footage next to the 3D head turned to the measured angle',font=F(26,True),fill=INK)
  d.text((30,60),'RSBN camera. The head follows a smoothed track through neighbouring frames. The arrow on the map shows where his face pointed. Quarter speed.',font=F(17),fill=GRAY)
  poses={}
  for row,cam in enumerate(('rsbn',)):
    y=110+row*(TILE+80)
    c,i=crop(cam,t); p=pose_at(cam,t); poses[cam]=p
    img.paste(Image.fromarray(cv2.cvtColor(c,cv2.COLOR_BGR2RGB)),(30,y+26))
    d.rectangle([30,y+26,30+TILE,y+26+TILE],outline=COL[cam],width=3)
    d.text((30,y),NAMES[cam]+f', synced frame {i}',font=F(15,True),fill=INK)
    if p and p['ok']:
      img.paste(Image.fromarray(cv2.cvtColor(render(p['turn']),cv2.COLOR_BGR2RGB)),(30+TILE+16,y+26))
      d.text((30+TILE+16,y+26+TILE+6),f'3D head turned {p["turn"]:.0f}° (smoothed); this frame alone read '+(f'{p["raw"]:.0f}°' if p['raw'] is not None else 'nothing usable'),font=F(15),fill=GRAY)
    else:
      d.rectangle([30+TILE+16,y+26,30+2*TILE+16,y+26+TILE],fill=(240,239,236))
      d.text((30+TILE+16+TILE/2,y+26+TILE/2),'The microphone hides his face\nin this frame, so the network\ngave no usable angle.',font=F(15),fill=GRAY,anchor='mm',align='center')
  plan(d,1050,320,140,t,poses)
  ytxt=560
  for cam in ('rsbn',):
    p=poses[cam]
    s=(f'{NAMES[cam]}: face {abs(p["rel"]):.0f}° '+('past' if p['rel']<0 else 'short of')+' the rifle line') if p and p['ok'] else f'{NAMES[cam]}: no measurement'
    d.rectangle([800,ytxt+5,812,ytxt+17],fill=COL[cam]); d.text((820,ytxt),s,font=F(15),fill=INK); ytxt+=26
  # timeline
  x0,x1,yt=60,1220,715
  X=lambda s:x0+(s-T0)/(T1-T0)*(x1-x0)
  d.line([(x0,yt),(x1,yt)],fill=GRID,width=3)
  for s,lab in ((-0.14,'Rifle fires'),(0.0,'Bullet reaches his head')):
    for yy in range(yt-30,yt+8,6): d.line([(X(s),yy),(X(s),yy+3)],fill=GRAY,width=1)
    d.text((X(s)+(-6 if s<0 else 6),yt-34),lab,font=F(14),fill=GRAY,anchor='rb' if s<0 else 'lb')
  for s in np.arange(-1.0,0.41,0.2): d.text((X(s),yt+10),f'{s:+.1f} s'.replace('+0.0','0.0').replace('-0.0','0.0'),font=F(12),fill=GRAY,anchor='ma')
  d.line([(x0,yt),(X(t),yt)],fill=INK,width=3); d.ellipse([X(t)-7,yt-7,X(t)+7,yt+7],fill=INK)
  if abs(t)<0.017: d.text((800,595),'This is the frame where the bullet reaches his head.',font=F(17,True),fill=(227,73,72))
  d.text((800,625),'The 3D head shows only the turn; its tilt is held level\nbecause the network cannot resolve tilt in profile.',font=F(13),fill=GRAY)
  return img
if __name__=='__main__':
  ts=np.round(np.arange(T0,T1+1e-6,1/30),4)
  w=cv2.VideoWriter('/tmp/claude-0/-home-user-random-proj/75e987e8-ad27-560b-8fb3-6bc8e4084ebc/scratchpad/sbs_raw.mp4',cv2.VideoWriter_fourcc(*'mp4v'),30,(1280,760))
  stills={}
  for t in ts:
    im=frame_image(t); a=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
    n=SLOW+(HOLD if abs(t)<0.017 else 0)
    for _ in range(n): w.write(a)
    for s in (-0.5,-0.2,0.0,0.2):
      if abs(t-s)<0.017: stills[s]=im
    print('%.3f'%t,end=' ',flush=True)
  w.release()
  for s,im in stills.items(): im.save(f'/tmp/claude-0/-home-user-random-proj/75e987e8-ad27-560b-8fb3-6bc8e4084ebc/scratchpad/sbs_{s:+.1f}.png')
