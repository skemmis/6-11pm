import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.edgecolor':'#e4e3df','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e',
  'figure.facecolor':'#fcfcfb','axes.facecolor':'#fcfcfb','axes.spines.top':False,'axes.spines.right':False})
D=json.load(open('/mnt/project-files/butler-shooting/video/head_pose_shot1.json')); S=D['summary']
fig,ax=plt.subplots(figsize=(9,5.2))
ax.axhspan(-35,35,color='#e4e3df',alpha=0.45,lw=0)
ax.text(-0.98,31,'Ear-only hit possible (3D model: face within about 35° of the rifle)',color='#52514e',fontsize=8.5,va='top')
ax.axhline(0,color='#52514e',lw=0.8,ls=(0,(4,3)))
ax.text(0.12,1.5,'Face pointed straight at the rifle',color='#52514e',fontsize=8.5,va='bottom')
cols={'pool':'#2a78d6','rsbn':'#eb6834'}; names={'pool':'Pool camera (ABC, C-SPAN)','rsbn':'RSBN camera'}
for k in ('rsbn',):
  fr=[r for r in D['frames'] if r['camera']==k and -1.0<=r['t_rel_arrival_s']<=0.45]
  t=np.array([r['t_rel_arrival_s'] for r in fr]); y=np.array([r['rel_to_rifle_deg'] for r in fr]); ok=np.array([r['reliable'] for r in fr])
  yy=np.where(ok,y,np.nan)
  ax.plot(t,yy,color=cols[k],lw=2,solid_capstyle='round')
  ax.plot(t[ok],y[ok],'o',color=cols[k],ms=3.2,mec='#fcfcfb',mew=0.8)
  if k=='rsbn':
    last=np.where(ok)[0][-1]; ax.text(t[last]+0.015,y[last],names[k],color='#0b0b0b',fontsize=9,va='center')
  else:
    ax.text(-0.97,-6,names[k],color='#0b0b0b',fontsize=9,va='center')
for x,lab,ha in ((-0.14,'Rifle fires','right'),(0.0,'Bullet reaches his head','left')):
  ax.axvline(x,color='#52514e',lw=0.8,ls=(0,(4,3)))
  ax.text(x+(0.01 if ha=='left' else -0.01),ax.get_ylim()[1] if False else 58,lab,color='#52514e',fontsize=9,ha=ha,va='bottom')
m,sd=S['rel_deg_mean_sd']; lo,med,hi=S['rel_deg_5_50_95']
ax.errorbar([0.0],[med],yerr=[[med-lo],[hi-med]],fmt='D',color='#0b0b0b',ms=6,capsize=4,lw=1.2,zorder=5)
ax.annotate('Estimate when the bullet arrived: %+.0f° (90%% range %+.0f° to %+.0f°)'%(med,lo,hi),xy=(0.0,med),xytext=(0.06,-48),fontsize=9,color='#0b0b0b',
  arrowprops=dict(arrowstyle='-',color='#8a8985',lw=0.8))
ax.set_xlim(-1.0,0.6); ax.set_ylim(-60,60)
ax.set_xlabel('Seconds relative to the moment the bullet reached his head')
ax.set_ylabel('Angle between his face and the rifle (degrees)\nnegative = turned past the rifle; positive = short of it')
ax.grid(axis='y',color='#e4e3df',lw=0.6); ax.set_axisbelow(True)
fig.suptitle('Trump was facing almost straight at the rifle when the first bullet arrived',x=0.06,ha='left',fontsize=13,color='#0b0b0b',y=0.98)
ax.set_title('He turned about 25° further toward the chart just before the shot, then held roughly still while the bullet flew',loc='left',fontsize=10,color='#52514e',pad=22)
fig.text(0.06,0.01,'Head pose: 6DRepNet360 on every video frame, median of 9 jittered crops; RSBN camera only. \nGeometry: USSS site diagram on Esri imagery. Sync: the bullet\'s crack on the podium microphone, 0.22 s before the muzzle report. \nFootage: RSBN broadcast (Internet Archive copy). Shaded band from the project 3D head model.',fontsize=7.5,color='#52514e')
fig.subplots_adjust(left=0.13,right=0.8,top=0.84,bottom=0.2)
fig.savefig('/mnt/project-files/butler-shooting/video/head_pose_vs_time.png',dpi=160)
