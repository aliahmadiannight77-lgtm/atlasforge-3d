"""AtlasForge original fictional civilian gas carrier exterior illustration.
No real ship engineering, dimension plan, internal system or operational model.
Coordinates are arbitrary artistic units; final library length is about 160.
Run: blender -b -t 4 --python build_gas_carrier.py -- /path/to/output
"""
import bpy, bmesh, math, sys, os, json, hashlib, struct
from collections import defaultdict
from mathutils import Vector
from math import sin,cos,pi,sqrt
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in bpy.data.materials: 
    if m.users==0:bpy.data.materials.remove(m)
COLORS={
 'Hull teal':('#166272',.56,.16),'Hull dark':('#164452',.62,.15),'Lower antifouling':('#a3443f',.68,.05),'Lower shadow red':('#8a3833',.68,.06),
 'Waterline':('#e8e5d9',.58,.06),'Deck gray':('#788582',.78,.04),'Deck dark':('#4c5b59',.78,.04),'Deck white':('#e5e8dc',.57,.08),
 'Tank shell':('#e5e9e4',.48,.06),'Tank shade':('#c4d2d0',.55,.09),'Tank seam':('#a7b6b4',.62,.10),
 'Rail ivory':('#f5f1dc',.43,.18),'Metal trim':('#a7b1ad',.43,.35),'Cable dark':('#3e5357',.62,.24),
 'Bridge cream':('#eef0e5',.57,.06),'Glass navy':('#173c50',.26,.38),'Glass reflection':('#4f7888',.35,.27),
 'Lifeboat orange':('#f27826',.43,.06),'Lifeboat base':('#c74f1e',.60,.05),'Safety yellow':('#e9bb36',.54,.1),
 'Stack red':('#c94a38',.54,.08),'Stack black':('#263a40',.6,.2),'Graphic ivory':('#f9f3df',.78,.01),
 'Weathered plate':('#829499',.65,.14),'Signal green':('#59a879',.4,.08),'Signal red':('#df543e',.4,.04)}
