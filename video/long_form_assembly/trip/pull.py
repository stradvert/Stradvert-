# pull.py : after reseg.py, fill missing pieces from the hook and b-roll folders beside this build (same piece, rendered there already)
import json, os, glob, shutil
B = os.getcwd()
KEYS = ('id', 'kind', 'src', 'f0', 'n', 'cy', 'opts', 'text', 'cap', 'ask', 'ty', 'note', 'style', 'va', 'punch', 'hit', 'hask', 'z', 'ctr', 'pos', 'trin', 'trout', 'chfirst',
        'chl', 'sub', 'bars', 'mg', 'snd', 'tag')
key = lambda p: json.dumps({k: p.get(k) for k in KEYS}, sort_keys=True)
have = {}
for d in sorted(glob.glob(B + '/../hk?')) + [B + '/../br1']:
    if os.path.exists(d + '/edl.json'):
        for p in json.load(open(d + '/edl.json')):
            f = f"{d}/seg/{p['i']:04d}.mp4"
            if os.path.exists(f):
                have.setdefault(key(p), f)
got, need = [], []
for p in json.load(open(B + '/edl.json')):
    f = f"{B}/seg/{p['i']:04d}.mp4"
    if not os.path.exists(f):
        if key(p) in have:
            shutil.copy2(have[key(p)], f)
            got.append(p['id'])
        else:
            need.append(p['id'])
print('pulled', len(got), got)
print('to render:', ' '.join(need))
