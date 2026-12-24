import {X,W,HH,cl,lerp,seg,eo,eo5,eio,S,start,at,shot,font,face,cut,fr,logo,END} from './nlib.js';
const Y='#F6EC12',G='contrast(1.07) saturate(1.1)';
await start('p1',[]);
const W8=await(await fetch('p1_words.json')).json();
const CUT={};for(const d of['s1','s3','s4'])for(const n of['all','sub'])CUT[d+n]=await createImageBitmap(await(await fetch(`cut/${d}_${n}.png`)).blob());
const last=id=>S[id].f1-S[id].f0-1;
// house caption: Inter caps, active word in brand yellow
function capn(f,y=1470){const g=W8.find(g=>f>=g.a&&f<g.b);if(!g)return;const s=.82+.18*eo(cl((f-g.a+1)/3));X.save();font(X,'800 64px Inter',0,'left');const sp=X.measureText(' ').width,ws=g.w.map(w=>X.measureText(w.t).width),tot=ws.reduce((a,b)=>a+b,0)+sp*(ws.length-1);X.translate(540,y);X.scale(s,s);let x=-tot/2;let on=0;g.w.forEach((w,i)=>{if(f>=w.a)on=i});X.lineJoin='round';X.lineWidth=13;X.strokeStyle='#000';X.shadowColor='rgba(0,0,0,.45)';X.shadowBlur=10;X.shadowOffsetY=4;g.w.forEach((w,i)=>{X.strokeText(w.t,x,0);x+=ws[i]+sp});X.shadowColor='transparent';x=-tot/2;g.w.forEach((w,i)=>{X.fillStyle=i===on?Y:'#fff';X.fillText(w.t,x,0);x+=ws[i]+sp});X.restore();
 if(g.who==='c'){X.save();font(X,'600 34px Inter',0);X.fillStyle='rgba(255,255,255,.85)';X.shadowColor='rgba(0,0,0,.8)';X.shadowBlur=12;X.fillText('Client, voice changed',540,y+72);X.restore()}}
function top(lines,k,n,y=300){const p=eo(cl((k+1)/4)),o=cl((n-k)/4);X.save();X.globalAlpha=o;X.translate(540,y);X.scale(lerp(.88,1,p),lerp(.88,1,p));font(X,'800 80px Inter',-1);X.lineJoin='round';X.lineWidth=14;X.strokeStyle='#000';X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=14;X.shadowOffsetY=5;lines.forEach((t,i)=>X.strokeText(t,0,i*98));X.shadowColor='transparent';X.fillStyle='#fff';lines.forEach((t,i)=>X.fillText(t,0,i*98));X.restore()}
// site style type: small tracked yellow label, big tight white line
function title(lab,big,k,x,y,size){const a=eo5(cl((k-3)/12)),b=eo5(cl((k-5)/14));X.save();font(X,'800 38px Inter',7,'left');X.fillStyle=Y;X.globalAlpha=a;X.fillText(lab,x+4,y+(1-a)*30);X.globalAlpha=b;font(X,`900 ${size}px Inter`,-size*.055,'left','top');X.fillStyle='#fff';X.wordSpacing='14px';X.fillText(big,x,y+42+(1-b)*70);X.wordSpacing='0px';X.restore()}
const CAM={s1:{a:{cx:560,cy:760,z:1.42},b:{cx:545,cy:800,z:1.13}},s3:{a:{cx:500,cy:960,z:1.49},b:{cx:560,cy:1010,z:1.16}},s4:{a:{cx:560,cy:800,z:1.45},b:{cx:560,cy:800,z:1.16}}};
async function freeze(d,k,n,lab,big,x,y,size){const u=eo5(cl(k/14)),A=CAM[d].a,B=CAM[d].b,p=k/n*.025,c={cx:lerp(A.cx,B.cx,u),cy:lerp(A.cy,B.cy,u),z:lerp(A.z,B.z,u)+p};const dim=`grayscale(${u}) contrast(${1+.05*u}) brightness(${lerp(1,.4,u)})`;
 await shot(X,d,last(d),c,{filter:dim});title(lab,big,k,x,y,size);
 await shot(X,d,last(d),c,{im:CUT[d+'all'],filter:`grayscale(${u}) brightness(${lerp(1,.46,u)})`});await shot(X,d,last(d),c,{im:CUT[d+'sub'],filter:G})}
