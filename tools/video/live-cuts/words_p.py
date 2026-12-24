import json,re,numpy as np,soundfile as sf,librosa
from faster_whisper import WhisperModel
from concurrent.futures import ThreadPoolExecutor
D=json.load(open('p1_edl.json'));O={s['id']:s for s in json.load(open('n3_edl.json'))['segs']}
T={'s1':'Would you say your eye colour matches your personality?','s2':'Yeah! Without question.','s3':'Would you rate that one out of ten? That? Twenty!','s4':"It's called Eye Pic, if you want to check it out.",'c1':'Share like a concrete script','c2':'for all three concepts.','r1':'You need good hooks.','r2':'Hooks and the CTA is really all that needs doing.','w1':'Does your eye colour match your personality?','w2':'Tough question.','w3':'What would you say your eye colour is? Oh my God. Actually, hold on.','w4':"Oh wow. It's cool.",'g1':'I like how professional this is, honestly.','g2':"That's the whole point of the street, mate. It's meant to be raw.",'g3':"So it's got a little bit messy."}
x,_=sf.read('n3_speech.wav',dtype='float32');m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4);out=[]
N=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
for s in D['segs']:
    if s['id'] not in T:continue
    o=O[s['id']];y=x[int(o['f0']/30*48000):int(o['f1']/30*48000)];d=len(y)/48000;y=np.pad(y,(9600,24000))
    W=[w for g in m.transcribe(librosa.resample(y,orig_sr=48000,target_sr=16000),word_timestamps=True,initial_prompt=T[s['id']],condition_on_previous_text=False)[0] for w in g.words]
    tw=T[s['id']].split();import difflib;hit={}
    for a,b,n in difflib.SequenceMatcher(None,[N(t) for t in tw],[N(w.word) for w in W]).get_matching_blocks():
        for j in range(n):hit[a+j]=(max(0,W[b+j].start-.2),W[b+j].end-.2)
    k=sorted(hit);xs=[-.5]+k+[len(tw)-.0];ts=[0]+[hit[i][0] for i in k]+[min(d,hit[k[-1]][1]) if k else d]
    st=[float(np.interp(i,xs,ts)) for i in range(len(tw))];print(s['id'],f'{len(hit)}/{len(tw)}',[f'{t}:{a:.2f}' for t,a in zip(tw,st)])
    # phrases: up to 4 words, 19 characters, break on punctuation
    G=[];c=[]
    for i,t in enumerate(tw):
        if c and (len(c)>=4 or len(' '.join(tw[j] for j in c)+' '+t)>19):G.append(c);c=[]
        c.append(i)
        if re.search(r'[.?!,]$',t):G.append(c);c=[]
    if c:G.append(c)
    i=0
    while i<len(G):   # no orphan single words if they fit with the previous phrase
        if len(G[i])==1 and i and not re.search(r'[.?!]$',tw[G[i-1][-1]]) and len(' '.join(tw[j] for j in G[i-1]+G[i]))<=24:G[i-1]+=G.pop(i)
        else:i+=1
    for gi,g in enumerate(G):
        a=s['f0'] if gi==0 and s['id'] in('s1',) else s['f0']+max(0,round(st[g[0]]*30)-1);b=s['f0']+round(st[G[gi+1][0]]*30)-1 if gi+1<len(G) else s['f1']
        out.append(dict(a=a,b=b,who=s['who'],w=[dict(t=re.sub(r'[.,?!]','',tw[j]).upper(),a=s['f0']+round(st[j]*30)-1) for j in g]))
json.dump(out,open('p1_words.json','w'));print(len(out),max(len(' '.join(w['t'] for w in g['w'])) for g in out))