def srgb(hex):
    rgb=[int(hex[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb)+(1,)
mats={}
for name,(hex,rough,metal) in COLORS.items():
    m=bpy.data.materials.new(name);m.diffuse_color=srgb(hex);m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=m.diffuse_color;n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
    mats[name]=m
batches=defaultdict(lambda:[[],[],[]])
def geom(group,material,vertices,faces,smooth=False):
    v,f,s=batches[(group,material)];n=len(v);v.extend(vertices);f.extend(tuple(n+i for i in p) for p in faces);s.extend([smooth]*len(faces))
def face(group,material,points,smooth=False):
    geom(group,material,points,[tuple(range(len(points)))],smooth)
def box(group,material,x,y,z,w,d,h,angle=0):
    c,s=cos(angle),sin(angle)
    v=[]
    for zz in (-h/2,h/2):
      for a,b in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]:v.append((x+a*c-b*s,y+a*s+b*c,z+zz))
    geom(group,material,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def rod(group,material,a,b,r=.12,n=10,r2=None):
    A,B=Vector(a),Vector(b);D=B-A
    if D.length<1e-7:return
    D.normalize();u=D.cross(Vector((0,0,1)) if abs(D.z)<.9 else Vector((0,1,0))).normalized();v=D.cross(u).normalized()
    verts=[tuple(C+R*(u*cos(i*2*pi/n)+v*sin(i*2*pi/n))) for C,R in ((A,r),(B,r if r2 is None else r2)) for i in range(n)]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
    geom(group,material,verts,faces,True)
def polyline(group,material,pts,r=.10,n=8,closed=False):
    for a,b in zip(pts,pts[1:]+([pts[0]] if closed else [])):rod(group,material,a,b,r,n)
def circle_pts(x,y,z,r,n=48):return [(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n),z) for i in range(n)]
def ring(group,material,x,y,z,r,w=.11,n=48):
    # one continuous annulus tube, less geometry and fewer disconnected ends
    verts=[];faces=[];segments=8
    for i in range(n):
      a=2*pi*i/n
      for j in range(segments):
        b=2*pi*j/segments;rr=r+w*cos(b);verts.append((x+rr*cos(a),y+rr*sin(a),z+w*sin(b)))
    for i in range(n):
      for j in range(segments):faces.append((i*segments+j,((i+1)%n)*segments+j,((i+1)%n)*segments+(j+1)%segments,i*segments+(j+1)%segments))
    geom(group,material,verts,faces,True)
def ellipsoid(group,material,x,y,z,rx,ry,rz,segments=28,rings=16,hemi=False):
    v=[(x,y,z+rz)];f=[]
    end=rings if hemi else rings-1
    for i in range(1,end+1):
      a=(pi/2 if hemi else pi)*i/rings
      for j in range(segments):
        b=j*2*pi/segments;v.append((x+rx*sin(a)*cos(b),y+ry*sin(a)*sin(b),z+rz*cos(a)))
    for j in range(segments):f.append((0,1+j,1+(j+1)%segments))
    for i in range(end-1):
      for j in range(segments):
        k=1+i*segments+j;nj=1+i*segments+(j+1)%segments;f.append((k,k+segments,nj+segments,nj))
    if not hemi:
      bot=len(v);v.append((x,y,z-rz))
      for j in range(segments):f.append((1+(end-1)*segments+j,bot,1+(end-1)*segments+(j+1)%segments))
    geom(group,material,v,f,True)
def railing(group,pts,base=.1,postHeight=.86,step=2.6,closed=False):
    path=pts+[pts[0]] if closed else pts
    for a,b in zip(path,path[1:]):
      A,B=Vector(a),Vector(b);L=(B-A).length
      for h in [base+postHeight*.53,base+postHeight]:rod(group,'Rail ivory',(a[0],a[1],a[2]+h),(b[0],b[1],b[2]+h),.055,6)
      for j in range(max(1,math.ceil(L/step))):
        p=A.lerp(B,j/max(1,math.ceil(L/step)));rod(group,'Rail ivory',(p.x,p.y,p.z+base),(p.x,p.y,p.z+base+postHeight),.085,7)
def text(name,body,x,y,z,size,rot,material='Graphic ivory'):
    c=bpy.data.curves.new(name,'FONT');c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=.008;c.resolution_u=4
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=rot;o.data.materials.append(mats[material])
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False);return o

# Curved author-designed hull: broad midsection, refined cruiser stern and raised forecastle.
# No naval plans, internal compartments or real measurements.
stations=[(-100,.45,5.8,17.0),(-98,7.6,3.2,16.9),(-93,12.2,1.1,16.8),(-84,14.8,.2,16.8),(-68,15.5,0,16.8),(-45,15.8,0,16.8),(-20,15.8,0,16.8),(5,15.8,0,16.8),(30,15.7,0,16.8),(52,15.3,.05,17),(67,14.7,.2,17.1),(77,12.6,.6,17.4),(86,9.4,1.6,18.0),(93,5.8,3.2,18.5),(98,2.9,5.4,18.9),(100,.15,7.9,19.1)]
# section normalized height, width silhouette; band colors
levels=[(0,.52),(.12,.78),(.28,.94),(.43,1),(.465,1.005),(.505,1.005),(.68,1.0),(.91,.98),(1,.945)]
bands=['Lower shadow red','Lower antifouling','Lower antifouling','Waterline','Waterline','Hull teal','Hull teal','Hull dark']
def P(st,j,q):
 y,w,b,d=st;t,f=levels[j];return (w*f*q,y,b+t*(d-b))
for a,b in zip(stations,stations[1:]):
    for q in (-1,1):
      for j,m in enumerate(bands):
        p=[P(a,j,q),P(b,j,q),P(b,j+1,q),P(a,j+1,q)]
        if q<0:p.reverse()
        face('Hull',m,p,True)
    face('Hull','Lower shadow red',[P(a,0,-1),P(b,0,-1),P(b,0,1),P(a,0,1)],True)
    face('Deck','Deck gray',[P(a,-1,-1),P(a,-1,1),P(b,-1,1),P(b,-1,-1)])
