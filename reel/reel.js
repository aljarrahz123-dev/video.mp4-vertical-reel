import * as THREE from 'three';
const Wd=1080,Ht=1920,V=THREE.Vector3;
const edl=await (await fetch('edl.json')).json();
await document.fonts.load('800 90px Alex','ابدأ');await document.fonts.load('90px Quran','ٱللَّهُ');
const out=document.getElementById('out'),cx=out.getContext('2d');
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});
R.setSize(Wd,Ht,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.NoToneMapping;
R.outputColorSpace=THREE.LinearSRGBColorSpace;
// ---------- helpers
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k;
const seg=(t,a,d)=>cl((t-a)/d),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,oe=x=>1-Math.pow(1-x,4);
const back=x=>{const c=1.4;return x<=0?0:1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const S=[0,1,2,3,4,5,6].map(s=>edl.words.filter(w=>w.s===s));
const T=(s,i)=>S[s][i].a;                      // time of word i in sentence s
const P={plaster:'#e4dccf',ink:'#16140f',green:'#0d7a50',deep:'#0c3b2b',light:'#fff6e2',stone:'#b9ae9d'};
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
// ---------- speaker (cardboard cutout standing in the set)
const spTex=new THREE.Texture();spTex.colorSpace=THREE.SRGBColorSpace;spTex.generateMipmaps=false;spTex.minFilter=THREE.LinearFilter;
const spMat=new THREE.MeshBasicMaterial({map:spTex,transparent:true,depthWrite:false});
const spDepth=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:spTex,alphaTest:.5});
const speaker=new THREE.Mesh(new THREE.PlaneGeometry(1,1),spMat);speaker.castShadow=true;speaker.customDepthMaterial=spDepth;speaker.renderOrder=5;
const crop=document.createElement('canvas');
function setSpeaker(img,bottom,x,sc){crop.width=720;crop.height=bottom;const c=crop.getContext('2d');c.clearRect(0,0,720,bottom);c.filter='contrast(1.38) brightness(.98)';c.drawImage(img,0,0);c.filter='none';
 // contrast grade
 spTex.dispose();spTex.image=crop;spTex.needsUpdate=true;const h=bottom/320*sc,w=2.25*sc;speaker.scale.set(w,h,1);speaker.position.set(x,h/2-.02,0)}
// ---------- scenes
const scenes=[];
function mk(o){const sc=new THREE.Scene();const sun=new THREE.DirectionalLight(o.sunC||'#fff0d8',o.sunI??3.1);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
 const c=sun.shadow.camera;c.left=-6;c.right=6;c.top=6;c.bottom=-6;c.near=1;c.far=40;sun.shadow.bias=-.0006;sun.shadow.normalBias=.02;sun.shadow.radius=2;
 const dome=new THREE.DirectionalLight(o.domeC||'#dfe9ff',o.domeI??1.5);dome.castShadow=true;dome.shadow.mapSize.set(1024,1024);const d=dome.shadow.camera;d.left=-7;d.right=7;d.top=7;d.bottom=-7;d.near=1;d.far=40;dome.shadow.bias=-.001;dome.shadow.normalBias=.04;dome.shadow.radius=3;
 sc.add(sun,sun.target,dome,dome.target,new THREE.HemisphereLight('#ffffff',o.bounce||'#cbb89a',o.hemi??.75));
 const par=add(sc,rbox(9,3,.7,.04),mat(o.parapet||P.plaster),0,-1.5,.15);
 const e={sc,sun,dome,sunDir:new V(...(o.sunDir||[-4.5,6.5,7])),par,camY:2.3,sp:{x:0,s:1},ink:P.ink,hi:P.green,bottom:930,...o};e.sunDir=new V(...(o.sunDir||[-4.5,6.5,7]));o.build(sc,e);scenes.push(e);return e}
