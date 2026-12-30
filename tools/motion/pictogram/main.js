// Stradvert "ship" explainer: monochrome pictogram world + footage card
// FIG: every number and client label on screen. The repo is public, so the real figures are not kept here:
// fill these from the screenshot for the job (stradvert-proof-vault), and every one must be said in the narration.
const FIG={views:10000,spend0:'£0',watch:20.0,noskip:80.0,otherA:'€100',otherB:'€200',spend:100000,roas:'2.00',client:'Client name',since:'Live since month'};
// URL: the end card link. CLAUDE.md rule 2: stradvert.org only, a path (/proof) only when Ryan approves it for the job.
const URL='stradvert.org';
const W=1080,H=1920,FPS=30,END=1326;
const c=document.getElementById('c'),X=c.getContext('2d');
const mk=(w=W,h=H)=>{const k=document.createElement('canvas');k.width=w;k.height=h;return k};
const G=mk(),BG=mk(),BL=mk();let x=G.getContext('2d');
const NOISE=[];
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,t)=>a+(b-a)*t;
const eo=t=>1-Math.pow(1-cl(t),3),eio=t=>{t=cl(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
const back=t=>{t=cl(t);const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(t-1,3)+c1*Math.pow(t-1,2)};
const P=(t,t0,d=.3)=>cl((t-t0)/d);            // linear progress
const fmt=n=>Math.round(n).toLocaleString('en-GB');
const F=(w,s)=>`${w} ${s}px Inter`;

// ---------- timing (seconds) ----------
const VO=[3.50,7.95,12.91,16.48,22.21,27.22,33.91,39.28];
const SC={A:[3.5,7.85],B:[7.85,12.8],C:[12.8,22.1],D:[22.1,27.1],E:[27.1,33.8],F:[33.8,39.15],G:[39.15,44.3]};
const CARD_BIG={x:130,y:540,w:820,h:786},CARD_SM={x:240,y:250,w:600,h:575};

// ---------- footage ----------
const cache=new Map();
function img(n){n=cl(Math.round(n),1,1192);if(cache.has(n))return cache.get(n);
  const p=new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src='v/'+String(n).padStart(4,'0')+'.jpg'});
  cache.set(n,p);if(cache.size>40)cache.delete(cache.keys().next().value);return p}
// world time -> source time in hook3.mp4
function src(t){
  if(t<1.27)return 19.47+t;
  if(t<2.2)return 5.07+(t-1.27);
  if(t<12.9)return 20.74+(t-2.2);
  if(t<16.48)return 10.4+(t-12.9);
  if(t<17.8)return 16.5+(t-16.48);
  if(t<20.1)return 4.8+(t-17.8);
  return 31.6+(t-20.1)}

// ---------- primitives ----------
function rr(k,a,b,w,h,r){k.beginPath();k.roundRect(a,b,w,h,r)}
function glow(b,col='rgba(255,255,255,.55)'){x.shadowColor=col;x.shadowBlur=b}
function fx(p,fn,blur=14){if(p<=0)return;x.save();x.globalAlpha*=cl(p);if(p<1)x.filter=`blur(${((1-p)*blur).toFixed(2)}px)`;fn();x.restore()}
function label(s,px,py,size=20,a=.8,al='center',sp=4,w=600){x.save();x.font=F(w,size);x.letterSpacing=sp+'px';x.textAlign=al;x.textBaseline='alphabetic';x.fillStyle=`rgba(255,255,255,${a})`;x.fillText(s.toUpperCase(),px,py);x.restore()}
function num(s,px,py,size=100,al='left',a=1){x.save();x.font=F(800,size);x.letterSpacing='-1px';x.textAlign=al;x.fillStyle=`rgba(255,255,255,${a})`;glow(26,'rgba(255,255,255,.45)');x.fillText(s,px,py);x.restore()}
function pill(s,cx,cy,p,size=24){if(p<=0)return;x.save();x.font=F(600,size);x.letterSpacing='4px';const tw=x.measureText(s.toUpperCase()).width;const w=tw+64,h=size*2.3;
  const e=eo(p);x.translate(cx,cy);x.scale(lerp(.82,1,e),1);x.globalAlpha*=cl(p*1.4);if(p<1)x.filter=`blur(${((1-e)*16).toFixed(2)}px)`;
  glow(46,'rgba(255,255,255,.7)');x.fillStyle='#f4f4f4';rr(x,-w/2,-h/2,w,h,h/2);x.fill();x.shadowBlur=0;
  x.fillStyle='#1a1a1a';x.textAlign='center';x.textBaseline='middle';x.fillText(s.toUpperCase(),2,1);x.restore()}
