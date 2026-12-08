# Checks on a finished reel: a sheet of one frame a second, how the last frame meets the first (for a loop),
# the largest frame-to-frame change (a jump shows as a spike), and picture against sound length.
#   python3 check_reel.py file.mp4 sheet.jpg [loop]
import sys, subprocess, json, numpy as np, cv2
f, sheet = sys.argv[1], sys.argv[2]; loop = len(sys.argv) > 3 and sys.argv[3] == 'loop'
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', f], capture_output=True, text=True).stdout)
v = [s for s in pr['streams'] if s['codec_type'] == 'video'][0]; a = [s for s in pr['streams'] if s['codec_type'] == 'audio']
W, H = int(v['width']), int(v['height']); num, den = v['r_frame_rate'].split('/'); fps = float(num) / float(den)
print('video %dx%d %.3f fps %s frames %.3f s | audio %s' % (W, H, fps, v.get('nb_frames'), float(v['duration']), ('%.3f s' % float(a[0]['duration'])) if a else 'none'))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'scale=270:480:flags=area', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
fr = []
while True:
    b = p.stdout.read(270 * 480 * 3)
    if len(b) < 270 * 480 * 3: break
    fr.append(np.frombuffer(b, np.uint8).reshape(480, 270, 3))
fr = np.array(fr); n = len(fr)
d = np.abs(fr[1:].astype(np.int16) - fr[:-1]).mean((1, 2, 3))
top = np.argsort(d)[::-1][:6]
print('frames', n, ' mean change between frames %.2f  largest:' % d.mean(), ' '.join('%.2fs:%.1f' % ((i + 1) / fps, d[i]) for i in sorted(top)))
if loop:
    dl = np.abs(fr[0].astype(np.int16) - fr[-1]).mean()
    print('last frame against first: %.2f (an ordinary step here is %.2f)' % (dl, np.median(d)))
step = int(round(fps)); idx = list(range(0, n, step)) + [n - 1]
tiles = []
for i in idx:
    t = cv2.cvtColor(fr[i], cv2.COLOR_RGB2BGR).copy(); cv2.putText(t, '%.1f' % (i / fps), (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2); tiles.append(t)
cols = 8; rows = []
for i in range(0, len(tiles), cols):
    row = tiles[i:i + cols]; row += [np.zeros_like(tiles[0])] * (cols - len(row)); rows.append(np.concatenate(row, 1))
cv2.imwrite(sheet, np.concatenate(rows, 0), [cv2.IMWRITE_JPEG_QUALITY, 88])
