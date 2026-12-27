import bpy,math,sys,random
from mathutils import Vector
# still:     desk.py -- <ui.png> <out.png> <push 0-1> <samples> <percent>
# animation: desk.py -- <ui dir> <out dir> anim <samples> <percent> <frames> ; resumable, also writes screen corners
import os,json
A=sys.argv[sys.argv.index('--')+1:];anim=A[2]=='anim';ui,out,k,spp=A[0],A[1],(0 if anim else float(A[2])),int(A[3])
if anim:uid,outd=ui,out;ui=uid+'/00000.jpg';os.makedirs(outd,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;random.seed(4)
def M(n,c,r=.5,m=0,**k):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return x
def noise(m,scale,strength,dist=.002):
    t=m.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=8
    c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],n.inputs['Vector']);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=strength;u.inputs['Distance'].default_value=dist
    t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);return m
def fin(o,m,bev=0,smooth=True):
    if m:o.data.materials.append(m)
    if bev:
        q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=4
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
        if bev:o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def box(l,d,m,bev=.002,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=rot);o=bpy.context.object;o.scale=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return fin(o,m,bev)
def cyl(l,r,h,m,bev=.001,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=l,rotation=rot,vertices=64);return fin(bpy.context.object,m,bev)
def lathe(prof,l,m):
    n=72;v=[];f=[]
    for i in range(n):
        a=i/n*2*math.pi
        for r,z in prof:v.append((r*math.cos(a),r*math.sin(a),z))
    L=len(prof)
    for i in range(n):
        for j in range(L-1):f.append((i*L+j,((i+1)%n)*L+j,((i+1)%n)*L+j+1,i*L+j+1))
    me=bpy.data.meshes.new('l');me.from_pydata(v,[],f);o=bpy.data.objects.new('l',me);o.location=l;S.collection.objects.link(o);return fin(o,m)
def rod(a,b,r,m):
    a,b=Vector(a),Vector(b);d=b-a;o=cyl((a+b)/2,r,d.length,m,0);o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');return o
