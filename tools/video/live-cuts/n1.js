import {X,W,HH,cl,lerp,seg,eo,eo5,eio,back,S,start,at,cap,shot,font,wrap,face,trk,logo,finish,END,hash,mkc} from './nlib.js';
const D='#0b0a09',CR='#f4efe6';
await start('n1',[['h1',26.32,27.3,'"There were a few videos'],['h1',27.3,28.92,'which you filmed with your father."'],['h2',29.62,31.1,'"He played the character Dave."'],
['a1',32.8,33.93,'"Those worked really well."'],['a2',33.95,35.4,'We got a lot of views from my dad.'],['a3',36.58,38.5,'His videos always work for some reason.'],
['b1',43.42,44.2,'"And there was another one,'],['b1',44.2,45.62,'I believe, with your mother."'],['b2',45.62,46.3,'Yeah.'],['b3',47.88,49.4,'"That one performed really well as well."'],
['c1',6.3,8.62,'"All the videos were edited by you as well?"'],['c2',8.62,10.5,'Yeah, yeah, yeah, yeah.'],['c3',10.5,12.4,'"Those worked really well."'],
['d1',60.7,63.2,'"Your edits worked really well out for us."'],['d2',63.92,65.44,'"We decided to move forward'],['d2',65.44,67.3,'with you handling the entire thing."'],['d3',68.1,68.7,'Amazing.'],['d4',69.14,70.0,'"Sorry?"'],['d5',70.62,71.7,'I said amazing. Yeah.']]);
const G='contrast(1.06) saturate(.86) sepia(.1) brightness(1.03)';
function sub(f){const c=cap(f);if(!c)return;font(X,'800 62px Inter',-1);const l=wrap(X,c.t,880);X.save();X.shadowColor='rgba(0,0,0,.85)';X.shadowBlur=14;X.shadowOffsetY=3;X.lineJoin='round';X.lineWidth=9;X.strokeStyle='rgba(0,0,0,.55)';l.forEach((t,i)=>{const y=1440+(i-(l.length-1)/2)*76;X.strokeText(t,540,y);X.fillStyle=c.who==='c'?'#ffe9a8':'#fff';X.fillText(t,540,y)});
 if(c.who==='c'){font(X,'800 33px Inter',.3);X.shadowBlur=8;X.fillStyle='rgba(255,255,255,.92)';X.fillText('The client. Voice changed.',540,1440+((l.length-1)/2)*76+72)}X.restore()}
// lower third
function third(k,n,a,b,y=1130){if(k<0||k>n)return;const p=eo5(k/9)*(1-eio((k-n+8)/8));X.save();X.beginPath();X.rect(70,y-20,980*p,210);X.clip();X.fillStyle='rgba(12,11,9,.82)';font(X,'700 66px Bas',0,'left');const w1=X.measureText(a).width;font(X,'italic 400 40px Bas',0,'left');const w=Math.max(w1,X.measureText(b).width)+76;X.fillRect(70,y,w,172);X.fillStyle='#d9a441';X.fillRect(70,y,8,172);X.fillStyle=CR;font(X,'700 66px Bas',0,'left');X.fillText(a,106,y+62);X.fillStyle='#d8d0c0';font(X,'italic 400 40px Bas',0,'left');X.fillText(b,106,y+128);X.restore()}
// deadpan title card
function card(k,L){X.fillStyle=D;X.fillRect(0,0,W,HH);let h=L.reduce((a,l)=>a+l.s*1.45,0),y=880-h/2;for(const l of L){y+=l.s*.72;if(k>=l.k){X.save();X.globalAlpha=cl((k-l.k)/3);X.fillStyle=l.c||CR;font(X,`${l.i?'italic 400':'700'} ${l.s}px Bas`,-.5);let w=X.measureText(l.t).width;X.translate(540,y);if(w>930)X.scale(930/w,930/w);X.fillText(l.t,0,0);X.restore()}y+=l.s*.73}}
// crash zoom: hold, slam in, overshoot, settle, focus hunts
function crash(k,k0,z0,z1,n=6){const u=cl((k-k0)/n),o=u<1?0:Math.exp(-(k-k0-n)*.35)*Math.cos((k-k0-n)*.9)*.06;return{z:lerp(z0,z1,eio(u))*(1+(u>=1?o:0)),blur:u>0&&u<1?14*Math.sin(u*3.14):(u>=1?Math.max(0,7*Math.exp(-(k-k0-n)*.3)*Math.abs(Math.cos((k-k0-n)*.5))):0)}}
// approved Stradvert end card: black, yellow tag, white Inter, logo 420
function brandEnd(k,tag,l1,l2){const Y='#F6EC12',p=a=>cl((k-a)/5);X.fillStyle='#000';X.fillRect(0,0,W,HH);const g=X.createRadialGradient(540,960,100,540,960,1100);g.addColorStop(0,'#121212');g.addColorStop(1,'#000');X.fillStyle=g;X.fillRect(0,0,W,HH);
 X.save();const s1=lerp(.8,1,eo(p(2)));X.globalAlpha=p(2);X.translate(540,700);X.scale(s1,s1);font(X,'800 53px Inter',0);const w=X.measureText(tag).width+72;X.fillStyle=Y;X.fillRect(-w/2,-50,w,100);X.fillStyle='#000';X.fillText(tag,0,3);X.restore();
 X.save();X.globalAlpha=p(8);font(X,'800 70px Inter',0);X.fillStyle='#fff';X.fillText(l1,540,889);X.fillText(l2,540,973);X.globalAlpha=p(17);font(X,'800 51px Inter',0);X.fillStyle=Y;X.fillText('Results at stradvert.org/proof',540,1192);X.globalAlpha=p(4);logo(X,540,1465,420);X.restore()}
