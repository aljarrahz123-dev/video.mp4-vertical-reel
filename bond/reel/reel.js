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
const S=[0,1,2,3,4,5,6,7].map(s=>edl.words.filter(w=>w.s===s));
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

// the two companions: plain rounded stones, green on the right, gold on the left
const pegG=(()=>{const p=[[0,0],[.3,0],[.345,.03],[.36,.08]];for(let i=0;i<=22;i++){const a=i/22*Math.PI/2;p.push([.36*Math.cos(a)*(1-.06*Math.sin(a)),.86+.4*Math.sin(a)])}return new THREE.LatheGeometry(p.map(q=>new THREE.Vector2(Math.max(0,q[0]),q[1])),72)})();
const PZ=-.62,PH=1.26;
function pegs(sc,e){const f=c=>{const g=nw();sc.add(g);g.position.set(0,-.08,PZ);add(g,pegG,mat(c,{roughness:.42,bumpScale:.4}));return g};e.g=f(P.green);e.y=f(P.gold)}
const hop=(k,n,h)=>Math.abs(Math.sin(cl(k)*Math.PI*n))*h;
const damp=(x,f,d)=>x<=0?1:Math.exp(-d*x)*Math.cos(f*x);
// move a companion along x with a little rocking walk
const walk=(g,x0,x1,k)=>{const q=io(cl(k));g.position.x=lerp(x0,x1,q);g.rotation.z=(x1<x0?1:-1)*.12*Math.sin(cl(k)*Math.PI)*Math.sign(Math.abs(x1-x0));};
const starShape=(n,R0,r0)=>{const s=new THREE.Shape();for(let i=0;i<n*2;i++){const a=Math.PI/2+i*Math.PI/n,r=i%2?r0:R0;i?s.lineTo(Math.cos(a)*r,Math.sin(a)*r):s.moveTo(Math.cos(a)*r,Math.sin(a)*r)}s.closePath();return s};
// 0 — two rings link as the two companions come together; the scholars' books rise behind
mk({build(sc,e){sc.background=new THREE.Color(P.plaster);add(sc,rbox(12,12,.4,.02),mat(P.plaster),0,2,-3);pegs(sc,e);
 const tor=new THREE.TorusGeometry(.74,.085,28,120);e.r1=add(sc,tor,mat(P.green,{roughness:.4,bumpScale:.4}),0,2.85,-1.9);e.r2=add(sc,tor,mat(P.gold,{roughness:.4,bumpScale:.4}),0,2.85,-1.9);e.r1.rotation.x=.2;e.r2.rotation.x=-.2;
 e.B=[];const col=['#0c3b2b','#b9ae9d','#0d7a50','#16140f','#c98d2b','#7d7263','#0c3b2b','#d8ccb6','#0d7a50','#16140f'];let x=1.62;for(let i=0;i<14;i++){const w=.17+(i*7%5)*.028,h=1.28+(i*11%7)*.075,g=nw();g.position.set(x-w/2,0,-1.35);sc.add(g);add(g,rbox(w-.012,h,.7,.018),mat(col[i%10],{roughness:.7}),0,h/2,0);for(const y of[.16,h-.16])add(g,box(w-.03,.022,.01),mat('#e9d9b4'),0,y,.352);x-=w;e.B.push(g)}
},up(t,e){const k=seg(t,T(0,1)-.35,1.35),q=io(k);walk(e.g,1.12,.4,k);walk(e.y,-1.12,-.4,k);
 e.r1.position.x=lerp(1.02,.46,q);e.r2.position.x=lerp(-1.02,-.46,q);const w=damp((t-T(0,1)-1)*1,7,2.6);const s=t>T(0,1)+1?w*.09:0;e.r1.rotation.y=.12+s;e.r2.rotation.y=-.12-s;e.r1.rotation.x=.2;e.r2.rotation.x=-.2;
 e.B.forEach((b,i)=>{const z=back(seg(t,T(0,7)-.12+i*.055,.55));b.position.y=-2.1+z*2.02;b.visible=z>0})}});
