import * as THREE from 'three';
const Wd=1080,Ht=1920,V=THREE.Vector3;
const edl=await (await fetch('edl.json')).json();
await document.fonts.load('800 90px Alex','ابدأ');await document.fonts.load('600 60px AlexL','@Zaid');
const out=document.getElementById('out'),cx=out.getContext('2d');
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});
R.setSize(Wd,Ht,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.NoToneMapping;
R.outputColorSpace=THREE.LinearSRGBColorSpace;
// ---------- helpers
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k;
const seg=(t,a,d)=>cl((t-a)/d),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,oe=x=>1-Math.pow(1-x,4);
const back=x=>{const c=1.4;return x<=0?0:1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const S=[0,1,2,3].map(s=>edl.words.filter(w=>w.s===s));
const T=(s,i)=>S[s][i].a;                      // time of word i in sentence s
const P={plaster:'#e4dccf',ink:'#16140f',green:'#0d7a50',deep:'#0c3b2b',light:'#fff6e2',stone:'#b9ae9d',gold:'#c98d2b'};
function noiseTex(){const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d');let s=7;const r=()=>(s=(s*16807)%2147483647)/2147483647;
 x.fillStyle='#808080';x.fillRect(0,0,512,512);for(let i=0;i<5200;i++){const g=r()>.5?255:0;x.fillStyle=`rgba(${g},${g},${g},${.02+r()*.05})`;x.beginPath();x.ellipse(r()*512,r()*512,1+r()*16,1+r()*4,r()*3,0,7);x.fill()}
 const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}
const NT=noiseTex();
const mat=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.88,bumpMap:NT,bumpScale:1.2,...o});
const glow=(c,i=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i)});
function add(p,g,m,x=0,y=0,z=0){const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o}
const box=(w,h,d)=>new THREE.BoxGeometry(w,h,d);
function rbox(w,h,d,r=.03){const s=new THREE.Shape(),a=w/2-r,b=h/2-r;s.moveTo(-a,-b);s.lineTo(a,-b);s.lineTo(a,b);s.lineTo(-a,b);s.closePath();
 const g=new THREE.ExtrudeGeometry(s,{depth:d-2*r,bevelSize:r,bevelThickness:r,bevelSegments:3});g.translate(0,0,-(d-2*r)/2);return g}
function archPath(p,x,y,w,h){const r=w/2,hs=h-r*1.25;p.moveTo(x-r,y);p.lineTo(x-r,y+hs);p.quadraticCurveTo(x-r,y+hs+r*.8,x,y+h);p.quadraticCurveTo(x+r,y+hs+r*.8,x+r,y+hs);p.lineTo(x+r,y);p.closePath();return p}
function archWall(W,H,holes,d=.4){const s=new THREE.Shape();s.moveTo(-W/2,0);s.lineTo(W/2,0);s.lineTo(W/2,H);s.lineTo(-W/2,H);s.closePath();
 for(const h of holes)s.holes.push(archPath(new THREE.Path(),...h));return new THREE.ExtrudeGeometry(s,{depth:d,bevelSize:.015,bevelThickness:.015,bevelSegments:2,curveSegments:20})}
function skyTex(a,b,c){const k=document.createElement('canvas');k.width=16;k.height=512;const x=k.getContext('2d'),g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,a);g.addColorStop(.6,b);g.addColorStop(1,c);x.fillStyle=g;x.fillRect(0,0,16,512);const t=new THREE.CanvasTexture(k);t.colorSpace=THREE.SRGBColorSpace;return t}
// ---------- scenes
const scenes=[];
function mk(o){const sc=new THREE.Scene();const sun=new THREE.DirectionalLight(o.sunC||'#fff0d8',o.sunI??3.1);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
 const c=sun.shadow.camera;c.left=-6;c.right=6;c.top=6;c.bottom=-6;c.near=1;c.far=40;sun.shadow.bias=-.0006;sun.shadow.normalBias=.02;sun.shadow.radius=2;
 const dome=new THREE.DirectionalLight(o.domeC||'#dfe9ff',o.domeI??1.5);dome.castShadow=true;dome.shadow.mapSize.set(1024,1024);const d=dome.shadow.camera;d.left=-7;d.right=7;d.top=7;d.bottom=-7;d.near=1;d.far=40;dome.shadow.bias=-.001;dome.shadow.normalBias=.04;dome.shadow.radius=3;
 sc.add(sun,sun.target,dome,dome.target,new THREE.HemisphereLight('#ffffff',o.bounce||'#cbb89a',o.hemi??.75));
 const par=add(sc,rbox(9,3,.7,.04),mat(o.parapet||P.plaster),0,-1.5,.15);
 const e={sc,sun,dome,sunDir:new V(...(o.sunDir||[-4.5,6.5,7])),par,camY:2.3,sp:{x:0,s:1},ink:P.ink,hi:P.green,bottom:930,...o};e.sunDir=new V(...(o.sunDir||[-4.5,6.5,7]));o.build(sc,e);scenes.push(e);return e}
