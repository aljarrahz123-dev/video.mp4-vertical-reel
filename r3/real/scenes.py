# Path-traced scenes (Blender Cycles). python3 scenes.py -- <scene 0-3> <out dir> <samples> <percent> <frames: a-b | i,j,k> [worker workers]
# Frames are global (30 fps) and resumable. Units match the earlier set: x right, z up, y away; ledge top z=0.
import bpy,math,sys,os,json,random
import numpy as np,time
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];SC=int(A[0]);OUT=A[1];SPP=int(A[2]);PCT=int(A[3])
FR=[int(x) for x in A[4].split(',')] if '-' not in A[4] else list(range(int(A[4].split('-')[0]),int(A[4].split('-')[1])+1))
os.makedirs(OUT,exist_ok=True);H=os.path.dirname(os.path.abspath(__file__));W=json.load(open(H+'/../reel/edl.json'))['words']
T=lambda s,i:[w for w in W if w['s']==s][i]['a'];FPS=30
CUTS=[0,T(1,0)-.4,T(2,0)-.5,T(3,0)-.1,18.0]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;random.seed(4);rs=np.random.default_rng(7);S.render.fps=FPS
F0,F1=int(CUTS[SC]*FPS)-12,int(CUTS[SC+1]*FPS)+12
cl=lambda x,a=0.,b=1.:min(b,max(a,x));lerp=lambda a,b,k:a+(b-a)*k
sm=lambda x:(lambda q:q*q*q*(q*(6*q-15)+10))(cl(x));seg=lambda t,a,d:cl((t-a)/d);out=lambda x:1-(1-cl(x))**3
# ---------- materials
def nt(m):return m.node_tree.nodes,m.node_tree.links
def M(n,c,r=.5,m=0,**k):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    x['b']=b.name;return x
def tex(m,c1,c2,scale=3,bumps=((4,.5,.03),(40,.35,.004)),rough=None,detail=8):
    N,L=nt(m);b=N[m['b']];co=N.new('ShaderNodeTexCoord')
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.62;L.new(co.outputs['Object'],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.32;e[0].color=(*c1,1);e[1].position=.68;e[1].color=(*c2,1);L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color'])
    if rough:
        q=N.new('ShaderNodeMapRange');q.inputs['To Min'].default_value,q.inputs['To Max'].default_value=rough;L.new(n.outputs[0],q.inputs['Value']);L.new(q.outputs[0],b.inputs['Roughness'])
    pv=None
    for sc,st,di in bumps:
        n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=sc;n2.inputs['Detail'].default_value=9;n2.inputs['Roughness'].default_value=.6;L.new(co.outputs['Object'],n2.inputs['Vector']);u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=st;u.inputs['Distance'].default_value=di;L.new(n2.outputs[0],u.inputs['Height'])
        if pv:L.new(pv.outputs[0],u.inputs['Normal'])
        pv=u
    L.new(pv.outputs[0],b.inputs['Normal']);return m
def emis(n,c,s=1):
    x=bpy.data.materials.new(n);x.use_nodes=True;N,L=nt(x);N.clear();e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=s;o=N.new('ShaderNodeOutputMaterial');L.new(e.outputs[0],o.inputs[0]);x['e']=e.name;return x
def thin(n='glass',tint=(1,1,1),gl=.16):
    x=bpy.data.materials.new(n);x.use_nodes=True;N,L=nt(x);N.clear();t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*tint,1);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.04;f=N.new('ShaderNodeLayerWeight');f.inputs[0].default_value=gl;m=N.new('ShaderNodeMixShader');o=N.new('ShaderNodeOutputMaterial');L.new(f.outputs['Fresnel'],m.inputs[0]);L.new(t.outputs[0],m.inputs[1]);L.new(g.outputs[0],m.inputs[2]);L.new(m.outputs[0],o.inputs[0]);return x
brass=tex(M('brass',(.6,.36,.12),.28,1),(.50,.28,.085),(.70,.44,.16),6,((14,.10,.004),(160,.10,.0008)),(.2,.42))
glass=thin(gl=.05);wax=M('wax',(.82,.72,.54),.42,Emission_Color=(1,.55,.22,1),Emission_Strength=.22);wick=M('wick',(.01,.008,.006),.9)
# ---------- geometry
def fin(o,m,bev=0,smooth=True):
    if m:o.data.materials.append(m)
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3
    if smooth and o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
        if bev:o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def par(o,p):
    if p:o.parent=p
    return o
def box(l,d,m,bev=.01,rot=(0,0,0),p=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=rot);o=bpy.context.object;o.scale=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return par(fin(o,m,bev,bev>0),p)
def mesh(v,f,m,l=(0,0,0),p=None,smooth=True):
    me=bpy.data.meshes.new('m');me.from_pydata([tuple(x) for x in v],[],f);o=bpy.data.objects.new('m',me);o.location=l;S.collection.objects.link(o);return par(fin(o,m,0,smooth),p)
def lathe(prof,l,m,p=None,n=64,smooth=True):
    v=[];f=[];L=len(prof)
    for i in range(n):
        a=i/n*2*math.pi
        for r,z in prof:v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n):
        for j in range(L-1):f.append((i*L+j,((i+1)%n)*L+j,((i+1)%n)*L+j+1,i*L+j+1))
    return mesh(v,f,m,l,p,smooth)
def cyl(l,r,h,m,rot=(0,0,0),p=None,v=32,bev=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=l,rotation=rot,vertices=v);return par(fin(bpy.context.object,m,bev),p)
def sph(l,r,m,p=None,s=(1,1,1),seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,location=l,radius=r);o=bpy.context.object;o.scale=s;return par(fin(o,m),p)
def tor(l,R,r,m,rot=(0,0,0),p=None,a=40,b=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=l,rotation=rot,major_segments=a,minor_segments=b);return par(fin(bpy.context.object,m),p)
def empty(l=(0,0,0),p=None):
    o=bpy.data.objects.new('e',None);o.location=l;S.collection.objects.link(o);return par(o,p)
