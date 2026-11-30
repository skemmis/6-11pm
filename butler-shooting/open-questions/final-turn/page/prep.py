"""Builds data.json for the "Chart minute" scrolling page.

Reads (read-only):
- infographics/02-speech/track_raw.json: the video thread's head track with the 3D thread's camera correction
  (the raw readings, about 5 a second).
- infographics/03-fire-while-turning/data.json: the same track smoothed for display (robust local-linear fit,
  sigma 0.3 s, no bridging of gaps over 0.6 s), with each point's ear-only chance from the 3D thread's curve.
- results/speech_luck.json: the quoted "final_turn" figures and the headline figures.
Every number the page prints comes from these files. The page opens on the whole speech and closes in on the last minute (Sam, 2026-10-15 22:34),
superseding the earlier rule that only The Margin carries a whole-speech timeline.
"""
import json
from pathlib import Path

B = Path('/mnt/project-files/butler-shooting')
raw = json.loads((B / 'infographics/02-speech/track_raw.json').read_text())['track']
p3 = json.loads((B / 'infographics/03-fire-while-turning/data.json').read_text())
q = json.loads((B / 'results/speech_luck.json').read_text())['quoted']
import re
# "about 1 in 135" for an ear-only hit at his turn is quoted in RESULTS.md, not in speech_luck.json
m = re.search(r'\| Hits only the ear \| [^|]+\| (\d+\.\d+%) \(about (1 in \d+)\) \|', (B / 'results/RESULTS.md').read_text())
assert m.group(1) == q['wound_corrected']['ear_only_at_shot'], 'RESULTS.md and speech_luck.json disagree on the ear-only chance at his turn'
data = {
    'raw': [[round(p['t'], 2), round(p['rel'], 1)] for p in raw if p['t'] <= 0.6],
    'smooth': [[round(p['t'], 1), round(p['rel'], 1), round(p['ear'] * 100, 3)] for p in p3['track'] if p['t'] <= 0.6],
    'q': q['final_turn'],
    'headline': q['wound_corrected']['ear_only_speech_average_one_in'],
    'ear_at_shot': q['wound_corrected']['ear_only_at_shot'],
    'ear_at_shot_one_in': m.group(2),
}
(Path(__file__).parent / 'data.json').write_text(json.dumps(data, separators=(',', ':')))
print(len(data['raw']), len(data['smooth']), data['q'])