const nw=n=>new THREE.Group();


// one lamp carries through every line; no figures anywhere
const beam=(stops)=>{const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d'),g=x.createRadialGradient(256,256,4,256,256,256);for(let i=0;i<=14;i++){const q=i/14;g.addColorStop(q,`rgba(${stops[0]},${stops[1]-30*q|0},${stops[2]-55*q|0},${(Math.pow(1-q,2.4)).toFixed(3)})`)}x.fillStyle=g;x.fillRect(0,0,512,512);const t=new THREE.CanvasTexture(c);return t};
const HT=beam([255,205,125]);
const haloM=()=>new THREE.MeshBasicMaterial({map:HT,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,opacity:1});
function halo(p,w,x,y,z){const m=haloM(),o=add(p,new THREE.PlaneGeometry(w,w),m,x,y,z);o.castShadow=o.receiveShadow=false;return o}
function lamp(p){const F=nw();p.add(F);const m=mat(P.gold,{roughness:.35});const cn=(r1,r2,h,y)=>add(F,new THREE.CylinderGeometry(r1,r2,h,8),m,0,y,0);cn(.05,.3,.26,.72);cn(.33,.33,.05,.57);cn(.33,.33,.05,-.12);cn(.3,.36,.1,-.19);
 const t=add(F,new THREE.TorusGeometry(.085,.018,12,36),m,0,.93,0);for(let i=0;i<8;i++){const a=(i+.5)/8*6.2832;add(F,box(.032,.66,.032),m,Math.cos(a)*.3,.22,Math.sin(a)*.3)}
 const fp=[[0,0],[.075,.05],[.1,.13],[.075,.24],[.03,.36],[0,.44]].map(q=>new THREE.Vector2(...q));const fl=add(F,new THREE.LatheGeometry(new THREE.SplineCurve(fp).getPoints(30).map(v=>new THREE.Vector2(Math.max(0,v.x),v.y)),32),glow('#ffe7a6',1.15),0,-.04,0);fl.castShadow=false;
 const wax=add(F,new THREE.CylinderGeometry(.12,.12,.06,32),mat('#efe7d8'),0,-.07,0);const L=new THREE.PointLight('#ffc56e',5,7,1.4);L.position.set(0,.25,.5);F.add(L);const h=halo(F,2.3,0,.2,-.36);
 return{F,L,h,fl,set(t,v=1){const k=1+.05*Math.sin(t*13)+.035*Math.sin(t*29+1);fl.scale.set(v*(2-k),v*k*1.05,v*(2-k));fl.rotation.z=.05*Math.sin(t*7);L.intensity=5*v*k;h.material.opacity=.5*v*k}}}
const mixc=(a,b,k)=>new THREE.Color().setStyle(a,THREE.LinearSRGBColorSpace).lerp(new THREE.Color().setStyle(b,THREE.LinearSRGBColorSpace),cl(k));
const css=c=>'#'+c.getHexString(THREE.LinearSRGBColorSpace);
function ramp(keys,t){let i=0;while(i<keys.length-2&&t>keys[i+1][0])i++;const a=keys[i],b=keys[i+1],k=io(cl((t-a[0])/(b[0]-a[0])));return a.slice(1).map((v,j)=>typeof v==='string'?css(mixc(v,b[j+1],k)):lerp(v,b[j+1],k))}
function skyC(){const c=document.createElement('canvas');c.width=16;c.height=512;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return{t,set(a,b,d){const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,a);g.addColorStop(.6,b);g.addColorStop(1,d);x.fillStyle=g;x.fillRect(0,0,16,512);t.needsUpdate=true}}}
const rnd=i=>{const v=Math.sin(i*127.1+3.7)*43758.5453;return v-Math.floor(v)};
// 0 — a love that has not ceased: days and nights pass the window, the lamp stays lit
mk({camY:2.3,sunDir:[-4.5,6.5,7],build(sc,e){e.sky=skyC();sc.background=e.sky.t;const w=add(sc,archWall(12,9,[[0,1.35,2.35,3.35]],.45),mat(P.plaster),0,-1,-2.6);
 add(sc,rbox(2.9,.16,.8,.03),mat('#efe7d8'),0,.3,-2.05);
 for(let j=0;j<5;j++)add(sc,new THREE.SphereGeometry(7,64,32),mat(j%2?'#2f7d50':'#1f6b43',{bumpScale:0}),(j-2)*5,-6.15+(j%2)*.35,-22-j*2);
 e.sn=add(sc,new THREE.SphereGeometry(.62,48,32),glow('#ffd879',1.1),0,0,-18);e.mn=nw();sc.add(e.mn);const m=add(e.mn,new THREE.SphereGeometry(.5,48,32),glow('#f4efdc',1),0,0,0);m.castShadow=e.sn.castShadow=false;
 e.st=[];for(let i=0;i<60;i++){const s=add(sc,new THREE.SphereGeometry(.028+.03*rnd(i),8,8),new THREE.MeshBasicMaterial({color:'#fff',transparent:true}),(rnd(i+90)-.5)*7.5,1.6+rnd(i+200)*5,-19);s.castShadow=false;e.st.push(s)}
 // push sun, moon and stars back behind the hills, keeping their size and place as seen by the camera
 const far=nw(),K=1.55;sc.add(far);far.scale.setScalar(K);far.position.set(0,2.3*(1-K),11.2*(1-K));far.add(e.sn,e.mn,...e.st);
 e.l=lamp(sc);e.l.F.scale.setScalar(1.45);e.l.F.position.set(0,.25,-.55)
},up(t,e){const[a,b,c,sun,dom,n]=ramp([[0,'#2f7fc4','#9fd0ee','#fdf1d6',3.1,1.5,0],[1.75,'#2f7fc4','#9fd0ee','#fdf1d6',3.0,1.5,0],[2.45,'#3a4f86','#d98a5c','#f6c27a',1.7,1.1,.15],[2.95,'#0b1730','#1c2d52','#3a4a70',.35,.6,1],[3.75,'#0b1730','#1c2d52','#3a4a70',.35,.6,1],[4.25,'#46639c','#e6a57e','#ffe0a8',1.7,1.1,.1],[4.8,'#2f7fc4','#9fd0ee','#fdf1d6',3.1,1.5,0]],t);
 e.sky.set(a,b,c);e.sun.intensity=sun;e.dome.intensity=dom;const arc=(o,k)=>{o.position.set(lerp(2.3,-2.3,k),.9+3.1*Math.sin(Math.PI*cl(k,-.2,1.2)),-18);o.visible=k>-.15&&k<1.15};
 if(t<3.3)arc(e.sn,.25+t/3.35);else arc(e.sn,(t-3.95)/3.2);e.sn.position.y-=3.2*n;arc(e.mn,(t-2.5)/1.7);e.st.forEach((s,i)=>{s.material.opacity=n*(.6+.4*Math.sin(t*5+i));s.visible=n>.01});e.l.set(t,1);e.l.h.material.opacity*=.55+.75*n}});