const nw=n=>new THREE.Group();
// 0 — ten seconds, then the wall parts "as wide as the heavens and the earth"
mk({camY:2.1,build(sc,e){
 sc.background=skyTex('#2f7fc4','#9fd0ee','#fdf1d6');
 const L=e.L=nw(),Rr=e.R=nw();sc.add(L,Rr);
 add(L,rbox(6,9,.4,.02),mat(P.plaster),-3,2,-1.9);add(Rr,rbox(6,9,.4,.02),mat(P.plaster),3,2,-1.9);
 // ١٠ as solid numerals: slanted stroke + diamond
 const N=e.N=nw();sc.add(N);N.position.set(0,2.72,-1.25);N.scale.setScalar(.9);
 const one=new THREE.Shape();one.moveTo(-.34,.62);one.lineTo(-.1,.66);one.quadraticCurveTo(.16,.05,.1,-.62);one.lineTo(-.06,-.62);one.quadraticCurveTo(-.06,.02,-.34,.62);
 const ex={depth:.26,bevelSize:.025,bevelThickness:.025,bevelSegments:4,curveSegments:24};
 add(N,new THREE.ExtrudeGeometry(one,ex),mat(P.green,{roughness:.55}),-.22,0,0);
 const z=new THREE.Shape();z.moveTo(0,.2);z.lineTo(.2,0);z.lineTo(0,-.2);z.lineTo(-.2,0);z.closePath();e.zero=add(N,new THREE.ExtrudeGeometry(z,ex),mat(P.green,{roughness:.55}),.32,0,0);
 e.ticks=[];for(let i=0;i<60;i++){const a=Math.PI/2-i/60*Math.PI*2,g=nw();g.position.set(Math.cos(a)*1.02,Math.sin(a)*1.02,-.2);g.rotation.z=a;N.add(g);
  const m=mat(P.stone);e.ticks.push(add(g,box(i%5?.09:.16,.032,.12),m));}
 // the wide world behind
 add(sc,new THREE.SphereGeometry(60,96,48),mat('#2c7a4b',{bumpScale:0}),0,-59.2,-24);
 for(let i=0;i<46;i++){const x=Math.sin(i*7.13)*11,zz=-8-(i*37%100)/7;const r=.18+(i*13%10)/26;add(sc,new THREE.IcosahedronGeometry(r,3),mat(i%3?'#1f6b43':'#3c8b55'),x,.95+r-(zz+24)**2*-.0-Math.abs(zz+24)*.03,zz)}
 for(let i=0;i<7;i++){const g=nw();g.position.set(-5+i*1.9,3.1+Math.sin(i*2.4)*.7,-12-i%3);for(let k=0;k<9;k++)add(g,new THREE.SphereGeometry(.2+.17*Math.sin((k+.5)/9*Math.PI)+.04*Math.sin(k*3+i),28,20),mat('#ffffff',{bumpScale:0}),k*.19-.76,Math.sin(k*2.3+i)*.06+.12*Math.sin(k/8*Math.PI),Math.cos(k*2)*.15);sc.add(g)}
},up(t,e){const a=T(0,2),b=T(0,6)+.35,n=Math.floor(cl((t-a)/(b-a))*10);
 e.ticks.forEach((m,i)=>{const on=i<n;m.material.color.set(on?P.green:P.stone);m.scale.set(on?1.5:1,on?1.4:1,on?2:1)});
 const o=io(seg(t,T(0,7)+.25,1.5)),o2=io(seg(t,T(0,9),1.6));e.L.position.x=-(o*1.0+o2*2.2);e.R.position.x=o*1.0+o2*2.2;
 const out=io(seg(t,T(0,7)-.05,.7));e.N.position.y=2.72+out*3.4;e.N.rotation.y=(1-oe(seg(t,0,.9)))*-.6}});
// 1 — five prescribed prayers: five doors
mk({camY:2.2,bottom:846,sunDir:[-3.5,5,7],parapet:P.deep,ink:'#f3ead9',hi:'#5fe0a4',bounce:'#4d7c66',build(sc,e){
 sc.background=new THREE.Color('#0a2a20');const xs=[1.4,.7,0,-.7,-1.4];e.wall=nw();sc.add(e.wall);
 add(e.wall,archWall(12,9,xs.map(x=>[x,2.95,.5,1.3]),.42),mat(P.deep),0,-1,-2.2);
 e.lights=xs.map(x=>add(sc,new THREE.PlaneGeometry(1.0,1.9),new THREE.MeshBasicMaterial({map:skyTex('#ffd98a','#fff0c4','#fffdf4'),color:'#000'}),x,2.6,-2.6));e.lights.forEach(l=>l.castShadow=false);
 e.doors=xs.map(x=>add(sc,rbox(.56,1.5,.06,.015),mat('#1a7a57'),x,2.62,-2.27));
 e.sills=xs.map(x=>add(e.wall,rbox(.68,.08,.3,.015),mat('#d9c8a4'),x,1.9,-1.68));
 e.pt=xs.map(x=>{const p=new THREE.PointLight('#ffdf9e',0,3.2,1.6);p.position.set(x,2.5,-1.3);sc.add(p);return p});
},up(t,e){const st=T(1,11),all=T(1,18);
 e.doors.forEach((d,i)=>{const k=io(seg(t,st+i*.36,.55)),f=io(seg(t,all,.8));d.position.y=2.62+k*1.42;e.lights[i].material.color.set('#ffffff').multiplyScalar(k*(.8+.35*f));e.pt[i].intensity=k*(1.1+2.6*f)})}});
