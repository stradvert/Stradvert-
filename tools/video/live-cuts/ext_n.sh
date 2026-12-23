python3 - <<'P' | xargs -P4 -d '\n' -I{} sh -c '{}'
from edl_n import V,P
import os,shutil
for v,S in V.items():
    for id,s,a,b,w,g in S:
        if not s: continue
        n=round((b-a)*30);d=f'fr/{v}/{id}'
        if os.path.exists(d) and len(os.listdir(d))==n: continue
        shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
        print(f'ffmpeg -v error -y -ss {a} -i {P[s]} -vf fps=30 -frames:v {n} -q:v 1 -qmin 1 {d}/%04d.jpg')
P
