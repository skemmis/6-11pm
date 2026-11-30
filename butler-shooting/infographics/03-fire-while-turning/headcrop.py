# Cuts the corner video: the camera's 1080p broadcast cropped to Trump's head, following headbox.json.
# Usage: python3 headcrop.py rsbn1080.webm   (the Internet Archive item youtube-vDxodBcJNgQ, file vDxodBcJNgQ.webm)
# Writes head.mp4 and head.webm, 400x400, 30 fps, on the same clock as speech.mp4 (which starts 119.3 s into the broadcast).
# Publishes as ~15 MB each (Artifact files must stay under 16 MB).
import json, subprocess, sys, numpy as np, cv2
SRC, START, DUR, OUT, FPS = sys.argv[1], 119.3, 388.0, 400, 30
HB = json.load(open('headbox.json')); box = np.array([b[:3] for b in HB['box']], float) * 3  # speech.mp4 px -> 1080p px
n = int(DUR * FPS)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(START), '-i', SRC, '-t', str(DUR), '-an', '-r', str(FPS),
                        '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OUT}x{OUT}', '-r', str(FPS), '-i', '-',
                        '-ss', str(START), '-t', str(DUR), '-i', SRC, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'libx264', '-crf', '29', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                        '-c:a', 'aac', '-b:a', '80k', 'head.mp4'], stdin=subprocess.PIPE)
for i in range(n):
    raw = dec.stdout.read(1920 * 1080 * 3)
    if len(raw) < 1920 * 1080 * 3: break
    img = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)
    f = min(len(box) - 1.001, i / FPS * HB['fps']); j = int(f); q = f - j
    x, y, s = box[j] + (box[j + 1] - box[j]) * q
    k = OUT / s
    M = np.float32([[k, 0, -x * k], [0, k, -y * k]])
    enc.stdin.write(cv2.warpAffine(img, M, (OUT, OUT), flags=cv2.INTER_AREA, borderValue=(0, 0, 0)).tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'head.mp4', '-c:v', 'libvpx-vp9', '-crf', '40', '-b:v', '0', '-row-mt', '1',
                '-c:a', 'libopus', '-b:a', '80k', 'head.webm'], check=True)
