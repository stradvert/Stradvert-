# a little desk computer in a tie, on a work call. Blender (Cycles, CPU)
import bpy,math,sys,json,random
from mathutils import Vector,Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; C=bpy.context
def srgb(h):
    h=h.lstrip('#'); f=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)
    return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))+(1,)
def mat(name,col,rough=.6,emit=0,bump=0,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=srgb(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=srgb(col); b.inputs['Emission Strength'].default_value=emit
    if bump:
        nt=m.node_tree; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=14; n.inputs['Detail'].default_value=4
        t=nt.nodes.new('ShaderNodeTexCoord'); u=nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.02
        nt.links.new(t.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs[0],u.inputs['Height']); nt.links.new(u.outputs['Normal'],b.inputs['Normal'])
    return m
def fin(o,m,bev=0,par=None,seg=4,sub=0):
    if m: o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    for p in o.data.polygons: p.use_smooth=True
    if par: o.parent=par
    return o
def box(x,y,z,sx,sy,sz,m,bev=.02,par=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=rot); o=C.object; o.scale=(sx,sy,sz)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return fin(o,m,bev,par)
def cyl(x,y,z,r,h,m,rot=(0,0,0),par=None,bev=.01,r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y,z),rotation=rot,vertices=48)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=h,location=(x,y,z),rotation=rot,vertices=48)
    return fin(C.object,m,bev,par,2)
def ball(x,y,z,s,m,par=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(x,y,z),segments=32,ring_count=16); o=C.object; o.scale=s; return fin(o,m,0,par)
def poly(pts,y,th,m,par=None,loc=(0,0,0),bev=.006):
    me=bpy.data.meshes.new('p'); n=len(pts)
    v=[(a,-th/2,b) for a,b in pts]+[(a,th/2,b) for a,b in pts]
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o); o.location=Vector(loc)+Vector((0,y,0))
    if m: me.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    if par: o.parent=par
    return o
def text(s,x,y,z,size,m,par=None,rot=(math.pi/2,0,0),al='CENTER'):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.align_x=al; cu.align_y='CENTER'; cu.extrude=.002
    cu.font=bpy.data.fonts.load('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'); o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o)
    o.location=(x,y,z); o.rotation_euler=rot; cu.materials.append(m); 
    if par:o.parent=par
    return o
def empty(x,y,z,par=None):
    o=bpy.data.objects.new('e',None); sc.collection.objects.link(o); o.location=(x,y,z); 
    if par:o.parent=par
    return o
M=dict(case=mat('case','#e6d8b8',.55,bump=.25),case2=mat('case2','#cdbd98',.6,bump=.25),dark=mat('dark','#23262b',.5),scr=mat('scr','#12343b',.25,emit=.5),
 face=mat('face','#fff3d6',.5,emit=2.6),wall=mat('wall','#8fa19a',.9,bump=.2),wall2=mat('wall2','#6f827c',.9),floor=mat('floor','#565b63',.95,bump=.5),desk=mat('desk','#a8713f',.5,bump=.15),
 tie=mat('tie','#ffd60a',.7,bump=.3),shirt=mat('shirt','#f5f5f2',.8),chair=mat('chair','#2f3a4d',.85,bump=.4),steel=mat('steel','#9aa0a6',.35,metal=.8),mug=mat('mug','#c8472f',.35),
 white=mat('white','#f4efe2',.7),pot=mat('pot','#b5623c',.8,bump=.3),dead=mat('dead','#8a7440',.9),sea=mat('sea','#2aa7b8',.7),sky=mat('sky','#ffcf8a',.7),sun=mat('sun','#ff7a3c',.7),sand=mat('sand','#f3dda6',.8),
 palm=mat('palm','#1f6b4a',.8),b1=mat('b1','#3f6d8c',.7),b2=mat('b2','#a33b3b',.7),b3=mat('b3','#4c7a4a',.7),note=mat('note','#ffe66b',.8),red=mat('red','#d8452e',.4,emit=.6),ink=mat('ink','#1b1b1b',.8),tube=mat('tube','#f2fbff',.4,emit=5))
# room
box(0,2.6,1.9,9,.1,5,M['wall'],0); box(0,2.53,.28,9,.06,.16,M['wall2'],.01); box(0,0,-.05,9,8,.1,M['floor'],0); box(-3.6,0,1.9,.1,8,5,M['wall'],0)
# beach poster
PX,PZ=1.12,2.12
box(PX,2.5,PZ,1.02,.05,1.3,M['white'],.01); box(PX,2.465,PZ+.2,.9,.02,.78,M['sky'],.002); cyl(PX+.1,2.45,PZ+.02,.2,.012,M['sun'],(math.pi/2,0,0),bev=0)
box(PX,2.44,PZ-.16,.9,.02,.36,M['sea'],.002); box(PX,2.43,PZ-.42,.9,.02,.2,M['sand'],.002)
poly([(-.03,-.36),(.03,-.36),(.0,.18),(-.03,.18)],2.42,.012,M['desk'],loc=(PX-.25,0,PZ),bev=0)
for a in(-160,-125,-60,-20,20,200):
    r=math.radians(a); o=ball(PX-.25+.13*math.cos(r),2.415,PZ+.19+.09*math.sin(r)+.03,(.15,.012,.035),M['palm']); o.rotation_euler=(0,-r,0)