function ground(y,a,b,p=1,al=.55){if(p<=0)return;x.save();x.strokeStyle=`rgba(255,255,255,${al})`;x.lineWidth=2.5;x.setLineDash([14,10]);x.beginPath();x.moveTo(a,y);x.lineTo(lerp(a,b,eo(p)),y);x.stroke();x.restore()}
// pictogram figure. tone: 0 grey .. 1 white-glow ; arms: 0 none, up 0..1 ; alpha
function fig(cx,gy,h,o={}){const tone=o.tone??0,al=o.alpha??1,up=o.up??0;if(al<=0)return;
  const r=h*.165,bw=h*.40,bh=h*.60,by=gy-bh,hy=gy-h+r;
  x.save();x.globalAlpha*=al;
  const top=Math.round(lerp(226,255,tone)),bot=Math.round(lerp(120,255,tone));
  const gr=x.createLinearGradient(0,gy-h,0,gy);gr.addColorStop(0,`rgb(${top},${top},${top})`);gr.addColorStop(1,`rgb(${bot},${bot},${bot})`);
  if(tone>.05)glow(50*tone,`rgba(255,255,255,${.75*tone})`);
  x.fillStyle=gr;
  // arms
  if(up>0||o.point){x.strokeStyle=`rgb(${top},${top},${top})`;x.lineCap='round';x.lineWidth=h*.085;x.beginPath();
    if(up>0){const a=lerp(.5,-1.05,eo(up)),L=h*.36;for(const s of[-1,1]){const sx=cx+s*bw*.36,sy=by+h*.09;x.moveTo(sx,sy);x.lineTo(sx+s*Math.cos(a)*L*.8,sy+Math.sin(a)*L)}}
    if(o.point){const s=o.point,sx=cx+s*bw*.34,sy=by+h*.12;x.moveTo(sx,sy);x.lineTo(sx+s*h*.34,sy-h*.02+(o.py||0))}
    x.stroke()}
  // body: bell shape
  x.beginPath();const hw=bw/2;x.moveTo(cx-hw*1.08,gy);x.lineTo(cx-hw,by+hw*.9);x.quadraticCurveTo(cx-hw,by,cx-hw*.2,by);x.lineTo(cx+hw*.2,by);x.quadraticCurveTo(cx+hw,by,cx+hw,by+hw*.9);x.lineTo(cx+hw*1.08,gy);x.closePath();x.fill();
  // head
  const hg=x.createRadialGradient(cx-r*.3,hy-r*.35,r*.1,cx,hy,r);const ht=Math.round(lerp(245,255,tone)),hb=Math.round(lerp(170,255,tone));hg.addColorStop(0,`rgb(${ht},${ht},${ht})`);hg.addColorStop(1,`rgb(${hb},${hb},${hb})`);
  x.fillStyle=hg;x.beginPath();x.arc(cx,hy,r,0,7);x.fill();x.shadowBlur=0;
  if(o.tie){x.fillStyle='rgba(60,60,60,.9)';x.beginPath();x.moveTo(cx-h*.022,by+2);x.lineTo(cx+h*.022,by+2);x.lineTo(cx+h*.03,by+h*.2);x.lineTo(cx,by+h*.25);x.lineTo(cx-h*.03,by+h*.2);x.closePath();x.fill()}
  // floor glow
  if(tone>.3){x.globalAlpha*=.5*tone;const fg=x.createRadialGradient(cx,gy,0,cx,gy,h*.6);fg.addColorStop(0,'rgba(255,255,255,.5)');fg.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=fg;x.save();x.translate(cx,gy);x.scale(1,.12);x.beginPath();x.arc(0,0,h*.6,0,7);x.fill();x.restore()}
  x.restore()}
function box(a,b,w,h,r,p=1,lw=3){if(p<=0)return;x.save();x.globalAlpha*=cl(p);glow(22,'rgba(255,255,255,.45)');x.strokeStyle='#fff';x.lineWidth=lw;x.fillStyle='rgba(255,255,255,.035)';rr(x,a,b,w,h,r);x.fill();x.stroke();x.restore()}
function check(cx,cy,r,p){if(p<=0)return;const s=back(p);x.save();x.translate(cx,cy);x.scale(s,s);glow(26,'rgba(255,255,255,.7)');x.fillStyle='#fff';x.beginPath();x.arc(0,0,r,0,7);x.fill();x.shadowBlur=0;x.strokeStyle='#111';x.lineWidth=r*.2;x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(-r*.42,0);x.lineTo(-r*.1,r*.32);x.lineTo(r*.45,-r*.3);x.stroke();x.restore()}
function ring(cx,cy,r,p){if(p<=0)return;x.save();x.globalAlpha*=p*.5;x.strokeStyle='#fff';x.lineWidth=3;x.beginPath();x.arc(cx,cy,r,0,7);x.stroke();x.restore()}
function bubble(cx,cy,s,p,size=20){if(p<=0)return;x.save();x.font=F(700,size);x.letterSpacing='2px';const tw=x.measureText(s).width,w=tw+34,h=size*2.1;const e=back(p);x.translate(cx,cy+h/2+10);x.scale(e,e);x.translate(0,-h/2-10);x.globalAlpha*=cl(p*2);
  x.strokeStyle='#fff';x.lineWidth=3;x.fillStyle='rgba(10,10,10,.9)';glow(16,'rgba(255,255,255,.4)');rr(x,-w/2,-h/2,w,h,12);x.fill();x.stroke();
  x.beginPath();x.moveTo(-10,h/2-1);x.lineTo(-16,h/2+13);x.lineTo(4,h/2-1);x.fillStyle='rgba(10,10,10,1)';x.fill();x.shadowBlur=0;x.beginPath();x.moveTo(-10,h/2);x.lineTo(-16,h/2+13);x.lineTo(4,h/2);x.stroke();
  x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.fillText(s,1,1);x.restore()}
