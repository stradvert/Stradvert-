import {createFrame,clearFrame,createFx,composite,hex} from './px/core/index.js';
export const W=1080,HH=1920,YEL='#ffe600',RED='#ff3b3b',GRN='#2bff88',INKC='#0a0d16';
export const cv=document.getElementById('c'),X=cv.getContext('2d');
export const mkc=(w=W,h=HH)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,seg=(f,a,b)=>cl((f-a)/(b-a));
export const eo=t=>1-Math.pow(1-cl(t),3),eo5=t=>1-Math.pow(1-cl(t),5),ei=t=>cl(t)**3,eio=t=>{t=cl(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
export const back=t=>{t=cl(t);const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(t-1,3)+c1*Math.pow(t-1,2)};
export const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const cache=new Map();export function img(u){if(cache.has(u))return cache.get(u);const p=fetch(u).then(r=>{if(!r.ok)throw new Error('404 '+u);return r.blob()}).then(b=>createImageBitmap(b));cache.set(u,p);if(cache.size>40){const k=cache.keys().next().value;cache.get(k).then(b=>b.close&&b.close()).catch(()=>{});cache.delete(k)}return p}
export const S={};let CAPS=[];export let VID,END,TRK={};let logoA,logoT,noise;
export async function load(vid,caps){VID=vid;const e=await (await fetch(vid+'_edl.json')).json();END=e.end;for(const s of e.segs)S[s.id]=s;TRK=await fetch(vid+'_trk.json').then(r=>r.ok?r.json():{}).catch(()=>({}));
  // captions: [segId, srcIn, srcOut, text]
  CAPS=caps.map(([id,a,b,t,o])=>{const s=S[id];return{a:s.f0+Math.round((a-s.a)*30),b:s.f0+Math.round((b-s.a)*30),t,who:s.who,...(o||{})}});
  for(let i=0;i<CAPS.length-1;i++){const g=CAPS[i+1].a-CAPS[i].b;if(g>0&&g<9)CAPS[i].b=CAPS[i+1].a}
  const ld=u=>fetch(u).then(r=>r.blob()).then(b=>createImageBitmap(b));logoA=await ld('logo_arrow.png');logoT=await ld('logo_text.png');
  noise=mkc(270,480);const nx=noise.getContext('2d'),id=nx.createImageData(270,480);for(let i=0;i<id.data.length;i+=4){const v=128+(hash(i)-.5)*150;id.data[i]=id.data[i+1]=id.data[i+2]=v;id.data[i+3]=255}nx.putImageData(id,0,0);
  for(const x of['400 100px Anton','900 60px Inter','800 60px Inter','600 60px Inter'])await document.fonts.load(x)}
// ---- footage
const pad4=n=>String(n).padStart(4,'0');
export const fr=(id,k)=>{const s=S[id],n=s.f1-s.f0;return img(`fr/${VID}/${id}/${pad4(cl(Math.round(k),0,n-1)+1)}.jpg`)};
export const ma=(id,k)=>{const s=S[id],n=s.f1-s.f0;return img(`ma/${VID}/${id}/${pad4(cl(Math.round(k),0,n-1)+1)}.png`)};
export const trk=(id,k)=>{const t=TRK[id];return t?t[cl(Math.round(k),0,t.length-1)]:{x:600,y:760,top:560}};
const CUTC=mkc();export async function cutout(id,k,dst=CUTC){const c=dst.getContext('2d');c.globalCompositeOperation='copy';c.drawImage(await ma(id,k),0,0,W,HH);c.globalCompositeOperation='source-in';c.drawImage(await fr(id,k),0,0);c.globalCompositeOperation='source-over';return dst}
export function camFix(c){const hw=W/2/c.z,hh=HH/2/c.z;c.cx=cl(c.cx,hw,W-hw);c.cy=cl(c.cy,hh,HH-hh);return c}
export function applyCam(x,c){x.translate(W/2+(c.sx||0),HH/2+(c.sy||0));x.rotate(c.r||0);x.scale(c.z,c.z);x.translate(-c.cx,-c.cy)}
export const GRADE='contrast(1.12) saturate(1.18) brightness(1.04)';
export async function foot(x,id,k,cam,o={}){camFix(cam);x.save();x.filter=o.filter||GRADE;applyCam(x,cam);x.drawImage(await fr(id,k),0,0);x.restore();x.filter='none';
  if(o.dim){x.fillStyle=`rgba(8,9,20,${o.dim})`;x.fillRect(0,0,W,HH)}
  if(o.tint){x.save();x.globalCompositeOperation='multiply';x.fillStyle=o.tint;x.fillRect(0,0,W,HH);x.restore()}
  if(o.behind){o.behind(x);const c=await cutout(id,k);x.save();x.filter=o.filter||GRADE;applyCam(x,cam);if(o.outline)sticker(x,c,o.outline,o.oc||'#fff');x.drawImage(c,0,0);x.restore();x.filter='none'}
  if(o.front)o.front(x)}
const SIL=mkc();export function sticker(x,c,w,col){const s=SIL.getContext('2d');s.globalCompositeOperation='copy';s.drawImage(c,0,0);s.globalCompositeOperation='source-in';s.fillStyle=col;s.fillRect(0,0,W,HH);const f=x.filter;x.filter='none';for(let i=0;i<20;i++){const a=i/20*6.2832;x.drawImage(SIL,Math.cos(a)*w,Math.sin(a)*w)}x.filter=f}
export const head=(id,k,z,ox=0,oy=0)=>{const t=trk(id,k);return{cx:t.x+ox,cy:t.y+oy,z}};
// ---- pixels
export class Pix{constructor(w,h,s){this.w=w;this.h=h;this.s=s;this.F=createFrame(w,h);this.c=mkc(w,h);this.x=this.c.getContext('2d');this.id=this.x.createImageData(w,h);this.bg=null}
  clear(){clearFrame(this.F);return this.F}
  flush(bg=this.bg,k=1){composite(this.F,this.id.data,bg,k);this.x.putImageData(this.id,0,0)}
  draw(x,dx=0,dy=0,s=this.s){x.save();x.imageSmoothingEnabled=false;x.drawImage(this.c,Math.round(dx),Math.round(dy),this.w*s,this.h*s);x.restore()}}
const FX=new Map();
export function fxAt(key,mod,opts,t,F,layer){if(t<0)return;let i=FX.get(key);if(!i||t<i.t-1e-4){i=createFx(mod,opts);FX.set(key,i)}while(i.t<t-1e-4)i.update(Math.min(1/30,t-i.t));if(opts.x!==undefined){i.options.x=opts.x;i.options.y=opts.y}if(!i.done()||mod.meta.loop)i.draw(F,layer)}
// ---- type
export function big(x,t,px,py,size,o={}){const k=o.k==null?99:o.k;if(k<0)return;const s=1+(o.pop==null?.7:o.pop)*(1-eo5(k/5));x.save();x.translate(px,py);x.rotate(o.rot||0);x.scale(s*(o.sx||1),s);x.globalAlpha*=cl(k/2+.4)*(o.alpha==null?1:o.alpha);
  x.font=`400 ${size}px Anton`;x.textAlign=o.align||'center';x.textBaseline='middle';if(o.ls)x.letterSpacing=o.ls+'px';if(o.max){const w=x.measureText(t).width;if(w>o.max)x.scale(o.max/w,o.max/w)}
  if(o.stroke){x.lineJoin='round';x.lineWidth=o.stroke;x.strokeStyle=o.sc||INKC;x.strokeText(t,0,0)}
  if(o.shadow!==false){x.shadowColor='rgba(0,0,0,.5)';x.shadowBlur=30;x.shadowOffsetY=10}
  if(o.outline){x.lineWidth=o.outline;x.strokeStyle=o.color||'#fff';x.lineJoin='round';x.strokeText(t,0,0)}else{x.fillStyle=o.color||'#fff';x.fillText(t,0,0)}x.restore()}
export const rr=(x,a,b,w,h,r)=>{x.beginPath();x.roundRect(a,b,w,h,r)};
export function label(x,t,px,py,size,o={}){x.save();x.translate(px,py);x.rotate(o.rot||0);const s=o.k==null?1:back(cl(o.k/7));if(s<=0){x.restore();return}x.scale(s,s);x.font=`${o.w||900} ${size}px Inter`;x.letterSpacing=(o.ls||0)+'px';x.textBaseline='middle';const w=x.measureText(t).width+size*1.1,h=size*1.75,x0=o.align==='left'?0:-w/2;x.shadowColor='rgba(0,0,0,.4)';x.shadowBlur=20;x.shadowOffsetY=8;x.fillStyle=o.bg||YEL;rr(x,x0,-h/2,w,h,o.r==null?10:o.r);x.fill();x.shadowColor='transparent';x.fillStyle=o.color||INKC;x.textAlign='left';x.fillText(t,x0+size*.55,size*.04);x.restore()}
export function caption(x,f,yy=1310,o={}){const c=CAPS.find(c=>f>=c.a&&f<c.b);if(!c)return;const k=f-c.a;let size=o.size||80;const client=c.who==='c',max=o.max||900;x.save();
  const toks=[];let em=false;for(const p of c.t.split('*')){for(const w of p.split(' ').filter(Boolean))toks.push({w:w.toUpperCase(),em});em=!em}
  const lines=()=>{x.font=`900 ${size}px Inter`;x.letterSpacing='-1px';for(const t of toks)t.wd=x.measureText(t.w).width;const g=size*.26,L=[[]];let w=0;for(const t of toks){if(w+t.wd>max&&L[L.length-1].length){L.push([]);w=0}L[L.length-1].push(t);w+=t.wd+g}return L};
  let L=lines();while((L.length>2||L.some(l=>l.reduce((a,t)=>a+t.wd+size*.26,0)-size*.26>max))&&size>40){size-=3;L=lines()}
  const s=1+.14*(1-eo5(k/4));x.translate(o.x||W/2,yy);x.scale(s,s);x.textBaseline='middle';x.textAlign='left';x.lineJoin='round';
  L.forEach((l,i)=>{let tw=l.reduce((a,t)=>a+t.wd,0)+(l.length-1)*size*.26,px=-tw/2;const y=(i-(L.length-1)/2)*size*1.14;for(const t of l){x.shadowColor='rgba(0,0,0,.55)';x.shadowBlur=16;x.shadowOffsetY=6;x.lineWidth=size*.2;x.strokeStyle='#07090f';x.strokeText(t.w,px,y);x.shadowColor='transparent';x.fillStyle=t.em?(client?'#7fe3ff':YEL):'#fff';x.fillText(t.w,px,y);px+=t.wd+size*.26}});x.restore();
  if(client){x.save();x.font='800 28px Inter';x.letterSpacing='2px';const lab='CLIENT  (VOICE CHANGED)',w=x.measureText(lab).width+104,h=54,x0=(o.x||W/2)-w/2,y0=yy-L.length*size*.57-h-26;x.fillStyle='rgba(8,10,18,.86)';rr(x,x0,y0,w,h,27);x.fill();x.fillStyle='#7fe3ff';for(let i=0;i<5;i++){const hh=10+22*Math.abs(Math.sin(f*.55+i*1.3));x.fillRect(x0+26+i*9,y0+h/2-hh/2,5,hh)}x.fillStyle='#fff';x.textBaseline='middle';x.fillText(lab,x0+84,y0+h/2+2);x.restore()}}
export function finish(x,f,v=.34){const g=x.createRadialGradient(W/2,HH*.47,HH*.3,W/2,HH*.5,HH*.74);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${v})`);x.fillStyle=g;x.fillRect(0,0,W,HH);x.save();x.globalCompositeOperation='overlay';x.globalAlpha=.11;x.drawImage(noise,-hash(f)*200,-hash(f+.5)*200,W+220,HH+220);x.restore()}
export const punch=k=>1+.1*(1-eo5(k/6));
export function shake(k,p=1,n=12){if(k<0||k>n)return[0,0];const d=Math.exp(-k*.32)*p;return[Math.sin(k*2.9+1)*28*d,Math.cos(k*3.7)*22*d]}
export function flash(x,k,a=.6,c='255,255,255'){if(k<0||k>4)return;x.fillStyle=`rgba(${c},${a*(1-k/5)})`;x.fillRect(-200,-200,W+400,HH+400)}
export function bar(x,x0,y,w,h,v,o={}){const sk=12,P=(a,b)=>{x.beginPath();x.moveTo(a+sk,y);x.lineTo(b+sk,y);x.lineTo(b-sk,y+h);x.lineTo(a-sk,y+h);x.closePath()};x.save();x.shadowColor='rgba(0,0,0,.6)';x.shadowBlur=18;x.shadowOffsetY=6;x.fillStyle='rgba(8,10,18,.85)';P(x0-6,x0+w+6);x.fill();x.shadowColor='transparent';const g0=o.ghost;if(g0>v){x.fillStyle='#fff';if(o.right)P(x0+w*(1-g0),x0+w);else P(x0,x0+w*g0);x.fill()}if(v>.003){x.fillStyle=o.c||YEL;if(o.right)P(x0+w*(1-v),x0+w);else P(x0,x0+w*v);x.fill()}x.strokeStyle='#fff';x.lineWidth=4;P(x0-6,x0+w+6);x.stroke();if(o.name){x.font=`400 ${o.ns||50}px Anton`;x.letterSpacing='2px';x.textBaseline='alphabetic';x.shadowColor='rgba(0,0,0,.7)';x.shadowBlur=10;x.fillStyle=o.nc||'#fff';x.textAlign=o.right?'right':'left';x.fillText(o.name,o.right?x0+w:x0,y-14)}x.restore()}
// mosaic wipe between footage and pixel world, p 0..1..0
const MO=mkc();export function mosaic(p){if(p<=.02)return;const n=Math.round(lerp(4,90,p)),w=Math.ceil(W/n),h=Math.ceil(HH/n),m=MO.getContext('2d');m.imageSmoothingEnabled=true;m.drawImage(cv,0,0,w,h);X.save();X.imageSmoothingEnabled=false;X.drawImage(MO,0,0,w,h,0,0,w*n,h*n);X.restore()}
export function logo(x,cx,cy,w){const h=w*logoT.height/logoT.width;x.drawImage(logoA,cx-w/2,cy-h/2,w,h);x.drawImage(logoT,cx-w/2,cy-h/2,w,h)}
export function rays(x,cx,cy,rot,a,b,n=18){x.save();x.translate(cx,cy);x.rotate(rot);x.fillStyle=a;x.fillRect(-2600,-2600,5200,5200);x.fillStyle=b;for(let i=0;i<n;i++){const t=i/n*6.2832,d=3.1416/n;x.beginPath();x.moveTo(0,0);x.lineTo(Math.cos(t)*2600,Math.sin(t)*2600);x.lineTo(Math.cos(t+d)*2600,Math.sin(t+d)*2600);x.fill()}x.restore()}
export {hex};
// arcade lettering: drawn tiny, hardened, scaled up with square pixels
const PT=new Map();
export function ptext(x,t,cx,cy,size,o={}){const q=o.q||6,key=[t,size,o.a,o.b,q,o.ink].join('|');let c=PT.get(key);if(!c){const s=Math.round(size/q);const m=mkc(4,4).getContext('2d');m.font=`400 ${s}px Anton`;m.letterSpacing='1px';const w=Math.ceil(m.measureText(t).width)+8,h=Math.ceil(s*1.35)+8;const g=mkc(w,h),k=g.getContext('2d',{willReadFrequently:true});k.font=m.font;k.letterSpacing='1px';k.textBaseline='middle';k.fillStyle='#fff';k.fillText(t,4,h/2);const d=k.getImageData(0,0,w,h),A=(X_,Y)=>X_>=0&&Y>=0&&X_<w&&Y<h&&d.data[(Y*w+X_)*4+3]>120;const out=k.createImageData(w,h),pa=s=>[parseInt(s.slice(1,3),16),parseInt(s.slice(3,5),16),parseInt(s.slice(5,7),16)],a=pa(o.a||'#fff7c2'),b=pa(o.b||'#ffb300'),ink=pa(o.ink||'#120a1e');
  let y0=h,y1=0;for(let Y=0;Y<h;Y++)for(let X_=0;X_<w;X_++)if(A(X_,Y)){y0=Math.min(y0,Y);y1=Math.max(y1,Y)}
  for(let Y=0;Y<h;Y++)for(let X_=0;X_<w;X_++){const i=(Y*w+X_)*4;let c=null;if(A(X_,Y)){const u=(Y-y0)/Math.max(1,y1-y0);c=u<.12?[255,255,255]:u<.5?a:b;if(Math.abs(u-.5)<.04)c=[255,255,255]}else{for(let dx=-1;dx<=1&&!c;dx++)for(let dy=-2;dy<=1;dy++)if(A(X_+dx,Y+dy)){c=ink;break}}if(c){out.data[i]=c[0];out.data[i+1]=c[1];out.data[i+2]=c[2];out.data[i+3]=255}}
  k.putImageData(out,0,0);c=g;PT.set(key,c)}
  const k=o.k==null?99:o.k;if(k<0)return;let z=1+(o.pop==null?1.2:o.pop)*(1-eo5(k/6));let w=c.width*q,h=c.height*q;if(o.max&&w>o.max){const r=o.max/w;w*=r;h*=r}x.save();x.translate(cx,cy);x.rotate(o.rot||0);x.scale(z,z);x.globalAlpha*=o.alpha==null?1:o.alpha;x.imageSmoothingEnabled=false;x.drawImage(c,-w/2,-h/2,w,h);x.restore()}
export const RCT=(x,c,a,b,w,h)=>{x.fillStyle=c;x.fillRect(a,b,w,h)};
// the series card every video ends on
export function nextCard(k,t1,trio,o={}){const u=eo5(k/8);X.save();X.globalAlpha=cl(k/4);X.fillStyle='#0a0616';X.fillRect(0,0,W,HH);rays(X,W/2,860,k*.006,'#150c2e','#1d1140',20);
 ptext(X,'NEXT FIGHT',540,330,170,{k,a:'#ffffff',b:'#b9c6ff'});
 // mystery figure
 const bw=430,bh=560,x0=540-bw/2,y0=470,pu=.5+.5*Math.sin(k*.25);X.shadowColor=`rgba(255,59,59,${.5+.4*pu})`;X.shadowBlur=70;X.fillStyle='#2a0f22';X.fillRect(x0,y0,bw,bh);X.shadowColor='transparent';X.strokeStyle='#ff3b3b';X.lineWidth=12;X.strokeRect(x0,y0,bw,bh);X.save();X.beginPath();X.rect(x0+6,y0+6,bw-12,bh-12);X.clip();X.fillStyle='#07030f';const q=14,dr=(a,b,w,h)=>X.fillRect(x0+a*q,y0+b*q+Math.round(pu)*4,w*q,h*q);dr(9,9,13,3);dr(8,12,15,9);dr(12,21,7,3);dr(4,24,23,18);X.fillStyle='#ff3b3b';if((k%40)>3){dr(11,15,3,2);dr(17,15,3,2)}X.restore();
 ptext(X,'RYAN VS ???',540,1150,210,{k:k-5,max:960,b:'#ff3b3b',a:'#ffd9d9'});
 if(k>12)ptext(X,'FOLLOW TO SEE WHO',540,1340,130,{k:k-12,max:940});
 if(k>16){logo(X,540,1500,330);label(X,'stradvert.org/proof',540,1655,36,{bg:'#fff',w:800})}X.restore();if(k<4)flash(X,k,.7)}

// shake the picture without ever showing its edge
export const jolt=([a,b])=>{if(!a&&!b)return;const s=1.004+Math.max(2*Math.abs(a)/W,2*Math.abs(b)/HH);X.translate(W/2+a,HH/2+b);X.scale(s,s);X.translate(-W/2,-HH/2)};