// 1 — a longing deep inside that has not come to rest
mk({camY:2.3,parapet:'#3a1a10',ink:'#f3ead9',hi:'#ffc65c',bounce:'#6a3a22',sunC:'#ffd9b0',sunI:1.5,domeC:'#ffd8c0',domeI:.8,hemi:.5,sunDir:[-3,6,7],build(sc,e){sc.background=new THREE.Color('#1c0b06');e.A=[];const col=['#6b2f1c','#7c3a20','#8d4824','#9d5829','#b0692f'];
 for(let i=0;i<5;i++){const w=2.75-i*.36,h=4.15-i*.42;e.A.push(add(sc,archWall(14,11,[[0,1.0,w,h]],.4),mat(col[i]),0,-1,-1.9-i*.95))}
 add(sc,rbox(12,12,.3,.02),mat('#c98d2b'),0,2,-6.9);e.bh=halo(sc,3.6,0,2.0,-6.6);
 e.pv=nw();sc.add(e.pv);e.pv.position.set(0,5.4,-1.15);add(e.pv,new THREE.CylinderGeometry(.013,.013,2.45,8),mat(P.gold,{roughness:.35}),0,-1.22,0);e.l=lamp(e.pv);e.l.F.scale.setScalar(1.3);e.l.F.position.y=-3.72
},up(t,e){const x=t-starts[1];const th=.235*(1+.18*Math.sin(x*.9))*Math.cos(x*3.35+.2);e.pv.rotation.z=th;e.l.set(t,1);const pulse=y=>{const u=(y%1.0);return Math.exp(-u*7)+.6*Math.exp(-Math.pow((u-.24)*9,2))};e.A.forEach((a,i)=>{const k=1+.018*pulse(Math.max(0,x-i*.07));a.scale.set(k,k,1)});e.bh.material.opacity=.45+.4*pulse(x);}});
// 2 — salutations upon him: dawn light over the Green Dome of Madinah
mk({camY:1.7,sunDir:[-5,5,6],sunC:'#ffe6c0',domeC:'#d8e6ff',build(sc,e){e.sky=skyC();sc.background=e.sky.t;const W=mat('#efe7d8'),G=mat('#1c7a4c',{roughness:.5}),A=mat(P.gold,{roughness:.3});
 add(sc,box(40,.4,30),mat('#d9cbb0'),0,-.3,-16);const M=nw();sc.add(M);M.position.set(0,-.05,-4.2);
 // prayer hall with an arcade
 const xs=[-2.4,-1.6,-.8,0,.8,1.6,2.4];add(M,archWall(6.4,1.15,xs.map(x=>[x,.02,.56,.86]),.4),W,0,0,0);add(M,rbox(6.4,1.1,.3,.02),mat('#a89a82'),0,.56,-.5);add(M,rbox(6.6,.1,1.0,.02),W,0,1.2,0);for(let i=0;i<27;i++)add(M,rbox(.13,.15,.1,.01),W,-3.12+i*.24,1.31,.36);
 // the dome
 const D=e.D=nw();M.add(D);D.position.set(.55,1.2,-.45);const dr=add(D,new THREE.CylinderGeometry(.86,.9,.62,64),G,0,.3,0);for(let i=0;i<16;i++){const a=i/16*6.2832,g=nw();g.rotation.y=a;D.add(g);add(g,rbox(.13,.3,.05,.01),mat('#0a4a33'),0,.32,.875)}add(D,new THREE.CylinderGeometry(.95,.95,.07,64),G,0,.63,0);
 const pr=[];for(let i=0;i<=30;i++){const a=i/30*Math.PI/2;pr.push(new THREE.Vector2(.9*Math.pow(Math.cos(a),.86)*(1+.05*Math.sin(a*2)),1.08*Math.sin(a)))}pr[30].x=0;add(D,new THREE.LatheGeometry(pr,96),G,0,.66,0);
 for(let i=0;i<20;i++){const a=i/20*6.2832,pts=pr.filter((_,k)=>k%3==0&&k<30).map(p=>new V(Math.cos(a)*(p.x+.004),p.y+.66,Math.sin(a)*(p.x+.004)));add(D,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),24,.011,6),mat('#15623d',{roughness:.5}))}
 const fin=(p,y,s)=>{add(p,new THREE.CylinderGeometry(.014*s,.02*s,.4*s,12),A,0,y+.2*s,0);add(p,new THREE.SphereGeometry(.05*s,20,16),A,0,y+.1*s,0);add(p,new THREE.SphereGeometry(.035*s,20,16),A,0,y+.24*s,0);const c=new THREE.Shape();c.absarc(0,0,.095*s,Math.PI/2+.5,Math.PI/2-.5+Math.PI*2,false);c.absarc(0,.03*s,.075*s,Math.PI/2-.75+Math.PI*2,Math.PI/2+.75,true);const m=add(p,new THREE.ExtrudeGeometry(c,{depth:.02*s,bevelEnabled:false,curveSegments:32}),A,0,y+.49*s,-.01)};fin(D,1.72,1);
 // the minaret beside it
 const N=nw();M.add(N);N.position.set(-1.0,1.2,-.35);add(N,rbox(.56,1.0,.56,.02),W,0,.5,0);add(N,rbox(.7,.09,.7,.02),W,0,1.02,0);add(N,new THREE.CylinderGeometry(.22,.24,.95,8),W,0,1.52,0);add(N,new THREE.CylinderGeometry(.34,.24,.13,8),W,0,2.03,0);add(N,new THREE.CylinderGeometry(.16,.17,.55,32),W,0,2.36,0);add(N,new THREE.CylinderGeometry(.24,.17,.09,32),W,0,2.66,0);add(N,new THREE.CylinderGeometry(.1,.11,.26,24),W,0,2.82,0);add(N,new THREE.SphereGeometry(.13,32,24),W,0,3.0,0);fin(N,3.1,.7);for(let k=0;k<4;k++){const g=nw();g.rotation.y=k*Math.PI/2;N.add(g);const s=new THREE.Shape();archPath(s,0,0,.18,.42);add(g,new THREE.ExtrudeGeometry(s,{depth:.02,bevelEnabled:false}),mat('#a89a82'),0,.35,.275)}
 // palms
 const palm=(x,z,h)=>{const g=nw();g.position.set(x,-.1,z);sc.add(g);const c=new THREE.QuadraticBezierCurve3(new V(0,0,0),new V(.06,h*.5,0),new V(.16,h,0));add(g,new THREE.TubeGeometry(c,24,.05,10),mat('#7a5c3e'));for(let i=0;i<13;i++){const a=i*2.4,l=.62+.12*rnd(i),dr=.28+.25*rnd(i+9),s=new THREE.Shape();s.moveTo(0,-.02);s.quadraticCurveTo(l*.5,-.075,l,0);s.quadraticCurveTo(l*.5,.075,0,.02);const q=new THREE.ShapeGeometry(s,12),p=q.attributes.position;for(let k=0;k<p.count;k++){const u=p.getX(k)/l,y=p.getY(k);p.setXYZ(k,p.getX(k),u*.32-u*u*(.42+dr),y)}q.computeVertexNormals();const m=add(g,q,mat(i%2?'#2b8350':'#1f6b43',{side:THREE.DoubleSide,bumpScale:0}),.16,h,0);m.rotation.y=a}};palm(1.55,-2.6,1.55);palm(1.95,-3.2,2.0);palm(-1.8,-2.8,1.7);
 // light from above
 const c=document.createElement('canvas');c.width=256;c.height=512;const x=c.getContext('2d'),im=x.createImageData(256,512);for(let j=0;j<512;j++)for(let i=0;i<256;i++){const u=(i-128)/128,v=j/512,w=.1+.62*v,k=Math.exp(-Math.pow(u/w,2)*2.2)*(1-.55*v)*Math.min(1,(1-v)*3)*(.85+.15*Math.cos(u/w*14)),o=(j*256+i)*4;im.data[o]=255;im.data[o+1]=226;im.data[o+2]=160;im.data[o+3]=255*k}x.putImageData(im,0,0);
 e.rm=new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(c),transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,opacity:0});e.ray=add(sc,new THREE.PlaneGeometry(4.2,6.2),e.rm,.6,4.9,-5.6);e.ray.castShadow=e.ray.receiveShadow=false;e.ha=halo(sc,5.2,.6,2.7,-6.2);
 // white doves
 e.B=[];const wing=s=>{const q=new THREE.Shape();q.moveTo(0,-.05);q.quadraticCurveTo(s*.16,-.06,s*.34,.05);q.quadraticCurveTo(s*.16,.07,0,.06);return new THREE.ShapeGeometry(q,10)};for(let i=0;i<9;i++){const g=nw();sc.add(g);const m=mat('#ffffff',{side:THREE.DoubleSide,bumpScale:0});const b=add(g,new THREE.SphereGeometry(.05,20,14),m);b.scale.set(1.0,.8,2.2);const l=nw(),r=nw();g.add(l,r);for(const[q,s]of[[l,-1],[r,1]]){const w=add(q,wing(s),m);w.rotation.x=-Math.PI/2}g.rotation.set(.5,-.9,0);e.B.push({g,l,r})}
},up(t,e){const k=io(seg(t,T(2,0)-.3,1.6));e.sky.set(css(mixc('#223a6b','#2f7fc4',k)),css(mixc('#c98567','#a9d3ea',k)),css(mixc('#f6cf8f','#fff0d0',k)));e.sun.intensity=lerp(1.3,3.0,k);e.dome.intensity=lerp(1.0,1.5,k);const r=oe(seg(t,T(2,0)-.05,1.1));e.rm.opacity=.62*r;e.ha.material.opacity=.34*r;
 e.B.forEach((b,i)=>{const u=(t-T(2,2)-i*.09)*.95,a=Math.sin(t*15+i*1.7)*.75;b.g.position.set(-2.3+u*1.55+(i%3)*.28,1.9+u*.62+rnd(i)*1.0-.12*u*u,-1.6-(i%4)*.4);b.g.visible=u>-.2;b.l.rotation.z=-a;b.r.rotation.z=a;b.g.scale.setScalar(1.05)})}});