def arch(x,y,w,h,n=28):
    r=w/2;hs=h-r*1.25;P=[(x+r,y),(x+r,y+hs)]
    q=lambda a,b,c:[((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in np.linspace(0,1,n)[1:]]
    return P+q((x+r,y+hs),(x+r,y+hs+r*.8),(x,y+h))+q((x,y+h),(x-r,y+hs+r*.8),(x-r,y+hs))+[(x-r,y)]
def slab(polys,y,d,m,bev=.02,p=None):   # flat shape with holes, standing up, front face at y
    c=bpy.data.curves.new('c','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=d/2-bev;c.bevel_depth=bev;c.bevel_resolution=2
    for P in polys:
        s=c.splines.new('POLY');s.points.add(len(P)-1);s.use_cyclic_u=True
        for i,(a,b) in enumerate(P):s.points[i].co=(a,b,0,1)
    o=bpy.data.objects.new('slab',c);o.location=(0,y+d/2,0);o.rotation_euler=(math.pi/2,0,0);S.collection.objects.link(o);c.materials.append(m);return par(o,p)
rect=lambda w,h0,h1:[(-w/2,h0),(w/2,h0),(w/2,h1),(-w/2,h1)]
def light(kind,l,e,c,size=.1,rot=None,to=None,p=None):
    bpy.ops.object.light_add(type=kind,location=l);o=bpy.context.object;d=o.data;d.energy=e;d.color=c
    if kind=='SUN':d.angle=size
    elif kind=='AREA':d.size=size
    else:d.shadow_soft_size=size
    if to is not None:o.rotation_euler=(Vector(to)-Vector(l)).to_track_quat('-Z','Y').to_euler()
    return par(o,p)
# ---------- animation: one key per frame, so motion blur sees the true path
def key(o,path,fn,idx=-1):
    for f in range(F0-1,F1+2):
        v=fn(f/FPS)
        if idx>=0:getattr(o,path)[idx]=v
        else:setattr(o,path,v)
        o.keyframe_insert(path,index=idx,frame=f)
flick=lambda t:1+.055*math.sin(t*11.3)+.035*math.sin(t*23.7+1)+.025*math.sin(t*41+2)
def lamp(p,scale=1,power=26,rad=.035):
    R=empty((0,0,0),p);R.scale=(scale,)*3;n=6
    ring=lambda r1,r2,z0,z1:lathe([(0,z0),(r1,z0),(r1+.004,z0+.004),(r2+.004,z1-.004),(r2,z1),(0,z1)],(0,0,0),brass,R,64)
    ring(.36,.35,-.24,-.205);ring(.335,.33,-.205,-.12);ring(.35,.35,-.12,-.095);ring(.335,.335,.56,.585);ring(.35,.35,.585,.61)
    lathe([(.35,.61),(.33,.63),(.25,.69),(.17,.77),(.12,.85),(.095,.87),(.095,.93),(.11,.94),(.11,.955),(.06,.985),(.03,1.0),(.03,1.02),(0,1.02)],(0,0,0),brass,R,64)
    for i in range(18):   # vents under the cap
        a=i/18*2*math.pi;o=box((.105*math.cos(a),.105*math.sin(a),.9),(.012,.012,.05),wick,0,(0,0,a),R)
    tor((0,0,1.1),.085,.013,brass,(math.pi/2,0,0),R)
    for i in range(n):
        a=i/n*2*math.pi;x,y=.31*math.cos(a),.31*math.sin(a);cyl((x,y,.235),.014,.66,brass,p=R,v=16)
        for z in(-.05,.235,.52):sph((x,y,z),.021,brass,R,seg=16)
        a2=(i+.5)/n*2*math.pi;ap=.31*math.cos(math.pi/n);w=2*.31*math.sin(math.pi/n)-.02
        g=box((ap*math.cos(a2),ap*math.sin(a2),.235),(.004,w,.64),glass,0,(0,0,a2),R);g.visible_shadow=False
    cyl((0,0,-.085),.17,.02,brass,p=R,bev=.004)
    lathe([(0,-.075),(.105,-.075),(.108,-.06),(.106,.10),(.1,.118),(.085,.112),(.05,.098),(0,.094)],(0,0,0),wax,R,48)
    cyl((0,0,.12),.006,.06,wick,p=R,v=8)
    # flame: two shells, blue root to white-gold body
    P=[(.001,.115),(.026,.135),(.041,.17),(.042,.21),(.031,.265),(.016,.32),(.005,.365),(0,.385)]
    fl=lathe(P,(0,0,0),None,R,32);m=bpy.data.materials.new('flame');m.use_nodes=True;N,L=nt(m);N.clear();co=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');L.new(co.outputs['Generated'],sp.inputs[0]);r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    e[0].position=0;e[0].color=(.05,.12,.6,1);e[1].position=1;e[1].color=(1,.30,.04,1);q=e.new(.16);q.color=(.9,.32,.06,1);q=e.new(.4);q.color=(1,.58,.17,1);q=e.new(.72);q.color=(1,.42,.08,1);L.new(sp.outputs['Z'],r.inputs[0])
    lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.38;em=N.new('ShaderNodeEmission');em.inputs[1].default_value=5;L.new(r.outputs[0],em.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');L.new(lw.outputs['Facing'],mx.inputs[0]);L.new(em.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(mx.outputs[0],o.inputs[0]);fl.data.materials.append(m)
    fl.visible_diffuse=False;fl.visible_shadow=False
    key(fl,'scale',lambda t:(1.02-.05*(flick(t)-1),1.02,.8*flick(t)+.2));key(fl,'rotation_euler',lambda t:.045*math.sin(t*3.1)+.02*math.sin(t*8.3),1)
    pl=light('POINT',(0,0,.23),power,(1,.63,.32),rad,p=R);key(pl.data,'energy',lambda t:power*flick(t));R['light']=pl.name;return R
def ledge(m):box((0,.15,-1.5),(9,.7,3),m,.03)
STONE=lambda n,a,b:tex(M(n,a,.7),a,b,1.6,((3,.25,.02),(28,.25,.004),(140,.15,.001)),(.55,.8))
def sky(y,modes,fac,size=150,clouds=(1,1,1),stars=False):
    # emission backdrop: gradients blended over time, drifting noise clouds, stars
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,y,28),rotation=(math.pi/2,0,0));o=bpy.context.object;o.scale=(size,size,1);m=bpy.data.materials.new('sky');m.use_nodes=True;N,L=nt(m);N.clear()
    g=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],sp.inputs[0]);mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=0;mr.inputs['From Max'].default_value=modes['top'];L.new(sp.outputs['Z'],mr.inputs['Value'])
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=modes.get('cs',(.045,1,.16));L.new(g.outputs['Position'],mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=10;n.inputs['Roughness'].default_value=.58;n.inputs['Distortion'].default_value=.35;L.new(mp.outputs[0],n.inputs['Vector']);cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=modes.get('cov',.5);cr.color_ramp.elements[1].position=.74;L.new(n.outputs[0],cr.inputs[0])
    for f in(F0-1,F1+1):mp.inputs['Location'].default_value=(f/FPS*modes.get('wind',.5),0,f/FPS*.02);mp.inputs['Location'].keyframe_insert('default_value',frame=f)
    act=m.node_tree.animation_data.action
    prev=None
    for i,(cols,cc,ca) in enumerate(modes['list']):
        r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements
        while len(e)<len(cols):e.new(.5)
        for k,(ps,c) in enumerate(cols):e[k].position=ps;e[k].color=(*c,1)
        L.new(mr.outputs[0],r.inputs[0]);mc=N.new('ShaderNodeMix');mc.data_type='RGBA';ma=N.new('ShaderNodeMath');ma.operation='MULTIPLY';ma.inputs[1].default_value=ca;L.new(cr.outputs[0],ma.inputs[0]);L.new(ma.outputs[0],mc.inputs[0]);L.new(r.outputs[0],mc.inputs[6]);mc.inputs[7].default_value=(*cc,1);last=mc.outputs[2]
        if stars and i==stars:
            v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=modes.get('ss',.8);v.inputs['Randomness'].default_value=1;L.new(g.outputs['Position'],v.inputs['Vector']);lt=N.new('ShaderNodeMapRange');lt.inputs['From Min'].default_value=.015;lt.inputs['From Max'].default_value=.05;lt.inputs['To Min'].default_value=1;lt.inputs['To Max'].default_value=0;L.new(v.outputs['Distance'],lt.inputs['Value']);wn=N.new('ShaderNodeSeparateColor');L.new(v.outputs['Color'],wn.inputs[0]);pw=N.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=3;L.new(wn.outputs[0],pw.inputs[0]);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(lt.outputs[0],mu.inputs[0]);L.new(pw.outputs[0],mu.inputs[1]);ad=N.new('ShaderNodeMix');ad.data_type='RGBA';ad.blend_type='ADD';ad.inputs[0].default_value=1;m2=N.new('ShaderNodeMix');m2.data_type='RGBA';m2.inputs[6].default_value=(0,0,0,1);m2.inputs[7].default_value=(3,3.2,3.8,1);L.new(mu.outputs[0],m2.inputs[0]);L.new(last,ad.inputs[6]);L.new(m2.outputs[2],ad.inputs[7]);last=ad.outputs[2]
        if prev is None:prev=last
        else:
            b=N.new('ShaderNodeMix');b.data_type='RGBA';L.new(prev,b.inputs[6]);L.new(last,b.inputs[7])
            for f in range(F0-1,F1+2):b.inputs[0].default_value=fac[i-1](f/FPS);b.inputs[0].keyframe_insert('default_value',frame=f)
            prev=b.outputs[2]
    em=N.new('ShaderNodeEmission');em.inputs[1].default_value=modes.get('e',1);L.new(prev,em.inputs[0]);ou=N.new('ShaderNodeOutputMaterial');L.new(em.outputs[0],ou.inputs[0]);o.data.materials.append(m);o.visible_shadow=False;o.visible_diffuse=False;return o
def terrain(x0,x1,y0,y1,fn,m,nx=160,ny=120):
    X=np.linspace(x0,x1,nx);Y=np.linspace(y0,y1,ny);v=[(x,y,fn(x,y)) for y in Y for x in X];f=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)];return mesh(v,f,m)