# materials
wall=noise(M('wall',(.63,.57,.49),.95),60,.25)
wood=M('wood',(.2,.1,.05),.42);t=wood.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.3,16,16);n1=t.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=3.2;n1.inputs['Detail'].default_value=12;n1.inputs['Distortion'].default_value=.7
rp=t.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=.3;e[0].color=(.085,.038,.018,1);e[1].position=.72;e[1].color=(.33,.17,.08,1);q=e.new(.5);q.color=(.2,.095,.042,1)
bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.18;bu.inputs['Distance'].default_value=.001
for a,c in((co.outputs['Object'],mp.inputs[0]),(mp.outputs[0],n1.inputs['Vector']),(n1.outputs[0],rp.inputs[0]),(rp.outputs[0],b.inputs['Base Color']),(n1.outputs[0],bu.inputs['Height']),(bu.outputs[0],b.inputs['Normal'])):t.links.new(a,c)
blk=noise(M('blk',(.012,.012,.013),.42),900,.08,.0003);alu=M('alu',(.62,.62,.63),.3,1);keyc=M('key',(.72,.69,.63),.6);keyd=M('keyg',(.03,.2,.12),.55)
cer=noise(M('cer',(.74,.7,.62),.28,Coat_Weight=.5),90,.1,.001);cof=M('cof',(.02,.008,.004),.08);pap=M('pap',(.8,.76,.67),.9);lea=noise(M('lea',(.02,.09,.055),.55),350,.3,.0006);leaf=M('leaf',(.035,.13,.035),.45,Subsurface_Weight=.1);terra=noise(M('ter',(.42,.17,.09),.85),200,.2,.0008);soil=noise(M('soil',(.03,.018,.01),1),90,1,.01)
# room: wall y=.42, desk top z=0
box((0,.45,.6),(4,.06,4),wall,0);box((0,0,-.02),(2.2,.84,.04),wood,.004)
# monitor
Z=.37;W,H=.6,.3375
box((0,.12,Z),(W+.016,.022,H+.016),blk,.005);box((0,.145,Z),(.3,.04,.2),blk,.012)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,.1085,Z),rotation=(math.pi/2,0,0));sc=bpy.context.object;sc.scale=(W,H,1)
sm=bpy.data.materials.new('scr');sm.use_nodes=True;t=sm.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(ui);im.interpolation='Cubic'
b.inputs['Base Color'].default_value=(.01,.01,.01,1);b.inputs['Roughness'].default_value=.35;b.inputs['Specular IOR Level'].default_value=.25;t.links.new(im.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.0;sc.data.materials.append(sm)
box((0,.2,.17),(.05,.018,.36),alu,.004);box((0,.16,.005),(.23,.17,.01),alu,.004)
# keyboard
kx,ky=-.03,-.16;box((kx,ky,.009),(.31,.118,.016),alu,.005)
for r in range(5):
    xs=[1]*15 if r<4 else [1.3,1.3,1.3,6,1.3,1.3,1.25,1.25];u=.0198;x=kx-.1485
    for i,w in enumerate(xs):
        box((x+w*u/2,ky+.04-r*.02,.0215),(w*u-.0028,.0172,.009),keyd if (r,i)in((0,0),(2,14)) else keyc,.0022);x+=w*u
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,location=(.2,-.17,.006));mo=bpy.context.object;mo.scale=(.03,.052,.026);fin(mo,keyc)
# mug + coffee
lathe([(0,.002),(.036,.002),(.039,.006),(.041,.09),(.0405,.093),(.038,.092),(.0365,.012),(0,.01)],(-.25,-.03,0),cer);cyl((-.25,-.03,.076),.0375,.002,cof,0)
bpy.ops.mesh.primitive_torus_add(major_radius=.024,minor_radius=.0055,location=(-.292,-.045,.048),rotation=(math.pi/2,0,.35),major_segments=48,minor_segments=16);fin(bpy.context.object,cer)
# notebook + pen
box((.24,-.32,.008),(.15,.2,.014),pap,.001,(0,0,-.22));box((.24,-.32,.0165),(.154,.205,.003),lea,.001,(0,0,-.22));rod((.2,-.38,.0225),(.27,-.27,.0225),.0042,alu)
# plant
lathe([(0,0),(.045,0),(.06,.1),(.063,.1),(.063,.115),(.056,.115),(.054,.095),(0,.095)],(.31,.27,0),terra);cyl((.31,.27,.097),.054,.004,soil,0)
for i in range(34):
    a=i*2.4;L=.16+random.random()*.17;tilt=.25+random.random()*.75;v=[];f=[];N=12
    for j in range(N+1):
        s=j/N;ang=tilt*(.35+s*1.25);rr=L*s*math.sin(ang);z=L*s*math.cos(ang*.8);w=.021*math.sin(math.pi*min(1,s*.93+.06))**.8
        c=(math.cos(a),math.sin(a));p=(-c[1],c[0]);
        v+=[(c[0]*rr+p[0]*w,c[1]*rr+p[1]*w,z+.004),(c[0]*rr,c[1]*rr,z),(c[0]*rr-p[0]*w,c[1]*rr-p[1]*w,z+.004)]
        if j<N:q=j*3;f+=[(q,q+1,q+4,q+3),(q+1,q+2,q+5,q+4)]
    me=bpy.data.meshes.new('lf');me.from_pydata(v,[],f);o=bpy.data.objects.new('lf',me);o.location=(.31,.27,.095);S.collection.objects.link(o);fin(o,leaf)
# lamp
lx=-.37;cyl((lx,.27,.01),.07,.02,blk,.004);rod((lx,.27,.02),(lx-.03,.27,.42),.006,alu);rod((lx-.03,.27,.42),(lx+.14,.2,.72),.006,alu)
o=lathe([(.014,.085),(.022,.08),(.03,.055),(.075,0),(.073,0),(.028,.052),(.0,.06)],(lx+.16,.19,.66),blk);o.rotation_euler=(.15,-.3,0)
bpy.ops.object.light_add(type='POINT',location=(lx+.165,.187,.675));l=bpy.context.object.data;l.energy=1.6;l.color=(1,.72,.42);l.shadow_soft_size=.025
# framed shelf + books above
box((.12,.36,.86),(.62,.13,.02),wood,.002)
x=-.13
for w,h,c in((.03,.2,(.05,.13,.09)),(.024,.18,(.5,.44,.34)),(.038,.215,(.09,.08,.075)),(.022,.17,(.36,.15,.08)),(.03,.195,(.6,.55,.46))):
    box((x+w/2,.35,.87+h/2),(w-.0015,.1,h),M('bk',c,.7),.002);x+=w
