const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,v,mode,a,z,step]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('console',m=>console.log('PAGE',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));p.on('requestfailed',r=>console.log('FAIL',r.url()));
 await p.goto('http://127.0.0.1:8771/'+v+'.html');await p.waitForFunction(()=>window.ready,{timeout:60000});
 const save=async(path)=>{const d=await p.evaluate(()=>document.getElementById('c').toDataURL('image/jpeg',.95));fs.writeFileSync(path,Buffer.from(d.split(',')[1],'base64'))};
 if(v==='test'){await save('test.jpg');await b.close();return}
 const L=mode==='t'?a.split(',').map(Number):Array.from({length:Math.ceil((z-a)/(step||1))},(_,i)=>+a+i*(+step||1)),dir=mode==='t'?`t_${v}`:`f_${v}`;fs.mkdirSync(dir,{recursive:true});const t0=Date.now();
 for(const f of L){await p.evaluate(f=>window.render(f),f);await save(`${dir}/${String(f).padStart(4,'0')}.jpg`)}
 console.log(v,L[0],L.length,((Date.now()-t0)/1000).toFixed(0)+'s');await b.close()})().catch(e=>{console.log('FATAL',e.message);process.exit(1)});