for st,reverse in [(stations[0],False),(stations[-1],True)]:
    for j,m in enumerate(bands):
      p=[P(st,j,-1),P(st,j,1),P(st,j+1,1),P(st,j+1,-1)]
      if reverse:p.reverse()
      face('Hull',m,p)
# raised bulwark and safety railing follow deck outline, with a narrow walkway inside.
for q in (-1,1):
  edge=[(w*.945*q,y,d) for y,w,b,d in stations]
  for a,b in zip(edge,edge[1:]):
    face('Deck','Hull dark',[a,b,(b[0],b[1],b[2]+.54),(a[0],a[1],a[2]+.54)])
    rod('Deck','Rail ivory',(a[0],a[1],a[2]+.55),(b[0],b[1],b[2]+.55),.10,8)
  inner=[((w*.945-.4)*q,y,d+.48) for y,w,b,d in stations[1:-1]]
  railing('Deck perimeter rails',inner,0,.92,2.4)
  # rubbing stripe above painted hull; a simple graphic, not a working feature
  side=[(w*.979*q,y,b+.78*(d-b)) for y,w,b,d in stations]
  polyline('Hull graphic','Hull dark',side,.075,6)

# Four unmistakable rounded cargo-cover silhouettes, with layered collars and external trim.
for k,y in enumerate((-45,-11,23,57),1):
    z=17.1
    group='Rounded cargo shroud %02d'%k
    rod(group,'Tank shade',(0,y,z),(0,y,z+3.6),13.2,64)
    rod(group,'Tank shell',(0,y,z+3.5),(0,y,z+4.0),13.4,64)
    ellipsoid(group,'Tank shell',0,y,z+4.0,13.1,13.1,12.6,64,24,True)
    ring(group,'Tank seam',0,y,z+3.8,13.47,.17,64)
    ring(group,'Tank seam',0,y,z+1.05,13.26,.12,64)
    ring(group,'Rail ivory',0,y,z+4.25,13.05,.07,64)
    # sculpted longitudinal seams and tinted decorative arc accents
    for j in range(8):
      a=j*pi/4
      points=[(13.125*cos(a)*sin(t),y+13.125*sin(a)*sin(t),z+4.04+12.63*cos(t)) for t in [i*pi/40 for i in range(1,21)]]
      polyline(group,'Tank seam',points,.035,5)
    for a in (pi/4,3*pi/4,5*pi/4,7*pi/4):
      xx=9.9*cos(a);yy=y+9.9*sin(a)
      box(group,'Tank shade',xx,yy,z+12.55,.48,.6,.32)
    # cosmetic top access housing and crowning cap, not a functional fitting.
    rod(group,'Tank shade',(0,y,z+16.4),(0,y,z+17.1),1.18,28)
    rod(group,'Tank shell',(0,y,z+17.1),(0,y,z+17.35),1.30,28)
    # ringed decorative support skirt panels and outer visitor/maintenance-like perimeter rail
    for j in range(32):
      a=j*2*pi/32
      xx=13.23*cos(a);yy=y+13.23*sin(a)
      rod(group,'Tank shade',(xx,yy,z+.12),(xx,yy,z+3.45),.065,6)
    # side platforms rather than complete ring rails that would overlap adjacent walkways
    for q in (-1,1):
      box('Service walkways','Deck dark',q*13.9,y,z+.28,1.5,12,.48)
      railing('Service walkway rails',[(q*14.65,y-6,z+.52),(q*14.65,y+6,z+.52)],.05,1.0,1.7)
      for yy in [y-5.4,y+5.4]:
        box('Deck detail','Safety yellow',q*13.8,yy,z+.55,1.0,.22,.04)
    # small contrasting identification panel at port/starboard
    for q in (-1,1):
      box(group,'Tank seam',q*13.15,y,z+2.28,.12,2.8,1.26)
      text('Shroud label %d %s'%(k,q),'0%d'%k,q*13.24,y,z+2.3,.84,(pi/2,0,q*pi/2),'Graphic ivory')