cyl((.26,.35,.91),.035,.08,cer,.006)
# daylight: window sun through muntins
bpy.ops.object.light_add(type='SUN');s=bpy.context.object;s.data.energy=4.2;s.data.angle=.012;s.data.color=(1,.83,.62);d=Vector((.75,.95,-.62));s.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
g=M('g',(0,0,0),1);C=Vector((0,.42,.55))-d.normalized()*2.2;rot=d.to_track_quat('-Z','Y')
def bar(x,y,w,h):
    o=box((0,0,0),(w,h,.01),g,0);o.rotation_mode='QUATERNION';o.rotation_quaternion=rot;o.location=C+rot@Vector((x,y,0));o.visible_camera=False;o.visible_diffuse=False;o.visible_glossy=False
for x in(-.24,.02,.28):bar(x,0,.03,3)
for y in(-.5,-.2,.1,.4):bar(0,y,3,.028)
bar(-1.7,0,2.7,4);bar(1.75,0,2.7,4)
bpy.ops.object.light_add(type='AREA',location=(-1.5,-1.4,1.5));a=bpy.context.object;a.data.size=1.6;a.data.energy=16;a.data.color=(.78,.88,1);a.rotation_euler=(Vector((0,.1,.3))-a.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;next(q for q in w.node_tree.nodes if q.type=='BACKGROUND').inputs[0].default_value=(.10,.115,.14,1)
# camera: k 0 = wide desk, 1 = programme viewer fills the frame
vh=1300/2160*H;vz=Z+(1080-740)/2160*H;f=38;fov=2*math.atan(36/2/f);dend=(vh/2)/math.tan(fov/2)
p0,p1=Vector((.2,-1.38,.66)),Vector((0,.1085-dend,vz));t0,t1=Vector((-.005,.11,.37)),Vector((0,.11,vz))
P=p0.lerp(p1,k);Tt=t0.lerp(t1,min(1,k*1.15));cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam
cam.location=P;cam.rotation_euler=(Tt-P).to_track_quat('-Z','Y').to_euler();cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.lens=f;cd.clip_start=.01;cd.dof.use_dof=True;cd.dof.focus_distance=(Tt-P).length;cd.dof.aperture_fstop=2.2
r=S.render;r.resolution_percentage=int(A[4]) if len(A)>4 else 100;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.04;S.cycles.use_auto_tile=False;r.engine='CYCLES';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.max_bounces=4;r.resolution_x,r.resolution_y=1080,1920
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.45;r.filepath=out;r.image_settings.file_format='PNG';
if not anim:bpy.ops.render.render(write_still=True)
else:
    from bpy_extras.object_utils import world_to_camera_view as w2c
    r.use_persistent_data=True;S.cycles.seed=1;n=int(A[5]);Q={}
    ease=lambda x:x*x*x*(x*(6*x-15)+10)
    def pose(i):
        t=i/30;x=max(0,min(1,(t-.7)/((n-1)/30-.7)));k=ease(x)*.985+.015*i/(n-1);D0,D1=1.5,dend;k=(D0-D0*(D1/D0)**k)/(D0-D1) # geometric, so the zoom feels even
        P=p0.lerp(p1,k);q=t0.lerp(t1,min(1,k*1.15))
        cam.location=P;cam.rotation_euler=(q-P).to_track_quat('-Z','Y').to_euler();cd.dof.focus_distance=(q-P).length;cd.dof.aperture_fstop=2.2+6*k;bpy.context.view_layer.update()
    vw=731/3840*W
    for i in range(n):
        pose(i);Q[i]=[[c.x*1080,(1-c.y)*1920] for c in(w2c(S,cam,Vector((x,.1085,z))) for x,z in((-vw/2-.5/3840*W,vz+vh/2),(vw/2-.5/3840*W,vz+vh/2),(vw/2-.5/3840*W,vz-vh/2),(-vw/2-.5/3840*W,vz-vh/2)))]
    json.dump(Q,open(outd+'/quads.json','w'))
    for i in ([int(x) for x in A[6].split(',')] if len(A)>6 else sorted(range(n),key=lambda i:(i%8,i))):
        f=f'{outd}/{i:05d}.png'
        if os.path.exists(f):continue
        pose(i);r.resolution_percentage=int(A[4]) if i<24 else int(int(A[4])*.75);im.image.filepath=f'{uid}/{i:05d}.jpg';im.image.reload();r.filepath=f;bpy.ops.render.render(write_still=True)
