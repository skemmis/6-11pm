"""Draws figures/final_turn.png: Trump's head turn relative to the rifle over the Butler speech.

Reads (read-only) the head track the infographic pages use, infographics/02-speech/track_raw.json, which is the
video thread's pose_track.csv with the 3D thread's -1.1 degree camera correction applied. rel = 0 means his face
pointed at the rifle; rel = 90 means his right ear did; negative means he had turned past the rifle.
"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

B = '/mnt/project-files/butler-shooting/'
d = json.load(open(B + 'infographics/02-speech/track_raw.json'))['track']
t = np.array([p['t'] for p in d]); r = np.array([p['rel'] for p in d])
pre = t <= 0.5

plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#e4e3df', 'axes.labelcolor': '#52514e',
                     'xtick.color': '#52514e', 'ytick.color': '#52514e', 'figure.facecolor': '#fcfcfb',
                     'axes.facecolor': '#fcfcfb', 'axes.spines.top': False, 'axes.spines.right': False})
RED, BLUE, GREEN, INK, GRAY, GRID = '#e34948', '#2a78d6', '#1baf7a', '#0b0b0b', '#52514e', '#e4e3df'

fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 7.4), gridspec_kw={'height_ratios': [1, 1.15], 'hspace': 0.55})

def base(ax, x0, x1):
    ax.axhspan(-30, 30, color=BLUE, alpha=0.10, lw=0, zorder=0)
    ax.axhline(0, color=GRAY, lw=0.8, zorder=1)
    ax.set_ylim(-45, 125); ax.set_xlim(x0, x1)
    ax.set_yticks([-30, 0, 30, 60, 90, 120])
    ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.set_ylabel('Face angle from the rifle (degrees)')

# Panel 1: the whole speech, in minutes before the shot
m = t / 60
base(a1, -6.4, 0.15)
early = pre & (t < -50)
a1.scatter(m[early], r[early], s=7, color=RED, alpha=0.45, lw=0, zorder=3)
a1.scatter(m[pre & (t >= -50)], r[pre & (t >= -50)], s=9, color=RED, lw=0, zorder=3)
for x, lab, ha in [(-65 / 60, 'Asks for "that chart"', 'right'), (-51 / 60, 'Chart goes up', 'left'), (0, 'Shot', 'left')]:
    a1.axvline(x, color=GRAY, lw=0.8, ls=(0, (3, 3)), zorder=1)
    a1.text(x + (0.03 if ha == 'left' else -0.03), 127, lab, ha=ha, va='bottom', color=GRAY, fontsize=9)
a1.text(-6.35, 2, 'Facing the rifle', color=GRAY, fontsize=8.5, va='bottom')
a1.text(-6.35, -27, 'Ear-only hit possible (blue band)', color=BLUE, fontsize=8.5, va='bottom')
a1.set_xlabel('Minutes before the first shot')
a1.set_title('For five and a half minutes Trump rarely faced the gunman. Once the chart went up, he barely looked away.',
             loc='left', color=INK, fontsize=12, pad=26)
a1.annotate('Last 51 seconds: face within 35 degrees\nof the rifle 96% of the time, against\n10% for the rest of the speech',
            xy=(-0.75, 0), xytext=(-4.6, -6), color=INK, fontsize=9, va='top',
            arrowprops=dict(arrowstyle='-', color=GRAY, lw=0.8))

# Panel 2: the last 60 seconds
base(a2, -62, 1)
a2.axhspan(-39, -12, color=GREEN, alpha=0.16, lw=0, zorder=0)
a2.text(-61.5, -37, 'Direction of the chart screen', color='#127a55', fontsize=8.5, va='bottom')
a2.text(-61.5, 31, 'Ear-only hit possible', color=BLUE, fontsize=8.5, va='bottom')
w = pre & (t > -62)
seg = np.split(np.where(w)[0], np.where(np.diff(t[w]) > 0.6)[0] + 1)
for g in seg:
    a2.plot(t[g], r[g], color=RED, lw=0.8, alpha=0.35, zorder=2)
a2.scatter(t[w], r[w], s=16, color=RED, edgecolor='#fcfcfb', lw=0.8, zorder=3)
for x, lab, ha in [(-51, 'Chart goes up', 'left'), (-8, '"That chart\'s a couple of months old"', 'right'), (0, 'Shot', 'left')]:
    a2.axvline(x, color=GRAY, lw=0.8, ls=(0, (3, 3)), zorder=1)
    a2.text(x + (0.4 if ha == 'left' else -0.4), 127, lab, ha=ha, va='bottom', color=GRAY, fontsize=9)
a2.annotate('Only readings past the rifle in the\nwhole speech: he looks straight at the screen', xy=(-6.3, -30),
            xytext=(-38, -26), color=INK, fontsize=9, va='center',
            arrowprops=dict(arrowstyle='-', color=GRAY, lw=0.8))
a2.annotate('At the shot: about 10 degrees short\nof the rifle, swinging back to the chart', xy=(0, 12),
            xytext=(-27, 72), color=INK, fontsize=9, va='center',
            arrowprops=dict(arrowstyle='-', color=GRAY, lw=0.8))
a2.set_xlabel('Seconds before the first shot')
a2.set_title('In the last nine seconds he turned past the gunman to read the chart, then swung back',
             loc='left', color=INK, fontsize=12, pad=26)

fig.text(0.0, -0.01, 'Source: the video thread\'s head track from the Right Side Broadcasting Network broadcast (about 5 readings a second; gaps are frames it could not read), '
         'with the 3D thread\'s camera correction. Shares from results/RESULTS.md.\nScreen direction from the Opening scene thread\'s camera solve (scene/camera_solve.json). '
         'Speech words from a machine transcript of the broadcast audio.', color=GRAY, fontsize=8)
fig.savefig(B + 'open-questions/final-turn/figures/final_turn.png', dpi=170, bbox_inches='tight')
