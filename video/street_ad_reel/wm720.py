# wm720.py : client preview copy. 720 x 1280, 30 fps, low bitrate, with the two moving marks of watermark.py.
#   python3 -I wm720.py clean.mp4 out.mp4
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watermark as wm3

def main(src, out, w=720, h=1280):
    a, b = os.path.join(wm3.HERE, f'wm3a_{w}.png'), os.path.join(wm3.HERE, f'wm3b_{w}.png')
    if not os.path.exists(a): wm3.mark(a, int(w * 0.075), 0.42)
    if not os.path.exists(b): wm3.mark(b, int(w * 0.052), 0.30)
    xa, ya = wm3.path_expr(9.1, 13.3, 0.0, 1.1)
    xb, yb = wm3.path_expr(11.7, 7.9, 2.6, 4.0)
    fc = (f"[0:v]fps=30,scale={w}:{h}:flags=lanczos[s];[s][1:v]overlay=x='{xa}':y='{ya}':eval=frame:format=auto[v1];"
          f"[v1][2:v]overlay=x='{xb}':y='{yb}':eval=frame:format=auto,format=yuv420p[v]")
    subprocess.check_call(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-loop', '1', '-i', a, '-loop', '1', '-i', b,
                           '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-shortest',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '27', '-maxrate', '1500k', '-bufsize', '3000k',
                           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                           '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', '-map_metadata', '-1', out])

if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
