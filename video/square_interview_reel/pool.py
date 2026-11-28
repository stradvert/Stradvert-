# Pieces (times from the MP3 timeline) -> video frame ranges, frame pool, and per-variant voice + segment list.
# usage: python3 pool.py extract | python3 pool.py variant <name> <piece,piece,...>
import json,math,os,sys,subprocess,numpy as np,soundfile as sf
FPS=30;SR=48000;OFF=0.0;RAW='../src/raw.mp4';AUD='../an'    # OFF: video time minus the time base the piece times use (measure it by cross-correlation)
GRADE="hqdn3d=1.5:1.5:3:3,eq=gamma=1.05:saturation=1.08:contrast=1.03,unsharp=5:5:0.35,format=yuvj420p"
PC={'hookline':(12.34,14.10,"the words spoken in this piece"),          # name: (in, out, words) in seconds on the audio you cut from
 'point1':(20.50,24.90,"each piece ends in a gap after its last word")}
def piece(k):
    a,b,text=PC[k];av=a+OFF;bv=b+OFF;k0=int(math.floor(av*FPS+1e-6));n=int(math.ceil(bv*FPS-1e-6))-k0
    return {'k':k,'k0':k0,'n':n,'ain':av,'aend':bv,'text':text}
if sys.argv[1]=='extract':
    need=sorted({f for k in PC for f in range(piece(k)['k0'],piece(k)['k0']+piece(k)['n'])});os.makedirs('pool',exist_ok=True)
    runs=[];s=need[0];p=s
    for f in need[1:]:
        if f!=p+1:runs.append((s,p));s=f
        p=f
    runs.append((s,p))
    for s,e in runs:
        n=e-s+1
        if all(os.path.exists(f'pool/{f:06d}.jpg') for f in range(s,e+1)):continue
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f"{(s-0.4)/FPS:.5f}",'-i',RAW,'-frames:v',str(n),'-vf',GRADE,'-q:v','3','-start_number',str(s),'pool/%06d.jpg'],check=True)
    print('pool frames',len(need),'runs',len(runs),runs)
else:
    name=sys.argv[2];order=sys.argv[3].split(',');os.makedirs(name,exist_ok=True)
    o,_=sf.read(f'{AUD}/raw.48.wav');d,_=sf.read(f'{AUD}/raw.dn48.wav');d=d[480:];m=min(len(o),len(d));o=o[:m];d=d[:m]
    segs=[];voice=[];t0=0.0;f0=1
    for k in order:
        p=piece(k);a=p['k0']/FPS;L=int(round(p['n']/FPS*SR));i0=int(round(a*SR));x=0.45*o[i0:i0+L]+0.55*d[i0:i0+L];g=np.ones(L)
        j0=max(0,int(round((p['ain']-a)*SR)));j1=min(L,int(round((p['aend']-a)*SR)));fi=int(0.008*SR);fo=int(0.014*SR)
        g[:j0]=0;g[j0:j0+fi]=np.linspace(0,1,fi)**1.5;g[j1:]=0;g[j1-fo:j1]=np.minimum(g[j1-fo:j1],np.linspace(1,0,fo)**1.5)
        voice.append(x*g);segs.append({'k':k,'k0':p['k0'],'n':p['n'],'t0':round(t0,5),'t1':round(t0+p['n']/FPS,5),'f0':f0,'a':a,'b':a+p['n']/FPS,'ain':p['ain'],'aend':p['aend'],'note':p['text']})
        t0+=p['n']/FPS;f0+=p['n']
    v=np.concatenate(voice);sf.write(f'{name}/voice_raw.wav',np.clip(v,-1,1),SR,subtype='PCM_16');json.dump(segs,open(f'{name}/segs_out.json','w'),indent=1)
    print(name,'frames',f0-1,'dur',round(t0,3))