// 2 — the mat, then the verse on the wall
function verse(){const c=document.createElement('canvas');c.width=1500;c.height=900;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;
 const lines=[[['ٱللَّهُ',11],['لَآ',12],['إِلَٰهَ',13],['إِلَّا',14],['هُوَ',15]],[['ٱلْحَىُّ',16],['ٱلْقَيُّومُ',17]]];
 return{t,draw(time){const x=c.getContext('2d');x.clearRect(0,0,1500,900);x.direction='rtl';x.textAlign='right';x.textBaseline='alphabetic';
  lines.forEach((l,j)=>{x.font=(j?230:205)+'px Quran';const sp=j?60:46,ws=l.map(w=>x.measureText(w[0]).width),tot=ws.reduce((a,b)=>a+b,0)+sp*(l.length-1);let px=750+tot/2;
   l.forEach((w,i)=>{const k=oe(seg(time,T(2,w[1])-.05,.35));x.globalAlpha=k;x.fillStyle='#f6ecd6';x.fillText(w[0],px,(j?745:350));px-=ws[i]+sp})});t.needsUpdate=true}}}
mk({camY:2.75,build(sc,e){sc.background=new THREE.Color(P.plaster);
 add(sc,rbox(12,12,.4,.02),mat(P.plaster),0,2,-4.4);
 const st=e.stage=nw();sc.add(st);st.position.set(0,2.45,-2);st.rotation.x=.62;
 const c=document.createElement('canvas');c.width=700;c.height=1100;const x=c.getContext('2d');x.fillStyle='#0d6a47';x.fillRect(0,0,700,1100);
 const fr=(i,col,w)=>{x.strokeStyle=col;x.lineWidth=w;x.strokeRect(i,i,700-2*i,1100-2*i)};fr(34,'#e9d9b4',10);fr(62,'#0a4a33',26);fr(92,'#e9d9b4',5);
 for(let i=0;i<14;i++)for(const yy of[62,1038]){x.save();x.translate(75+i*42.3,yy);x.rotate(Math.PI/4);x.fillStyle='#e9d9b4';x.fillRect(-7,-7,14,14);x.restore()}
 x.fillStyle='#0a4a33';x.beginPath();archPath(x,350,-940,400,760);x.save();x.scale(1,-1);x.beginPath();archPath(x,350,-960,420,780);x.fill();x.strokeStyle='#e9d9b4';x.lineWidth=9;x.stroke();x.restore();
 x.globalAlpha=.1;for(let y=0;y<1100;y+=4){x.fillStyle=y%8?'#000':'#fff';x.fillRect(0,y,700,2)}x.globalAlpha=1;
 const rt=new THREE.CanvasTexture(c);rt.colorSpace=THREE.SRGBColorSpace;rt.anisotropy=8;
 e.rugG=new THREE.PlaneGeometry(1.5,2.36,1,120);e.base=e.rugG.attributes.position.array.slice();
 e.rug=add(st,e.rugG,mat('#ffffff',{map:rt,side:THREE.DoubleSide,roughness:1}),0,0,.1);
 add(st,rbox(2.3,2.9,.14,.03),mat('#d6ccbb'),0,0,0);
 e.v=verse();e.slab=nw();sc.add(e.slab);add(e.slab,rbox(2.95,1.86,.2,.03),mat(P.deep),0,0,0);
 const vp=add(e.slab,new THREE.PlaneGeometry(2.9,1.74),new THREE.MeshBasicMaterial({map:e.v.t,transparent:true}),0,0,.115);vp.castShadow=false;
},up(t,e){const k=io(seg(t,T(2,2)-.45,1.5)),L=2.36,front=L/2-k*L,r=.1+.09*(1-k),p=e.rugG.attributes.position.array,b=e.base;
 for(let i=0;i<p.length;i+=3){const y=b[i+1];if(y>=front){p[i+1]=y;p[i+2]=0}else{const s=front-y,a=s/r,rr=r*(1-.012*a);p[i+1]=front-Math.sin(a)*rr;p[i+2]=r-Math.cos(a)*rr}}
 e.rugG.attributes.position.needsUpdate=true;e.rugG.computeVertexNormals();
 const o=io(seg(t,T(2,11)-.75,.7));e.stage.position.y=2.45-o*4.2;e.stage.visible=o<1;const d=oe(seg(t,T(2,11)-.45,.7));e.slab.visible=t>T(2,11)-.46;e.slab.position.set(0,lerp(5.6,2.8,d),-.95);e.v.draw(t)}});
