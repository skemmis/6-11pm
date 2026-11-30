# Clean the 30 fps head-turn run over the 12 seconds before shot 1 (long_pose.py output) with the same rules as long_clean.py:
# detected face over the podium sign, crops agreeing within 12 degrees, his red cap over the face, and the cap-side test for
# front-back flips (when he looks back toward the chart, the network reads the back of his head as a face turned the other way).
import csv,json,subprocess,numpy as np,cv2
CR=501.317; B_CAM,B_SHOOT=289.1,18.8; W,H=1920,1080   # bearings from the camera solve, 2026-10-14
wrap=lambda x:((x+180)%360)-180
rows=list(csv.DictReader(open('long/clip_30fps.csv')))
t0=float(rows[0]['t_video_s'])
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-i','ia/rsbn_main_vDxod.webm','-t',str(float(rows[-1]['t_video_s'])-t0+0.05),'-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
def cap(fr,a):
  x0,y0,x1,y1=[float(a[c]) for c in ('face_x0','face_y0','face_x1','face_y1')]; fw=x1-x0; cx=(x0+x1)/2
  X0,X1=int(max(0,cx-1.6*fw)),int(min(W,cx+1.6*fw)); Y0,Y1=int(max(0,y0-1.4*fw)),int(max(1,y0+0.3*fw))
  c=cv2.cvtColor(fr[Y0:Y1,X0:X1],cv2.COLOR_BGR2HSV)
  m=(((c[:,:,0]<8)|(c[:,:,0]>172))&(c[:,:,1]>130)&(c[:,:,2]>90)).astype(np.uint8)
  n,lab,st,_=cv2.connectedComponentsWithStats(m)
  if n<2: return None
  i=1+np.argmax(st[1:,4]); xs=np.where(lab==i)[1]
  return (xs.min()+X0-cx)/fw,(xs.max()+X0-cx)/fw,st[i,4]/fw**2
out=[];stats=dict(frames=len(rows),no_face=0,unsure=0,off_sign=0,no_cap=0,flipped=0)
for a in rows:
  raw=p.stdout.read(W*H*3)
  if len(raw)<W*H*3: break
  t=float(a['t_video_s'])-CR
  if not a['turn_deg'] or a['box_source']!='detected': stats['no_face']+=1; continue
  if float(a['turn_sd_deg'])>12: stats['unsure']+=1; continue
  sx,sw=float(a['sign_x']),float(a['sign_w']); fx=(float(a['face_x0'])+float(a['face_x1']))/2
  if abs(fx-(sx+sw/2))>0.4*sw: stats['off_sign']+=1; continue
  c=cap(np.frombuffer(raw,np.uint8).reshape(H,W,3),a)
  if c is None or c[0]>0.4 or c[1]<-0.4 or c[2]<0.25: stats['no_cap']+=1; continue
  turn=float(a['turn_deg']); asym=c[0]+c[1]; fl=0
  if turn<-45 and asym>0.15: turn=wrap(turn+180); fl=1; stats['flipped']+=1   # mirror rule removed, see long_clean.py
  out.append(dict(t=round(t,3),rel=round(wrap(B_SHOOT-(B_CAM+turn)),1),flip=fl))
stats['kept']=len(out); print(stats)
json.dump(dict(stats=stats,points=out),open('long/clip_clean.json','w'))