window.render=async f=>{X.setTransform(1,0,0,1,0,0);X.filter='none';X.globalAlpha=1;const s=at(f),k=f-s.f0,n=s.f1-s.f0,id=s.id;let c;
 const cam=(z,ox=0,oy=60)=>({...face(id,k,z,ox,oy),h:7,g:f});
 if(s.who!=='x'){
  if(id==='h1'){const q=crash(k,58,1.06,1.62);c={...cam(q.z,0,lerp(-120,90,cl((k-58)/6))),blur:q.blur}}
  else if(id==='h2'){const q=crash(k,30,1.62,2.35,5);c={...cam(q.z,0,lerp(90,60,cl((k-30)/5))),blur:q.blur}}
  else if(id==='a1')c=cam(1.3,0,110);
  else if(id==='a2')c=cam(1.3,0,90);
  else if(id==='a3'){const q=crash(k,34,1.3,1.6);c={...cam(q.z,0,lerp(90,100,cl((k-34)/6))),blur:q.blur}}
  else if(id==='b1'){const q=crash(k,52,1.1,1.9);c={...cam(q.z,0,lerp(-60,90,cl((k-52)/6))),blur:q.blur}}
  else if(id==='b2')c=cam(1.9,0,90);
  else if(id==='b3')c=cam(lerp(1.9,1.2,eio(k/10)),0,lerp(90,-30,eio(k/10)));
  else if(id==='c1')c=cam(1.42,0,190);
  else if(id==='c2'){const st=[0,14,43,51].filter(t=>k>=t).length;c=cam(1.42+.14*(st-1)+.02*Math.exp(-(k-[0,14,43,51][st-1])*.3),0,150-10*st)}
  else if(id==='c3')c=cam(1.3,0,110);
  else if(id==='d1')c=cam(lerp(1.28,1.38,k/n),0,130);
  else if(id==='d2')c=cam(lerp(1.38,1.75,k/n),0,lerp(130,110,k/n));
  else if(id==='d3')c=cam(1.75,0,110);
  else if(id==='d4'){const q=crash(k,14,1.35,2.1,6);c={...cam(q.z,0,110),blur:q.blur}}
  else if(id==='d5')c=cam(1.5,0,110);
  await shot(X,id,k,c,{filter:G});
  // small zoom hunting on every cut
  const g=X.createLinearGradient(0,1150,0,HH);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.5)');X.fillStyle=g;X.fillRect(0,1150,W,770);finish(X,f,.3);
  if(id==='h1'){const p=k<50?1:1-seg(k,50,57);X.save();X.globalAlpha=p;font(X,'700 92px Bas',-2);X.shadowColor='rgba(0,0,0,.75)';X.shadowBlur=26;X.shadowOffsetY=4;X.fillStyle='#fff';X.fillText('My client had',540,250);X.fillText('questions about',540,360);X.fillText('my dad.',540,470);X.restore()}
  if(id==='h2')third(k-2,99,'Ryan','Makes the ads');
  if(id==='a2'||id==='a3')third(f-S.a2.f0-4,62,'Ryan','Son of Dave',1130);
  if(id==='c1')third(k-4,58,'Part two','The edits');
  if(id==='c2'){const st=[0,14,43,51].filter(t=>k>=t).length;X.save();font(X,'700 74px Bas',0,'left');X.shadowColor='rgba(0,0,0,.7)';X.shadowBlur=18;X.fillStyle='#fff';X.fillText('Yeahs: '+st,86,1180);X.restore()}
  sub(f)}
 else if(id==='dave')card(k,[{t:'Dave is not a character.',s:70,k:3},{t:'Dave is my dad.',s:92,k:34}]);
 else if(id==='told')card(k,[{t:'Nobody has told Dave.',s:80,k:3}]);
 else if(id==='fam')card(k,[{t:'So the family is',s:76,k:3},{t:'two for two.',s:104,k:20}]);
 else if(id==='test')card(k,[{t:'They had been comparing',s:62,k:3},{t:'my edits with their',s:62,k:3},{t:'in-house team.',s:84,k:3},{t:'They picked one.',s:84,k:42,c:'#f0c060'}]);
 else if(id==='amz')card(k,[{t:'It was amazing.',s:92,k:4}]);
 else if(id==='end'){brandEnd(k,'FOLLOW','Dave might','be back.')}
 if(s.who==='x')finish(X,f,.1)};
window.ready=true;
