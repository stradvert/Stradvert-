# real sound only: voices, the location's own ambience, and the approved recorded SFX pack. No synthesised anything.
import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
SR=48000;v=sys.argv[1];D=json.load(open(v+'_edl.json'));S={s['id']:s for s in D['segs']};N=int(D['end']/30*SR)
T=lambda i,o=0:(S[i]['f0']+o)/30
def lp(x,f):return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f):return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x,axis=0)
sfx=np.zeros((N+5*SR,2));amb=np.zeros((N,2));vo=np.zeros(N)
def fx(name,t,g,al='start'):
    x=np.load(f'../sfx/{name}.npy')*g;p=np.abs(x).mean(1).argmax();i=int(t*SR)-(p if al=='peak' else len(x) if al=='end' else 0)
    if i<0:x=x[-i:];i=0
    x=x[:len(sfx)-i];sfx[i:i+len(x)]+=x
# voices, moved to this edit's timing
src='n3' if v=='p1' else v;O={s['id']:s for s in json.load(open(src+'_edl.json'))['segs']}
def comp(x):
    w=int(.02*SR);e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))+1e-5;g=np.minimum(1,(.10/e)**.55);return x*np.convolve(g,np.ones(w)/w,'same')
R=[comp(sf.read(f'{src}_{k}.wav')[0]) for k in('ryan','client')];R[1]=R[1]*1.05
for s in D['segs']:
    if s['who'] not in 'rcs':continue
    a=int(O[s['id']]['f0']/30*SR);n=int((s['f1']-s['f0'])/30*SR);b=int(s['f0']/30*SR)
    for r in R:x=r[a:a+n];x=x[:N-b];vo[b:b+len(x)]+=x
vo*=.17/np.sqrt((vo[np.abs(vo)>.01]**2).mean())
# ambience: the calmest stretch of each location, looped with crossfades
def bed(k,sec=2.2):
    x,_=sf.read(k+'.wav');x=hp(x,70);w=int(.1*SR);e=np.sqrt((x[:len(x)//w*w].mean(1).reshape(-1,w)**2).mean(1));m=int(sec*10)
    sc=[np.percentile(e[i:i+m],95) if e[i:i+m].min()>1e-4 else 9 for i in range(len(e)-m)];i=int(np.argmin(sc))*w;y=x[i:i+int(sec*SR)];f=int(.5*SR);r=np.linspace(0,1,f)[:,None]
    body=y[:-f].copy();body[:f]=body[:f]*np.sqrt(r)+y[-f:]*np.sqrt(1-r);return np.tile(body,(int(N/len(body))+2,1))/np.sqrt((body**2).mean())
B={k:bed(k) for k in {s['src'] for s in D['segs'] if s['src']}}
last=None
for s in D['segs']:
    a,b=int(s['f0']/30*SR),int(s['f1']/30*SR);k=s['src'] or last
    if not k:continue
    last=k;x=B[k][a:b].copy();g=.013 if s['who']=='s' else .0035
    if s['who']=='z':x=lp(x,380);x*=1/np.sqrt((x**2).mean());g=.016
    if s['who']=='x':g=.0008
    n=min(int(.02*SR),len(x)//2);x[:n]*=np.linspace(0,1,n)[:,None];x[-n:]*=np.linspace(1,0,n)[:,None];amb[a:b]+=(x*g)[:N-a]
if v=='p1':
    fx('whoosh-fast',0,.16)
    for z,hit in(('z1',3),('z2',3),('z3',3)):fx('click-camera',T(z),.55);fx('impact-cine',T(z,hit),.24,'peak');fx('swoosh-quick',(S[z]['f1'])/30,.09,'peak')
    fx('transition-snap',T('c1'),.22,'peak');fx('impact-cine',T('r2',2),.2,'peak');fx('impact-cine',T('r2',19),.24,'peak')
    for i in('s4','w1','w3','w4','g1'):fx('swoosh-quick',T(i),.07,'peak')
    fx('riser-cine',T('end'),.1,'end')
if v=='n1':
    for i,k in(('h1',60),('h2',32),('a3',36),('b1',54),('d4',16)):fx('swoosh-quick',T(i,k),.06,'peak')
    for i in('dave','told','fam','test','amz'):fx('click-camera',T(i),.4)
if v=='n2':
    for i,g in(('one',.36),('five',.34),('three',.36),('win',.34)):fx('riser-cine',T(i),.13,'end');fx('impact-cine',T(i,2),g,'peak')
    fx('impact-cine',T('q1',18),.3,'peak');[fx('whoosh-fast',T(i),.13,'peak') for i in('p1','p4','q2','q4')]
    [fx('transition-snap',T(i),.26,'peak') for i in('m1','m2','m3','m4','m5')];fx('riser-cine',T('hush'),.2,'end')
    fx('riser-cine',T('title'),.22,'end');fx('whoosh-big',T('title'),.18,'peak');fx('impact-cine',T('title',3),.44,'peak');fx('impact-cine',T('out',2),.3,'peak');fx('click-camera',T('k1'),.3)
fx('transition-soft',T('end'),.22,'peak');fx('impact-cine',T('end',3),.2,'peak');fx('pop',T('end',8),.12)
w=int(.09*SR);act=np.sqrt(np.convolve(vo**2,np.ones(w)/w,'same'));dk=1-.5*np.clip(act/.07,0,1);dk=np.convolve(dk,np.ones(w)/w,'same')[:,None]
# hold big hits inside their own moment so nothing smears over a joke
sx=sfx[:N]*dk
if v=='n2':a,b=int(T('hush')*SR),int(T('q7')*SR);e=np.ones(N);e[a:b]=.12;sx*=np.convolve(e,np.ones(1200)/1200,'same')[:,None]
o=vo[:,None]+amb+sx;f=int(.5*SR);o[-f:]*=np.linspace(1,0,f)[:,None];o=np.tanh(o*1.3);o=o/abs(o).max()*.94;sf.write(v+'_mix.wav',o,SR)
A=act>.05;db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);print(v,round(N/SR,1),'s | voice over everything else',round(db(vo[A])-db((amb+sx)[A]),1),'dB | gaps vs voice',round(db((amb+sx)[~A])-db(vo[A]),1))
