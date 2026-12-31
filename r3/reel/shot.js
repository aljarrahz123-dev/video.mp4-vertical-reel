const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [,,dir,N,...ts]=process.argv;fs.mkdirSync(dir,{recursive:true});const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8125/index.html');await p.waitForFunction('window.ready',null,{timeout:30000});
for(const t of ts){const s=Date.now();const u=await p.evaluate(async([t,N])=>{await renderAt(t,N);return document.getElementById('out').toDataURL('image/png')},[+t,+N]);fs.writeFileSync(`${dir}/t${(+t).toFixed(2)}.png`,Buffer.from(u.split(',')[1],'base64'));console.log(t,Date.now()-s,'ms')}await b.close()})()
