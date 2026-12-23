import * as L from './lib.js';
export const {X,W,HH,cl,lerp,seg,eo,eo5,ei,eio,back,hash,S,fr,ma,trk,mkc,cv,rr,logo,finish,flash,shake}=L;
export let END,CAP=[];
export async function start(v,caps){await L.load(v,[]);END=L.END;for(const x of['600 60px Cin','900 60px Cin','400 60px Bas','700 60px Bas','italic 400 60px Bas','400 60px Mark','800 60px Bar','italic 800 60px Bar'])await document.fonts.load(x);
 CAP=caps.map(([id,a,b,t,o])=>{const s=S[id];return{a:s.f0+Math.round((a-s.a)*30),b:Math.min(s.f0+Math.round((b-s.a)*30),s.f1),t,who:s.who,...(o||{})}});for(let i=0;i<CAP.length-1;i++){const g=CAP[i+1].a-CAP[i].b;if(g>0&&g<9)CAP[i].b=CAP[i+1].a}}
export const at=f=>Object.values(S).find(s=>f>=s.f0&&f<s.f1);
export const cap=f=>CAP.find(c=>f>=c.a&&f<c.b);
// footage with a camera: cx, cy in 1080x1920 picture space, z zoom, blur px, handheld h
export async function shot(x,id,k,c,o={}){const h=c.h||0,g=c.g||0,wob=(s,a)=>(Math.sin(g*.071*s+a)+.6*Math.sin(g*.137*s+a*2.3)+.3*Math.sin(g*.31*s+a*4))*h;const z=c.z*(1+(h?.006:0));let cx=c.cx+wob(1,1)/z,cy=c.cy+wob(1.13,4)/z;const hw=W/2/z,hh=HH/2/z;cx=cl(cx,hw,W-hw);cy=cl(cy,hh,HH-hh);
 const im=o.im||await(o.ma?ma:fr)(id,k);x.save();x.imageSmoothingQuality='high';x.filter=(o.filter||'none')+(c.blur>.4?` blur(${c.blur}px)`:'');x.translate(W/2+(c.sx||0),HH/2+(c.sy||0));x.rotate((c.r||0)+(h?wob(.6,2)*.00025:0));x.scale(z,z);x.translate(-cx,-cy);x.drawImage(im,0,0,W,HH);x.restore();x.filter='none';return{cx,cy,z}}
const CT=mkc();export async function cut(id,k){const c=CT.getContext('2d');c.globalCompositeOperation='copy';c.drawImage(await ma(id,k),0,0,W,HH);c.globalCompositeOperation='source-in';c.drawImage(await fr(id,k),0,0,W,HH);c.globalCompositeOperation='source-over';return CT}
export function font(x,f,ls=0,al='center',bl='middle'){x.font=f;x.letterSpacing=ls+'px';x.textAlign=al;x.textBaseline=bl}
export function wrap(x,t,max){const o=[];for(const p of t.split('|')){let l='';for(const w of p.split(' ')){const n=l?l+' '+w:w;if(x.measureText(n).width>max&&l){o.push(l);l=w}else l=n}o.push(l)}if(o.length===2&&!t.includes('|')){const w=t.split(' ');let b=null;for(let i=1;i<w.length;i++){const a=w.slice(0,i).join(' '),c=w.slice(i).join(' '),m=Math.max(x.measureText(a).width,x.measureText(c).width);if(!b||m<b.m)b={m,a,c}}return[b.a,b.c]}return o}
export const face=(id,k,z,ox=0,oy=0)=>{const t=trk(id,k);return{cx:t.x+ox,cy:t.y+oy,z}};
