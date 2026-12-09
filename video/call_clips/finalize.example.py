"""finalize.example.py [go] : move the checked finals out of the job's out/ folder under their delivery names.
Copy to finalize.py, set DST and NAMES. Without 'go' it only lists what it would move."""
import os, sys, shutil
C = os.environ.get('CALLS_DIR') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = C + '/out/'
DST = '/path/to/video_out/job/'
NAMES = {'example': 'calls_1_example'}          # spec name: delivery name
SH = {'sq': 'square', 'v': 'vertical'}
go = len(sys.argv) > 1 and sys.argv[1] == 'go'
tot = 0; n = 0
for k, nm in NAMES.items():
    for h in 'ABC':
        for s, sn in SH.items():
            a = f'{SRC}{k}_{h}_{s}.mp4'; b = f'{DST}{nm}_{sn}_hook{h}_v1.mp4'
            if not os.path.exists(a):
                print('MISSING', a); continue
            sz = os.path.getsize(a); tot += sz; n += 1
            if go: shutil.move(a, b)
            print(('moved ' if go else 'would move ') + os.path.basename(a), 'to', os.path.basename(b), f'{sz / 1048576:.0f} MiB')
print(n, 'files', f'{tot / 1048576:.0f} MiB')