// 3 — his remembrance lights the souls first, and only then rises to the tongues
mk({camY:2.9,parapet:P.deep,ink:'#f3ead9',hi:'#ffc65c',bounce:'#2a4a3c',sunC:'#b9cbff',sunI:.75,domeC:'#a9c0ff',domeI:.55,hemi:.4,sunDir:[-4,6,5],build(sc,e){sc.background=skyTex('#050d1c','#0c2030','#14392f');
 const hy=(x,z)=>.12*Math.sin(x*.9)+.1*Math.sin(z*.8+x*.4)-(z+1)*.085;const g=new THREE.PlaneGeometry(26,24,130,120);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i)-12;p.setY(i,hy(x,z)-.12)}g.computeVertexNormals();add(sc,g,mat('#14533a',{bumpScale:0}),0,0,-12);
 e.l=lamp(sc);e.l.F.scale.setScalar(1.25);e.l.F.position.set(0,.2,-.6);
 const lg=new THREE.SphereGeometry(.135,28,20);lg.translate(0,.2,0);const bg=new THREE.CylinderGeometry(.075,.11,.08,20),tg=new THREE.CylinderGeometry(.05,.07,.05,20),bm=mat(P.gold,{roughness:.4});
 e.K=[];for(let r=0;r<11;r++){const z=-1.75-r*.95,n=5+r*1;for(let i=0;i<n;i++){const x=(i-(n-1)/2)*(.86)+(rnd(r*31+i)-.5)*.3+((r%2)*.2);if(r==0&&Math.abs(x)<.6)continue;const m=new THREE.MeshStandardMaterial({color:'#6f8f8a',roughness:.25,emissive:new THREE.Color('#ffbe5a'),emissiveIntensity:0}),zz=z+(rnd(r*17+i)-.5)*.4,y=hy(x,zz)-.1;const o=add(sc,lg,m,x,y,zz);o.scale.setScalar(1.05);add(o,bg,bm,0,.04,0);add(o,tg,bm,0,.345,0);const h=halo(sc,1.15,x,y+.18,zz+.02);const s=add(sc,new THREE.SphereGeometry(.026,10,8),glow('#ffe2a0',1.1),x,y,zz);s.castShadow=s.receiveShadow=false;e.K.push({o,h,s,x,y,z:zz,d:Math.hypot(x,(zz+.6)*.62),i:e.K.length})}}
 e.pl=new THREE.PointLight('#ffbf66',0,14,1.1);e.pl.position.set(0,1.8,-4.5);sc.add(e.pl)
},up(t,e){e.l.set(t,1);let L=0;const t0=T(3,0)+.05,t1=T(3,4);for(const k of e.K){const w=t0+k.d*.235,v=back(seg(t,w,.4)),f=1+.07*Math.sin(t*9+k.i*2.1);L+=cl(v);k.o.material.emissiveIntensity=1.05*cl(v,0,1.2)*f;k.h.material.opacity=.6*cl(v)*f;const u=t-t1-rnd(k.i)*1.5;k.s.visible=u>0;if(u>0){const q=1-Math.exp(-u*.85);k.s.position.set(k.x+.12*Math.sin(t*1.4+k.i),k.y+.3+q*(1.9+2.1*rnd(k.i+50)),k.z);k.s.scale.setScalar(Math.min(1,u*4)*(.8+.4*Math.sin(t*4+k.i)))}}e.pl.intensity=7*L/e.K.length}});
// ---------- captions
const groups=[[4,3],[2,2,2],[3,3],[3,2]];
const disp={'0:4':'حبٌّ','1:1':'اشتياقٌ','1:5':'يسكنِ','2:0':'صلّى','3:4':'الألسنِ'};
const caps=[];S.forEach((ws,s)=>{let i=0;let gs=groups[s];let n=gs.reduce((a,b)=>a+b,0);if(n!==ws.length)console.log('CAPTION GROUP MISMATCH',s,n,ws.length);for(const g of gs){caps.push({s,ws:ws.slice(i,i+g).map((w,k)=>({t:w.a,x:disp[s+':'+(i+k)]||w.w}))});i+=g}});
const END=15.3;caps.forEach((c,i)=>{c.a=c.ws[0].t-.05;c.b=caps[i+1]?caps[i+1].ws[0].t-.05:END});
// a fading word is drawn solid first, then faded as one piece, so joined letters show no seams
const wc=document.createElement('canvas');wc.width=1080;wc.height=1920;const wx=wc.getContext('2d');
function word(x,X,Y){if(cx.globalAlpha>.999)return cx.fillText(x,X,Y);wx.clearRect(0,0,1080,1920);wx.font=cx.font;wx.direction='rtl';wx.textAlign='right';wx.fillStyle=cx.fillStyle;wx.fillText(x,X,Y);cx.drawImage(wc,0,0)}
function caption(t,e,s){cx.save();if(t>=END){const k=oe(seg(t,END,.45)),k2=oe(seg(t,END+.15,.45));cx.textAlign='center';cx.fillStyle=e.ink;cx.direction='rtl';cx.font='800 88px Alex';cx.globalAlpha=k;cx.fillText('زيد الجراح',540,1520+(1-k)*26);cx.direction='ltr';cx.font='600 54px AlexL';cx.globalAlpha=k2*.9;cx.fillText('@Zaidaljarrah_',540,1626+(1-k2)*26);cx.restore();return}
 const c=caps.find(c=>t>=c.a&&t<c.b)||caps[0];if(c.s!==s){cx.restore();return}cx.direction='rtl';cx.textAlign='right';cx.textBaseline='alphabetic';
 let f=100;const set=()=>{cx.font=`800 ${f}px Alex`;return c.ws.map(w=>cx.measureText(w.x).width)};let w=set();const sp=()=>f*.27;const tot=()=>w.reduce((a,b)=>a+b,0)+sp()*(w.length-1);while(tot()>920){f-=2;w=set()}
 let x=540+tot()/2;const now=c.ws.filter(q=>t>=q.t-.03).length-1,fo=1-seg(t,c.b-(c.b===END?.25:.12),c.b===END?.25:.12);c.ws.forEach((q,i)=>{const k=oe(seg(t,q.t-.05,.22));if(t>=q.t-.05){cx.globalAlpha=k*fo;cx.fillStyle=i==now?e.hi:e.ink;word(q.x,x,1534+(1-k)*26)}x-=w[i]+sp()});cx.restore()}