// 1 — one holds a heavy beam alone; the other comes up under it, and together they carry faith and worldly life
mk({sunDir:[-4,6.5,7],build(sc,e){sc.background=new THREE.Color('#d9cdb9');add(sc,rbox(12,12,.4,.02),mat('#d6cab6'),0,2,-3.2);pegs(sc,e);e.y.position.x=-.82;e.g.position.x=.82;
 const K=e.K=nw();sc.add(K);K.position.set(-.82,PH-.08,PZ);add(K,rbox(3.05,.2,.85,.03),mat(P.ink,{roughness:.55}),.82,.1,0);
 // religion: a mihrab  ·  worldly life: a house
 e.m=nw();K.add(e.m);const aw=archWall(.98,1.34,[[0,.0,.56,1.04]],.26);add(e.m,aw,mat('#efe7d8'),0,0,-.13);const c=new THREE.Shape();archPath(c,0,0,.56,1.04);add(e.m,new THREE.ExtrudeGeometry(c,{depth:.05,bevelEnabled:false}),mat(P.green,{roughness:.6}),0,0,-.12);add(e.m,rbox(1.1,.09,.36,.015),mat('#efe7d8'),0,1.38,0);
 add(e.m,new THREE.CylinderGeometry(.012,.012,.3,8),mat(P.ink),0,.86,.02);e.lamp=add(e.m,new THREE.SphereGeometry(.07,24,16),glow('#ffdf9e',1.05),0,.68,.02);
 e.h=nw();K.add(e.h);add(e.h,rbox(.86,.72,.6,.02),mat('#c98d2b',{roughness:.8}),0,.36,0);const rf=new THREE.Shape();rf.moveTo(-.55,0);rf.lineTo(.55,0);rf.lineTo(0,.46);rf.closePath();add(e.h,new THREE.ExtrudeGeometry(rf,{depth:.66,bevelSize:.02,bevelThickness:.02,bevelSegments:2}),mat('#7a3f22'),0,.73,-.33);
 add(e.h,rbox(.2,.38,.05,.01),mat(P.ink),-.16,.19,.3);add(e.h,rbox(.2,.2,.05,.01),glow('#ffe7b0',1),.2,.42,.3).castShadow=false;add(e.h,rbox(.13,.32,.13,.01),mat('#7a3f22'),.28,1.12,-.05)
},up(t,e){const k=seg(t,T(1,0)+.05,1.25),y=lerp(-1.25,-.08,back(k)*.98+.02*oe(k));e.g.position.y=y;const d1=t-T(1,3)-.12,d2=t-T(1,4)-.12;const dip=(d,s)=>d<=0?0:s*Math.exp(-5*d)*Math.sin(16*d);
 const base=Math.atan2(y+PH-(PH-.08),1.64),str=(1-oe(k))*.02*Math.sin(t*31);e.K.rotation.z=Math.max(-.62,base)+str;const p=-Math.abs(dip(d1,.05)+dip(d2,.05));e.K.position.y=PH-.08+p;e.y.scale.y=e.g.scale.y=1+p*.8;e.y.rotation.z=lerp(.09,0,oe(k))+str;
 const fall=(o,x,t0)=>{const q=seg(t,t0-.45,.57);o.visible=q>0;o.position.set(x,.2+7.5*(1-q*q),0)};fall(e.m,1.62,T(1,3));fall(e.h,.0,T(1,4))}});
