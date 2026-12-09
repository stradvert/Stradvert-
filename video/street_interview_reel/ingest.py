"""ingest.py <raw> <name> [proxy] : probe a raw (streams, rotation, HDR, start times, never location tags) and write the two wavs the
aligner reads. With "proxy": also a small review copy (360 wide, 10 fps, sound), which decodes every frame and is slow on a long 4K
raw. kf.py reads keyframes only and is the quick way to see the whole raw."""
import sys, os, json, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al
path, name = sys.argv[1], sys.argv[2]
j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', path], capture_output=True, text=True).stdout)
print('size %.2f GB  length %.1f s (%.1f min)  bitrate %.1f Mb/s' % (os.path.getsize(path) / 1e9, float(j['format']['duration']), float(j['format']['duration']) / 60, float(j['format'].get('bit_rate', 0)) / 1e6))
SAFE = ('creation_time', 'encoder', 'major_brand', 'compatible_brands', 'minor_version')
print('container tags (location and device tags are not printed):', {k: v for k, v in (j['format'].get('tags') or {}).items() if k in SAFE},
      '| other tag keys:', sorted(k for k in (j['format'].get('tags') or {}) if k not in SAFE and 'location' not in k.lower()), '| has a location tag:', any('location' in k.lower() for k in (j['format'].get('tags') or {})))
for s in j['streams']:
    rot = [sd.get('rotation') for sd in s.get('side_data_list', []) or [] if 'rotation' in sd]
    if s['codec_type'] == 'video':
        print('  video', s['codec_name'], s.get('profile'), f"{s['width']}x{s['height']}", 'rot', rot, s.get('r_frame_rate'), s.get('avg_frame_rate'), s.get('pix_fmt'),
              'transfer', s.get('color_transfer'), 'primaries', s.get('color_primaries'), 'start', s.get('start_time'), 'frames', s.get('nb_frames'))
    elif s['codec_type'] == 'audio':
        print('  audio', s['codec_name'], s.get('sample_rate'), 'ch', s.get('channels'), s.get('channel_layout'), 'start', s.get('start_time'), 'dur', s.get('duration'))
    else:
        print('  other', s['codec_type'], s.get('codec_name'), (s.get('tags') or {}).get('handler_name'))
t0 = time.time()
src = al.add_src(name, path); print('wavs', src['a48'], '%.0fs' % (time.time() - t0))
prox = f'{al.WORK}/{name}_proxy.mp4'
if len(sys.argv) < 4 or sys.argv[3] != 'proxy':
    print('no proxy asked for (kf.py for keyframe sheets)')
elif not os.path.exists(prox):
    v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]
    hdr = v.get('color_transfer') in ('arib-std-b67', 'smpte2084')
    vf = 'fps=10,scale=360:-2' + (',zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p' if hdr else ',format=yuv420p')
    t0 = time.time()
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-map', '0:v:0', '-map', '0:a:0', '-vf', vf, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '27', '-g', '10',
                        '-c:a', 'aac', '-b:a', '64k', '-ac', '1', '-map_metadata', '-1', prox], capture_output=True, text=True)
    print('proxy', prox, 'rc', r.returncode, r.stderr[-300:], '%.0fs' % (time.time() - t0), '%.0f MB' % (os.path.getsize(prox) / 1e6 if os.path.exists(prox) else 0))
else:
    print('proxy exists', prox)