// 3 — a small thing topples a huge one (right → left)
mk({camY:2.0,sp:{x:.42,s:.86},build(sc,e){sc.background=skyTex('#fff8e6','#ffeec2','#fff8e6');e.add=0;
 add(sc,archWall(12,8,[[-.98,2.55,1.15,2.1]],.5),mat(P.plaster),0,-1,-2.5);e.gl=add(sc,new THREE.PlaneGeometry(1.6,3),glow('#fff3cf',1.05),-.98,2.6,-2.9);e.gl.castShadow=false;
 add(sc,rbox(9,3,1.5,.03),mat('#d8cebd'),0,.06,-1.55);
 e.D=[];let x=1.5,h=.13;for(let i=0;i<8;i++){const w=h*.2,g=nw();g.position.set(x,1.56,-1.35);sc.add(g);const dp=Math.min(.62,h*.62);const m=add(g,rbox(w,h,dp,Math.min(.02,w*.2)),mat(i==0?P.green:P.ink,{roughness:.5}),w/2,h/2,0);e.D.push({g,h,w,x});const nh=h*1.36;x-=h*.42+nh*.2;h=nh}
 e.pl=new THREE.PointLight('#ffe0a0',3,5,1.5);e.pl.position.set(-.98,2.6,-1.9);sc.add(e.pl)
},up(t,e){let s=T(3,1);const n=e.D.length;e.D.forEach((d,i)=>{const dur=.17+i*.028,k=Math.pow(seg(t,s,dur),1.8);let mx;if(i<n-1){const q=e.D[i+1],gap=d.x-(q.x+q.w);mx=Math.asin(cl(gap/d.h))+.0;const k2=io(seg(t,s+dur,.3));mx=lerp(mx,Math.min(1.25,mx+.55),k2)}else mx=Math.PI/2;
  d.g.rotation.z=k*mx;s+=dur*.92})}});