def world(c,s):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=next(q for q in w.node_tree.nodes if q.type=='BACKGROUND');b.inputs[0].default_value=(*c,1);b.inputs[1].default_value=s;return b
def keysock(s,fn):
    for f in range(F0-1,F1+2):s.default_value=fn(f/FPS);s.keyframe_insert('default_value',frame=f)
track=lambda K:(lambda t:(lambda i:lerp(K[i][1],K[i+1][1],sm((t-K[i][0])/(K[i+1][0]-K[i][0]))))(max([k for k in range(len(K)-1) if t>=K[k][0]] or [0])))
CAMZ=2.3;FOC=.6;FST=1.6
# ---------- 0: days and nights pass the window, the lamp stays lit
if SC==0:
    pl=tex(M('plaster',(.62,.53,.41),.92),(.50,.41,.30),(.68,.59,.46),.9,((1.6,.35,.09),(9,.35,.02),(70,.35,.003)))
    slab([rect(12,-1,8),arch(0,.35,2.35,3.35)],2.3,.75,pl,.035);st=STONE('sill',(.52,.45,.35),(.70,.62,.50));box((0,2.0,.28),(2.95,1.1,.17),st,.02);wd=tex(M('wood',(.1,.05,.02),.4),(.045,.020,.009),(.125,.060,.027),1,((1.2,.2,.01),(9,.25,.003)),(.34,.6));N,L=nt(wd)
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.55,9,9);co=next(q for q in N if q.type=='TEX_COORD');L.new(co.outputs['Object'],mp.inputs[0])
    for q in N:
        if q.type=='TEX_NOISE':L.new(mp.outputs[0],q.inputs['Vector'])
    ledge(wd)
    gr=tex(M('hill',(.05,.09,.03),1),(.030,.055,.016),(.10,.13,.045),.5,((2,.6,.25),(14,.6,.05)))
    hz=[(19,.95,.8),(30,1.25,1.5),(46,1.7,2.4)]
    for k,(y,a,b) in enumerate(hz):
        c=lerp(0,.55,k/2);g=tex(M('hill%d'%k,(.05,.09,.03),1),tuple(lerp(p,q,c) for p,q in zip((.030,.058,.016),(.14,.19,.22))),tuple(lerp(p,q,c) for p,q in zip((.10,.135,.045),(.22,.27,.28))),.5,((2,.6,.25),(14,.6,.05)))
        terrain(-22,22,y,y+9,lambda x,yy,y=y,a=a,b=b,k=k:-.6+a*1.15*math.exp(-((yy-y-4.5)/3.6)**2)*(1+.35*math.sin(x*.42+k*2)+.16*math.sin(x*1.1+k)+.03*math.sin(x*4+yy*3))+ .15*k-max(0,1.2-(yy-y))*1.3,g)
        tm=tex(M('tree%d'%k,(.02,.04,.012),1),tuple(lerp(p,q,c) for p,q in zip((.012,.025,.008),(.10,.14,.16))),tuple(lerp(p,q,c) for p,q in zip((.035,.06,.018),(.14,.19,.2))),6,((9,1,.1),))
        me=None
        for i in range(70):
            x=rs.uniform(-9-k*2,9+k*2);yy=y+rs.uniform(1.5,5);z=-.6+a*1.15*math.exp(-((yy-y-4.5)/3.6)**2)*(1+.35*math.sin(x*.42+k*2)+.16*math.sin(x*1.1+k)+.03*math.sin(x*4+yy*3))+.15*k;h=rs.uniform(.16,.34)
            if me is None:
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1);o=bpy.context.object;d=np.array([v.co[:] for v in o.data.vertices])
                for v,q in zip(o.data.vertices,d):v.co*=1+.16*math.sin(q[0]*7+q[1]*5)*math.sin(q[2]*6+q[1]*3)
                fin(o,tm);me=o.data
            else:o=bpy.data.objects.new('t',me);S.collection.objects.link(o)
            cy=rs.random()<.35;o.scale=(h*.32,h*.32,h*1.35) if cy else (h*.75,h*.75,h*.72);o.location=(x,yy,z+h*(1.0 if cy else .5));o.rotation_euler=(0,0,rs.uniform(0,6))
    terrain(-16,16,3.6,24,lambda x,y:-1.75+max(0,y-6)*.085+.12*math.sin(x*.7+y*.3)+.05*math.sin(x*2.1-y*1.3),gr,200,160)
    box((0,75,-.75),(200,112,.2),tex(M('plain',(.1,.13,.1),1),(.07,.105,.07),(.13,.17,.11),.3,((2,.5,.2),)),0)
    # t: night share and dusk share
    night=track([(0,0),(2.35,0),(2.95,1),(3.65,1),(4.2,0),(5.5,0)]);dusk=track([(0,0),(1.7,0),(2.4,1),(2.95,1),(3.65,1),(4.05,1),(4.75,0),(5.5,0)])
    ml=light('AREA',(0,9,11),1,(1,.95,.85),12,to=(0,14,-1));key(ml.data,'energy',lambda t:lerp(lerp(1500,500,dusk(t)),45,night(t)));key(ml.data,'color',lambda t:tuple(lerp(lerp(a,b,dusk(t)),c,night(t)) for a,b,c in zip((1,.95,.85),(1,.6,.42),(.5,.66,1))))
    sky(95,dict(top=34,wind=3.2,e=1,cs=(.05,1,.15),cov=.47,ss=.55,list=[([(0,(.40,.56,.76)),(.35,(.14,.32,.68)),(1,(.05,.15,.48))],(.82,.84,.88),.75),([(0,(1.0,.42,.12)),(.22,(.78,.27,.17)),(.5,(.25,.17,.32)),(1,(.05,.07,.2))],(1.0,.40,.22),.7),([(0,(.022,.035,.085)),(.4,(.010,.018,.05)),(1,(.004,.007,.025))],(.03,.04,.08),.5)]),[dusk,night],stars=2)
    cp=Vector((0,-11.3,CAMZ));far=lambda x,z,y:tuple(cp+(Vector((x,18,z))-cp)*((y+11.3)/29.3))
    def arc(k):return lerp(2.3,-2.3,k),.6+3.3*math.sin(math.pi*cl(k,-.15,1.15))
    sn=sph((0,0,0),1.35,emis('sun',(1,.70,.32),5),seg=32);sn.visible_diffuse=False;sn.visible_shadow=False
    key(sn,'location',lambda t:far(*arc(.25+t/3.35 if t<3.3 else (t-3.9)/3.2),88))
    mm=emis('moon',(1,.95,.84),1);N,L=nt(mm);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.5;n.inputs['Detail'].default_value=6;r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[0].color=(.42,.41,.40,1);r.color_ramp.elements[1].position=.6;r.color_ramp.elements[1].color=(1,.96,.86,1);co=N.new('ShaderNodeTexCoord');L.new(co.outputs['Object'],n.inputs['Vector']);L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],N[mm['e']].inputs[0]);N[mm['e']].inputs[1].default_value=.95
    mo=sph((0,0,0),1.35,mm,seg=32);mo.visible_diffuse=False;mo.visible_shadow=False;key(mo,'location',lambda t:far(*arc((t-2.5)/1.7),84))
    # room light: a sun patch from a side window that travels as the day passes, then moonlight, then morning
    day=lambda t:1-dusk(t)
    s=light('SUN',(0,0,5),1,(1,.8,.55),.012);key(s,'rotation_euler',lambda t:(lambda a:tuple(Vector((.62-.34*a,1,-.50+.10*a)).to_track_quat('-Z','Y').to_euler()))((t if t<3.3 else t-3.6)/2.4))
    key(s.data,'energy',lambda t:(3.7*day(t)+1.6*dusk(t)*(1-night(t))+.22*night(t))*sm(abs(t-3.3)/.4));key(s.data,'color',lambda t:tuple(lerp(lerp(a,b,dusk(t)),c,night(t)) for a,b,c in zip((1,.84,.62),(1,.42,.16),(.5,.66,1))))  # beam is dark while it swings back
    gob=M('g',(0,0,0),1);G=empty((-3.1,-4.6,4.6))
    for x in(-1.2,-.4,.4,1.2):box((x,0,0),(.08,.05,7),gob,0,p=G)
    for z in(-2.2,-1.1,0,1.1,2.2):box((0,0,z),(2.5,.05,.08),gob,0,p=G)
    for x in(-6.2,6.2):box((x,0,0),(10,.05,14),gob,0,p=G)
    for o in G.children:o.visible_camera=False;o.visible_diffuse=False;o.visible_glossy=False
    f=light('AREA',(3.5,-6,5),60,(.8,.88,1),5,to=(0,1,1.5));key(f.data,'energy',lambda t:lerp(lerp(150,60,dusk(t)),26,night(t)));key(f.data,'color',lambda t:tuple(lerp(lerp(a,b,dusk(t)),c,night(t)) for a,b,c in zip((.86,.92,1),(.95,.72,.66),(.45,.6,1))))
    b=world((.5,.6,.8),.3);keysock(b.inputs[1],lambda t:lerp(lerp(.42,.16,dusk(t)),.03,night(t)))
    hs=light('SUN',(0,0,9),2,(1,.9,.75),.02,to=(1.2,12,5.5));key(hs.data,'energy',lambda t:.0001)
    L1=empty((0,.55,.35));lamp(L1,1.45,30)