const vig=(()=>{const c=document.createElement('canvas');c.width=W;c.height=HH;const x=c.getContext('2d'),g=x.createRadialGradient(540,930,700,540,960,1280);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.42)');x.fillStyle=g;x.fillRect(0,0,W,HH);return c})();
window.render=async f=>{X.setTransform(1,0,0,1,0,0);X.filter='none';X.globalAlpha=1;X.clearRect(0,0,W,HH);const s=at(f),k=f-s.f0,n=s.f1-s.f0,id=s.id,V=()=>X.drawImage(vig,0,0),q=k/n;
 const ST={s1:[560,760,1.36,1.42],s2:[480,780,1.5,1.55],s4:[560,800,1.39,1.45],w1:[560,760,1.42,1.48],w2:[400,800,1.7,1.75],w4:[540,700,1.42,1.48],g1:[430,640,1.62,1.68],g2:[600,660,1.4,1.46],g3:[560,680,1.5,1.56]};
 const CF='contrast(1.1) saturate(1.05) brightness(1.03)';
 if(id==='s3'){const b=k>=66;await shot(X,id,k,b?{cx:500,cy:960,z:1.45+(k-66)*.0011}:{cx:560,cy:900,z:1.2+k*.0008},{filter:G});V()}
 else if(ST[id]){const c=ST[id];await shot(X,id,k,{cx:c[0],cy:c[1],z:lerp(c[2],c[3],q)},{filter:G+(id==='s4'?' brightness(1.12)':'')});V()}
 else if(id==='w3'){await shot(X,id,k,k<40?{cx:470,cy:640,z:1.4+k*.0012}:{cx:400,cy:600,z:1.8+(k-40)*.0012},{filter:G});V()}
 else if(id==='z1')await freeze('s1',k,n,'LINE ONE','THE HOOK',62,262,190);
 else if(id==='z2')await freeze('s3',k,n,'THE MIDDLE','ALL THEIRS',62,300,176);
 else if(id==='z3')await freeze('s4',k,n,'LINE TWO','THE CTA',62,200,236);
 else if(id==='c1'||id==='c2'||id==='c3'){const z=id==='c1'?lerp(1.3,1.36,q):id==='c2'?lerp(1.42,1.48,q):lerp(1.6,1.72,q);await shot(X,id,k,{...face(id,k,z,0,id==='c3'?60:20)},{filter:CF});V()}
 else if(id==='r1'){await shot(X,id,k,face(id,k,1.3,-40,40),{filter:CF});V()}
 else if(id==='r2'){const c=face(id,k,lerp(1.16,1.2,q),150,-170);await shot(X,id,k,c,{filter:CF+' brightness(.62) saturate(.5)'});title('ALL YOU WRITE','HOOK',k,62,240,330);const b=eo5(cl((k-17)/12));X.save();X.globalAlpha=b;font(X,'900 330px Inter',-17,'left','top');X.fillStyle='#fff';X.fillText('+ CTA',62,570+(1-b)*70);X.restore();await shot(X,id,k,c,{im:await cut(id,k),filter:CF});V()}
 else if(id==='end'){const im=await fr('g3',last('g3'));X.fillStyle='#000';X.fillRect(0,0,W,HH);X.filter='blur(26px) brightness(.13) saturate(.6)';X.drawImage(im,-80,-140,W+160,HH+280);X.filter='none';const p=(a)=>cl((k-a)/5);
  X.save();const s1=lerp(.8,1,eo(p(2)));X.globalAlpha=p(2);X.translate(540,700);X.scale(s1,s1);X.fillStyle=Y;X.fillRect(-238,-50,476,100);font(X,'800 53px Inter',0);X.fillStyle='#000';X.fillText('BRAND OWNERS',0,3);X.restore();
  X.save();X.globalAlpha=p(8);font(X,'800 70px Inter',0);X.fillStyle='#fff';X.fillText('This is what a',540,889);X.fillText('street ad looks like.',540,973);X.globalAlpha=p(17);font(X,'800 51px Inter',0);X.fillStyle=Y;X.fillText('Results at stradvert.org/proof',540,1192);X.globalAlpha=p(4);logo(X,540,1465,420);X.restore()}
 if(id==='s1')top(['There are only 2 lines','in this ad. Spot them.'],k,n);
 if(id==='c1')top(['Then my client','asked for this'],k,n);if(id==='w1'||id==='w2')top(['Same 2 lines.','New strangers.'],f-S.w1.f0,S.w2.f1-S.w1.f0);
 if(id!=='end')capn(f,id==='r2'?1560:1470)};
window.ready=true;