// 2 — sincere advice: the needle finds true
mk({parapet:P.deep,ink:'#f3ead9',hi:'#5fe0a4',bounce:'#4d7c66',sunDir:[-3.5,6,7],build(sc,e){sc.background=new THREE.Color('#0a2a20');add(sc,rbox(12,12,.4,.02),mat('#11503a'),0,2,-3);pegs(sc,e);
 const C=e.C=nw();sc.add(C);C.position.set(0,2.75,-2.3);const d=add(C,new THREE.CylinderGeometry(1.12,1.12,.16,96),mat('#efe7d8'),0,0,0);d.rotation.x=Math.PI/2;add(C,new THREE.TorusGeometry(1.12,.075,24,128),mat(P.gold,{roughness:.35}),0,0,.05);
 for(let i=0;i<48;i++){const a=i/48*6.2832,m=nw();m.position.set(Math.sin(a)*.93,Math.cos(a)*.93,.1);m.rotation.z=-a;C.add(m);add(m,box(i%12?.02:.05,i%4?.06:.14,.03),mat(i?P.ink:P.green))}
 const st=add(C,new THREE.ExtrudeGeometry(starShape(8,.62,.36),{depth:.02,bevelEnabled:false}),mat('#dccfb6'),0,0,.08);
 e.N=nw();C.add(e.N);e.N.position.z=.2;const half=s=>{const q=new THREE.Shape();q.moveTo(-.12,0);q.lineTo(.12,0);q.lineTo(0,s*.86);q.closePath();return new THREE.ExtrudeGeometry(q,{depth:.05,bevelSize:.012,bevelThickness:.012,bevelSegments:2})};add(e.N,half(1),mat(P.green,{roughness:.4}));add(e.N,half(-1),mat(P.ink,{roughness:.4}));const h=add(e.N,new THREE.CylinderGeometry(.075,.075,.12,40),mat(P.gold,{roughness:.3}),0,0,.05);h.rotation.x=Math.PI/2
},up(t,e){const x=t-T(2,0);e.N.rotation.z=x<=0?1.9:1.9*Math.exp(-3.1*x)*Math.cos(8.5*x);const l=io(seg(t,T(2,0)-.05,.4));e.g.position.x=lerp(.62,.47,l);e.g.rotation.z=.15*l*(1-.4*io(seg(t,T(2,1)+.1,.5)));e.y.position.x=-.47;e.y.rotation.z=.05*l}});
// 3 — side by side over every hill, in storm and in sun
mk({sunDir:[-4.5,6,6],build(sc,e){const c=e.cv=document.createElement('canvas');c.width=16;c.height=512;e.sky=new THREE.CanvasTexture(c);e.sky.colorSpace=THREE.SRGBColorSpace;sc.background=e.sky;pegs(sc,e);
 e.w=2*Math.PI/3.6;e.amp=.27;e.v=1.6;e.hh=X=>.42+e.amp*Math.sin(e.w*X);
 const s=new THREE.Shape();s.moveTo(-16,-2);for(let x=-16;x<=16;x+=.06)s.lineTo(x,e.hh(x));s.lineTo(16,-2);s.closePath();e.G=add(sc,new THREE.ExtrudeGeometry(s,{depth:1.5,bevelEnabled:false}),mat('#2c7a4b'),0,0,-1.5);
 const s2=new THREE.Shape();s2.moveTo(-18,-2);for(let x=-18;x<=18;x+=.12)s2.lineTo(x,1.0+.34*Math.sin(x*1.1+1)+.14*Math.sin(x*2.3));s2.lineTo(18,-2);s2.closePath();e.G2=add(sc,new THREE.ExtrudeGeometry(s2,{depth:1,bevelEnabled:false}),mat('#1f6b43'),0,0,-5);
 e.S=add(sc,new THREE.SphereGeometry(.5,48,32),glow('#ffd36b',1.1),.85,3.15,-6);e.S.castShadow=false;
 e.cl=nw();sc.add(e.cl);e.cm=mat('#ffffff',{bumpScale:0});for(let j=0;j<3;j++)for(let k=0;k<9;k++)add(e.cl,new THREE.SphereGeometry(.3+.24*Math.sin((k+.5)/9*Math.PI)+.05*Math.sin(k*3+j),28,20),e.cm,k*.27-1.1+(j-1)*1.9,3.25+Math.sin(k*2.3+j)*.08+.15*Math.sin(k/8*Math.PI)+(j==1?.15:-.05),-2.6+Math.cos(k*2)*.2-(j%2)*.5);
 e.R=[];const rm=e.rm=new THREE.MeshBasicMaterial({color:'#cfe0ea',transparent:true,opacity:.6});for(let i=0;i<110;i++){const r=add(sc,box(.012,.3,.012),rm,(i*.6180339%1)*4.4-2.2,0,-2.2+(i*.377%1)*2);r.castShadow=r.receiveShadow=false;r.rotation.z=-.16;e.R.push(r)}
},up(t,e){const a=io(seg(t,T(3,3)-.22,.3))-io(seg(t,T(3,4)-.12,.35))+io(seg(t,T(3,6)-.2,.3)),st=cl(a);const x=e.cv.getContext('2d'),g=x.createLinearGradient(0,0,0,512),mx=(p,q)=>'#'+new THREE.Color().setStyle(p,THREE.LinearSRGBColorSpace).lerp(new THREE.Color().setStyle(q,THREE.LinearSRGBColorSpace),st).getHexString(THREE.LinearSRGBColorSpace);
 g.addColorStop(0,mx('#2f7fc4','#2a333b'));g.addColorStop(.6,mx('#9fd0ee','#5d6a72'));g.addColorStop(1,mx('#fdf1d6','#8b9294'));x.fillStyle=g;x.fillRect(0,0,16,512);e.sky.needsUpdate=true;
 e.sun.intensity=lerp(3.1,.7,st);e.dome.intensity=lerp(1.5,1.25,st);e.cm.color.set('#ffffff').lerp(new THREE.Color('#4a545b'),st);e.cl.position.set(lerp(3.6,0,st),lerp(.35,0,st),0);e.S.position.y=lerp(3.15,.2,st);
 const X=-(t-T(3,3)-.5)*e.v-.77;e.G.position.x=-X;e.G2.position.x=(t-T(3,0))*.35;
 for(const[p,x0]of[[e.g,.52],[e.y,-.52]]){const w=X+x0;p.position.set(x0,e.hh(w)-.03,PZ-.1);p.rotation.z=Math.atan(e.amp*e.w*Math.cos(e.w*w))*.5}
 e.rm.opacity=.62*st;e.R.forEach((r,i)=>{r.visible=st>.02;const q=(i*.7548%1+t*2.1)%1;r.position.y=3.5-q*3.7;})}});