# Upper side walkways with visible low, purely ornamental pale pipe-like surface details.
for q in (-1,1):
  for y in range(-59,72,5):
    box('Side path','Deck dark',q*13.95,y,17.18,1.65,4.9,.16)
    for j in range(5):box('Side path','Weathered plate',q*13.95,y-2+j,17.275,1.45,.044,.025)
  for x,z,r,m in [(q*12.95,18.0,.17,'Metal trim'),(q*13.47,18.45,.125,'Rail ivory'),(q*14.3,17.72,.10,'Safety yellow')]:
    rod('Decorative exterior tubes',m,(x,-63,z),(x,71,z),r,12)
    for y in range(-60,72,6):box('Decorative exterior tubes','Tank shade',x,y,z-.28,.45,.25,.65)
    for y in [-55,-21,13,47]:rod('Decorative exterior tubes',m,(x,y,z),(x,y+.5,z+.5),r,9)
  # Deck crossing colored line motifs
  for y in [-62,-28,6,40,74]:box('Deck striping','Safety yellow',q*13.3,y,17.30,1.3,.26,.035)

# Tapered aft accommodation, stepped decks, glass ribbon bridge and wing decks.
for z,w,d,y in [(18.9,25.5,21.5,-83),(22.6,24.8,19.8,-83),(26.1,22.8,17.8,-83),(29.4,20.9,15.7,-83),(33.0,22.9,13.2,-82),(35.3,24.1,13.7,-82)]:
    h=2.8 if z<34 else .48
    box('Accommodation','Bridge cream',0,y,z,w,d,h)
    box('Deck overhangs','Deck white',0,y,z+h/2+.11,w+.8,d+.75,.22)
    if z<34:
      for q in (-1,1):
        for yy in range(-90,-74,2):
          box('Accommodation glazing','Glass navy',q*(w/2+.025),yy,z+.22,.07,1.23,.95)
          box('Accommodation glazing','Glass reflection',q*(w/2+.064),yy+.35,z+.47,.015,.43,.24)
      for xx in range(-9,10,2):
        box('Accommodation glazing','Glass navy',xx,y+d/2+.03,z+.21,1.22,.07,.96)
        box('Accommodation glazing','Glass navy',xx,y-d/2-.03,z+.21,1.22,.07,.96)
# continuous wheelhouse glass band and separate window panels, with overhanging wings
box('Bridge visor','Deck dark',0,-81,34.12,23.4,14.5,.35)
for x in range(-10,11,2):
    box('Bridge glazing','Glass navy',x,-75.44,33.55,1.67,.10,1.45)
    box('Bridge glazing','Glass reflection',x-.40,-75.36,33.89,.53,.045,.48)
for q in (-1,1):
    for yy in [-87,-85,-83,-81,-79,-77]:
      box('Bridge glazing','Glass navy',q*11.5,yy,33.56,.10,1.64,1.43)
    box('Bridge wing platform','Deck dark',q*13.1,-81.5,32.20,3.7,4.2,.38)
    railing('Bridge wing guardrail',[(q*14.7,-83.6,32.4),(q*14.7,-79.4,32.4),(q*11.45,-79.4,32.4)],.05,.85,1.4)
