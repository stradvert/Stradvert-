import {posed,skeleton,PART} from './px/core/rig.js';
import {hex} from './px/core/index.js';
import {DUMMY_PAL} from './px/core/actor.js';
const H=a=>a.map(c=>hex(c)>>>0);
const T=new Map();[['A','B','C','D'],['E','F','G','G']].forEach(r=>r.forEach((k,i)=>{const c=hex(DUMMY_PAL[k])>>>0;if(!T.has(c))T.set(c,i)}));
const SEAM=hex(DUMMY_PAL.J)>>>0,MARK=hex(DUMMY_PAL.m)>>>0,INK=hex('#0d0b14')>>>0;
const skin=H(['#ffdcbd','#f3bb93','#d2926c','#a86d4d']),mk=(top,arm,leg,foot,hand=skin)=>{const m={};for(const[k,v]of Object.entries(PART)){m[v]=/chest|waist/.test(k)?top:/upper|elbow|fore/.test(k)?arm:/pelvis|thigh|knee|shin/.test(k)?leg:/foot/.test(k)?foot:/hand|neck/.test(k)?hand:null}return m};
const blk=H(['#62627a','#3c3c4e','#292936','#1a1a24']),jean=H(['#8fb2e6','#5b84c4','#40649c','#2a4573']),wht=H(['#ffffff','#e6e9f2','#b7bccb','#8389a0']);
const must=H(['#ffd073','#e0a040','#b57727','#855318']),grey=H(['#b3b3bd','#8a8a96','#666672','#474752']),slip=H(['#ff7a66','#d8433a','#a02c2c','#701c22']);
const purp=H(['#ff9be0','#dd5fb8','#a83d8d','#762a66']),navy=H(['#7a84c8','#4d57a0','#363e7a','#252b57']);
export const HP={k:'#0d0b14',B:'#5b84ea',b:'#3b5dc0',n:'#2a4596',y:'#ffe14a',s:'#ffd2ac',S:'#e5a27a',h:'#9a6238',H:'#7a4a28',w:'#ffffff',e:'#1a1420',g:'#c9ccd6',G:'#9a9eac',q:'#6b6f7d',t:'#8c7a5c',T:'#6b5c42',u:'#b09c78',p:'#ff8fb0',r:'#d63a4a',o:'#e9b24a',O:'#c08a2c',c:'#7fd8ff'};
export const HEAD={
ryan:["....kkkkkkk.....","..kkBBBBBBBkk...",".kBBBBBBByBBBk..",".kBBBBBByyyBBk..","kBBBBBBBByBBBBk.","kbbbbbbbbbbbbbkk","kknnnnnnnnnnnnnk",".kHhssssssssskk.",".khssswessweSk..",".khssssssssssk..",".kSssssssSsssk..",".kShhssshhhhhk..","..kHhhhskkkshk..","...kHhhhhhhhk...","....kkkkkkkk...."],
dad:[".....kkkkkkk....","...kkuuuuuuukk..","..kuutututuuuuk.",".kuututututuuuuk",".ktttttttttttttk",".kTTTTTTTTTTTTTk",".kgGssssssssskk.",".kgsqqqssqqqSk..",".kgsswessweSk...",".kSsssssssssSk..",".kSsssssSSsspk..",".kSsGggggggggk..","..kSgggggggggk..","...kSsssSSssk...","....kkkkkkkk...."],
mum:["...kkkkkkkkk....",".kkoooooooookk..",".koooOoooOoook..","kooOoooooooOoook","koooossssssooook","kOoosssssssssook","koossqssssqssOok","kOosswessweSsook","kooscccsscccsokk","kOosssssssssSok.","koOspssssssps​ok.".replace(/\u200b/,''),"kooosssrrrsssok.",".kOoossssssook..","..kkkkSssSkkk...",".....kkkkk......"]};
const KO={'w':'k','e':'k'};
export const CHARS={ryan:{m:mk(blk,blk,jean,wht),head:'ryan'},dad:{m:mk(must,must,grey,slip),head:'dad'},mum:{m:mk(purp,purp,navy,slip),head:'mum'}};
const put=(F,x,y,c)=>{x-=F.ox;y-=F.oy;if(x>=0&&y>=0&&x<F.w&&y<F.h)F.color[y*F.w+x]=c};
export function sprite(F,rows,x,y,flip,flash,map){for(let r=0;r<rows.length;r++)for(let c=0;c<rows[r].length;c++){let ch=rows[r][flip?rows[r].length-1-c:c];if(ch==='.'||ch===' ')continue;if(map&&map[ch])ch=map[ch];const col=HP[ch];if(!col)continue;put(F,x+c,y+r,flash?0xffffffff:hex(col)>>>0)}}
const MUG=["kkkkk..","kwwwwkk","kwrrwk.k","kwwwwkk","kwwwwk.",".kkkk.."];
// draw a dressed fighter. o:{flip,flash,mug,bag,ko,rot,t}
export function fighter(F,who,pose,X,Y,o={}){
  const C=CHARS[who],R=posed(pose),J=skeleton(pose).joints,s=o.flip?-1:1,rot=o.rot||0,cr=Math.cos(rot),sr=Math.sin(rot);
  const tr=(x,y)=>{if(rot){const yy=y+16,xx=x;x=Math.round(xx*cr-yy*sr);y=Math.round(xx*sr+yy*cr)-16}return[X+s*Math.round(x),Y+Math.round(y)]};
  for(let i=0;i<R.n;i++){const p=R.part[i];if(p===PART.head||p===PART.face)continue;
    let c;if(R.ink[i])c=INK;else{const ramp=C.m[p];if(!ramp)c=R.color[i];else if(R.color[i]===SEAM)c=ramp[3];else if(R.color[i]===MARK)c=ramp[1];else c=ramp[T.get(R.color[i])??1]}
    // keep the default head's ink ring out of the way
    const d=Math.hypot(R.xs[i]-J.head[0],R.ys[i]-J.head[1]);if(R.ink[i]&&d<4.6)continue;
    const[a,b]=tr(R.xs[i],R.ys[i]);put(F,a,b,o.flash?0xffffffff:c);if(rot){put(F,a+1,b,o.flash?0xffffffff:c)}}
  // zip and collar for Ryan, cardigan line for Dad
  if(!rot){const ch=J.chest,nk=J.neck;for(let k=0;k<7;k++){const u=k/6,x=nk[0]+(ch[0]-nk[0])*u+1,y=nk[1]+(ch[1]+4-nk[1])*u;const[a,b]=tr(x,y);if(!o.flash&&k>0)put(F,a,b,who==='ryan'?hex(k<3?'#ffffff':'#a9adbd')>>>0:who==='dad'?hex(k<3?'#ffffff':'#5a3510')>>>0:hex('#ffe1f4')>>>0)}}
  const h=HEAD[C.head],hx=J.head[0]+1,hy=J.head[1]-3;const[a,b]=tr(hx,hy);
  if(!rot)sprite(F,h,a-8+(o.flip?0:0),b-8,o.flip,o.flash,o.ko?KO:null);
  else{for(let r=0;r<h.length*1;r++)for(let c=0;c<h[r].length;c++){let q=h[r][c];if(q==='.')continue;if(o.ko&&KO[q])q=KO[q];const[a2,b2]=tr(hx-8+c,hy-8+r);const cc=o.flash?0xffffffff:hex(HP[q])>>>0;put(F,a2,b2,cc);put(F,a2+1,b2,cc)}}
  if(o.mug){const hd=J.handF,[mx,my]=tr(hd[0],hd[1]);sprite(F,MUG,mx-(o.flip?6:1),my-4,o.flip,o.flash);const tt=o.t||0;for(let k=0;k<3;k++){const yy=((tt*9+k*3)%9);put(F,mx+(o.flip?-3:2)+Math.round(Math.sin(tt*5+k*2)*1.2),my-6-Math.round(yy),hex(yy<5?'#e9edf6':'#9aa0b4')>>>0)}}
  if(o.bag){const hd=J.handN,[mx,my]=tr(hd[0],hd[1]);const B=["..kkkk..",".k....k.","kkkkkkkk","krrrrrrk","krryyrrk","krrrrrrk",".kkkkkk."];sprite(F,B,mx-4,my,o.flip,o.flash)}
  return{J,tr};
}
// the in-house editors: generic, headphones on
HP.d='#2f2a3a';HP.D='#1d1927';HP.v='#ff5a7a';HP.a='#8a5a3a';HP.A='#6a4228';HP.z='#c98a62';HP.Z='#a86d4a';
HEAD.ed1=["....kkkkkkkk....","..kkddddddddkk..",".kvkddddddddkvk.",".kvddddddddddvk.","kvvddddddddddvvk","kvvdzzzzzzzzdvvk","kvvzzzzzzzzzzvvk",".kvzzwezzwezzvk.",".kkzzwezzwezzkk.","..kzzzzzzzzzZk..","..kzzzzzZzzzZk..","..kZzzkkkkzzZk..","...kZzzzzzzZk...","....kkkkkkkk....","................"];
HEAD.ed2=[".....kkkkkk.....","....kaaaaaak....","...kkkaaaakkk...","..kaaaaaaaaaak..",".kvkaaaaaaaakvk.","kvvaaaaaaaaaavvk","kvvasssssssaavvk","kvvkkkksskkkkvvk",".kvkwekkkwekssk.",".kakkkksskkkksk.",".kaassssssssask.",".kaAsssrrsssAak.","..kAAssssssAAk..","...kkkkkkkkkk...","................"];
const teal=H(['#8fe3d0','#4fb8a4','#328878','#1f5a50']),slate=H(['#c4b8ff','#8f80dd','#6557ae','#43397a']);
CHARS.ed1={m:mk(teal,teal,navy,wht,H(['#e0a87e','#c98a62','#a86d4a','#7c4d32'])),head:'ed1'};CHARS.ed2={m:mk(slate,slate,blk,wht),head:'ed2'};