// 4 — he loves for him what he loves for himself: the same tree, twice
mk({sunDir:[-4.5,6.5,7],build(sc,e){sc.background=new THREE.Color(P.plaster);add(sc,rbox(12,12,.4,.02),mat(P.plaster),0,2,-3.4);pegs(sc,e);e.g.position.x=.8;e.y.position.x=-.8;
 const tree=x=>{const g=nw();g.position.set(x,0,-1.65);sc.add(g);const pot=add(g,new THREE.CylinderGeometry(.36,.27,.5,48),mat('#d6ccbb'),0,.12,0);const s=nw();s.position.y=.35;g.add(s);const tr=add(s,new THREE.CylinderGeometry(.045,.075,1.5,16),mat('#6b5137'),0,.75,0);const L=[];
  const pts=[[0,1.75,0,.44],[-.3,1.55,.1,.33],[.32,1.6,.05,.34],[-.17,2.0,.05,.33],[.2,2.08,-.05,.31],[0,1.5,.28,.3],[.02,2.3,0,.25]];pts.forEach((p,i)=>{const m=add(s,new THREE.IcosahedronGeometry(p[3],4),mat(['#1c6c43','#2b8350','#3e9a5e','#217448'][i%4]),p[0],p[1],p[2]);L.push(m)});
  const F=[[-.34,1.5,.42],[.3,1.72,.4],[0,1.62,.58],[-.12,1.95,.4],[.36,1.42,.32],[.14,2.2,.27],[-.38,1.8,.28]].map(p=>add(s,new THREE.SphereGeometry(.075,24,16),mat('#d9791f',{roughness:.4}),...p));return{g,pot,s,L,F}};
 e.t1=tree(-.8);e.t2=tree(.8)
},up(t,e){const grow=(q,t0)=>{const p=back(seg(t,t0-.55,.5));q.pot.position.y=lerp(-1.2,.12,p);const k=oe(seg(t,t0-.15,.55));q.s.visible=k>0;q.s.scale.set(.3+.7*k,Math.max(.01,k),.3+.7*k);q.L.forEach((m,i)=>m.scale.setScalar(Math.max(.001,back(seg(t,t0+.08+i*.045,.45)))));q.F.forEach((m,i)=>m.scale.setScalar(Math.max(.001,back(seg(t,t0+.5+i*.05,.35)))));q.s.rotation.z=.025*Math.sin(t*2.1)};
 grow(e.t1,T(4,1));grow(e.t2,T(4,4));const n=seg(t,T(4,2),.5);e.g.rotation.z=.1*Math.sin(n*Math.PI);e.y.position.y=-.08+hop(seg(t,T(4,2)+.15,.5),1,.12);e.g.position.y=-.08+hop(seg(t,T(4,5)+.1,.45),1,.12)}});