function stack(cx,gy,n,bw=150,bh=38,cur='€'){const gap=4;x.save();for(let i=0;i<Math.ceil(n);i++){const a=cl(n-i);const y=gy-(i+1)*(bh+gap)+gap;x.globalAlpha=a;glow(18,'rgba(255,255,255,.5)');x.fillStyle='#f6f6f6';rr(x,cx-bw/2,y+(1-a)*-14,bw,bh,6);x.fill();x.shadowBlur=0;
    x.fillStyle='#161616';x.fillRect(cx-13,y+(1-a)*-14,26,bh);x.fillStyle='#fff';x.font=F(800,bh*.62);x.textAlign='center';x.textBaseline='middle';x.fillText(cur,cx,y+bh/2+1+(1-a)*-14);
    x.strokeStyle='rgba(0,0,0,.18)';x.lineWidth=2;rr(x,cx-bw/2+10,y+7+(1-a)*-14,bw/2-30,bh-14,3);x.stroke();rr(x,cx+20,y+7+(1-a)*-14,bw/2-30,bh-14,3);x.stroke()}x.restore()}
function typed(s,px,py,size,p,al='left',t=0){const n=Math.floor(s.length*cl(p));const vis=s.slice(0,n);x.save();x.font=F(800,size);x.letterSpacing='1px';x.textAlign='left';x.fillStyle='#fff';glow(18,'rgba(255,255,255,.4)');
  const full=x.measureText(s).width;const sx=al==='center'?px-full/2:px;x.fillText(vis,sx,py);const cw=x.measureText(vis).width;x.shadowBlur=0;
  if(p>0&&(p<1||Math.floor(t*2.4)%2==0)){x.fillRect(sx+cw+6,py-size*.86,4,size*1.02)}x.restore()}
function stat(lab,val,px,py,size,al,p){fx(p,()=>{label(lab,px,py-size*1.02,20,.75,al,4);num(val,px,py,size,al)})}
function arrow(a,b,c2,d,p){if(p<=0)return;x.save();x.strokeStyle='#fff';x.lineWidth=4;x.lineCap='round';const ex=lerp(a,c2,eo(p)),ey=lerp(b,d,eo(p));x.beginPath();x.moveTo(a,b);x.lineTo(ex,ey);x.stroke();const an=Math.atan2(d-b,c2-a);x.beginPath();x.moveTo(ex,ey);x.lineTo(ex-14*Math.cos(an-.5),ey-14*Math.sin(an-.5));x.moveTo(ex,ey);x.lineTo(ex-14*Math.cos(an+.5),ey-14*Math.sin(an+.5));x.stroke();x.restore()}

// ---------- scenes ----------
const ROW=i=>190+i*78;                       // 10 viewers
function sceneA(t){
  pill('In one day',540,250,P(t,5.15,.3));
  // views counter
  const cp=eo(P(t,3.62,1.5));stat('Views',fmt(FIG.views*cp),130,455,104,'left',P(t,3.6,.3));
  stat('Ad spend',FIG.spend0,950,455,104,'right',P(t,6.55,.3));
  if(t>6.55)ring(905,418,lerp(40,130,eo(P(t,6.6,.6))),1-P(t,6.6,.6));
  ground(1500,110,970,P(t,3.75,.5));
  for(let i=0;i<10;i++){const p=P(t,3.9+i*.16,.28);if(p>0)fig(ROW(i),1500,92*back(p),{tone:i==4?.0:0,alpha:cl(p*2)})}
  fx(P(t,4.2,.3),()=>label('Viewers',540,1542,18,.6))}
