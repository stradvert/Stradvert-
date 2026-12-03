# reel_check.py : checks on a finished reel, not on its working files.
#   python3 reel_check.py reel.mp4 out_prefix [word ...]
# Prints the length of the picture and of the sound, loudness and true peak of the encoded sound, and what two speech models hear
# with times (to read against the captions). Searches both for the words given (what the reel hides). Writes a sheet of two frames
# a second (<prefix>_sheet.jpg) and the first frame at full size (<prefix>_first.jpg): the first frame is the cover.
import sys, os, subprocess, re, json
import numpy as np
os.environ['HF_HUB_DISABLE_XET'] = '1'
f, pre, words = sys.argv[1], sys.argv[2], [w.lower() for w in sys.argv[3:]]
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,nb_frames,duration,width,height,r_frame_rate,sample_rate', '-of', 'json', f],
                               capture_output=True, text=True).stdout)['streams']
for s in pr:
    print(' ', s['codec_type'], s['codec_name'], s.get('width', ''), s.get('height', ''), s.get('r_frame_rate', ''), 'frames', s.get('nb_frames'), 'seconds', s.get('duration'))
v = [s for s in pr if s['codec_type'] == 'video'][0]
a = [s for s in pr if s['codec_type'] == 'audio'][0]
print('  picture minus sound:', round(float(v['duration']) - float(a['duration']), 3), 's;', round(os.path.getsize(f) / 2 ** 20, 1), 'MiB')
r = subprocess.run(['ffmpeg', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('  loudness', re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1], 'LUFS, true peak', re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', r)[-1], 'dBFS')
n = int(float(v['duration']) * 2) + 1
rows = (n + 14) // 15
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'fps=2,scale=180:320,tile=15x{rows}', '-frames:v', '1', '-q:v', '3', pre + '_sheet.jpg'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-frames:v', '1', '-q:v', '2', pre + '_first.jpg'], check=True)
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.float32)
from faster_whisper import WhisperModel
for name in ('medium.en', 'large-v3-turbo'):
    M = WhisperModel(name, device='cpu', compute_type='int8', cpu_threads=4)
    segs, _ = M.transcribe(x, language='en', word_timestamps=True, vad_filter=False, condition_on_previous_text=False, beam_size=5)
    txt = []
    print(' ', name)
    for s in segs:
        print(f'    {s.start:6.2f} {s.end:6.2f} {s.text.strip()}')
        txt.append(s.text.lower())
    full = ' '.join(txt)
    print('    searched:', words, 'found:', [w for w in words if w in full])
    del M