// 5 — he hates for him what he hates for himself: one shelter over both
mk({parapet:P.ink,ink:'#f3ead9',hi:'#5fe0a4',sunC:'#ffe2c0',sunI:2.4,domeI:1.1,hemi:.5,sunDir:[-4,6,7],bounce:'#6a5a48',build(sc,e){sc.background=new THREE.Color('#4a3f35');add(sc,rbox(12,12,.4,.02),mat('#6d5e4e'),0,2,-3.2);pegs(sc,e);e.g.position.x=.62;e.y.position.x=-.62;
 const half=s=>{const g=nw();sc.add(g);g.position.set(0,0,PZ-.05);const a=nw();a.position.set(s*.02,2.28,0);a.rotation.z=-s*.36;g.add(a);add(a,rbox(1.58,.13,1.15,.03),mat(P.green,{roughness:.5}),s*.79,0,0);for(let i=0;i<5;i++)add(a,box(.03,.03,1.17),mat('#0a5a3b'),s*(.2+i*.3),.075,0);add(g,rbox(.13,1.85,.13,.02),mat('#d9c8a4'),s*1.3,.8,0);return g};e.R=half(1);e.L=half(-1);
 const rk=i=>{const g=new THREE.IcosahedronGeometry(.13+(i*7%5)*.028,1),p=g.attributes.position;for(let k=0;k<p.count;k++){const v=new V().fromBufferAttribute(p,k),q=1+.18*Math.sin(v.x*31+v.y*17+i);p.setXYZ(k,v.x*q,v.y*q,v.z*q)}g.computeVertexNormals();return add(sc,g,mat('#1f1b17',{flatShading:true,roughness:.8}))};
 e.K=[];const n0=15,n1=17;for(let i=0;i<n0;i++)e.K.push({m:rk(i),s:-1,x:.25+(i*.618%1)*1.05,t:T(5,1)+.16+i*.21});for(let i=0;i<n1;i++)e.K.push({m:rk(i+3),s:1,x:.25+(i*.618%1)*1.05,t:T(5,4)+.12+i*.17})
},up(t,e){const L=oe(seg(t,T(5,1)-.32,.4)),R0=oe(seg(t,T(5,4)-.32,.4));e.L.position.x=lerp(-3.4,0,L);e.R.position.x=lerp(3.4,0,R0);
 e.y.rotation.z=.1*Math.sin(seg(t,T(5,0),.6)*Math.PI);e.K.forEach((k,i)=>{const yh=2.28-Math.sin(.36)*k.x+.2,d=t-k.t;k.m.visible=d>-.6&&d<1.4;if(d<0)k.m.position.set(k.s*k.x,yh-d*7.5,PZ+.1+(i%3)*.12);else k.m.position.set(k.s*(k.x+d*(1.5+(i%4)*.25)),yh+d*1.9-4.9*d*d,PZ+.1+(i%3)*.12+d*.35);k.m.rotation.set(t*5+i,t*4,i)})}});