function sceneB(t){
  pill('And they stayed',540,250,P(t,7.98,.3));
  const wp=eo(P(t,8.6,1.1));stat('Avg watch time',(FIG.watch*wp).toFixed(1)+'s',130,455,104,'left',P(t,8.5,.3));
  const sp=eo(P(t,10.8,.8));stat("Didn't skip",(FIG.noskip*sp).toFixed(1)+'%',950,455,104,'right',P(t,10.75,.3));
  // scrubber under card
  fx(P(t,8.45,.3),()=>{x.fillStyle='rgba(255,255,255,.16)';rr(x,190,1348,700,8,4);x.fill();x.save();glow(16);x.fillStyle='#fff';rr(x,190,1348,700*.5615*wp,8,4);x.fill();x.beginPath();x.arc(190+700*.5615*wp,1352,11,0,7);x.fill();x.restore();
    label('0s',130,1359,17,.6,'left',2);label('40s',950,1359,17,.6,'right',2)});
  ground(1500,110,970,1);
  for(let i=0;i<10;i++){const skip=i==2||i==7;const kp=P(t,10.85+ (skip?0:.03*i),.4);
    if(skip){fig(ROW(i),1500+eo(kp)*10,92,{tone:0,alpha:lerp(1,.16,eo(kp))});bubble(ROW(i),1383,'SKIP',P(t,10.9,.25)*(1-P(t,12.3,.3)),14)}
    else fig(ROW(i),1500,92,{tone:eo(kp)})}
  label('Viewers',540,1542,18,.6)}
function icoClock(cx,cy,r,t){x.save();x.strokeStyle='#fff';x.lineWidth=3.5;x.lineCap='round';glow(12);x.beginPath();x.arc(cx,cy,r,0,7);x.stroke();const a=t*5.2;x.beginPath();x.moveTo(cx,cy);x.lineTo(cx+Math.cos(a)*r*.68,cy+Math.sin(a)*r*.68);x.moveTo(cx,cy);x.lineTo(cx+Math.cos(a/12-1.2)*r*.42,cy+Math.sin(a/12-1.2)*r*.42);x.stroke();x.restore()}
function icoPerson(cx,cy,t){fig(cx-8,cy+30,60,{tone:.6});x.save();x.strokeStyle='#fff';x.lineWidth=3;rr(x,cx+10,cy-34,34,24,8);x.stroke();x.fillStyle='#fff';for(let i=0;i<3;i++){x.globalAlpha=.4+.6*(Math.floor(t*4)%3==i);x.beginPath();x.arc(cx+19+i*8,cy-22,2.6,0,7);x.fill()}x.restore()}
function icoQ(cx,cy){x.save();x.strokeStyle='#fff';x.lineWidth=3.5;glow(12);rr(x,cx-27,cy-27,54,54,12);x.stroke();x.fillStyle='#fff';x.font=F(800,34);x.textAlign='center';x.textBaseline='middle';x.fillText('?',cx,cy+2);x.restore()}
function sceneC(t){
  pill('Not polished',540,250,P(t,12.95,.3)*(1-P(t,14.0,.25)));
  // checklist
  const bp=P(t,14.75,.4);if(bp<=0)return;
  const bx=110,by=890,bw=860,bh=434;
  fx(bp,()=>{x.save();x.translate(0,(1-eo(bp))*30);box(bx,by,bw,bh,22);
    x.save();rr(x,bx,by,bw,bh,22);x.clip();x.fillStyle='#f2f2f2';x.fillRect(bx,by,bw,74);x.restore();
    x.save();x.font=F(600,22);x.letterSpacing='5px';x.fillStyle='#222';x.textAlign='center';x.textBaseline='middle';x.fillText('WHY PEOPLE STAYED',540,by+38);x.restore();
    const rows=[['A CLOCK IS TICKING',16.5,17.2],['A PERSON, NOT A BRAND',17.82,19.3],["YOU DON'T KNOW THE ENDING",20.15,21.2]];
    rows.forEach((r,i)=>{const ry=by+74+60+i*118;const rp=P(t,r[1],.3);const a=lerp(.28,1,rp);
      x.save();x.globalAlpha*=a;if(i==0)icoClock(bx+70,ry,26,t);if(i==1)icoPerson(bx+66,ry,t);if(i==2)icoQ(bx+70,ry);
      x.font=F(700,34);x.letterSpacing='1.5px';x.fillStyle='#fff';x.textBaseline='middle';x.textAlign='left';if(rp>0)glow(14,'rgba(255,255,255,.35)');x.fillText(r[0],bx+128,ry+2);x.restore();
      x.save();x.strokeStyle='rgba(255,255,255,.35)';x.lineWidth=3;x.beginPath();x.arc(bx+bw-62,ry,24,0,7);x.stroke();x.restore();
      check(bx+bw-62,ry,24,P(t,r[2],.3));
      if(i<2){x.fillStyle='rgba(255,255,255,.12)';x.fillRect(bx+30,ry+58,bw-60,2)}});
    x.restore()});
  const dn=P(t,21.25,.35);fx(dn,()=>label('3 of 3',540,1392,22,.8,'center',6))}
function brackets(a,b,w,h,L,p){if(p<=0)return;x.save();x.globalAlpha*=p;x.strokeStyle='#fff';x.lineWidth=3.5;x.lineCap='round';const g2=(1-eo(p))*40;a-=g2;b-=g2;w+=g2*2;h+=g2*2;
  for(const[sx,sy,dx,dy]of[[a,b,1,1],[a+w,b,-1,1],[a,b+h,1,-1],[a+w,b+h,-1,-1]]){x.beginPath();x.moveTo(sx+dx*L,sy);x.lineTo(sx,sy);x.lineTo(sx,sy+dy*L);x.stroke()}x.restore()}