# clock
cyl(-1.35,2.5,2.62,.27,.06,M['white'],(math.pi/2,0,0)); cyl(-1.35,2.51,2.62,.3,.05,M['dark'],(math.pi/2,0,0)); box(-1.35,2.455,2.69,.025,.01,.16,M['ink'],0); box(-1.28,2.455,2.62,.14,.01,.025,M['ink'],0)
# cabinet and plant
box(-1.75,2.05,.75,.85,.8,1.5,M['steel'],.02)
for z in(.28,.75,1.22): box(-1.75,1.63,z,.75,.04,.4,M['wall2'],.015); box(-1.75,1.6,z+.06,.22,.04,.04,M['dark'],.01)
cyl(-1.75,1.95,1.64,.13,.28,M['pot'],r2=.17)
random.seed(4)
for i in range(7):
    a=i*.9; L=.3+.12*random.random(); o=cyl(-1.75+.09*math.cos(a),1.95+.09*math.sin(a),1.86,.012,L,M['dead'],(math.sin(a)*-.5,math.cos(a)*.5,0),bev=0)
    ball(-1.75+.24*math.cos(a),1.95+.2*math.sin(a),1.93+.05*math.sin(i*2),(.09,.05,.02),M['dead']).rotation_euler=(0,.9,a)
# desk (in front of him)
box(-1.72,.45,.98,1.25,.85,.07,M['desk'],.02)
for x in(-2.27,-1.17):
    for y in(.1,.8): box(x,y,.47,.07,.07,.95,M['steel'],.01)
cyl(-1.35,.32,1.14,.105,.24,M['mug'],r2=.115); bpy.ops.mesh.primitive_torus_add(major_radius=.075,minor_radius=.02,location=(-1.22,.32,1.14),rotation=(math.pi/2,0,0)); fin(C.object,M['mug'])
for i,(m,w) in enumerate((('b1',.5),('b2',.44),('b3',.47))): box(-1.95+.02*i,.45,1.045+.07*i,w,.34,.065,M[m],.01,rot=(0,0,.12*(i-1)))
# chair
CH=empty(0,.35,0)
for i in range(5):
    a=i*2*math.pi/5+.3; box(.22*math.cos(a),.22*math.sin(a),.1,.44,.06,.05,M['dark'],.015,CH,(0,0,a)); ball(.43*math.cos(a),.43*math.sin(a),.05,(.05,.05,.05),M['dark'],CH)
cyl(0,0,.33,.045,.45,M['steel'],par=CH); SEAT=empty(0,0,.6,CH)
box(0,0,0,.82,.78,.13,M['chair'],.06,SEAT); box(0,.42,.72,.74,.1,.86,M['chair'],.05,SEAT); box(0,.44,.2,.1,.05,.5,M['dark'],.01,SEAT)
z=.065
for i,(m,h,w) in enumerate((('b2',.1,.62),('b1',.085,.56),('b3',.11,.6),('b2',.08,.52),('b1',.1,.58))): box(.012*(-1)**i,-.03,z+h/2,w,.42,h-.006,M[m],.012,SEAT,(0,0,.09*(-1)**i)); z+=h
# him
B=empty(0,-.05,z,SEAT)                       # tilt from the base
box(0,0,.03,.46,.38,.06,M['case2'],.025,B); cyl(0,0,.1,.1,.12,M['case2'],par=B)
H=empty(0,0,.16,B)
box(0,-.02,.42,1.06,.44,.84,M['case'],.07,H); box(0,.27,.43,.8,.26,.62,M['case2'],.09,H)
box(0,-.237,.47,.88,.03,.62,M['dark'],.05,H); box(0,-.25,.47,.8,.03,.54,M['scr'],.06,H)
cyl(.42,-.245,.075,.022,.03,M['red'],(math.pi/2,0,0),par=H)
box(.05,-.245,.075,.36,.02,.085,M['white'],.006,H); text('TRAINEE',.05,-.258,.075,.064,M['ink'],H)
# headset
bpy.ops.mesh.primitive_torus_add(major_radius=.565,minor_radius=.024,location=(0,.02,.44),rotation=(math.pi/2,0,0),major_segments=64); hb=fin(C.object,M['dark']); hb.parent=H; hb.scale=(1,.88,1)
bm=hb.modifiers.new('x','BOOLEAN'); bpy.ops.mesh.primitive_cube_add(size=2,location=(0,0,-.56)); cut=C.object; cut.parent=H; cut.hide_render=True; bm.object=cut; bm.operation='DIFFERENCE'; bm.solver='EXACT'
for s in(-1,1): cyl(.565*s,.02,.44,.125,.09,M['dark'],(0,math.pi/2,0),par=H,bev=.025)
def rod(a,b,r,m,par):
    a,b=Vector(a),Vector(b); d=b-a; o=cyl(*((a+b)/2),r,d.length,m,par=par,bev=0); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
