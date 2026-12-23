import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;v=sys.argv[1];D=json.load(open(v+'_edl.json'));S={s['id']:s for s in D['segs']};N=int((D['end']/30+.4)*SR)
T=lambda i,o=0:(S[i]['f0']+o)/30
E=lambda i:S[i]['f1']/30
mus=np.zeros(N,np.float32);sfx=np.zeros((N,2),np.float32);rng=np.random.default_rng(4)
hz=lambda m:440*2**((m-69)/12)
def put(b,x,t,g=1):
    i=int(t*SR)
    if i<0 or i>=N:return
    x=x[:N-i]
    if b.ndim==2 and x.ndim==1:x=x[:,None]
    b[i:i+len(x)]+=x*g
def bp(x,lo,hi,o=2):
    return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,min(f,23000),'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def tt(d):return np.arange(int(d*SR))/SR
def env(d,a=.004,r=.06,dec=0):
    t=tt(d);e=np.minimum(1,t/a)*np.clip((d-t)/r,0,1);return e*np.exp(-t*dec)
def osc(m,d,w='sq',duty=.5,det=0,vib=0):
    t=tt(d);f=hz(m)*(1+vib*np.sin(2*np.pi*5.5*t)*np.clip(t*4-.4,0,1));p=np.cumsum(f*(1+det))/SR%1
    return {'sq':np.where(p<duty,1.,-1.),'tri':4*np.abs(p-.5)-1,'saw':2*p-1,'sin':np.sin(2*np.pi*p)}[w]
def kick(g=1):t=tt(.28);return np.sin(2*np.pi*(48*t+ (150/22)*(1-np.exp(-22*t))))*np.exp(-t*13)*g
def snare(g=1):t=tt(.2);return (hp(rng.normal(size=len(t)),1200)*np.exp(-t*22)*.45+np.sin(2*np.pi*190*t)*np.exp(-t*26)*.5)*g
def hat(g=1,o=0):t=tt(.14 if o else .045);return hp(rng.normal(size=len(t)),7500)*np.exp(-t*(26 if o else 90))*.35*g
def pluck(m,d=.5):
    n=int(SR/hz(m));b=rng.uniform(-1,1,n);L=int(d*SR);o=np.zeros(L)
    # string: filtered noise burst through a comb
    k=np.zeros(L);k[:n]=lp(b,4200);from scipy.signal import lfilter
    a=np.zeros(n+2);a[0]=1;a[n]=-.497;a[n+1]=-.497;o=lfilter([1],a,k);return o*np.clip((d-tt(d))/.05,0,1)*.9
def bell(m,d=.7):t=tt(d);return (np.sin(2*np.pi*hz(m)*t)+.4*np.sin(2*np.pi*hz(m)*2.76*t)*np.exp(-t*9))*np.exp(-t*6)*.6
def noise(d,lo,hi,dec=8):t=tt(d);return bp(rng.normal(size=len(t)),lo,hi)*np.exp(-t*dec)
def sweep(d,a,b,w=.5):
    t=tt(d);f=a*(b/a)**(t/d);x=rng.normal(size=len(t));o=np.zeros(len(t));n=1200
    for i in range(0,len(t),n):o[i:i+n]=bp(x[max(0,i-600):i+n],f[i]*.7,min(f[i]*1.4,20000))[-len(x[i:i+n]):]
    return o*np.sin(np.pi*np.clip(t/d,0,1))*w
def whoosh(t,g=.5,d=.3,up=1):put(sfx,sweep(d,300 if up else 4000,4200 if up else 300),t-d*.6,g)
def hit(t,g=1):put(sfx,noise(.25,200,3500,16)*1.1+np.pad(kick(1.3),(0,0))[:int(.25*SR)],t,g*.75)
def boom(t,g=1):
    q=tt(1.3);put(sfx,np.tanh(np.sin(2*np.pi*(34*q+9*(1-np.exp(-9*q))))*np.exp(-q*3.2)*1.8)+noise(1.3,60,900,5)*.7,t,g*.8)
def zap(t,a,b,d=.16,g=.35,w='sq'):
    q=tt(d);f=a*(b/a)**(q/d);p=np.cumsum(f)/SR%1;x=np.where(p<.5,1.,-1.) if w=='sq' else np.sin(2*np.pi*p);put(sfx,x*env(d,.002,.03),t,g*.5)
