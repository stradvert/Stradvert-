#!/usr/bin/env python3
"""Evidence for the sign-off gate: gate.py final.mp4 outdir
Frame sheets twice a second, frozen and black stretches, loudness, transcript."""
import os, re, subprocess, sys
import numpy as np

def run(*a):
    return subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', *a], capture_output=True, text=True).stderr

def main(f, out):
    os.makedirs(out, exist_ok=True)
    run('-v', 'error', '-y', '-i', f, '-vf', 'fps=2,scale=270:-2,tile=8x4', '-q:v', '3', f'{out}/sheet_%02d.jpg')
    log = run('-i', f, '-vf', 'scale=540:-2,freezedetect=n=-50dB:d=0.7,blackdetect=d=0.05:pix_th=0.05',
              '-af', 'ebur128=peak=true', '-f', 'null', '-')
    for name, pat in (('FROZEN from', r'freeze_start: ([\d.]+)'), ('FROZEN for', r'freeze_duration: ([\d.]+)'),
                      ('BLACK at', r'black_start:([\d.]+)')):
        for v in re.findall(pat, log):
            print(f'{name} {v} s')
    tail = log[log.rfind('Summary:'):]
    for name, pat in (('Loudness', r'I:\s+(-?[\d.]+ LUFS)'), ('True peak', r'Peak:\s+(-?[\d.]+ dBFS)')):
        m = re.search(pat, tail)
        print(name, m.group(1) if m else 'not measured')
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True).stdout
    from faster_whisper import WhisperModel
    m = WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo', device='cpu', compute_type='int8')
    for s in m.transcribe(np.frombuffer(raw, np.float32), language='en', word_timestamps=True)[0]:
        print(f'{s.start:6.2f} {s.end:6.2f} {s.text.strip()}')
    print(f'Sheets in {out}. Now look at every one of them.')

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