# Stern open terrace and two orange lifeboat art props
for q in (-1,1):
    x=q*13.15;y=-83.4;z=23.3
    box('Lifeboat platform','Deck dark',x,y,z-1.65,2.85,10.4,.44)
    ellipsoid('Lifeboat props','Lifeboat base',x,y,z,1.26,4.4,1.0,28,14)
    ellipsoid('Lifeboat props','Lifeboat orange',x,y,z+.33,1.28,4.18,1.0,28,14,True)
    box('Lifeboat props','Glass navy',x,y+2.5,z+.92,1.16,1.03,.42)
    for yy in [y-3.4,y+3.4]:
      rod('Lifeboat display frames','Metal trim',(x-q*1.4,yy,z-1.55),(x-q*.6,yy,z+2.6),.13,9)
      rod('Lifeboat display frames','Metal trim',(x-q*.6,yy,z+2.6),(x+q*.7,yy,z+2.15),.13,9)
    railing('Aft deck rails',[(q*14,-92,18.0),(q*14,-72,18.0)],0,.95,2.4)
# Two-tiered ornamental stack silhouette and roof detailing
box('Roof equipment','Bridge cream',-3.2,-88.7,36.5,7.8,5.7,1.4)
box('Stack','Stack red',-3.2,-88.7,39.3,6.8,4.8,4.3)
box('Stack','Stack black',-3.2,-88.7,41.35,7.0,5.0,.7)
for q in (-1,1):
  box('Stack graphics','Graphic ivory',-3.2+q*3.45,-88.7,39.35,.08,3.5,.56)
rod('Roof vents','Tank shade',(3.3,-88.5,35.5),(3.3,-88.5,37.4),.7,18)
rod('Roof vents','Stack black',(3.3,-88.5,37.4),(3.3,-88.5,37.62),.78,18)
for x in [-7,-3,3,7]:
  box('Roof equipment','Tank shade',x,-76.7,36.02,2.1,1.4,.9)
  for j in range(5):box('Roof louver graphics','Cable dark',x-.8+j*.4,-75.98,36.04,.1,.032,.6)
# General decorative antenna silhouettes, lights and flag; no functional sensors.
rod('Mast artwork','Rail ivory',(0,-81.0,35.5),(0,-81.0,44.7),.20,12,.11)
for z,w in [(39.6,5.8),(42.1,3.5)]:
    rod('Mast artwork','Rail ivory',(-w/2,-81,z),(w/2,-81,z),.10,9)
    for q in (-1,1):rod('Mast artwork','Rail ivory',(q*w/2,-81,z),(q*w/2,-81,z+.75),.06,7)
rod('Mast artwork','Rail ivory',(0,-81,44.7),(0,-81,45.9),.05,7)
box('Marker light props','Signal green',1.5,-81,42.2,.25,.25,.33);box('Marker light props','Signal red',-1.5,-81,42.2,.25,.25,.33)
railing('Roof guardrail',[(-11.43,-88.5,35.56),(11.43,-88.5,35.56),(11.43,-75.2,35.56),(-11.43,-75.2,35.56)],0,.72,2.2,True)

# Forecastle: textured-looking panel accents, railings, bollards and ornamental anchor silhouette.
for y in [77,82,87]:
  for q in [-1,1]:
    x=q*(8 if y<83 else 5.8)
    box('Foredeck fittings','Deck dark',x,y,18.36,2.65,2.35,.55)
    rod('Foredeck fittings','Metal trim',(x,y,18.63),(x,y,19.25),.55,16)
    rod('Foredeck fittings','Deck white',(x,y,19.25),(x,y,19.47),.68,18)
for q in (-1,1):
    # exterior decorative anchor icon raised above hull, no chain or working assembly.
    x=q*11.4;y=80.1;z=12.3
    rod('Anchor art','Cable dark',(x,y,z+1.8),(x,y,z-1.25),.25,10)
    rod('Anchor art','Cable dark',(x,y-1.05,z+1.25),(x,y+1.05,z+1.25),.20,9)
    polyline('Anchor art','Cable dark',[(x,y-1.36,z-.22),(x,y-1.13,z-1.32),(x,y,z-1.75),(x,y+1.13,z-1.32),(x,y+1.36,z-.22)],.19,9)
    ring('Foredeck fittings','Weathered plate',q*4.9,88.0,18.7,.71,.12,20)
    for yy in [-96,-93,73,76,89]: 
       xx=q*(7.6 if yy>86 or yy<-92 else 12.5)
       rod('Deck edge fittings','Cable dark',(xx,yy,17.7 if yy<0 else 18.25),(xx,yy,18.4 if yy<0 else 19.05),.28,12)
       rod('Deck edge fittings','Metal trim',(xx,yy,18.4 if yy<0 else 19.05),(xx,yy,18.52 if yy<0 else 19.17),.36,12)