def coin(t,g=.3,m=83):put(sfx,np.concatenate([osc(m,.06)*env(.06,.001,.01),osc(m+5,.26)*env(.26,.001,.2,6)]),t,g*.5)
def ding(t,m=84,g=.4):put(sfx,bell(m,1.),t,g)
def pop(t,g=.5):zap(t,280,1100,.07,g,'sin')
def blip(t,m=76,g=.12):put(sfx,osc(m,.035)*env(.035,.002,.012),t,g)
def riser(a,b,g=.4):d=b-a;q=tt(d);x=sweep(d,250,7000)*np.linspace(0,1,len(q))**1.5*2+osc(45,d,'saw')*0;f=110*(6)**(q/d);put(sfx,x+np.sin(2*np.pi*np.cumsum(f)/SR)*np.linspace(0,.35,len(q))**1.2,a,g)
def scratch(t,g=.5):d=.32;q=tt(d);f=900*np.abs(np.sin(q*22))+180;put(sfx,(np.sin(2*np.pi*np.cumsum(f)/SR)*.5+noise(d,700,5000,3))*env(d,.003,.05),t,g)
def crickets(a,b,g=.13):
    t=a
    while t<b-.3:
        for i in range(4):q=tt(.035);put(sfx,np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.035),t+i*.055,g)
        t+=.62