function mic(px,py,s=1){x.save();x.translate(px,py);x.rotate(.38);x.scale(s,s);x.fillStyle='#fff';glow(14);rr(x,-13,-34,26,40,13);x.fill();x.shadowBlur=0;x.strokeStyle='#222';x.lineWidth=2.5;for(const yy of[-22,-13,-4]){x.beginPath();x.moveTo(-9,yy);x.lineTo(9,yy);x.stroke()}x.fillStyle='#d8d8d8';rr(x,-5,6,10,34,5);x.fill();x.restore()}
function sceneD(t){
  pill('Not luck',540,250,P(t,22.3,.3)*(1-P(t,23.35,.25)));
  const gy=1320;ground(gy,150,930,P(t,22.2,.5));
  const ip=P(t,22.25,.35),sp=P(t,22.5,.35);
  fx(ip,()=>{fig(400,gy,330,{tone:1,point:1,py:-26});mic(400+330*.2*.34+330*.34+8,gy-330*.60+330*.12-52,1.25)});
  fx(sp,()=>fig(700,gy,330,{tone:0}));
  fx(P(t,22.7,.3),()=>{label('Interviewer',400,gy+48,19,.8);label('Stranger',700,gy+48,19,.8)});
  // speech bubble with dots
  const bp=P(t,23.0,.3);if(bp>0){x.save();const e=back(bp);x.translate(760,880);x.scale(e,e);x.strokeStyle='#fff';x.lineWidth=3.5;x.fillStyle='rgba(10,10,10,.9)';glow(18);rr(x,-70,-42,140,78,24);x.fill();x.stroke();x.shadowBlur=0;x.beginPath();x.moveTo(-34,35);x.lineTo(-46,60);x.lineTo(-12,35);x.fillStyle='#0a0a0a';x.fill();x.beginPath();x.moveTo(-34,36);x.lineTo(-46,60);x.lineTo(-12,36);x.stroke();
    x.fillStyle='#fff';for(let i=0;i<3;i++){const ph=(t*3.2-i*.35)%1.6;const up=ph<.5?Math.sin(ph/.5*Math.PI)*8:0;x.beginPath();x.arc(-28+i*28,-3-up,7,0,7);x.fill()}x.restore()}
  // viewfinder
  const vp=P(t,23.4,.4);brackets(190,760,700,640,46,vp);
  fx(vp,()=>{x.save();x.fillStyle='#fff';if(Math.floor(t*2)%2==0){glow(16);x.beginPath();x.arc(228,728,8,0,7);x.fill()}x.restore();label('Rec',246,736,20,.9,'left',4);
    const s=Math.max(0,t-23.4);label('00:00:'+String(Math.floor(s)).padStart(2,'0')+':'+String(Math.floor(s%1*30)).padStart(2,'0'),890,736,20,.8,'right',3)});
  // structure box
  const xp=P(t,23.4,.35);fx(xp,()=>{box(150,330,780,170,20);label('The exact structure',540,384,19,.7,'center',5);typed('STREET INTERVIEW AD',540,462,48,P(t,23.75,.9),'center',t)});
  // chips
  const ch=[['A CLOCK',24.6],['A PERSON',25.1],['AN ENDING',25.75]];
  ch.forEach((k,i)=>{const p=P(t,k[1],.3);if(p<=0)return;const cx=250+i*290;fx(p,()=>{x.save();x.translate(0,(1-eo(p))*16);box(cx-125,1430,250,62,31,1,2.5);x.font=F(700,21);x.letterSpacing='2.5px';x.fillStyle='#fff';x.textAlign='left';x.textBaseline='middle';x.fillText(k[0],cx-98,1462);x.restore()});check(cx+92,1461,17,P(t,k[1]+.12,.3))})}
function sceneE(t){
  const gy=1400;pill('Same ad account',540,250,P(t,27.3,.3));
  ground(gy,110,970,P(t,27.15,.5));
  const sp=P(t,27.35,.35);
  fx(sp,()=>{stack(230,gy,1,130,36);stack(420,gy,1,130,36);label('Ad spend',230,gy-128,15,.6,'center',3);label('Ad spend',420,gy-128,15,.6,'center',3);num(FIG.otherA,230,gy-70,46,'center');num(FIG.otherB,420,gy-70,46,'center');
    label('Video ad',230,gy+44,18,.75);label('Video ad',420,gy+44,18,.75)});
  // tall stack
  const gp=eio(P(t,28.3,2.3));const n=1+14*gp;const bh=40,topY=gy-Math.ceil(n-.001)*(bh+4)+(1-cl(n-Math.floor(n-.001)))*0;
  const sTop=gy-n*(bh+4);
  fx(P(t,27.6,.35),()=>{stack(770,gy,n,170,bh);label('Street interview ad',770,gy+44,18,.95,'center',3,700);
    const up=P(t,30.75,.45);fig(770,sTop+2,150,{tone:1,up:up});
    label('Ad spend',770,sTop-290,20,.8,'center',5);num('€'+fmt(FIG.spend*gp),770,sTop-205,84,'center')});
  const rp=P(t,31.2,.35);stat('Roas',FIG.roas,325,860,96,'center',rp);
  fx(P(t,31.45,.3),()=>label(FIG.client,325,912,18,.6,'center',4));
  // still running
  const lp=P(t,32.4,.3);if(lp>0){pill('Still running',325,560,lp,22);x.save();x.globalAlpha=lp;const pu=(t*1.6)%1;x.strokeStyle=`rgba(255,255,255,${(1-pu)*.5})`;x.lineWidth=2.5;x.beginPath();x.arc(325,560,40+pu*46,0,7);x.stroke();x.restore();fx(P(t,32.7,.3),()=>label(FIG.since,325,628,17,.65,'center',4))}}