# ---------- 1: the lamp swings deep inside and does not settle
if SC==1:
    for i in range(6):
        c=i/5;m=tex(M('clay%d'%i,(.3,.1,.05),.9),(.20+.10*c,.062+.05*c,.030+.02*c),(.36+.12*c,.125+.06*c,.060+.03*c),1.1,((1.7,.4,.09),(11,.4,.02),(80,.35,.003)))
        slab([rect(13,-1,8.5),arch(0,.0,2.85-i*.34,4.25-i*.40)],1.7+i*1.15,.55,m,.03)
    fl=tex(M('fl',(.2,.08,.04),.5),(.16,.055,.028),(.30,.11,.055),1.4,((2,.2,.03),(30,.25,.004)),(.32,.6));box((0,6,-.1),(12,11,.2),fl,.01);ledge(STONE('ledge',(.085,.032,.018),(.14,.055,.030)))
    bk=M('bk',(.75,.45,.18),1);box((0,9.6,2),(12,.1,10),bk,0)
    x0=CUTS[1];th=lambda t:(lambda x:.235*(1+.12*math.sin(x*.9))*math.cos(x*3.35+.2))(t-x0)
    P=empty((0,1.0,5.6));key(P,'rotation_euler',lambda t:th(t),1);P2=empty((0,0,-2.32),P);key(P2,'rotation_euler',lambda t:.16*(th(t-.16)-th(t))+.0,1)
    for i in range(34):tor((0,0,-.03-i*.067),.026,.0062,brass,(math.pi/2,0,(i%2)*math.pi/2),P,16,8).scale=(1,1.55,1)
    L1=empty((0,0,-1.44),P2);lamp(L1,1.3,120,.03)
    light('AREA',(0,9.2,2.4),75,(1,.62,.28),1.4,to=(0,0,1.4));light('AREA',(-3,-7,6),150,(.95,.62,.48),4,to=(0,1,1));world((.4,.17,.11),.28)