// 6 — a good companion to sit with: his light falls on you
mk({parapet:P.deep,ink:'#f3ead9',hi:'#5fe0a4',bounce:'#4d7c66',sunC:'#cfe0ff',sunI:1.0,domeC:'#bcd6ff',domeI:.75,hemi:.45,sunDir:[-3.5,6,7],build(sc,e){sc.background=new THREE.Color('#0a2a20');add(sc,archWall(12,9,[[0,1.0,2.7,3.05]],.45),mat('#145a41'),0,-1,-2.6);add(sc,rbox(12,12,.3,.02),mat('#0f4a35'),0,2,-3.1);pegs(sc,e);
 const cu=(x,c)=>add(sc,rbox(1.0,.24,.8,.1),mat(c,{roughness:.95}),x,.02,PZ);cu(.98,'#8c2f24');cu(-.98,'#8c2f24');
 const F=e.F=nw();sc.add(F);const m=mat(P.gold,{roughness:.35});add(F,new THREE.CylinderGeometry(.012,.012,5,8),m,0,3.35,0);const cn=(r1,r2,h,y)=>add(F,new THREE.CylinderGeometry(r1,r2,h,8),m,0,y,0);cn(.05,.3,.26,.72);cn(.33,.33,.05,.57);cn(.33,.33,.05,-.12);cn(.3,.12,.14,-.21);for(let i=0;i<8;i++){const a=(i+.5)/8*6.2832;add(F,box(.032,.66,.032),m,Math.cos(a)*.3,.22,Math.sin(a)*.3)}
 e.core=add(F,new THREE.CylinderGeometry(.2,.2,.58,32),new THREE.MeshBasicMaterial({color:'#000'}),0,.22,0);e.core.castShadow=false;
 const c=document.createElement('canvas');c.width=c.height=1024;const x=c.getContext('2d');x.translate(512,512);const g=x.createRadialGradient(0,0,20,0,0,512);g.addColorStop(0,'rgba(255,214,130,.95)');for(let i=1;i<=12;i++){const q=i/12;g.addColorStop(q,`rgba(255,${200-30*q|0},${115-55*q|0},${(.9*Math.pow(1-q,2.3)).toFixed(3)})`)};x.fillStyle=g;x.fillRect(-512,-512,1024,1024);x.globalCompositeOperation='destination-out';for(let i=0;i<8;i++){x.save();x.rotate(i*Math.PI/4);x.beginPath();x.moveTo(-6,-70);x.lineTo(-20,-512);x.lineTo(20,-512);x.lineTo(6,-70);x.fillStyle='rgba(0,0,0,.28)';x.fill();x.restore()}
 e.hm=new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(c),transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,opacity:0});e.halo=add(sc,new THREE.PlaneGeometry(4.6,4.6),e.hm,0,2.2,-2.08);e.halo.castShadow=e.halo.receiveShadow=false;
 e.pl=new THREE.PointLight('#ffc56e',0,8,1.4);sc.add(e.pl)
},up(t,e){walk(e.y,-2.4,-.98,seg(t,T(6,2)-.1,1.25));e.y.position.y=lerp(-.08,.12,io(seg(t,T(6,2)+.5,.5)));e.g.position.set(.98,.12,PZ);const d=oe(seg(t,T(6,4)+.35,1.15)),w=damp(t-T(6,5)-.1,4.2,1.1);e.F.position.set(0,lerp(5.2,1.72,d),PZ-.35);e.F.rotation.z=t>T(6,5)?.05*w:.05;
 const l=oe(seg(t,T(6,7)-.05,.45)),l2=io(seg(t,T(6,8)-.05,.8)),v=l*(.7+.3*l2)*(1+.03*Math.sin(t*13)+.02*Math.sin(t*29));e.core.material.color.set('#3a2c18').lerp(new THREE.Color('#fff0c0'),l);e.pl.position.set(0,1.95,PZ+.35);e.pl.intensity=9*v;e.hm.opacity=.85*v;e.halo.rotation.z=(t-T(6,7))*.12;e.halo.position.y=e.F.position.y+.2;
 const n=io(seg(t,T(6,9),.6));e.g.rotation.z=.07*n;e.y.rotation.z+=-.07*n}});
