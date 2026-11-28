# Light beat and sound design for the square interview reel. Everything synthesised (no samples). usage: python3 score.py <version dir>
import json,os,sys,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','counter_reel'))
from synth import *
V=sys.argv[1];D=json.load(open(f'{V}/data.json'));T=D['T'];TOT=D['total']/30.0;N=int(sr*(TOT+1.5))
music=np.zeros((N,2));sfx=np.zeros((N,2));R=np.random.default_rng(5)
BPM=92;B=60/BPM
def ep(m,dur=1.2,vel=0.6):
    n=int((dur+1.0)*sr);t=np.arange(n)/sr;f=note(m)
    y=(np.sin(2*np.pi*f*t)+0.32*np.sin(2*np.pi*2*f*t)*np.exp(-t*3)+0.08*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*6))
    e=np.clip(t/0.004,0,1)*np.exp(-t*1.1);e[int(dur*sr):]*=np.exp(-(t[int(dur*sr):]-dur)*9)
    return y*e*(1+0.18*np.sin(2*np.pi*4.6*t))*vel*0.16
def hat(g=1.0,dec=0.035):
    n=int(0.12*sr);t=np.arange(n)/sr;return bq(R.standard_normal(n),'hp',7000)*np.exp(-t/dec)*g*0.22
CH=[(50,[69,72,76,81]),(55,[67,71,74,79]),(48,[67,72,76,79]),(53,[69,72,77,81])]   # Dm9, G6, Cmaj7, Fmaj7
for q in range(int((TOT+0.4)/(B/2))+1):
    tb=q*B/2
    if tb>=TOT+0.3:break
    s8=q%8;bar=q//8;root,ch=CH[bar%4];sw=0.04 if q%2 else 0
    if s8 in(0,5):add(music,st(kick(0.9 if s8==0 else 0.6)),tb,0.5)
    if s8 in(2,6):add(music,st(clap(0.75),0.05),tb+0.01,0.34)
    add(music,st(hat(0.9 if q%2==0 else 0.5),0.3),tb+sw,0.45)
    if s8 in(0,3,5):add(music,st(bass(root-12,B*(1.2 if s8==0 else 0.7),0.7),0),tb,0.5)
    if s8==0:
        for i,m in enumerate(ch):add(music,st(ep(m,B*3.6,0.55),-0.4+0.27*i),tb+0.012*i,0.9)
    if s8==4 and bar%2==1:add(music,st(ep(ch[-1]+12,B*0.8,0.35),0.5),tb+sw,0.55)
fade=np.ones(N);fe=int((TOT-0.2)*sr);fade[fe:]=np.linspace(1,0,N-fe)**1.5;fi=int(0.02*sr);fade[:fi]=np.linspace(0,1,fi);music*=fade[:,None]
# ---- sound effects ----
def shimmer(dur,g=1.0):
    n=int(dur*sr);t=np.arange(n)/sr;y=np.zeros(n)
    for k in range(14):f=R.uniform(2500,7000);ph=R.uniform(0,6);y+=np.sin(2*np.pi*f*t+ph)*np.clip(np.sin(np.pi*(t/dur*R.uniform(1,3)+R.random())),0,1)**8
    return st(y*np.clip(t/0.05,0,1)*np.clip((dur-t)/0.1,0,1)*0.03*g,0.2)
def thump(g=1.0):
    n=int(0.45*sr);t=np.arange(n)/sr;lo=np.sin(2*np.pi*np.cumsum(70*np.exp(-t*9)+45)/sr)*np.exp(-t*9);s_=stamp(1.0)
    return st(lo*0.7+np.concatenate([s_,np.zeros(max(0,n-len(s_)))])[:n]*0.6,0)*g
def ticks(t0,t1,g=1.0):                       # count-up: a fast run of clicks that rises in pitch
    k=t0;i=0
    while k<t1-0.01:add(sfx,st(block(1500+int(2200*(k-t0)/max(.01,t1-t0)),0.4),0.25),k,0.5*g);k+=0.045;i+=1
def pp(t,f=620,g=0.8,p=0.2):add(sfx,st(pop(0.9,f),p),t,g)
if D.get('stat'):
    S=D['stat'];pp(S['tag']['s'],520,0.7);add(sfx,whoosh(0.3,0.8),S['card']['s']-0.2,0.7);ticks(S['num']['s'],S['num']['e']-0.02)
    add(sfx,bell((88,95),1.0),S['num']['e'],0.85);add(sfx,st(kick(1.0)),S['num']['e'],0.55);add(sfx,shimmer(0.7,1.2),S['num']['e'],1);pp(S['chip']['s'],700,0.85)
if D.get('strike'):
    K=D['strike'];pp(K['s'],560,0.7);add(sfx,scratch(0.9,0.14),K['at']-0.02,0.6)
if D.get('big'):add(sfx,thump(1.0),D['big']['s']+0.02,0.9)
if D.get('dash'):
    A=D['dash'];add(sfx,whoosh(0.28,0.8),A['s']-0.2,0.7)
    for i,r in enumerate(A['rows']):pp(r['s'],560-70*i,0.85);add(sfx,bell((84-5*i,),0.6),r['s']+0.05,0.35)
for s in D['stickers']:pp(s['s'],620,0.8)
for w in D['walls']:
    for i,t in enumerate(w['times']):pp(t,420+38*i,0.6,-0.5+i/11)
for g in D['stages']:
    pp(g['s']+0.02,480,0.8)
    if g['xAt'] is not None:add(sfx,buzzer(0.8),g['xAt'],0.5);add(sfx,thump(0.8),g['xAt'],0.7)
    for i,c in enumerate(g['counts']):pp(c[0],560+110*i,0.9);add(sfx,bell((84+4*i,),0.6),c[0],0.4)
    if g['winAt'] is not None:add(sfx,bell((91,98),1.0),g['winAt'],0.8);add(sfx,shimmer(0.9,1.5),g['winAt'],1);add(sfx,st(kick(1.0)),g['winAt'],0.5)
for w in D['whips']:add(sfx,whoosh(0.3,0.9),w-0.28,0.8)
if D.get('outro'):O=D['outro']['s'];add(sfx,whoosh(0.32,0.9),O-0.22,0.8);add(sfx,thump(0.8),O+0.08,0.6);add(sfx,bell((84,91,96),1.0),O+0.38,0.6)
sf.write(f'{V}/music.wav',(music[:int(TOT*sr)]*0.7).astype(np.float32),sr,subtype='FLOAT');sf.write(f'{V}/sfx.wav',(sfx[:int(TOT*sr)]*0.6).astype(np.float32),sr,subtype='FLOAT')
print(V,'music peak',round(float(np.abs(music).max()),3),'sfx peak',round(float(np.abs(sfx).max()),3))