rod((-.6,-.02,.38),(-.56,-.36,.17),.012,M['dark'],H); rod((-.56,-.36,.17),(-.36,-.4,.13),.012,M['dark'],H); ball(-.33,-.4,.125,(.05,.035,.035),M['dark'],H)
# collar and tie: hang off the front
T=empty(0,-.27,.0,H)
poly([(-.17,.03),(-.02,.03),(-.045,-.1)],0,.03,M['shirt'],T); poly([(.17,.03),(.02,.03),(.045,-.1)],0,.03,M['shirt'],T)
TK=poly([(-.055,.02),(.055,.02),(.035,-.09),(-.035,-.09)],-.02,.045,M['tie'],T,bev=.012)
TT=empty(0,-.02,-.08,T); poly([(-.036,0),(.036,0),(.088,-.52),(0,-.63),(-.088,-.52)],0,.025,M['tie'],TT,bev=.008)
# face
F=empty(0,-.268,.47,H); EY=[]
for s in(-1,1): EY.append(ball(.17*s,0,.07,(.045,.012,.085),M['face'],F))
MO=ball(0,0,-.13,(.08,.012,.012),M['face'],F)
BR=[box(.17*s,0,.2,.13,.012,.024,M['face'],.01,F) for s in(-1,1)]
# light
def area(loc,to,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=col; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
KEY=area((-2.2,-3,3.6),(0,0,1.5),1.6,170,(1,.93,.82)); TUBE=area((.4,.6,4.1),(0,.4,1),2,95,(.85,.96,1)); RIM=area((2.8,1.4,3),(0,.2,1.6),1,75,(.7,.85,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.42,.5,1); w.node_tree.nodes['Background'].inputs[1].default_value=.32
cam=bpy.data.cameras.new('c'); CO=bpy.data.objects.new('c',cam); sc.collection.objects.link(CO); sc.camera=CO; cam.dof.use_dof=True
def view(k):
    p,t,l,f={'med':((.3,-4.3,2.0),(.2,.3,1.97),63,3.2),'close':((-.12,-3.3,1.86),(-.02,.2,1.8),66,2.8),'wide':((1.0,-5.3,1.5),(-.22,.3,1.33),37,6)}[k]
    CO.location=p; CO.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=l; cam.dof.focus_distance=(Vector((0,.05,1.75))-Vector(p)).length; cam.dof.aperture_fstop=f
def pose(d):
    g=lambda k,v=0:d.get(k,v)
    H.rotation_euler=(g('nod'),g('tilt'),g('turn')); B.rotation_euler=(g('lean'),g('rock'),0); B.location.x=g('dx'); SEAT.rotation_euler=(0,0,g('spin'))
    TT.rotation_euler=(-g('lean')-g('nod')*.6,-(g('tilt')+g('rock'))*1.1+g('sway'),0)
    on=g('on',1); lid=g('lid',1); ex,ez=g('ex')*.05,g('ez')*.04
    for i,e in enumerate(EY): e.scale=(.045,.012,max(.006,.085*lid)); e.location=(.17*(-1,1)[i]+ex,0,.07+ez-(1-lid)*.02)
    o=g('mo'); MO.scale=(g('mw',.085)*(1-.25*o),.012,.012+.062*o); MO.location=(ex*.6,0,-.13)
    for i,b in enumerate(BR): b.location=(.17*(-1,1)[i]+ex,0,.205+g('br')*.045+ez); b.rotation_euler=(0,(1,-1)[i]*g('an'),0)
    for x in EY+[MO]+BR: x.hide_render=True
    M['scr'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.5 if on>=.5 else .02
r=sc.render; r.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=16; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.08; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
cy.max_bounces=3; cy.diffuse_bounces=2; cy.glossy_bounces=2; r.use_persistent_data=True; r.resolution_x=1920; r.resolution_y=1080
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; r.image_settings.file_format='JPEG'; r.image_settings.quality=95

from bpy_extras.object_utils import world_to_camera_view as wc
def corners():
    C.view_layer.update(); return [[(lambda c:(c.x*1920,(1-c.y)*1080))(wc(sc,CO,F.matrix_world@Vector((x,0,z))))][0] for x,z in((-.4,.27),(.4,.27),(.4,-.27),(-.4,-.27))]
BORD={'med':(.17,.72,0,.98),'close':(.08,.92,0,1),'wide':(.33,.76,.05,.95)}
def border(k): a=BORD[k]; r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=a