// 7 — he never leaves without good: the door opens on a garden
mk({camY:2.5,sunDir:[-4.5,6.5,6],build(sc,e){sc.background=skyTex('#3f93d2','#b7dcef','#fff3d6');add(sc,archWall(12,9,[[0,1.0,2.05,3.3]],.35),mat(P.plaster),0,-1,-2.6).castShadow=false;pegs(sc,e);
 for(let j=0;j<4;j++)add(sc,new THREE.SphereGeometry(9,64,32),mat(j%2?'#4f9e62':'#2c7a4b',{bumpScale:0}),(j-1.5)*8,-6.6+(j%2)*.5,-52-j*3);for(let j=0;j<3;j++)for(let k=0;k<8;k++)add(sc,new THREE.SphereGeometry(.5+.45*Math.sin((k+.5)/8*Math.PI),24,16),mat('#ffffff',{bumpScale:0}),k*.55-2+(j-1)*4.6,6.2+j%2*1.5+.25*Math.sin(k*2.3),-34).castShadow=false;
 add(sc,box(60,3,60),mat('#3f8f55'),0,-1.55,-33);add(sc,box(1.0,.06,60),mat('#efe0be'),0,-.04,-32);e.fl=add(sc,rbox(9,.5,3,.02),mat('#d8cebd'),0,-.33,-1.9);
 for(let i=0;i<10;i++)for(const s of[-1,1]){const z=-5-i*2.6,x=s*(1.25+(i%2)*.35+i*.12),h=.7;add(sc,new THREE.CylinderGeometry(.04,.06,h,10),mat('#6b5137'),x,h/2,z);for(let k=0;k<4;k++)add(sc,new THREE.IcosahedronGeometry(.42-k*.045,3),mat(['#1c6c43','#2b8350','#3e9a5e','#217448'][k]),x+Math.sin(k*2.2+i)*.2,h+.1+k*.2,z+Math.cos(k*2.2)*.15)}
 e.fw=[];for(let i=0;i<46;i++){const s=i%2?1:-1,z=-2.9-(i*.42)%9,g=nw();g.position.set(s*(.6+(i*.618%1)*.55),-.04,z);sc.add(g);const h=.2+(i*.37%1)*.18;add(g,new THREE.CylinderGeometry(.01,.012,h,6),mat('#217448'),0,h/2,0);const c=['#f3ead9','#d9791f','#e2b23c','#c8452f'][i%4];for(let k=0;k<5;k++)add(g,new THREE.SphereGeometry(.036,12,10),mat(c),Math.cos(k*1.2566)*.045,h+Math.sin(k*1.2566)*.045,0);add(g,new THREE.SphereGeometry(.028,12,10),mat('#7a4a16'),0,h,.02);e.fw.push(g)}
 const leaf=s=>{const g=nw();g.position.set(s*1.02,0,-2.35);sc.add(g);const p=new THREE.Shape(),w=1.02,q=x=>x;const hs=3.3-1.025*1.25;p.moveTo(0,0);p.lineTo(-s*w,0);p.lineTo(-s*w,3.3);p.quadraticCurveTo(0,hs+1.025*.8,0,hs);p.closePath();add(g,new THREE.ExtrudeGeometry(p,{depth:.08,bevelSize:.008,bevelThickness:.008,bevelSegments:2,curveSegments:20}),mat('#0c5a3d',{roughness:.55,side:THREE.DoubleSide}),0,0,0);for(const y of[.35,1.15,1.95])add(g,rbox(.62,.6,.04,.03),mat('#0d7a50',{roughness:.5}),-s*.5,y+.12,.1);const k=add(g,new THREE.TorusGeometry(.07,.016,12,32),mat(P.gold,{roughness:.3}),-s*.9,1.2,.14);return g};e.D=[leaf(1),leaf(-1)];
 e.pl=new THREE.PointLight('#ffe2a4',0,7,1.3);e.pl.position.set(0,1.6,-2.0);sc.add(e.pl)
},up(t,e){const o=io(seg(t,T(7,5)-.12,.95));e.D[0].rotation.y=o*1.9;e.D[1].rotation.y=-o*1.9;e.D[0].visible=e.D[1].visible=true;e.pl.intensity=4.5*o;
 e.g.position.set(.62,-.08,PZ);e.g.rotation.z=.08*Math.sin(seg(t,T(7,1),.9)*Math.PI);
 const a=io(seg(t,T(7,1),2.1)),b=io(seg(t,T(7,6)+.15,4.8));e.y.position.set(lerp(-.62,-.0,a),-.08+hop(a,4,.05)*(1-b)+hop(b,7,.05),lerp(lerp(PZ,-1.75,a),-7.2,b));e.y.rotation.z=0;
 e.fw.forEach((f,i)=>f.scale.setScalar(Math.max(.001,back(seg(t,T(7,6)+.1+(-f.position.z-2.9)*.2+(i%3)*.05,.5)))))}});
