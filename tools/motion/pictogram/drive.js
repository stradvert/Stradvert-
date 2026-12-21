const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const mode=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('console',m=>console.log('PAGE',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://127.0.0.1:8771/index.html');await p.waitForFunction(()=>window.ready,{timeout:60000});await p.evaluate(()=>init());
 const save=async(path)=>{const d=await p.evaluate(()=>grab());fs.writeFileSync(path,Buffer.from(d.split(',')[1],'base64'))};
 if(mode==='test'){fs.mkdirSync('test',{recursive:true});for(const f of process.argv[3].split(',').map(Number)){await p.evaluate(f=>renderFrame(f),f);await save(`test/t${String(f).padStart(4,'0')}.jpg`)}}
 else{const a=+process.argv[3],z=+process.argv[4];fs.mkdirSync('frames',{recursive:true});const t0=Date.now();for(let f=a;f<z;f++){const path=`frames/${String(f).padStart(4,'0')}.jpg`;if(fs.existsSync(path))continue;await p.evaluate(f=>renderFrame(f),f);await save(path);if(f%50==0)console.log(f,((Date.now()-t0)/1000).toFixed(0)+'s')}}
 await b.close()})();
