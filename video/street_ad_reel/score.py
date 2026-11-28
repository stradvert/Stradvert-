# Light bed and sound design for the street ad. A sparse plucked groove while people talk, a riser and a bright hit as the brand lands,
# a fuller groove after it that thins out under the objection (data.json "thin"), and a hit on the end card. Everything synthesised (no samples).
# usage: python3 score_h.py   (reads data.json, writes music.wav and sfx.wav)
import json,os,sys,numpy as np,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..','counter_reel'))
from synth import *
D=json.load(open('data.json'));TOT=D['total']/30.0;N=int(sr*(TOT+1.5))
music=np.zeros((N,2));sfx=np.zeros((N,2))
B=D['brand'];BS=B['s'];ES=D['end']['s'];THIN=D.get('thin',[0,0])
BPM=104.0;bt=60/BPM;e8=bt/2
def hat(g=1.0,dec=0.03):
    n=int(0.1*sr);t=np.arange(n)/sr;return bq(rng.standard_normal(n),'hp',7500)*np.exp(-t/dec)*g*0.2
def ep(m,dur=1.0,vel=0.5):
    n=int((dur+0.8)*sr);t=np.arange(n)/sr;f=note(m)
    y=np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t)*np.exp(-t*3)+0.08*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*6)
    e=np.clip(t/0.004,0,1)*np.exp(-t*1.2);k=int(dur*sr);e[k:]*=np.exp(-(t[k:]-dur)*9)
    return y*e*vel*0.16
# ---- before the brand: sparse and curious. Counted back from the brand so it lands on a downbeat ----
CHA=[(45,[57,60,64]),(41,[57,60,65]),(48,[55,60,64]),(43,[55,59,62])]     # Am, F, C, G
for q in range(int(BS/e8),1,-1):
    t=BS-q*e8
    if t<0.05:continue
    j=(-q)%8;root,ch=CHA[((-q)//8)%4]
    if j in(0,3):add(music,st(pizz(root,0.75),-0.1),t,0.55)
    if j in(2,6):add(music,st(marimba(ch[(q//2)%3]+12,0.5),0.3),t,0.5)
    if j==5:add(music,st(marimba(ch[0]+12,0.35),-0.3),t,0.4)
    add(music,st(shaker(0.5 if j%2 else 0.8),0.4),t,0.3)
    if j==0:add(music,st(kick(0.55)),t,0.4)
# ---- the brand lands ----
add(sfx,st(riser(1.2,1.0)),BS-1.22,0.7);add(sfx,whoosh(0.4,1.0),BS-0.36,0.9)
add(music,st(kick(1.0)),BS,0.7);add(music,crash(0.7,1.4),BS,0.45);add(music,bell((84,88,91,96),1.0),BS,0.9)
# ---- after the brand: same tempo, brighter and fuller ----
CHB=[(48,[60,64,67,74]),(43,[59,62,67,74]),(45,[60,64,69,76]),(41,[60,65,69,72])]   # C, G, Am, F
for q in range(int((ES-BS)/e8)+1):
    t=BS+q*e8
    if t>=ES-0.02:break
    j=q%8;bar=(q//8)%4;root,ch=CHB[bar];thin=THIN[0]<=t<THIN[1]
    if not thin:
        if j in(0,4) and q>0:add(music,st(kick(0.9 if j==0 else 0.75)),t,0.5)
        if j==7 and bar%2==1:add(music,st(kick(0.5)),t,0.4)
        if j in(2,6):add(music,st(clap(0.7),0.05),t+0.005,0.3)
        add(music,st(hat(0.9 if j%2==0 else 0.5),0.3),t+(0.012 if j%2 else 0),0.4)
        add(music,st(marimba(ch[[0,1,2,1,3,2,1,2][j]]+12,0.4),-0.35+0.1*j),t,0.34)
    else:
        if j%2==0:add(music,st(hat(0.4),0.3),t,0.3)
        if j in(3,6):add(music,st(marimba(ch[(q//3)%3]+12,0.35),0.3),t,0.3)
    if j in(0,3,6) and (not thin or j==0):add(music,st(bass(root-12,bt*(1.1 if j==0 else 0.6),0.7),0),t,0.5)
    if j==0:
        for i,m in enumerate(ch):add(music,st(ep(m,bt*3.4,0.5),-0.4+0.27*i),t+0.012*i,0.8 if not thin else 0.6)
if THIN[1]>THIN[0]:
    for k,g in((2,0.45),(1,0.7)):add(music,st(clap(g),0),THIN[1]-k*e8/2,0.3)      # pickup back into the groove
# ---- end card ----
add(music,st(kick(1.0)),ES,0.7);add(music,crash(0.6,1.4),ES,0.4);add(music,bell((84,91,96),1.0),ES+0.02,0.9)
fade=np.ones(N);a=int(0.25*sr);fade[:a]=np.linspace(0,1,a);e=int((TOT-0.5)*sr);fade[e:]=np.clip(np.linspace(1,-0.5,N-e),0,1)**1.5;music*=fade[:,None]
# ---- sound effects: one small sound per graphic ----
def pp(t,f=620,g=0.8,p=0.2):add(sfx,st(pop(0.9,f),p),t,g)
for w in D['whips']:add(sfx,whoosh(0.3,0.9),w-0.27,0.7)
for i,s in enumerate(D['stickers']):
    pp(s['s'],520+50*(i%4),0.75,-0.3+0.2*(i%4))
    if s['e']=='❌':add(sfx,st(buzzer(0.6)),s['s'],0.45);add(sfx,st(stamp(0.8)),s['s'],0.6)
for c in D.get('chips',[]):pp(c['s'],700,0.9);add(sfx,bell((88,),0.6),c['s']+0.03,0.5)
pp(B['iconAt'],480,0.9);pp(B['nameAt'],640,0.9);add(sfx,whoosh(0.34,0.8),B['headAt']-0.05,0.55)
add(sfx,st(stamp(0.7)),B['badgeAt'],0.55);add(sfx,bell((91,98),1.0),B['badgeAt'],0.8)
if D.get('bug'):pp(D['bug']['s'],560,0.55)
add(sfx,whoosh(0.36,1.0),ES-0.3,0.85);add(sfx,st(stamp(0.8)),ES+0.06,0.55);pp(ES+0.44,760,0.9)
n=int(TOT*sr);sf.write('music.wav',(music[:n]*0.7).astype(np.float32),sr,subtype='FLOAT');sf.write('sfx.wav',(sfx[:n]*0.6).astype(np.float32),sr,subtype='FLOAT')
print('music peak',round(float(np.abs(music).max()),3),'sfx peak',round(float(np.abs(sfx).max()),3),'dur',round(TOT,2))