// ---------- captions
const groups=[[2,2,3,3],[1,2,2],[2],[2,3,2],[3,3],[3,3],[3,2,2,3],[3,2,2]];
const disp={'6:7':'جليسًا','6:8':'صالحًا'};
const caps=[];S.forEach((ws,s)=>{let i=0;let gs=groups[s];let n=gs.reduce((a,b)=>a+b,0);if(n!==ws.length)console.log('CAPTION GROUP MISMATCH',s,n,ws.length);for(const g of gs){caps.push({s,ws:ws.slice(i,i+g).map((w,k)=>({t:w.a,x:disp[s+':'+(i+k)]||w.w}))});i+=g}});
const END=37.0;caps.forEach((c,i)=>{c.a=c.ws[0].t-.05;c.b=caps[i+1]?caps[i+1].ws[0].t-.05:END});
function caption(t,e,s){cx.save();if(t>=END){const k=oe(seg(t,END,.45));cx.textAlign='center';cx.direction='ltr';cx.font='600 74px AlexL';cx.fillStyle=e.ink;cx.globalAlpha=k;cx.fillText('@Zaidaljarrah_',540,1528+(1-k)*26);cx.restore();return}
 const c=caps.find(c=>t>=c.a&&t<c.b)||caps[0];if(c.s!==s){cx.restore();return}cx.direction='rtl';cx.textAlign='right';cx.textBaseline='alphabetic';
 let f=100;const set=()=>{cx.font=`800 ${f}px Alex`;return c.ws.map(w=>cx.measureText(w.x).width)};let w=set();const sp=()=>f*.27;const tot=()=>w.reduce((a,b)=>a+b,0)+sp()*(w.length-1);while(tot()>920){f-=2;w=set()}
 let x=540+tot()/2;const now=c.ws.filter(q=>t>=q.t-.03).length-1,fo=c.b===END?1-seg(t,END-.25,.25):1;c.ws.forEach((q,i)=>{const k=oe(seg(t,q.t-.05,.22));if(t>=q.t-.05){cx.globalAlpha=k*fo;cx.fillStyle=i==now?e.hi:e.ink;cx.fillText(q.x,x,1534+(1-k)*26)}x-=w[i]+sp()});cx.restore()}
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
const starts=S.map((w,i)=>i?w[0].a-(i==1||i==4||i==5?.42:.18):-1);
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
