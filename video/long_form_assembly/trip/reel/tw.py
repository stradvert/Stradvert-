# tw.py : the words heard in stretches of a clip, with their clip times, from two speech models (to set captions and cuts by what is heard).
#   python3 tw.py clip a b [clip a b ...]
import os, sys, json, numpy as np, scipy.signal as ss
os.environ['HF_HUB_DISABLE_XET'] = '1'
from faster_whisper import WhisperModel
B = os.getcwd()                    # run from the long form's build folder
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}
raw = np.memmap(B + '/an/master48.wav', dtype=np.int16, mode='r', offset=44)
dn = np.memmap(B + '/an/master48_dn.wav', dtype=np.int16, mode='r', offset=44)
args = sys.argv[1:]
for name in ('medium.en', 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'):
    M = WhisperModel(name, device='cpu', compute_type='int8', cpu_threads=2)
    print('==', name)
    for q in range(0, len(args), 3):
        c, a, b = args[q], float(args[q + 1]), float(args[q + 2])
        i0, i1 = int((SL[c]['start'] + a) * 48000), int((SL[c]['start'] + b) * 48000)
        x = 0.4 * raw[i0:i1].astype(np.float32) + 0.6 * dn[i0 + 480:i1 + 480].astype(np.float32)
        x = x / (np.abs(x).max() + 1e-9) * 0.7
        x16 = np.concatenate([np.zeros(8000, np.float32), ss.resample_poly(x, 1, 3).astype(np.float32), np.zeros(8000, np.float32)])
        segs, _ = M.transcribe(x16, language='en', beam_size=5, vad_filter=False, condition_on_previous_text=False, temperature=0, word_timestamps=True)
        out = []
        for s in segs:
            for w in s.words:
                out.append(f"{w.word.strip()}@{a + w.start - 0.5:.2f}-{a + w.end - 0.5:.2f}")
        print(f'  {c} {a}-{b}: ' + ' '.join(out))
    del M
