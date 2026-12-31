// node frames.js <dir> <samples> <fps> <from> <to> <worker> <workers> ; resumable
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [,,dir,N,fps,a,b,w,W]=process.argv;fs.mkdirSync(dir,{recursive:true});const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(!/GL/.test(m.text()))console.log(m.text())});
await p.goto('http://localhost:8125/index.html');await p.waitForFunction('window.ready',null,{timeout:60000});
for(let i=Math.round(a*fps);i<Math.round(b*fps);i++){if(i%W!=w)continue;const f=`${dir}/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(f))continue;
const u=await p.evaluate(async([t,N])=>{await renderAt(t,N);return document.getElementById('out').toDataURL('image/jpeg',.97)},[i/fps,+N]);fs.writeFileSync(f+'.tmp',Buffer.from(u.split(',')[1],'base64'));fs.renameSync(f+'.tmp',f)}
await br.close();console.log('done',w)})()
