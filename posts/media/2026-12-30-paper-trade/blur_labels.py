# Blur DRT One indicator labels (Target / Entry / SL boxes, STOP tag) frame by frame on the cut reel.
# Color-matched connected components with box-shaped size limits; chart area only (x < 905).
# Boxes are held for +-4 frames to avoid flicker. usage: blur_labels.py IN.mp4 OUT.mp4 [debug_dir]
import sys, subprocess, numpy as np
from scipy import ndimage
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]; dbg = sys.argv[3] if len(sys.argv) > 3 else None
W, H, XMAX = 1080, 1920, 905
def near(a, c, tol): return (np.abs(a.astype(int) - c).max(axis=2) <= tol)
def comps(mask, wmin, wmax, hmin, hmax, fillmin):
    lab, n = ndimage.label(ndimage.binary_closing(mask, iterations=3))
    res = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        y, x = sl; h, w = y.stop - y.start, x.stop - x.start
        if wmin <= w <= wmax and hmin <= h <= hmax and (lab[sl] == i + 1).mean() >= fillmin:
            res.append((x.start, y.start, x.stop, y.stop))
    return res
def detect(f):
    a = f[:, :XMAX]
    boxes = []
    boxes += comps(near(a, (47, 96, 47), 14), 90, 300, 26, 60, 0.45)          # Target box
    boxes += comps(near(a, (74, 74, 74), 5) | near(a, (106, 96, 74), 10), 90, 260, 24, 60, 0.40)  # Entry box (opaque grey, or over the yellow zone)
    sl = comps(near(a, (84, 24, 34), 14), 90, 260, 26, 60, 0.40)              # SL box
    boxes += sl
    r0 = (a[:, :, 0] > 230) & (a[:, :, 1] < 60) & (a[:, :, 2] > 40) & (a[:, :, 2] < 100)
    for x0, y0, x1, y1 in sl:                                                  # STOP tag hangs off the SL box's lower left
        bx = (max(0, x0 - 50), max(0, y1 - 26), x0 + 40, min(H, y1 + 26))
        if r0[bx[1]:bx[3], bx[0]:bx[2]].mean() > 0.15: boxes.append(bx)
    r = (a[:, :, 0] > 200) & (a[:, :, 1] < 90) & (a[:, :, 2] < 110)
    for b in comps(r, 34, 95, 16, 40, 0.55):                                   # STOP tag (needs white text)
        x0, y0, x1, y1 = b; sub = a[y0:y1, x0:x1]
        if ((sub > 220).all(axis=2)).sum() > 20: boxes.append(b)
    return boxes
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
frames = []
while True:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    frames.append(np.frombuffer(buf, np.uint8).reshape(H, W, 3))
det = [detect(f) for f in frames]
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
cnt = 0
for i, f in enumerate(frames):
    im = Image.fromarray(f)
    bx = [b for j in range(max(0, i - 4), min(len(det), i + 5)) for b in det[j]]
    for x0, y0, x1, y1 in bx:
        x0, y0, x1, y1 = max(0, x0 - 10), max(0, y0 - 8), min(XMAX, x1 + 10), min(H, y1 + 8)
        im.paste(im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(14)), (x0, y0))
    cnt += bool(det[i])
    if dbg and i % 60 == 0: im.save(f'{dbg}/b_{i:04d}.png')
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait()
print('frames', len(frames), 'with detections', cnt)