function feedCard(cy,kind,hot){const cx=540,w=340,h=250;x.save();if(kind==1){x.strokeStyle=`rgba(255,255,255,${lerp(.75,1,hot)})`;x.lineWidth=3;x.fillStyle=`rgba(255,255,255,${lerp(.07,.16,hot)})`;if(hot>0)glow(40*hot,'rgba(255,255,255,.8)');rr(x,cx-w/2,cy-h/2,w,h,22);x.fill();x.stroke();x.shadowBlur=0;x.font=F(800,34);x.letterSpacing='3px';x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.fillText('YOUR AD',cx,cy)}
  else{x.strokeStyle='rgba(255,255,255,.28)';x.lineWidth=2.5;rr(x,cx-w/2,cy-h/2,w,h,22);x.stroke();x.fillStyle='rgba(255,255,255,.14)';x.beginPath();x.arc(cx-w/2+44,cy-h/2+44,18,0,7);x.fill();rr(x,cx-w/2+76,cy-h/2+34,150,10,5);x.fill();rr(x,cx-w/2+76,cy-h/2+52,90,8,4);x.fill();rr(x,cx-w/2+26,cy-h/2+90,w-52,h-116,12);x.fill()}x.restore()}
function sceneF(t){
  const stopT=37.25;
  pill('If people skip your ads',540,250,P(t,33.95,.3)*(1-P(t,35.85,.2)));
  if(t<stopT+.1)pill('Stop polishing them',540,250,P(t,35.95,.3)*(1-P(t,stopT-.12,.2)));
  // strike through
  if(t>36.25&&t<stopT){x.save();x.strokeStyle='#111';x.lineWidth=5;const sp=eo(P(t,36.25,.3));x.beginPath();x.moveTo(380,250);x.lineTo(380+320*sp,250);x.stroke();x.restore()}
  const gy=1420;ground(gy,110,970,P(t,33.85,.5));
  // phone
  const px=340,py=560,pw=400,ph=780;const pp=P(t,33.85,.35);
  // feed scroll distance: fast, then ease to stop so a YOUR AD card sits centered
  const v=1500,T=stopT-33.9;const tt=cl(t-33.9,0,T+.9);let d;const dec=.9;
  if(tt<T)d=v*tt;else{const u=(tt-T)/dec;d=v*T+v*dec*(u-u*u/2)}
  const pitch=280,total=v*T+v*dec/2;const off=((Math.ceil(total/pitch/3)*3*pitch)-total);  // align so a kind-1 card centers
  const hot=eo(P(t,stopT+.75,.45));
  fx(pp,()=>{x.save();rr(x,px,py,pw,ph,54);x.clip();x.fillStyle='rgba(255,255,255,.03)';x.fillRect(px,py,pw,ph);
    const base=d+off;const cy0=py+ph/2;for(let k=-3;k<60;k++){const y=cy0+k*pitch-base;if(y<py-200||y>py+ph+200)continue;feedCard(y,(k%3==0)?1:0,(k*pitch-base===0||Math.abs(k*pitch-base)<1)?hot:0)}
    x.restore();
    x.save();x.strokeStyle='#fff';x.lineWidth=4;glow(24);rr(x,px,py,pw,ph,54);x.stroke();x.shadowBlur=0;x.fillStyle='#fff';rr(x,px+pw/2-50,py+18,100,10,5);x.fill();x.restore()});
  // skipped counter
  const skips=Math.min(Math.floor((d+off+pitch*1.2)/(pitch*3)),99);
  fx(P(t,34.3,.3)*(1-P(t,stopT+.6,.3)),()=>{label('Skipped',905,690,18,.75);num(String(Math.max(0,skips)),905,780,84,'center')});
  // viewer
  const fp=P(t,34.0,.35);fx(fp,()=>fig(190,gy,270,{tone:hot,point:hot>0?0:1,py:(t<stopT)?Math.sin(t*14)*16-10:-4,up:hot}));
  fx(fp,()=>label('Viewer',190,gy+46,18,.7));
  // reasons
  if(hot>0){['A CLOCK','A PERSON','AN ENDING'].forEach((s,i)=>{const p=P(t,stopT+.9+i*.14,.3);const cy=py+ph/2+178+i*0;});
    const big=P(t,stopT+.05,.5);fx(big,()=>{x.save();x.font=F(800,50);x.letterSpacing='2px';x.fillStyle='#fff';x.textAlign='center';glow(30,'rgba(255,255,255,.55)');x.fillText('GIVE THEM A REASON TO STAY.',540,270);x.restore()},22);
    fx(hot,()=>{label('Stayed',905,690,18,.85);check(905,760,34,hot)})}
  else if(t>=stopT+.05){const big=P(t,stopT+.05,.5);fx(big,()=>{x.save();x.font=F(800,50);x.letterSpacing='2px';x.fillStyle='#fff';x.textAlign='center';glow(30,'rgba(255,255,255,.55)');x.fillText('GIVE THEM A REASON TO STAY.',540,270);x.restore()},22)}}