def tick(t,g=.25):put(sfx,noise(.03,2500,8000,120),t,g*2)
def bleep(a,b):put(sfx,osc(83,b-a,'sin')*env(b-a,.003,.004),a,.42)
def paper(t,g=.5):
    d=.22;q=tt(d);x=hp(rng.normal(size=len(q)),1800)*(rng.uniform(0,1,len(q)//400+1).repeat(400)[:len(q)])*np.sin(np.pi*q/d);put(sfx,x,t,g)
def roar(t,d=.8,g=.6):q=tt(d);x=osc(33,d,'saw',vib=.05)+osc(34,d,'saw',det=.01)+rng.normal(size=len(q))*.6;put(sfx,np.tanh(bp(x,90,1100)*2)*env(d,.06,.3)*(1+.5*np.sin(2*np.pi*23*q)),t,g*.7)
mute=[]
def loop(a,b,bpm,fn):
    s=60/bpm/4;i=0
    while a+i*s<b-.02:fn(i,a+i*s,s);i+=1
def fanfare(t,ms,g=.4,w='sq',s=.11):
    for i,(m,d) in enumerate(ms):
        for k in ([m] if isinstance(m,int) else m):put(mus,osc(k,d*s*1.02,w,.25)*env(d*s*1.02,.004,.04,1.5),t+sum(q for _,q in ms[:i])*s,g*.5)

def braam(t,m=33,d=1.7,g=1.):
    q=tt(d);x=sum(osc(m+o,d,'saw',det=dt)*a for o,dt,a in((0,0,1),(0,.006,1),(12,-.004,.6),(7,.003,.4),(-12,0,.8)))
    n=1600;y=np.zeros(len(q))
    for i in range(0,len(q),n):y[i:i+n]=lp(x[max(0,i-800):i+n],220+1500*np.exp(-((i/SR-.18)/.35)**2))[-len(x[i:i+n]):]
    put(sfx,np.tanh(y*.7)*np.minimum(1,q/.05)*np.exp(-q*1.5),t,g*.8);boom(t,g*.8)
def drone(a,b,m,g=.5):
    d=b-a
    if d<=.2:return
    x=lp(osc(m,d,'saw',det=.002)+osc(m+7,d,'saw',det=-.003)+osc(m-12,d,'saw'),340)*env(d,.4,.4);put(mus,x*(1+.25*np.sin(2*np.pi*.31*tt(d))),a,g)
def heart(a,b,s=.92,g=.8):
    t=a
    while t<b-.25:put(sfx,lp(kick(1.3),160),t,g);put(sfx,lp(kick(1),140),t+.2,g*.65);t+=s
def piano(ms,t,d=2.,g=.3):
    q=tt(d)
    for m in(ms if hasattr(ms,'__len__') else [ms]):put(sfx,sum(np.sin(2*np.pi*hz(m)*h*q*(1+.0003*h*h))/h**1.5*np.exp(-q*(1.6+h*.8)) for h in range(1,8))*np.minimum(1,q/.003),t,g*.5)
def shutter(t,g=.6):put(sfx,noise(.05,1500,9000,70),t,g);put(sfx,noise(.07,900,7000,55),t+.07,g*.8)
def marker(t,d=.36,g=.32):
    q=tt(d);x=bp(rng.normal(size=len(q)),1500,6500)*(.55+.45*np.sin(2*np.pi*13*q))*env(d,.02,.05)+.18*np.sin(2*np.pi*np.cumsum(1900+500*np.sin(2*np.pi*6*q))/SR)*env(d,.02,.05);put(sfx,x,t,g)
def stop(t,g=.45):
    d=.34;q=tt(d);p=np.cumsum(420*(1-q/d)**1.7+30)/SR;put(sfx,(2*(p%1)-1)*.5*env(d,.004,.05),t,g*.6);shutter(t,.4)
def servo(t,d=.2,g=.12):q=tt(d);put(sfx,bp(osc(62,d,'saw',vib=.01)+rng.normal(size=len(q))*.4,500,2600)*env(d,.02,.04),t,g)
if v=='n1':
    ch=[(50,57,62,66),(55,59,62,67),(52,59,64,67),(45,57,61,64)]
    def doc(i,t,s):
        c=ch[(i//16)%4]
        if i%8==0:put(mus,pluck(c[0]-12,s*6),t,.75)
        if i%8==5:put(mus,pluck(c[0]-5,s*3),t,.45)
        if i%8 in(2,4,7):put(mus,pluck(c[1+(i//2)%3]+12,s*2.5),t,.42)
        if i%16 in(6,14):put(mus,bell(c[3]+12,.5),t,.12)
        if i%4==2:put(mus,hat(.8),t,.18)
    c=lambda a,b:loop(T(a),T(b),104,doc)
    c('h1','dave');c('a1','told');c('b1','fam');c('c1','test');c('d1','d4')
    for i,k in(('h1',58),('h2',30),('a3',34),('b1',52),('d4',14)):servo(T(i,k),.2,.16)
    piano([38,45],T('dave',2),2.2,.35);piano([62,66],T('dave',34),2,.3);piano([38,45],T('told',2),2,.35);piano([43,50],T('fam',2),1.6,.3);piano([62,67,71],T('fam',20),2,.3)
    piano([40,47],T('test',2),2,.3);piano([62,66,69],T('test',42),2,.34);piano([38,45],T('amz',3),2,.35);[tick(T('c2',k),.18) for k in(0,14,43,51)]
    crickets(T('d4',22),T('d5'),.05);loop(T('end',22),T('end',100),104,doc);piano([50,57,62],T('end',2),2,.3);ding(T('end',24),81,.16)
if v=='n2':
    drone(0,T('one'),33,.7);drone(T('p1'),T('five'),33,.7);drone(T('p4'),T('q1',16),34,.7);drone(T('q2'),E('q3'),33,.6);drone(T('q4'),T('win'),36,.7)
    braam(T('one'),33,1.8,.9);braam(T('five'),31,1.7,.9);hit(T('five',7),.6);braam(T('q1',18),36,1.9,.8);braam(T('three'),33,1.6,.8);hit(T('three',9),.6);braam(T('win'),38,1.5,.9)
    whoosh(T('p1'),.35);whoosh(T('p4'),.35);whoosh(T('q2'),.35);heart(T('q3'),E('q3'),.8,.9);[tick(T('p1',k),.12) for k in range(0,140,15)];[tick(T('q4',k),.12) for k in range(0,136,12)]
    riser(T('win',6),T('hush'),.34)
    def ost(i,t,s):put(mus,lp(osc([45,45,48,45,52,45,50,48][i%8],s*.8,'saw'),1500)*env(s*.8,.004,.03,5),t,.5*(1+i/40));put(mus,kick(),t,.7) if i%4==0 else None
    loop(T('win',14),T('hush'),156,ost);[(hit(T(m),.55),whoosh(T(m),.25,.16)) for m in('m1','m2','m3','m4','m5')]
    boom(T('hush'),.8);riser(T('q7',10),T('title'),.3);braam(T('title'),33,2.4,1.1);braam(T('title'),45,2.2,.5);[bell(0,.1)];ding(T('title',2),69,.12);hit(T('title',12),.3)
    braam(T('out'),33,1.6,.8);hit(T('out',7),.5)
    drone(T('end'),E('end'),33,.7);braam(T('end'),33,1.8,.7);braam(T('end',14),40,2.2,.9);pop(T('end',26),.3)
if v=='n3':
    def groove(g=1.):
        def f(i,t,s):
            b=[40,40,43,45][(i//16)%4]
            if i%16 in(0,3,8,11):put(mus,lp(osc(b,s*2,'saw')+osc(b-12,s*2,'sq'),650)*env(s*2,.004,.05,3),t,.42*g)
            if i%16 in(0,6,8):put(mus,kick(),t,.85*g)
            if i%8==4:put(mus,snare(),t,.55*g)
            put(mus,hat(1,i%8==6),t,(.42 if i%2==0 else .22)*g)
            if i%16 in(2,5,10,13):put(mus,pluck(b+24+[0,7,10,12][(i//5)%4],s*2),t,.32*g)
        return f
    G=lambda a,b,g=1.:loop(T(a),T(b),100,groove(g))
    G('s1','z1',.8);G('s2','z2');G('s4','z3');G('w1','g1');G('g3','end',.8);loop(T('end',22),T('end',100),100,groove(1.))
    for z,m in(('z1',(4,20)),('z2',(3,)),('z3',(3,19))):
        stop(T(z));[marker(T(z,k)) for k in m]
    for z,a,b in(('z1',14,18),('z2',12,17),('z3',13,17)):hit(T(z,a),.35);hit(T(z,b),.55);
    ding(T('z1',14),81,.2);ding(T('z3',13),86,.22);hit(T('r2',1),.5);marker(T('r2',1),.3);hit(T('r2',17),.55);marker(T('r2',17),.3);zap(T('c3',2),420,180,.3,.3)
    [whoosh(T(m),.3,.16) for m in('s2','s4','c1','w1','w3','w4','g1')];marker(T('g3',16),.4);hit(T('end',2),.4);hit(T('end',10),.4);hit(T('end',22),.7);marker(T('end',28),.3)
# ---- mix
def rev(x,d=.5):q=tt(d);ir=rng.normal(size=len(q))*np.exp(-q*9);ir/=np.sqrt((ir**2).sum());return fftconvolve(x,ir)[:len(x)]
R=lambda k:np.pad(sf.read(f'{v}_{k}.wav',dtype='float32')[0],(0,N))[:N]
ry,cl=R('ryan'),R('client')
if False:
    a,b=int((T('e3')+.38)*SR),int((T('e3')+.66)*SR);k=int(.008*SR);e=np.ones(N);e[a:b]=0;e[a-k:a]=np.linspace(1,0,k);e[b:b+k]=np.linspace(0,1,k);ry=ry*e
def comp(x):
    w=int(.02*SR);e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))+1e-5;g=np.minimum(1,(.10/e)**.55);g=np.convolve(g,np.ones(w)/w,'same');return x*g
d=comp(ry)+comp(cl)*1.05;d=d/np.sqrt((d[np.abs(d)>.01]**2).mean())*.17
w=int(.09*SR);act=np.sqrt(np.convolve(d**2,np.ones(w)/w,'same'));duck=1-.45*np.clip(act/.07,0,1);duck=np.convolve(duck,np.ones(w)/w,'same')
m=hp(mus,45);m=m/np.sqrt((m[np.abs(m)>1e-3]**2).mean())*.030;m=m*duck
sx=sfx[:,0];sx=np.tanh(sx*.75)*.27*(1-.4*(1-duck)/.45)
wet=rev(sx,.6)*.10+rev(m,.7)*.05;wr=np.roll(wet,int(.011*SR))
dl=int(.009*SR);mr=np.concatenate([np.zeros(dl),lp(m,9000)[:-dl]])
Lc=d+m+sx+wet;Rc=d+m*.75+mr*.35+sx+wr;o=np.stack([Lc,Rc],1);end=int(D['end']/30*SR);o=o[:end];f=int(.35*SR);o[-f:]*=np.linspace(1,0,f)[:,None]
o=np.tanh(o*1.35);o=o/abs(o).max()*.94;sf.write(v+'_mix.wav',o,SR);A=act>.05;db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);print(v,'voice over music dB',round(db(d[A])-db(m[A]),1),'| music alone vs voice',round(db(m[~A])-db(d[A]),1),'| voice over everything',round(20*np.log10(np.sqrt((d[act>.05]**2).mean())/np.sqrt(((m+sx)[act>.05]**2).mean())),1))