// 4 — the light tile outweighs the boulder
mk({camY:2.2,sunDir:[4.5,6,7],build(sc,e){sc.background=new THREE.Color(P.plaster);add(sc,rbox(12,12,.4,.02),mat('#ddd3c3'),0,2,-3);
 add(sc,rbox(.22,3.1,.22,.03),mat(P.ink,{roughness:.45}),0,1.2,-1.4);const B=e.B=nw();B.position.set(0,2.92,-1.15);sc.add(B);add(B,rbox(2.5,.1,.16,.02),mat(P.ink,{roughness:.45}));
 const hub=add(B,new THREE.CylinderGeometry(.13,.13,.3,40),mat('#cdb98e',{roughness:.4}));hub.rotation.x=Math.PI/2;
 const pan=(x)=>{const g=nw();g.position.x=x;B.add(g);for(const a of[-.36,.36]){const r=add(g,new THREE.CylinderGeometry(.009,.009,.8,8),mat(P.ink),a/2,-.36,0);r.rotation.z=Math.atan2(a,.72)}add(g,new THREE.CylinderGeometry(.44,.36,.07,56),mat('#cdb98e',{roughness:.4}),0,-.74,0);return g};
 e.a=pan(-1.08);e.b=pan(1.08);const rk=new THREE.IcosahedronGeometry(.36,2),p=rk.attributes.position;for(let i=0;i<p.count;i++){const v=new V().fromBufferAttribute(p,i),k=1+.13*Math.sin(v.x*9+v.y*5)+.09*Math.sin(v.z*13+v.y*8);p.setXYZ(i,v.x*k*1.05,v.y*k*.85,v.z*k)}rk.computeVertexNormals();
 add(e.a,rk,mat('#8f8678',{flatShading:true}),0,-.41,0);e.tile=add(e.b,rbox(.3,.3,.07,.02),mat(P.green,{roughness:.5}),0,-.55,0)
},up(t,e){const drop=oe(seg(t,T(4,1),.5)),k=seg(t,T(4,7)-.1,1.6),sw=k<=0?0:1-Math.exp(-4.2*k)*Math.cos(k*9);const a=lerp(.2,-.2,sw);e.B.rotation.z=a;e.a.rotation.z=e.b.rotation.z=-a;e.tile.position.y=lerp(2.6,-.55,drop);e.tile.rotation.y=.5+t*.25}});
// 5 — an endless garden
mk({camY:2.95,sp:{x:0,s:.92},sunDir:[-5,6,4],domeC:'#cfe6ff',build(sc,e){sc.background=skyTex('#3f93d2','#b7dcef','#fff3d6');sc.fog=new THREE.Fog('#f5efdc',14,46);
 const G=e.G=nw();sc.add(G);add(sc,box(60,3,90),mat('#3f8f55'),0,-.2,-46);
 add(sc,box(.9,.06,90),new THREE.MeshStandardMaterial({color:'#7cc4d8',roughness:.12,metalness:.1}),0,1.31,-46);
 for(const s of[-1,1])add(sc,box(.12,.12,90),mat('#efe7d8'),s*.52,1.33,-46);
 const aw=archWall(3.5,2.75,[[0,.02,2.5,2.35]],.22);
 for(let i=0;i<13;i++){const z=-7-i*3.2;if(i%2==0)add(G,aw,mat('#efe7d8'),0,1.3,z);for(const s of[-1,1])for(let q=0;q<4;q++){const x=s*(2.15+q*1.35+(i%2)*.4),h=.55+((i*5+q*3)%4)*.14;add(G,new THREE.CylinderGeometry(.035,.05,h,10),mat('#6b5137'),x,1.3+h/2,z-1.5);
   for(let k=0;k<4;k++)add(G,new THREE.IcosahedronGeometry(.3-k*.03,3),mat(['#1c6c43','#2b8350','#3e9a5e','#217448'][k]),x+Math.sin(k*2.2+i)*.17,1.35+h+k*.13,z-1.5+Math.cos(k*2.2)*.15)}}
},up(t,e){e.G.position.z=(t-T(5,0))*1.05}});
// 6 — a chain that stays unbroken, starting with the next link
mk({camY:2.2,parapet:P.ink,ink:'#f3ead9',hi:'#5fe0a4',sunDir:[-4,6,7],bounce:'#5a7a69',build(sc,e){sc.background=new THREE.Color('#0c3b2b');add(sc,rbox(14,12,.4,.02),mat('#11563e'),0,2,-3);
 const ring=new THREE.Shape();const rr=(p,w,h,r)=>{p.moveTo(-w+r,-h);p.lineTo(w-r,-h);p.absarc(w-r,0,h,-Math.PI/2,Math.PI/2);p.lineTo(-w+r,h);p.absarc(-w+r,0,h,Math.PI/2,Math.PI*1.5)};rr(ring,.5,.27,.27);const hole=new THREE.Path();rr(hole,.37,.14,.14);ring.holes.push(hole);
 const g=new THREE.ExtrudeGeometry(ring,{depth:.06,bevelSize:.035,bevelThickness:.035,bevelSegments:6,curveSegments:28});g.translate(0,0,-.03);
 e.C=nw();sc.add(e.C);e.C.position.set(0,2.62,-1.2);e.K=[];for(let i=0;i<13;i++){const m=add(e.C,g,mat('#d8ccb6',{roughness:.45}),1.05-i*.7,0,0);m.rotation.x=(i%2?1:-1)*Math.PI/4;e.K.push(m)}
},up(t,e){const t0=T(6,0),t1=T(6,4);e.K.forEach((m,i)=>{const w=i==0?t0+.1:t1+(i-1)*.2,k=back(seg(t,w-.25,.5)),l=oe(seg(t,w,.3));m.material.color.set('#d8ccb6').lerp(new THREE.Color('#1fb777'),l);m.position.x=1.05-i*.7-(i?(1-k)*(1.4+i*.12):0);m.visible=i==0||k>0;m.position.y=Math.sin(i*.55)*.16});
 const z=io(seg(t,t1+.5,2.4));e.C.scale.setScalar(lerp(1.15,.72,z));e.C.position.x=lerp(-.55,2.0,z);e.C.rotation.z=.12-.12*z}});
