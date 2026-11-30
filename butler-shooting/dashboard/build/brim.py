# For each measured frame of the speech run, find which way his cap points in the image:
# the red cap's centroid relative to the face-box centre, in face widths (negative = cap mass to image-left).
import csv,subprocess,numpy as np,cv2,json
rows={round(float(a['t_video_s']),1):a for a in csv.DictReader(open('long/speech_5fps.csv')) if a['turn_deg']}
W,H=1920,1080; t0,t1,fps=100,502,5
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-i','ia/rsbn_main_vDxod.webm','-t',str(t1-t0),'-vf',f'fps={fps}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
out={}; k=0
while True:
  raw=p.stdout.read(W*H*3)
  if len(raw)<W*H*3: break
  t=round(t0+k/fps,1); k+=1; a=rows.get(t)
  if not a: continue
  fr=np.frombuffer(raw,np.uint8).reshape(H,W,3)
  x0,y0,x1,y1=[float(a[c]) for c in ('face_x0','face_y0','face_x1','face_y1')]; fw=x1-x0; cx=(x0+x1)/2
  X0,X1=int(max(0,cx-1.6*fw)),int(min(W,cx+1.6*fw)); Y0,Y1=int(max(0,y0-1.4*fw)),int(max(1,y0+0.3*fw))
  c=cv2.cvtColor(fr[Y0:Y1,X0:X1],cv2.COLOR_BGR2HSV)
  m=(((c[:,:,0]<8)|(c[:,:,0]>172))&(c[:,:,1]>130)&(c[:,:,2]>90))
  # keep the largest red blob (his cap), not red signs or other caps
  n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8))
  if n<2: continue
  i=1+np.argmax(st[1:,4]); ys,xs=np.where(lab==i)
  out[t]=dict(dx=float((xs.mean()+X0-cx)/fw),xmin=float((xs.min()+X0-cx)/fw),xmax=float((xs.max()+X0-cx)/fw),area=float(st[i,4]/fw**2))
json.dump(out,open('long/brim.json','w'))
print(len(out))