// ---------- accumulation renderer: jittered sun + sky dome = soft shadows, AO and AA
const rt=new THREE.WebGLRenderTarget(Wd,Ht,{type:THREE.HalfFloatType}),acc=new THREE.WebGLRenderTarget(Wd,Ht,{type:THREE.FloatType,depthBuffer:false});
const qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
const addM=new THREE.ShaderMaterial({uniforms:{m:{value:rt.texture},w:{value:1}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D m;uniform float w;void main(){gl_FragColor=vec4(texture2D(m,u).rgb*w,1.);}',blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,depthTest:false,depthWrite:false});
const finM=new THREE.ShaderMaterial({uniforms:{m:{value:acc.texture},s:{value:0}},vertexShader:addM.vertexShader,fragmentShader:`varying vec2 u;uniform sampler2D m;uniform float s;
 float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+s)*43758.5453);}
 void main(){vec3 c=texture2D(m,u).rgb;vec3 x=c/(1.+max(vec3(0.),c-.8)*.55);vec3 g=mix(x*12.92,1.055*pow(max(x,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,x));g+=(h(gl_FragCoord.xy)-.5)*.022;gl_FragColor=vec4(g,1.);}`,depthTest:false});
const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),addM);qs.add(quad);
const cam=new THREE.PerspectiveCamera(30,Wd/Ht,.1,120);
const hal=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
const starts=S.map((w,i)=>i?w[0].a-[0,.4,.5,.1][i]:-1);
window.sceneAt=t=>{let s=0;starts.forEach((a,i)=>{if(t>=a)s=i});return s};
window.renderAt=async(t,N=8,cap=true)=>{const s=sceneAt(t),e=scenes[s];e.up(t,e);
 const loc=t-Math.max(0,starts[s]),push=1-.03*oe(cl(loc/.8))-.004*loc,D=11*(1.03)*push;
 // lens-shift camera: horizon at camY, frame spans y −1.6…3.6 at z=0
 const n=.1,half=2.95*push/D*n,cy=1.2;cam.position.set(Math.sin(loc*.35)*.10,e.camY,D);cam.rotation.set(0,0,0);cam.updateMatrixWorld();
 R.setRenderTarget(acc);R.setClearColor(0,1);R.clear();
 for(let i=0;i<N;i++){const jx=(hal(i+1,2)-.5)/Wd*2,jy=(hal(i+1,3)-.5)/Ht*2,off=(cy-e.camY)/D*n,hx=half*Wd/Ht,ox=-cam.position.x/D*n;
  cam.projectionMatrix.makePerspective(ox-hx+jx*hx,ox+hx+jx*hx,off+half+jy*half,off-half+jy*half,n,120);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  const a=hal(i+1,2)*6.283,r=Math.sqrt(hal(i+1,3)),c=new V(0,1.2,-1.5);e.sun.position.copy(e.sunDir).normalize().multiplyScalar(18).add(new V(Math.cos(a)*r*.55,Math.sin(a)*r*.55,0)).add(c);e.sun.target.position.copy(c);
  const p=((i+.5)/N)*6.283*3+1,ct=Math.sqrt(1-.92*hal(i+1,5)),sn=Math.sqrt(1-ct*ct);e.dome.position.set(Math.cos(p)*sn,ct,Math.abs(Math.sin(p)*sn)*.9+.25).multiplyScalar(18).add(c);e.dome.target.position.copy(c);
  R.setRenderTarget(rt);R.clear();R.render(e.sc,cam);quad.material=addM;addM.uniforms.w.value=1/N;R.autoClear=false;R.setRenderTarget(acc);R.render(qs,qc);R.autoClear=true}
 quad.material=finM;finM.uniforms.s.value=(Math.round(t*30)%97)*.37;R.setRenderTarget(null);R.render(qs,qc);cx.drawImage(R.domElement,0,0);if(cap)caption(t,e,s);return s};
window.info={starts,T:S.map(w=>w.map(x=>x.a))};window.ready=true;

// ---------- captions alone, transparent, for the path-traced pictures (real/)
window.captionAt=(t,light)=>{const c=caps.find(c=>t>=c.a&&t<c.b),s=t>=END?3:c?c.s:-1;cx.save();cx.setTransform(1,0,0,1,0,0);cx.globalAlpha=1;cx.clearRect(0,0,1080,1920);
 if(s>=0){const e=scenes[s],o={ink:e.ink,hi:e.hi};if(!light){e.ink='#16140f';e.hi='#0d7a50'}else{e.ink='#fbf3e4';e.hi='#ffc65c';cx.shadowColor='rgba(0,0,0,.55)';cx.shadowBlur=22}caption(t,e,s);Object.assign(e,o)}cx.restore();return document.getElementById('out').toDataURL('image/png')};