# Foredeck white mooring-style decoration, not functional equipment.
box('Foredeck artwork','Deck dark',0,87.0,18.70,5.2,4.5,.6)
for x in [-1.55,1.55]:
    rod('Foredeck artwork','Tank shade',(x,86,18.95),(x,86,20.0),.83,20)
    rod('Foredeck artwork','Weathered plate',(x,86,20.0),(x,86,20.25),.95,20)
for y in [74,79,84,89,94]:box('Deck striping','Deck white',0,y,18.05+(y-74)*.035,1.5,.19,.032)
rod('Foredeck mast artwork','Rail ivory',(0,92,18.7),(0,92,25.4),.16,10,.08)
rod('Foredeck mast artwork','Rail ivory',(-1.4,92,23.0),(1.4,92,23.0),.085,8)
# Fictional ship's name and graphic stripes on mid-hull, big but understated.
for q in (-1,1):
    text('Hull name '+str(q),'A U R O R A   G A S',q*15.74,5,12.7,2.5,(pi/2,0,q*pi/2))
    text('Bow label '+str(q),'AURORA',q*13.03,74.1,14.35,1.2,(pi/2,0,q*pi/2))
    text('Stern name '+str(q),'AURORA',q*13.98,-87.6,12.8,1.1,(pi/2,0,q*pi/2))

# Build efficient semantic, material-batched meshes.
for (group,m), (verts,faces,smooth) in batches.items():
    mesh=bpy.data.meshes.new(group+' · '+m);mesh.from_pydata(verts,[],faces);mesh.update();mesh.validate(verbose=False)
    o=bpy.data.objects.new(group+' · '+m,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(mats[m])
    if len(mesh.polygons)==len(smooth):
      for poly,sm in zip(mesh.polygons,smooth):poly.use_smooth=sm 
    if group in ('Hull','Deck'):
      bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);bm.to_mesh(mesh);bm.free();mesh.update()

objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
# Authoring axes: Blender bow +Y, glTF bow -Z / Y-up. 200 native art units
# scaled by .8 for requested visual comparison with existing library.
for o in objects:o.scale=(.8,.8,.8);o.location*=.8
bpy.context.view_layer.update()
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'aurora-gas-carrier.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False)
for o in objects:o.select_set(False)

# White studio background render of exactly the exported exterior (not a generated concept).
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.cycles.adaptive_threshold=.10
scene.render.resolution_x=1500;scene.render.resolution_y=920;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world.color=(.85,.85,.85)
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.9,.92,.95,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.70
groundmat=bpy.data.materials.new('Studio white');groundmat.diffuse_color=(.92,.92,.92,1);groundmat.use_nodes=True;groundmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.92,.92,.92,1);groundmat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.83
bpy.ops.mesh.primitive_plane_add(size=1000,location=(0,0,-.20));bpy.context.object.data.materials.append(groundmat)
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,location,energy,size,target=(0,0,10)):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=location;aim(o,target)
area('Large top softbox',(100,60,135),140000,115)
area('Broad fill',(-95,-50,100),65000,110)
area('Rim softbox',(0,-160,90),85000,100)
camdata=bpy.data.cameras.new('Studio overview');camdata.type='ORTHO';camdata.ortho_scale=181
cam=bpy.data.objects.new('Studio overview',camdata);scene.collection.objects.link(cam);cam.location=(190,150,116);aim(cam,(0,0,12));scene.camera=cam
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.join(OUT,'aurora-gas-carrier.png')
bpy.ops.render.render(write_still=True)
