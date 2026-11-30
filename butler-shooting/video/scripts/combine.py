# Combine per-frame head turn (relative to each camera) with site geometry into the angle between Trump's face and the rifle.
import sys; sys.path.insert(0,"scripts")
import json,numpy as np,csv
CLIP_T_ARRIVAL=12.0      # bullet passes the head at clip time 12.000 s in every synced clip (crack on the podium mic)
FLIGHT=0.14              # time of flight from the muzzle, ~135 m at ~2,800 ft/s
def series(files):
  fr=[]
  for f in files: fr+=json.load(open(f))['frames']
  fr=sorted({round(r['t'],3):r for r in fr}.values(),key=lambda r:r['t']); out=[]
  for r in fr:
    R=np.array(r['R']); v=R[:,:,2]
    turn=np.degrees(np.arctan2(v[:,0],v[:,2])); elev=np.degrees(np.arcsin(np.clip(v[:,1],-1,1)))
    out.append(dict(t=r['t']-CLIP_T_ARRIVAL,turn=float(np.median(turn)),turn_sd=float(turn.std()),elev=float(np.median(elev))))
  return out
cams={'pool':series(['pose/abc_r360.json']),'rsbn':series(['pose/rsbn_r360_early.json','pose/rsbn_r360.json','pose/rsbn_r360_late.json'])}
# --- geometry (bearings in degrees clockwise from true north), see geometry notes ---
B_CAM,SD_CAM=289.1,9.0      # bearing from Trump to the RSBN camera: the Opening scene thread's camera solve (scene/camera_solve.json, 2026-10-14); sd = where on the 9 m riser it stood
B_SHOOT,SD_SHOOT=18.8,2.5   # bearing from his head to Crooks's firing point, from the same solve (lidar roof ridge, 139 m)
SD_MODEL_SHARED,SD_MODEL_IND=5.0,6.0   # 6DRepNet360 error near profile: a bias shared by both cameras plus independent error per camera
UNREL=12.0                  # frames whose crop-jitter spread exceeds this are treated as unreliable (microphone or motion)
def at_arrival(s,win=0.07):
  pts=[p for p in s if abs(p['t'])<=win+1e-6 and p['turn_sd']<=20]
  w=np.array([1/max(p['turn_sd'],3)**2 for p in pts]); x=np.array([p['turn'] for p in pts]); e=np.array([p['elev'] for p in pts])
  return float((w*x).sum()/w.sum()), float(np.sqrt(1/w.sum())), float((w*e).sum()/w.sum()), [round(p['t'],3) for p in pts]
res={}
for k,s in cams.items(): res[k]=at_arrival(s)
# Decision (Sam, 2026-10-13): use the RSBN camera only. The pool camera is lower resolution and the microphone hides his face
# in most frames near the shot, which produced wrong-way readings. The pool readings stay in the CSV for reference.
import smooth_track as ST
rows_r=[(p['t'],p['turn'],p['turn_sd']) for p in cams['rsbn']]
sm=ST.smooth(rows_r,[0.0],gap=0.05)[0]          # smoothed turn at the arrival frame and its standard error
res['rsbn_smoothed']=(float(sm[0]),float(sm[1]),res['rsbn'][2],res['rsbn'][3])
rng=np.random.default_rng(1); N=200000
shared=rng.normal(0,SD_MODEL_SHARED,N)
turn=res['rsbn_smoothed'][0]+shared+rng.normal(0,np.hypot(SD_MODEL_IND,res['rsbn_smoothed'][1]),N)
cam=B_CAM+rng.normal(0,SD_CAM,N)
face=cam+turn
shoot=B_SHOOT+rng.normal(0,SD_SHOOT,N)
rel=((shoot-face+180)%360)-180
q=lambda a:[float(np.percentile(a,p)) for p in (5,50,95)]
summary=dict(
  cameras_used=['rsbn'], turn_from_rsbn_camera_deg=res['rsbn_smoothed'][:2], turn_from_rsbn_raw_window_deg=res['rsbn'][:2], turn_from_pool_camera_deg_not_used=res['pool'][:2],
  frames_used={k:res[k][3] for k in res},
  elevation_deg_model_rsbn=res['rsbn'][2],
  face_bearing_deg_5_50_95=[x%360 for x in q(face)],
  rel_deg_mean_sd=[float(rel.mean()),float(rel.std())], rel_deg_5_50_95=q(rel),
  p_abs_rel_lt_35=float((np.abs(rel)<35).mean()),
  geometry=dict(camera_bearing=[B_CAM,SD_CAM],shooter_bearing=[B_SHOOT,SD_SHOOT],model_sd_shared=SD_MODEL_SHARED,model_sd_independent=SD_MODEL_IND),
  convention="rel = bearing to the rifle minus bearing the face points. 0 = face pointed straight at the rifle; positive = rifle to his right of where he faced (rel=90 puts the right ear toward the rifle). Same sign as rel in the 3D thread's sim3d.py.")
print(json.dumps(summary,indent=1))
json.dump([round(float(x),1) for x in rel[:2000]],open('pose/rel_samples.json','w'))
# time series of rel using the nominal geometry (for the chart and the side-by-side)
rows=[]
for k,s in cams.items():
  for p in s:
    face_b=B_CAM+p['turn']; r=((B_SHOOT-face_b+180)%360)-180
    rows.append(dict(camera=k,t_rel_arrival_s=round(p['t'],4),turn_from_camera_deg=round(p['turn'],2),jitter_sd_deg=round(p['turn_sd'],2),
      elev_deg=round(p['elev'],1),face_bearing_deg=round(face_b%360,1),rel_to_rifle_deg=round(r,1),reliable=p['turn_sd']<=UNREL,used=(k=='rsbn')))
json.dump(dict(summary=summary,frames=rows),open('/mnt/project-files/butler-shooting/video/head_pose_shot1.json','w'),indent=1)
with open('/mnt/project-files/butler-shooting/video/head_pose_series.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
