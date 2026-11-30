# Build dash/data.json and copy the 3D thread's exports for the Butler dashboard.
import sys,json,csv,shutil,os,numpy as np
sys.path.insert(0,'scripts'); import smooth_track as ST
A='/mnt/project-files/butler-shooting/assets/dashboard'; V='/mnt/project-files/butler-shooting/video'; O='dash'
os.makedirs(O+'/hitmaps',exist_ok=True)
B_CAM,B_SHOOT=289.1,18.8   # camera solve, 2026-10-14
CRACK_ORIG=501.317            # first crack in the original RSBN file; clip t = 12.000
rel_of=lambda turn:((B_SHOOT-(B_CAM+turn)+180)%360)-180
# ---------- dense track around the shot (30 fps), smoothed
rows=ST.load(V+'/head_pose_series.csv','rsbn')
ts=[r[0] for r in rows]; sm=ST.smooth(rows,ts,gap=0.05)
dense=[]
for (t,turn,sd),(v,_) in zip(rows,sm):
  if np.isnan(v): continue
  dense.append(dict(t=round(t,4),rel=round(rel_of(v),2),raw=round(rel_of(turn),2) if sd<=20 else None,dense=1))
d0,d1=dense[0]['t'],dense[-1]['t']
# ---------- whole-speech track (5 fps) from long_pose.py, cleaned by long_clean.py if present
speech=json.load(open('long/speech_clean.json')) if os.path.exists('long/speech_clean.json') else {'points':[],'caption':'','boxes':[]}
# The 12 seconds before the dense shot-1 window come from the 30 fps run (clip_clean.py), with a 5-frame running median inside
# each unbroken run of frames; the 5 fps speech points fill in only if that run is missing.
if os.path.exists('long/clip_clean.json'):
  cp=[q for q in json.load(open('long/clip_clean.json'))['points'] if q['t']<d0-0.02]
  runs=[];cur=[]
  for q in cp:
    if cur and (q['t']-cur[-1]['t']>0.05 or abs(q['rel']-cur[-1]['rel'])>30): runs.append(cur); cur=[]
    cur.append(q)
  if cur: runs.append(cur)
  far=[]
  for r in runs:
    if len(r)<3: continue   # a run of one or two frames is an isolated misreading, not a head position
    v=[q['rel'] for q in r]
    for i,q in enumerate(r): far.append(dict(t=q['t'],rel=round(float(np.median(v[max(0,i-2):i+3])),1),raw=q['rel']))
else:
  far=[dict(t=p['t'],rel=p['rel'],raw=None) for p in speech['points'] if -12.5<=p['t']<d0-0.1]
track=sorted(far+dense,key=lambda p:p['t'])
# ---------- crop boxes for the close-up (video is 1280x720; boxes come in 1920x1080)
k=1280/1920; boxes=[]
for f in ['pose/rsbn_r360_early.json','pose/rsbn_r360.json','pose/rsbn_r360_late.json']:
  for r in json.load(open(f))['frames']:
    x0,y0,S=r['box']; boxes.append(dict(t=round(r['t']-12.0,3),x0=round(x0*k,1),y0=round(y0*k,1),s=round(S*k,1)))
for b in speech.get('boxes',[]):
  if -12.5<=b['t']<d0-0.05: boxes.append(dict(t=b['t'],x0=round(b['x0']*k,1),y0=round(b['y0']*k,1),s=round(b['s']*k,1)))
boxes.sort(key=lambda b:b['t'])
# ---------- shots (podium-mic onsets on this clip; cracks of shots 1-3, then the rapid volley)
shots=[dict(n=1,t=0.0,label='Shot 1'),dict(n=2,t=0.857,label='2'),dict(n=3,t=1.537,label='3'),dict(n=4,t=4.32,label='4–8')]
s1=json.load(open(V+'/head_pose_shot1.json'))['summary']
top=json.load(open(A+'/top_down_view.json'))
lay=top['layers']['opaque_anatomy']
col={}
for kk,v in lay.items():
  for name in kk.split('+'): col[name]=v