function sceneG(t){
  pill('The results are public',540,470,P(t,39.3,.3));
  fx(P(t,39.2,.5),()=>{x.save();x.font=F(900,112);x.letterSpacing='6px';x.fillStyle='#fff';x.textAlign='center';glow(44,'rgba(255,255,255,.55)');x.fillText('STRADVERT',543,680);x.restore();label('Street interview ads',540,738,22,.8,'center',9)},24);
  const bp=P(t,40.5,.35);fx(bp,()=>{box(150,860,780,190,24);label('See the ad accounts',540,918,19,.7,'center',5);typed(URL,540,1004,60,P(t,40.9,1.35),'center',t)});
  const gy=1400;ground(gy,230,850,P(t,39.6,.5));
  fx(P(t,39.7,.35),()=>{fig(450,gy,230,{tone:1,point:1,py:-18});mic(450+230*.2*.34+230*.34+6,gy-230*.60+230*.12-38,.95);fig(650,gy,230,{tone:0})});
  const b=P(t,42.3,.3);bubble(668,1118,'PROOF',b,20)}

// ---------- background ----------
function buildBG(){const k=BG.getContext('2d');k.fillStyle='#060606';k.fillRect(0,0,W,H);
  const g1=k.createRadialGradient(540,620,0,540,620,900);g1.addColorStop(0,'rgba(255,255,255,.075)');g1.addColorStop(1,'rgba(255,255,255,0)');k.fillStyle=g1;k.fillRect(0,0,W,H);
  k.fillStyle='rgba(255,255,255,.11)';for(let yy=27;yy<H;yy+=54)for(let xx=27;xx<W;xx+=54){k.beginPath();k.arc(xx,yy,1.5,0,7);k.fill()}
  for(let i=0;i<3;i++){const n=mk(540,960),nk=n.getContext('2d'),d=nk.createImageData(540,960);for(let j=0;j<d.data.length;j+=4){const v=Math.random()*255;d.data[j]=d.data[j+1]=d.data[j+2]=v;d.data[j+3]=255}nk.putImageData(d,0,0);NOISE.push(n)}}
function hookPill(k,a,s){k.save();k.translate(540,1318);k.scale(s,s);k.globalAlpha=a;k.shadowColor='rgba(0,0,0,.35)';k.shadowBlur=30;k.shadowOffsetY=8;k.fillStyle='#fff';rr(k,-388,-92,776,184,36);k.fill();k.shadowColor='transparent';
  k.font=F(800,54);k.textAlign='center';k.textBaseline='middle';k.fillStyle='#111';k.fillText('the ship was leaving',0,-38);
  const tw=k.measureText('without us').width;k.fillStyle='#FFE14D';rr(k,-tw/2-14,8,tw+28,66,10);k.fill();k.fillStyle='#111';k.fillText('without us',0,42);k.restore()}

// ---------- frame ----------
function sceneOf(t){for(const k in SC)if(t>=SC[k][0]&&t<SC[k][1])return k;return null}
const DRAW={A:sceneA,B:sceneB,C:sceneC,D:sceneD,E:sceneE,F:sceneF,G:sceneG};
const ACT=[[3.5,22.1],[22.1,27.1],[27.1,33.8],[33.8,39.15],[39.15,44.3]];
function zoomAt(t){for(const a of ACT)if(t>=a[0]&&t<a[1])return 1+.03*(t-a[0])/(a[1]-a[0]);return 1}
function cardRect(t){ // returns dest rect + radius + source crop height
  const m=eio(P(t,3.5,.5));if(t<4.02)return{x:lerp(0,CARD_BIG.x,m),y:lerp(0,CARD_BIG.y,m),w:lerp(W,CARD_BIG.w,m),h:lerp(H,CARD_BIG.h,m),r:lerp(0,34,m),sh:lerp(1920,1035,m),m};
  const s=eio(P(t,14.15,.6));return{x:lerp(CARD_BIG.x,CARD_SM.x,s),y:lerp(CARD_BIG.y,CARD_SM.y,s),w:lerp(CARD_BIG.w,CARD_SM.w,s),h:lerp(CARD_BIG.h,CARD_SM.h,s),r:34,sh:1035,m:1}}
