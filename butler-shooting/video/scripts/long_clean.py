# Clean the whole-speech head-turn run (long_pose.py output) and summarise how often his face sat in the ear-only zone.
# Rules, in order:
#  1. Keep frames where the podium sign was found, a face was detected (not held), and the nine-crop spread is under 12 degrees.
#  2. Keep only faces centred over the podium sign (Trump stands behind it); this drops most crowd faces after camera cuts.
#  3. Front-back flips: near and beyond profile, his cap makes the network read the head as if seen from the other side
#     (true +113 read as -67). See the cap-asymmetry test below.
#  4. Drop isolated readings more than 45 degrees from both neighbours.
import csv,json,sys,numpy as np
CRACK=501.317; B_CAM,B_SHOOT=289.1,18.8   # camera solve, 2026-10-14
OUT=sys.argv[1] if len(sys.argv)>1 else 'long/speech_clean.json'
rows=list(csv.DictReader(open('long/speech_5fps.csv')))
pts=[]
for a in rows:
  if not a['turn_deg'] or a['box_source']!='detected' or float(a['turn_sd_deg'])>12: continue
  sx,sw=float(a['sign_x']),float(a['sign_w']); fx=(float(a['face_x0'])+float(a['face_x1']))/2
  if abs(fx-(sx+sw/2))>0.4*sw: continue
  pts.append(dict(t=float(a['t_video_s']),turn=float(a['turn_deg']),fw=float(a['face_x1'])-float(a['face_x0']),
                  cx=fx,cy=(float(a['face_y0'])+float(a['face_y1']))/2))
wrap=lambda x:((x+180)%360)-180
# Front-back flips are found from the cap, not from continuity. Over the whole run, frames the network reads as turned to his
# right (face toward image-left, turn +50..+90) have the red cap spread to the right of the face box (asymmetry about +0.4 face
# widths), and frames read as turned to his left (-50..-20) have it to the left (about -0.55). A reading beyond 30 degrees
# whose cap asymmetry has the opposite sign is taken as flipped and turned by 180 degrees. Only readings beyond -45 or +60
# are tested, because near-frontal views give a symmetric cap and a noisy asymmetry.
brim=json.load(open('long/brim.json'))
flipped=0; nocap=0
# Crowd faces: after some camera cuts the detector locks onto a spectator over the sign. His red cap must sit over the face box
# (a by-eye check of 48 random frames found 2 such crowd faces; this rule removes them).
def capok(p):
  bb=brim.get(str(round(p['t'],1)))
  return bool(bb) and bb['xmin']<=0.4 and bb['xmax']>=-0.4 and bb['area']>=0.25
nocap=sum(1 for p in pts if not capok(p)); pts=[p for p in pts if capok(p)]
for p in pts:
  bb=brim.get(str(round(p['t'],1)))
  asym=bb['xmin']+bb['xmax']
  if p['turn']<-45 and asym>0.15:   # the mirror rule (turn>60, cap to the left) was removed 2026-10-13: red signs behind him fooled it
    p['turn']=wrap(p['turn']+180); p['flipped']=1; flipped+=1
keep=[]
for i,p in enumerate(pts):
  nb=[q['turn'] for q in pts[max(0,i-1):i+2] if q is not p and abs(q['t']-p['t'])<0.5]
  if nb and all(abs(wrap(p['turn']-q))>45 for q in nb): continue
  keep.append(p)
for p in keep: p['rel']=wrap(B_SHOOT-(B_CAM+p['turn'])); p['t_rel']=p['t']-CRACK
# ear-only chance by angle (right ear, level head) from the 3D thread's table
O=json.load(open('/mnt/project-files/butler-shooting/assets/dashboard/outcomes_by_turn.json'))
R=sorted([r for r in O['rows'] if r['pitch_deg']==0 and r['roll_deg']==0],key=lambda r:r['rel_deg'])
xs=np.array([r['rel_deg'] for r in R]); er=np.array([r['codes']['ear_only_right'] for r in R]); eg=np.array([r['buckets']['grazed'] for r in R])
rel=np.array([p['rel'] for p in keep]); t=np.array([p['t_rel'] for p in keep])
pe=np.interp(rel,xs,er); pg=np.interp(rel,xs,eg)
zone=O['ear_only_right_possible_rel_deg'][0]
inzone=(rel>=zone[0])&(rel<=zone[1])
s1=json.load(open('/mnt/project-files/butler-shooting/video/head_pose_shot1.json'))['summary']['rel_deg_5_50_95'][1]
p_at_shot=float(np.interp(s1,xs,er)); g_at_shot=float(np.interp(s1,xs,eg))
summ=dict(frames_measured=len(keep),frames_flipped=flipped,frames_dropped_no_cap=nocap,frames_total=len(rows),span_s=[float(t.min()),float(t.max())],
  frac_time_in_right_ear_zone=float(inzone.mean()),
  mean_ear_only_right_over_speech=float(pe.mean()),ear_only_right_at_shot=p_at_shot,
  mean_grazed_over_speech=float(pg.mean()),grazed_at_shot=g_at_shot,
  ratio_shot_vs_speech_average=p_at_shot/float(pe.mean()) if pe.mean()>0 else None,
  percentile_of_shot_angle_ear_chance=float((pe<p_at_shot).mean()),
  frac_time_with_higher_ear_chance_than_shot=float((pe>p_at_shot).mean()),
  rel_quantiles_5_25_50_75_95=[float(x) for x in np.percentile(rel,[5,25,50,75,95])])
# crop boxes for the dashboard close-up, in 1920x1080 pixels (same crop rule as long_pose.py)
boxes=[dict(t=round(p['t_rel'],2),x0=round(p['cx']-1.5*p['fw'],1),y0=round(p['cy']-0.45*p['fw']-1.5*p['fw'],1),s=round(3.0*p['fw'],1)) for p in keep]
cap=(f"His face's angle from the rifle over the {(t.max()-t.min())/60:.1f} minutes before the shot, five frames a second ({len(keep):,} readable frames). "
     f"He faced the ear-only zone <b>{inzone.mean()*100:.0f}%</b> of the time. At the shot-1 angle, a head-aimed shot grazes only his right ear <b>{p_at_shot*100:.2f}%</b> of the time, "
     f"against <b>{pe.mean()*100:.2f}%</b> averaged over the speech; only {int((pe>p_at_shot).sum())} of {len(pe):,} frames did better. Any graze: {g_at_shot*100:.2f}% at the shot, {pg.mean()*100:.2f}% on average. "
     f"Where the camera stood is uncertain by about 9&deg;, which shifts every frame together.")
json.dump(dict(summary=summ,points=[dict(t=round(p['t_rel'],2),rel=round(p['rel'],1)) for p in keep],boxes=boxes,caption=cap),open(OUT,'w'))
print(json.dumps(summ,indent=1))

# time series for the 3D thread
with open('/mnt/project-files/butler-shooting/video/pose_track.csv','w',newline='') as f:
  w=csv.writer(f); w.writerow(['t_s','rel_deg','rel_sd_deg','pitch_deg','source'])
  for p in keep: w.writerow([round(p['t_rel'],2),round(p['rel'],1),12.2,'',('rsbn_5fps_flipfixed' if p.get('flipped') else 'rsbn_5fps')])
