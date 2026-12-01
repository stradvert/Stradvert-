# reseg.py old_edl.json : after a small change to the cut, keep the rendered pieces that did not change (matched by what they show), and list the ones to render.
# Rendered files are named by position, so a piece that moved position is renamed, never rendered again.
import json, os, sys, shutil
B = os.getcwd()
old = json.load(open(sys.argv[1]))
new = json.load(open(B + '/edl.json'))
key = lambda p: json.dumps({k: p.get(k) for k in ('id', 'kind', 'src', 'f0', 'n', 'cy', 'opts', 'text', 'cap', 'ask', 'ty', 'note', 'style', 'va', 'punch', 'hit', 'hask', 'z', 'ctr', 'pos', 'trin', 'trout', 'chfirst', 'chl', 'sub', 'bars', 'mg', 'snd', 'tag')}, sort_keys=True)
have = {}
for p in old:
    f = f"{B}/seg/{p['i']:04d}.mp4"
    if os.path.exists(f):
        have[key(p)] = f
os.makedirs(B + '/seg_new', exist_ok=True)
todo = []
for p in new:
    f = have.get(key(p))
    if f:
        shutil.copy2(f, f"{B}/seg_new/{p['i']:04d}.mp4")
    else:
        todo.append(p['id'])
shutil.rmtree(B + '/seg')
os.rename(B + '/seg_new', B + '/seg')
print('kept', len(new) - len(todo), 'to render:', ' '.join(todo))