col['skin_plain']=top['layers']['translucent_skin']['colour']
hm=json.load(open(A+'/hitmaps/index.json'))
for m in hm['maps']:
  for key in ('overlay','codes'): shutil.copy(f"{A}/hitmaps/{m[key]}",f"{O}/hitmaps/{m[key]}")
hm['centre_below_skull_mm']=25.0; hm['half_width_mm']=hm['maps'][0]['half_width_mm']
for f in ('head_model.glb','hair.glb'): shutil.copy(f'{A}/{f}',f'{O}/{f}')
USE_3D_LUCK=False   # off until the 3D thread reruns speech_luck on the camera-solve track (2026-10-14)
def luck_text(base):
  # Headline follows the 3D thread's definitions (results/speech_luck.json): share of the speech at least as lucky as shot 1.
  f='/mnt/project-files/butler-shooting/results/speech_luck.json'
  if not os.path.exists(f) or not USE_3D_LUCK: return base
  L=json.load(open(f)); w,v=L['pitch_averaged'],L['video_only_pitch_averaged']
  pc=lambda x:f"{x*100:.0f}%"
  zs=speech.get('summary',{}).get('frac_time_in_right_ear_zone')
  return (f"Over the 6.3 minutes of speech before the shot, his head was turned at least as luckily as at shot 1 only <b>{pc(w['grazed_pct_frames_higher']['mean'])}</b> of the time "
    f"(90% range {pc(w['grazed_pct_frames_higher']['p05'])} to {pc(w['grazed_pct_frames_higher']['p95'])}) when the wound is used to pin the camera bearing, "
    f"and <b>{pc(v['grazed_pct_frames_higher']['mean'])}</b> (90% range {pc(v['grazed_pct_frames_higher']['p05'])} to {pc(v['grazed_pct_frames_higher']['p95'])}) when the video is used alone. "
    f"With the wound, his turn at shot 1 made a graze {w['grazed_lift']['mean']:.1f} times as likely as his average turn ({w['grazed_shot']['mean']*100:.2f}% against {w['grazed_avg']['mean']*100:.2f}%) "
    f"and an ear-only hit about {w['ear_lift']['mean']:.0f} times as likely; with the video alone, a graze was {v['grazed_lift']['mean']:.1f} times as likely. "
    + (f"A looser measure: his face sat somewhere inside the ear-only zone {pc(zs)} of the time, a figure that also counts angles less favourable than shot 1. " if zs else "")
    + "The camera's compass bearing is uncertain by about 14&deg;, and that one error shifts every frame together. The wound pins it about "
    f"{w['offset_posterior_mean']:.0f}&deg; toward the rifle, but the wound is the outcome whose luck is being measured, so both values are shown. "
    "The dots are the video angle as measured, without that correction. Figures from the 3D thread's results/speech_luck.json.")
data=dict(
  clip=dict(src='rsbn.mp4',fps=30,t_arrival=12.0,duration=22.0,shots=shots,crack_in_original_s=CRACK_ORIG),
  track=track,boxes=boxes,
  shot1=dict(rel_p5=round(s1['rel_deg_5_50_95'][0],1),rel_p50=round(s1['rel_deg_5_50_95'][1],1),rel_p95=round(s1['rel_deg_5_50_95'][2],1)),
  outcomes=json.load(open(A+'/outcomes_by_turn.json')),
  hitmaps=hm,dispersion=json.load(open(A+'/dispersion.json')),
  model=dict(pivot_mm=[0,-30,-15],colours=col,fire_dir_torso=top['bullet']['path_torso_frame_mm']['direction'],
             recorded_path=dict(start=top['bullet']['path_torso_frame_mm']['start'],end=top['bullet']['path_torso_frame_mm']['end'])),
  summary3d=json.load(open(A+'/charts/summary.json')),
  speech=dict(points=speech['points'],caption=luck_text(speech['caption'])))
json.dump(data,open(O+'/data.json','w'),separators=(',',':'))
print('track',len(track),'boxes',len(boxes),'speech',len(speech['points']),'bytes',os.path.getsize(O+'/data.json'))
