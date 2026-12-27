import json,numpy as np,librosa,math
FPS=15; y,sr=librosa.load('call.wav',sr=16000); OFF=326
def env(t,w=.07):
    a=int((t-OFF-w/2)*sr); s=y[a:a+int(w*sr)]; return 20*math.log10(np.sqrt(np.mean(s**2))+1e-6),float(np.sum(np.abs(np.diff(np.sign(s))))/2/len(s))
# clip list: (kind,view,src in,src out,'src'|'amb')
TL=[('ryan','a',337.55,341.6,'src'),('bot','med',343.2,346.7,'src'),('bot','wide',346.7,348.2,'src'),('ryan','b',348.2,349.95,'src'),('bot','med',351.3,355.2,'src'),('ryan','c',355.2,358.15,'src'),
('bot','close',359.7,365.85,'src'),('ryan','d',366.15,370.6,'src'),('bot','med',372.1,376.67,'src'),('bot','med',376.67,377.2,'amb'),('bot','med',376.67,378.05,'src'),('bot','med',378.05,379.15,'amb'),
('ryan','e',384.05,386.7,'src'),('bot','wide',388.2,390.65,'src'),('bot','wide',391.8,393.5,'src'),('bot','wide',393.5,396.7,'amb')]
K={0:[],1:[(343.2,{}),(343.8,dict(tilt=.06,turn=.06)),(345,dict(tilt=-.06,turn=-.08)),(346.1,dict(nod=.04))],
2:[(346.7,dict(turn=.12)),(347.15,dict(nod=.3,turn=.06))],
4:[(351.3,dict(turn=-.06,tilt=-.04)),(352.5,dict(tilt=.08,rock=.02)),(353.6,dict(tilt=-.04,turn=.06)),(354.7,dict(nod=.04))],
6:[(359.7,dict(turn=.1)),(360.3,dict(lean=.04)),(361.9,dict(lean=.08,tilt=.04)),(363.9,dict(lean=.12)),(365.1,dict(lean=.1,tilt=-.06))],
8:[(372.1,dict(nod=.08,turn=-.12)),(373,dict(nod=.14,turn=-.3,tilt=-.04)),(375.3,{})],9:[(376.67,{})],10:[(376.67,{}),(377.45,dict(turn=.7,tilt=.04))],11:[(378,dict(turn=.7,tilt=.04))],
13:[(388.2,dict(turn=.1)),(388.9,dict(tilt=.06,turn=.1)),(389.6,dict(turn=.06))],14:[(391.8,dict(nod=.1)),(392.7,{})],15:[]}
FK={1:dict(br=.6),2:dict(ez=-1,br=.8),4:dict(br=.2),6:dict(lid=.5,an=.3,br=-.5),8:dict(ex=-.8,ez=-.6,br=.7),9:{},10:dict(br=.5),11:dict(ex=.9,br=.9,lid=1.1),13:dict(br=.4),14:dict(br=.3),15:dict(br=.5)}
bl=[343.9,346.0,347.75,351.6,353.55,360.9,363.7,372.9,375.0,377.5,378.75,388.6,390.3,392.0]
out=[];n=0
for i,(kind,v,a,b,au) in enumerate(TL):
    N=round((b-a)*FPS); 
    for j in range(N):
        t=a+j/FPS; f=dict(clip=i,kind=kind,v=v,t=round(t,3))
        if kind=='bot':
            th=a+(j//2*2)/FPS; p={}
            ks=K[i]; cur=dict(ks[0][1]) if ks else {}
            for tk,d in ks[1:]:
                u=min(1,max(0,(th-tk)/.34)); u=u*u*(3-2*u)
                cur={k:cur.get(k,0)*(1-u)+d.get(k,0)*u for k in set(cur)|set(d)}
            p=cur; e,z=env(t) if au=='src' else (-60,0); es=max(env(th+x)[0] for x in(0,.06)) if au=='src' else -60
            if au=='src' and es>-34 and t<392.78: p['nod']=p.get('nod',0)+.02
            fc=dict(FK[i])
            if i==15:
                q=th-393.5
                if .5<q<2.0: s=math.sin((q-.5)*2*math.pi/.54); p=dict(rock=.1*s,spin=.14*s)
                if q<.5: fc['ex']=-.9
                elif q<2.0: fc.update(lid=.7,br=-.2)
                else: fc.update(ex=0,br=0)
                if 2.55<q<2.7: fc['lid']=.06
            f['on']=0 if (i==8 and t>376.28) or i==9 or (i==10 and t<376.87) else 1
            op=min(1,max(0,(e+44)/14)) if t<392.78 else 0
            if i==2 and t>347.6: op=0
            if au=='amb': op=0
            fc['mo']=round(op**1.2,2); fc['mw']=.07+.035*min(1,max(0,(z-.05)/.2)) if op>.1 else .085
            if any(x<=t<x+.13 for x in bl): fc['lid']=.06
            f['face']=fc; f['pose']={k:round(round(x/.02)*.02,2) for k,x in p.items() if abs(round(x/.02))>0}
            f['key']=v+('' if f['on'] else '_off')+''.join(f'_{k}{x:+.2f}' for k,x in sorted(f['pose'].items()))
        out.append(f)
json.dump(dict(tl=TL,fr=out),open('anim.json','w')); u={f['key']:(f['v'],f['pose'],f['on']) for f in out if f['kind']=='bot'}
json.dump(u,open('uniq.json','w')); print(len(out)/FPS,'s',len(u),'renders',{v:sum(x[0]==v for x in u.values()) for v in('med','wide','close')})