# ---------- 2: dawn light over the Green Dome
if SC==2:
    CAMZ=1.6
    k=lambda t:sm((t-T(2,0)+.4)/2.6)
    sky(120,dict(top=44,wind=1.4,e=1,cs=(.035,1,.12),cov=.50,list=[([(0,(1.0,.50,.18)),(.2,(.80,.36,.24)),(.5,(.22,.24,.45)),(1,(.05,.10,.30))],(1.0,.46,.27),.75),([(0,(1.0,.80,.55)),(.25,(.50,.65,.85)),(.6,(.17,.38,.78)),(1,(.07,.20,.58))],(1,.93,.84),.8)]),[k])
    def ST(rx):
      wh=tex(M('stone',(.6,.53,.43),.85),(.50,.43,.33),(.68,.61,.50),1.4,((5,.25,.02),(60,.3,.003)));N,L=nt(wh);b=N[wh['b']];co=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(rx,0,0);br=N.new('ShaderNodeTexBrick');br.inputs['Scale'].default_value=5.5;br.inputs['Mortar Size'].default_value=.012;br.inputs['Color1'].default_value=(1,1,1,1);br.inputs['Color2'].default_value=(.86,.86,.86,1);br.inputs['Mortar'].default_value=(.45,.45,.45,1);L.new(co.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],br.inputs['Vector']);mu=N.new('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=.75;src=b.inputs['Base Color'].links[0].from_socket;L.new(src,mu.inputs[6]);L.new(br.outputs['Color'],mu.inputs[7]);L.new(mu.outputs[2],b.inputs['Base Color']);return wh
    wh,whs=ST(math.pi/2),ST(0)
    pw=tex(M('white',(.7,.65,.56),.8),(.60,.54,.45),(.74,.69,.60),2,((6,.2,.015),(70,.25,.002)));gn=tex(M('green',(.02,.2,.09),.38,Coat_Weight=.25),(.012,.150,.062),(.028,.235,.105),2.2,((5,.12,.015),(50,.18,.002)),(.3,.55));dg=M('dg',(.008,.08,.035),.5);gold=tex(M('gold',(.85,.55,.17),.22,1),(.75,.46,.12),(.95,.65,.25),8,((20,.05,.002),));dk=tex(M('in',(.06,.045,.035),.95),(.04,.03,.022),(.09,.07,.05),2)
    fl=tex(M('court',(.6,.54,.45),.35),(.50,.44,.36),(.66,.60,.51),.8,((3,.08,.01),(50,.1,.001)),(.22,.45));box((0,12,-.12),(60,24,.2),fl,0);ledge(STONE('ledge',(.55,.48,.38),(.70,.62,.51)))
    B=empty((0,4.2,-.03));xs=[-3.2,-2.4,-1.6,-.8,0,.8,1.6,2.4,3.2]
    slab([rect(8,0,1.18)]+[arch(x,.02,.56,.86,16) for x in xs],-.2,.4,whs,.012,B)
    slab([[(px*1.0,pz) for px,pz in arch(0,0,.1,.1,4)]],5,.1,dk,.01,B)
    for x in xs:
        o=arch(x,.02,.66,.94,16);i=arch(x,.02,.56,.86,16);slab([o,i],-.235,.06,pw,.008,B)
        for sx in(-.33,.33):cyl((x+sx+(.07 if sx<0 else -.07)*0,-.25,.26),.035,.5,pw,p=B,v=20);box((x+sx,-.25,.53),(.1,.1,.045),pw,.006,p=B)
    box((0,.95,.6),(8,.1,1.2),dk,0,p=B);box((0,.5,1.2),(8.1,1.3,.07),pw,.012,p=B);box((0,-.24,1.14),(8.1,.12,.05),pw,.01,p=B)
    for i in range(33):
        x=-3.9+i*.244;slab([[(x-.075,1.23),(x+.075,1.23),(x+.075,1.33),(x+.045,1.33),(x+.045,1.37),(x+.02,1.37),(x+.02,1.41),(x-.02,1.41),(x-.02,1.37),(x-.045,1.37),(x-.045,1.33),(x-.075,1.33)]],-.2,.07,pw,.005,B)
    D=empty((.55,.55,1.23),B);lathe([(0,0),(.95,0),(.95,.05),(.9,.07),(.89,.50),(.93,.53),(.97,.56),(.97,.62),(.93,.64),(0,.64)],(0,0,0),gn,D,96)
    for i in range(16):
        a=i/16*2*math.pi+.1;g=empty((0,0,0),D);g.rotation_euler=(0,0,a);slab([arch(0,.12,.17,.32,10)],-.905,.05,dk,.004,g);slab([arch(0,.09,.24,.39,10),arch(0,.12,.17,.32,10)],-.925,.05,gn,.006,g)
    pr=[(.905*math.cos(a)**.84*(1+.055*math.sin(2*a)) if a<1.57 else 0,.64+1.09*math.sin(a)) for a in np.linspace(0,math.pi/2,44)];pr[-1]=(0,pr[-1][1]);lathe(pr,(0,0,0),gn,D,160)
    for i in range(32):
        a=i/32*2*math.pi;c=bpy.data.curves.new('r','CURVE');c.dimensions='3D';c.bevel_depth=.0085;s=c.splines.new('POLY');q=pr[:-3:2];s.points.add(len(q)-1)
        for j,(r,z) in enumerate(q):s.points[j].co=((r+.002)*math.cos(a),(r+.002)*math.sin(a),z,1)
        o=bpy.data.objects.new('r',c);S.collection.objects.link(o);o.parent=D;c.materials.append(gn)
    def finial(p,z,s):
        lathe([(0,0),(.05*s,0),(.03*s,.03*s),(.018*s,.05*s),(.05*s,.09*s),(.06*s,.12*s),(.05*s,.15*s),(.016*s,.18*s),(.035*s,.22*s),(.04*s,.24*s),(.03*s,.27*s),(.012*s,.3*s),(.01*s,.42*s),(0,.42*s)],(0,0,z),gold,p,32)
        R=.1*s;P=[(R*math.sin(a),R*math.cos(a)) for a in np.linspace(.42,2*math.pi-.42,40)];Q=[(.076*s*math.sin(a),.030*s+.080*s*math.cos(a)) for a in np.linspace(2*math.pi-.62,.62,40)];slab([[(x,z+.52*s+y) for x,y in P+Q]],-.012*s,.024*s,gold,.004*s,p)
    finial(D,1.72,1.05)
    Mn=empty((-1.05,.35,1.23),B);box((0,0,.5),(.56,.56,1.0),wh,.012,p=Mn);box((0,0,.99),(.64,.64,.05),pw,.01,p=Mn);box((0,0,1.04),(.74,.74,.06),pw,.012,p=Mn)
    for q in range(4):
        g=empty((0,0,0),Mn);g.rotation_euler=(0,0,q*math.pi/2);slab([arch(0,.32,.18,.44,12)],-.284,.03,dk,.004,g);slab([arch(0,.28,.27,.54,12),arch(0,.32,.18,.44,12)],-.30,.04,pw,.006,g)
        for x in np.linspace(-.33,.33,8):box((x,-.35,1.13),(.022,.022,.12),pw,.003,p=g)
        box((0,-.35,1.2),(.72,.035,.025),pw,.004,p=g)
    lathe([(.25,1.05),(.24,1.1),(.225,1.15),(.215,1.85),(.24,1.9),(.29,1.96),(.35,2.0),(.35,2.05),(0,2.05)],(0,0,0),wh,Mn,8,False)
    for q in range(20):a=q/20*6.2832;cyl((.325*math.cos(a),.325*math.sin(a),2.1),.009,.11,pw,p=Mn,v=8)
    tor((0,0,2.16),.325,.012,pw,p=Mn);lathe([(.17,2.05),(.16,2.1),(.155,2.62),(.18,2.66),(.25,2.71),(.25,2.75),(0,2.75)],(0,0,0),pw,Mn,40);lathe([(.11,2.75),(.105,3.0),(.13,3.02),(.13,3.05),(0,3.05)],(0,0,0),pw,Mn,32);lathe([(.135*math.cos(a)**.8*(1+.12*math.sin(2*a)),3.05+.24*math.sin(a)) for a in np.linspace(0,1.55,20)]+[(0,3.29)],(0,0,0),pw,Mn,40);finial(Mn,3.28,.72)
    for x in xs:light('POINT',(x,4.6,.6),1.6,(1,.62,.3),.05)
    # palms with real leaflets
    trk=tex(M('trk',(.2,.13,.08),.95),(.12,.075,.042),(.26,.18,.11),7,((12,.8,.03),(60,.5,.005)));lf=M('leaf',(.045,.11,.025),.5,Subsurface_Weight=.08);lf2=M('leaf2',(.07,.13,.03),.55)
    def palm(x,y,h,sd):
        r=np.random.default_rng(sd);G=empty((x,y,-.05));pr=[]
        for i in range(60):u=i/59;pr.append(((.075-.025*u+.05*max(0,.06-u)*8)*(1+.10*((i%3)==0)),h*u))
        o=lathe(pr,(0,0,0),trk,G,20)
        for v in o.data.vertices:v.co.x+=.13*h*.4*(v.co.z/h)**2
        tx=.13*h*.4;C=empty((tx,0,h),G);sw=r.uniform(0,6);key(C,'rotation_euler',lambda t:.018*math.sin(t*1.7+sw),1)
        for i in range(24):
            a=i*2.39996;el=lerp(1.15,-.35,i/23)+r.uniform(-.1,.1);Ln=r.uniform(.72,.95);v=[];f=[];pt=[];x0=z0=0;ang=el
            for j in range(27):pt.append((x0,z0,ang));ds=Ln/26;x0+=ds*math.cos(ang);z0+=ds*math.sin(ang);ang-=.052+.02*(j/26)
            for j,(px,pz,an) in enumerate(pt):
                u=j/26;ll=.25*math.sin(math.pi*min(1,u*.86+.12))**.8
                if j<2:continue
                for sd2 in(-1,1):
                    q=len(v);fx,fz=math.cos(an-.0),math.sin(an);ex=px+ll*.62*fx;ez=pz+ll*.62*fz-ll*.30-r.uniform(0,.02);ey=sd2*ll*.72
                    v+=[(px-.006,0,pz),(px+.012,0,pz+.003),((px+ex)/2+.008,ey*.55,(pz+ez)/2+.02),(ex,ey,ez)];f+=[(q,q+1,q+2),(q,q+2,q+3)]
            q=len(v)
            for j,(px,pz,an) in enumerate(pt):w=.010*(1-j/30);v+=[(px,-w,pz),(px,0,pz+w*1.4),(px,w,pz)]
            for j in range(26):
                b0=q+j*3
                for e in(0,1):f.append((b0+e,b0+e+1,b0+e+4,b0+e+3))
            o=mesh(v,f,lf if i%3 else lf2,(0,0,0),C,False);o.rotation_euler=(0,0,a)
    palm(1.62,2.5,1.65,1);palm(2.15,3.2,2.2,2);palm(-1.85,2.7,1.85,3)
    sun=light('SUN',(0,0,8),3,(1,.7,.4),.02);key(sun,'rotation_euler',lambda t:tuple(Vector((.80,.75,lerp(-.22,-.62,k(t)))).to_track_quat('-Z','Y').to_euler()));key(sun.data,'energy',lambda t:lerp(2.2,3.5,k(t)));key(sun.data,'color',lambda t:tuple(lerp(a,b,k(t)) for a,b in zip((1,.50,.22),(1,.84,.64))))
    b=world((.42,.55,.85),.4);keysock(b.inputs[1],lambda t:lerp(.30,.42,k(t)))
    # doves
    fe=M('dove',(.85,.84,.82),.7,Subsurface_Weight=.1)
    for i in range(11):
        g=empty();sph((0,0,0),.055,fe,g,(2.2,.85,.8),24);sph((.125,0,.018),.03,fe,g,(1.2,.9,.9),16);mesh([(-.1,-.018,0),(-.1,.018,0),(-.22,.05,-.005),(-.23,0,0),(-.22,-.05,-.005)],[(0,1,2,3,4)],fe,p=g)
        ph=i*1.9;fr=17+rs.uniform(-1.5,1.5)
        for sd in(-1,1):
            w1=empty((.02,sd*.03,.02),g);X=[0,.07,.14];mesh([(.055,0,0),(-.055,0,0),(-.075,sd*.15,0),(.075,sd*.15,.004)],[(0,1,2,3)],fe,p=w1);w2=empty((0,sd*.15,0),w1);mesh([(.075,0,.004),(-.075,0,0),(-.115,sd*.09,0),(-.10,sd*.17,0),(-.02,sd*.19,0),(.045,sd*.1,.002)],[(0,1,2,3,4,5)],fe,p=w2)
            key(w1,'rotation_euler',lambda t,s=sd:s*(.18+.85*math.sin(t*fr+ph)),0);key(w2,'rotation_euler',lambda t,s=sd:s*(-.10+.65*math.sin(t*fr+ph-1.0)),0)
        x1,y1,z1=rs.uniform(-.25,.25),rs.uniform(-.5,1.2),rs.uniform(-.1,1.0);d0=T(2,1)+.35+i*.085
        pos=lambda t,x1=x1,y1=y1,z1=z1,d0=d0,ph=ph:(lambda u:(-2.6+u*1.45+x1,1.5+y1,2.0+z1+.42*u+.04*math.sin(t*2.2+ph)))(t-d0)
        key(g,'location',pos);g.rotation_euler=(rs.uniform(-.12,.12),-.27,rs.uniform(-.15,.15));g.scale=(.62,)*3
# ---------- 3: souls light up first, then sparks rise
if SC==3:
    CAMZ=2.9
    sky(110,dict(top=60,wind=.8,e=1,cs=(.03,1,.1),cov=.52,ss=.5,list=[([(0,(.030,.075,.085)),(.25,(.013,.030,.060)),(1,(.003,.007,.022))],(.03,.05,.08),.45)]*2),[lambda t:1.],stars=1)
    hy=lambda x,y:.12*math.sin(x*.9)+.10*math.sin(y*.8+x*.4)+max(0,y-1)*.085+.012*math.sin(x*7+y*5)
    gd=tex(M('gd',(.05,.07,.04),1),(.022,.040,.018),(.075,.090,.045),2.2,((3,.7,.12),(16,.9,.05),(90,.6,.008)));terrain(-14,14,.2,26,lambda x,y:hy(x,y)-.12-max(0,1.5-y)*.3,gd,280,260)
    # short grass near the camera
    gv,gf=[],[]
    for i in range(26000):
        y=.45+rs.random()**1.6*9;x=rs.uniform(-1.9-y*.17,1.9+y*.17);z=hy(x,y)-.125-max(0,1.5-y)*.3;h=rs.uniform(.05,.13);a=rs.uniform(0,6.28);w=.0045;l=rs.uniform(-.05,.05);q=len(gv);dx,dy=w*math.cos(a),w*math.sin(a);gv+=[(x-dx,y-dy,z),(x+dx,y+dy,z),(x+l*.4+dx*.6,y+dy*.6,z+h*.6),(x+l,y+l*.3,z+h)];gf+=[(q,q+1,q+2),(q,q+2,q+3)]
    mesh(gv,gf,tex(M('gr',(.05,.1,.03),.6),(.030,.065,.018),(.085,.12,.040),3,((5,.1,.01),)),smooth=False);ledge(STONE('ledge',(.020,.050,.038),(.036,.080,.060)))
    L1=empty((0,.6,.30));lamp(L1,1.25,24)
    t0,t1=T(3,0)+.05,T(3,4);gl=thin('gl',(1,.97,.92),.22);bg=None;n=0;tot=[]
    def globe(x,y):
        global bg,n
        z=hy(x,y)-.10;R=empty((x,y,z));R.rotation_euler=(rs.uniform(-.05,.05),rs.uniform(-.05,.05),rs.uniform(0,6))
        if bg is None:
            a=lathe([(0,0),(.105,0),(.11,.012),(.085,.035),(.07,.06),(.078,.075),(0,.075)],(0,0,0),brass,R,32);b=lathe([(.06,.075),(.10,.105),(.135,.16),(.142,.21),(.128,.265),(.09,.31),(.062,.335)],(0,0,0),gl,R,32);c=lathe([(.066,.33),(.07,.345),(.05,.37),(.02,.385),(0,.385)],(0,0,0),brass,R,24);b.visible_shadow=False;bg=(a.data,b.data,c.data)
        else:
            for i,d in enumerate(bg):o=bpy.data.objects.new('g',d);S.collection.objects.link(o);o.parent=R;o.visible_shadow=i!=1
        d=math.hypot(x,(y-.6)*.62);w=t0+d*.235;ph=n*2.1;n+=1;on=lambda t:sm((t-w)/.55)*(1+.07*math.sin(t*9+ph)+.04*math.sin(t*17+ph*2))
        m=emis('f',(1,.60,.20),0);keysock(nt(m)[0][m['e']].inputs[1],lambda t:7*on(t));f=sph((0,0,.20),.034,m,R,(1,1,1.9),12);f.visible_diffuse=False;f.visible_shadow=False
        h=emis('h',(1,.52,.17),0);N,L=nt(h);e=N[h['e']];keysock(e.inputs[1],lambda t:.42*on(t));lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');mt=N.new('ShaderNodeMapRange');mt.inputs['To Min'].default_value=.55;mt.inputs['To Max'].default_value=1;L.new(lw.outputs['Facing'],mt.inputs['Value']);L.new(mt.outputs[0],mx.inputs[0]);L.new(e.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],next(q for q in N if q.type=='OUTPUT_MATERIAL').inputs[0]);g=sph((0,0,.205),.118,h,R,seg=20);g.visible_diffuse=False;g.visible_shadow=False;g.visible_glossy=False
        l=light('POINT',(0,0,.21),0,(1,.56,.2),.05,p=R);key(l.data,'energy',lambda t:3.6*on(t))
        # spark
        dl=t1+.05+rs.random()*1.6;s=sph((x,y,z),.017,sm_,seg=10);s.visible_diffuse=False;s.visible_shadow=False;up=1.9+2.3*rs.random();sx=rs.uniform(-.35,.35)
        key(s,'location',lambda t:(lambda u:(x+sx*u*.35+.10*math.sin(t*1.3+ph)*min(1,u),y,z+.3+(1-math.exp(-u*.62))*up*1.25))(max(0,t-dl)));key(s,'scale',lambda t:(max(.0001,sm((t-dl)/.35)*(.8+.35*math.sin(t*3.3+ph))),)*3)
    sm_=emis('sp',(1,.52,.16),6)
    for r in range(10):
        c=5+r
        for i in range(c):
            x=(i-(c-1)/2)*.88+rs.uniform(-.16,.16)+(r%2)*.2;y=1.75+r*1.0+rs.uniform(-.2,.2)
            if r==0 and abs(x)<.62:continue
            globe(x,y)
    light('SUN',(0,0,9),.42,(.5,.68,1),.05,to=(5,11,0));light('AREA',(-3,-6,6),70,(.55,.75,1),4,to=(0,1,.2));world((.05,.09,.16),.7)
# ---------- camera: slow continuous drift, lens shift keeps verticals straight
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cam.rotation_euler=(math.pi/2,0,0);cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_end=400;D0=11.3;cd.lens=36*D0/5.9;cd.shift_y=(1.2-CAMZ)/5.9;cd.dof.use_dof=True;cd.dof.aperture_fstop=[2.0,.9,2.2,2.4][SC]
fo=[.4,.8,3.6,.5][SC];a,b=CUTS[SC],CUTS[SC+1]
key(cam,'location',lambda t:(lambda u:(lerp(-.16,.16,u)*(1 if SC%2==0 else -1),-D0-.22+.62*u,CAMZ+.03*u))((t-a)/(b-a)));key(cd.dof,'focus_distance',lambda t:fo+D0+.22-.62*(t-a)/(b-a))
r=S.render;r.engine='CYCLES';c=S.cycles;c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.05;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='FAST';c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=3;c.transparent_max_bounces=10;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=4;c.use_auto_tile=False;c.use_light_tree=True
r.use_motion_blur=True;r.motion_blur_shutter=.5;r.use_persistent_data=True;r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,PCT;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=[.35,.55,.35,.65][SC];r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB'
w,n=(int(A[5]),int(A[6])) if len(A)>6 else (0,1)
for i,f in enumerate(FR):
    p=f'{OUT}/{f:05d}.png'
    if i%n!=w or os.path.exists(p):continue
    c.seed=f;t_=time.time();S.frame_set(f);r.filepath=p+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(p+'.tmp.png',p);print('FRAME',f,round(time.time()-t_,1),flush=True)
