# Run the flag-patch measurement over every kept frame of the speech (5 fps) and of the last 12 s (30 fps).
import sys,csv,json,subprocess,numpy as np
sys.path.insert(0,'scripts'); import flagpatch as F
W,H=1920,1080; CR=501.317
def run(csvf,t0,t1,fps):
  rows={round(float(a['t_video_s']),3):a for a in csv.DictReader(open(csvf)) if a['box_source']=='detected'}
  keys=np.array(sorted(rows))
  p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-i','ia/rsbn_main_vDxod.webm','-t',str(t1-t0),'-vf',f'fps={fps}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
  out={}; k=0
  while True:
    raw=p.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    t=t0+k/fps; k+=1
    j=np.argmin(abs(keys-t))
    if abs(keys[j]-t)>0.02: continue
    a=rows[keys[j]]; fr=np.frombuffer(raw,np.uint8).reshape(H,W,3)
    r=F.patch(fr,[float(a[c]) for c in ('face_x0','face_y0','face_x1','face_y1')])
    if r: out[round(t-CR,2)]=dict(angle=round(float(r['angle']),2),aspect=round(float(r['aspect']),2),area=round(float(r['area']),3))
  return out
s=run('long/speech_5fps.csv',float(sys.argv[1]),float(sys.argv[2]),5)
json.dump(s,open(sys.argv[3],'w')); print(len(s))