// ---------- captions
const groups=[[2,5,2,3],[3,4,4,4,2,3,3],[2,3,3,3,7,3],[2,4,3],[1,4,2,2],[1,3,3],[2,2,4]];
const disp={'1:11':'دُبُر','3:0':'ثواني','4:3':'شي','5:4':'خالدًا','5:5':'مخلدًا'};
const caps=[];S.forEach((ws,s)=>{let i=0;let gs=groups[s];let n=gs.reduce((a,b)=>a+b,0);if(n!==ws.length)console.log('CAPTION GROUP MISMATCH',s,n,ws.length);for(const g of gs){caps.push({s,ws:ws.slice(i,i+g).map((w,k)=>({t:w.a,x:disp[s+':'+(i+k)]||w.w})),verse:s==2&&i==11});i+=g}});
caps.forEach((c,i)=>{c.a=c.ws[0].t-.04;c.b=caps[i+1]?caps[i+1].ws[0].t-.04:99});
function caption(t,e,s){const c=caps.find(c=>t>=c.a&&t<c.b)||caps[0];if(c.s!==s)return;cx.save();cx.direction='rtl';cx.textAlign='right';cx.textBaseline='alphabetic';
 if(c.verse){cx.textAlign='center';cx.font='800 46px Alex';cx.fillStyle=e.ink;cx.globalAlpha=.8*oe(seg(t,c.a,.3));cx.fillText('سورة البقرة ٢٥٥',540,1500);cx.restore();return}
 let f=96;const set=()=>{cx.font=`800 ${f}px Alex`;return c.ws.map(w=>cx.measureText(w.x).width)};let w=set();const sp=()=>f*.27;const tot=()=>w.reduce((a,b)=>a+b,0)+sp()*(w.length-1);while(tot()>920){f-=2;w=set()}
 let x=540+tot()/2;const now=c.ws.filter(q=>t>=q.t-.03).length-1;c.ws.forEach((q,i)=>{const k=oe(seg(t,q.t-.05,.22));if(t>=q.t-.05){cx.globalAlpha=k;cx.fillStyle=i==now?e.hi:e.ink;cx.fillText(q.x,x,1534+(1-k)*26)}x-=w[i]+sp()});cx.restore()}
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
function srcTime(t){const s=edl.segs;for(let i=0;i<s.length;i++){const e=s[i].t+s[i].b-s[i].a;if(t<e||i==s.length-1)return[Math.min(s[i].b+Math.max(0,t-e),s[i].a+Math.max(0,t-s[i].t)),i]}}
const starts=S.map((w,i)=>i?w[0].a-.1:-1);
const BAD=[[8.110,8.650],[18.950,19.317],[21.050,21.550],[28.650,29.717],[33.350,33.817],[45.017,46.683]]; // blur transitions in the source clip
const sharp=(x,s)=>{for(const[a,b]of BAD)if(x>=a&&x<=b){const st=S[s][0].src,nx=S[s+1]?.[0].src??45.2;
 if(st>=a-.1)return b+.04;if(nx>=a&&nx<=b+.3)return a-.04;return x-a<b-x?a-.04:b+.04}return x};
window.sceneAt=t=>{let s=0;starts.forEach((a,i)=>{if(t>=a)s=i});return s};
window.frameAt=t=>Math.min(1364,Math.round(sharp(srcTime(t)[0],sceneAt(t))*30));
window.renderAt=async(t,N=8,cap=true)=>{const s=sceneAt(t),e=scenes[s];const[st,si]=srcTime(t);const f=String(Math.min(1364,Math.round(sharp(st,s)*30))).padStart(5,'0');
 const img=new Image();img.src=`cut/${f}.png`;await img.decode();const punch=si%2?1.035:1;setSpeaker(img,e.bottom,e.sp.x,e.sp.s*punch);e.sc.add(speaker);speaker.position.y-=io(seg(t,38.45,.65))*3.2*e.sp.s;e.up(t,e);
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