async function renderFrame(f){
  const t=f/FPS;x=G.getContext('2d');x.clearRect(0,0,W,H);
  const k=sceneOf(t);let a=1,bl=0,dy=0;
  if(k){const[s0,s1]=SC[k];const pin=P(t,s0,.3),pout=1-P(t,s1-.2,.2);a=Math.min(k=='A'?1:eo(pin),k=='G'?1:pout);bl=Math.max((1-eo(pin))*(k=='A'?0:12),(1-pout)*14);dy=(1-eo(pin))*(k=='A'?0:18);x.save();DRAW[k](t);x.restore()}
  X.setTransform(1,0,0,1,0,0);X.filter='none';X.globalAlpha=1;X.globalCompositeOperation='source-over';
  const world=t<3.5?0:(t<4.02?eio(P(t,3.5,.5)):1);
  X.fillStyle='#000';X.fillRect(0,0,W,H);
  const z=zoomAt(t);
  if(world>0){X.save();X.globalAlpha=world;X.drawImage(BG,0,0);X.restore();
    // graphics with transition
    X.save();X.translate(540,960);X.scale(z,z);X.translate(-540,-960+dy);X.globalAlpha=cl(a)*world;if(bl>.05)X.filter=`blur(${bl.toFixed(2)}px)`;X.drawImage(G,0,0);X.restore();
    // bloom
    const bk=BL.getContext('2d');bk.clearRect(0,0,W,H);bk.filter='blur(18px)';bk.drawImage(c,0,0);bk.filter='none';
    X.save();X.globalCompositeOperation='screen';X.globalAlpha=.42;X.drawImage(BL,0,0);X.restore()}
  // footage card
  if(t<22.1){const im=await img(Math.round(src(t)*30)+1);const R=cardRect(t);const out=1-P(t,21.85,.25);
    if(im&&out>0){X.save();X.translate(540,960);X.scale(z,z);X.translate(-540,-960);X.globalAlpha=out;
      if(R.m>0){X.shadowColor='rgba(255,255,255,.28)';X.shadowBlur=50*R.m;X.fillStyle='#000';rr(X,R.x,R.y,R.w,R.h,R.r);X.fill();X.shadowBlur=0}
      X.save();rr(X,R.x,R.y,R.w,R.h,R.r);X.clip();
      const qb=t>20.35?eio(P(t,20.35,1.1))*22:0;const ob=(1-out)*16;if(qb+ob>.1)X.filter=`blur(${(qb+ob).toFixed(1)}px)`;
      // cover-fit the source crop
      const sw=1080,sh=R.sh;const sc=Math.max(R.w/sw,R.h/sh);const dw=sw*sc,dh=sh*sc;
      X.drawImage(im,0,0,sw,sh,R.x+(R.w-dw)/2,R.y+(R.h-dh)/2,dw,dh);X.filter='none';
      if(qb>0){X.fillStyle=`rgba(0,0,0,${.35*qb/22})`;X.fillRect(R.x,R.y,R.w,R.h)}
      X.restore();
      if(R.m>0){X.strokeStyle=`rgba(255,255,255,${R.m})`;X.lineWidth=3.5;rr(X,R.x,R.y,R.w,R.h,R.r);X.stroke()}
      if(t>20.35){const q=P(t,20.55,.4);X.save();X.globalAlpha=eo(q)*out;X.font=F(800,230);X.textAlign='center';X.textBaseline='middle';X.fillStyle='#fff';X.shadowColor='rgba(255,255,255,.7)';X.shadowBlur=50;X.translate(R.x+R.w/2,R.y+R.h/2+10);const s=lerp(.6,1,back(q));X.scale(s,s);X.fillText('?',0,0);X.restore()}
      X.restore()}
    if(t<3.5+.2){hookPill(X,1-P(t,3.4,.14),lerp(1,.86,eo(P(t,3.4,.14))))}}
  // grain + vignette
  if(world>0){X.save();X.globalCompositeOperation='screen';X.globalAlpha=.045*world;X.drawImage(NOISE[f%3],0,0,W,H);X.restore();
    const vg=X.createRadialGradient(540,900,500,540,960,1250);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,`rgba(0,0,0,${.55*world})`);X.fillStyle=vg;X.fillRect(0,0,W,H)}
}
function grab(){return c.toDataURL('image/jpeg',.95)}
async function init(){await document.fonts.load('800 40px Inter');await document.fonts.load('600 20px Inter');await document.fonts.load('700 20px Inter');await document.fonts.load('900 40px Inter');await document.fonts.load('500 20px Inter');buildBG()}
window.ready=true;
