"""Original fictional civilian commercial tanker exterior. Blender 4.3.
All geometry and decorative fittings are visual game-art, arbitrary proportions.
No interior, operating mechanisms, process layouts, or engineering data.
"""
import bpy, bmesh, math, os, sys, random, json, hashlib, struct
from mathutils import Vector, Matrix
from collections import defaultdict
from math import sin, cos, pi
OUT=os.path.dirname(os.path.abspath(__file__))
L=167.0; B=13.6; random.seed(24)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
# A compact palette with differentiated roughness, specular highlights and muted wear.
def material(name, rgb, rough=.55, metal=.05, emission=0.):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if emission:p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=emission
    return m
M={}
for n,c,r,me in [
 ('Ocean navy hull',(0.027,0.075,0.105),.44,.24),('Deep oxblood lower hull',(.305,.068,.043),.55,.14),('Rust-red boot stripe',(.45,.105,.065),.53,.1),('Ivory waterline',(.77,.79,.75),.69,.04),('Teal-gray deck',(.125,.211,.206),.78,.07),('Deck edge steel',(.18,.28,.28),.55,.13),('Oxide safety rails',(.49,.19,.09),.58,.17),('Ivory rail',(.79,.81,.76),.48,.15),('Charcoal rail',(.094,.12,.13),.53,.23),('Weathered ochre catwalk',(.58,.38,.12),.73,.06),('Offwhite superstructure',(.77,.79,.75),.54,.08),('Light trim',(.95,.95,.86),.51,.07),('Dark window glass',(.031,.086,.115),.22,.22),('Glazing reflection',(.18,.39,.45),.26,.12),('Black funnel',(.025,.032,.039),.55,.15),('Burnt orange accent',(.93,.26,.065),.52,.08),('Safety orange boats',(.93,.39,.075),.36,.09),('Boat canopy',(.93,.76,.49),.52,.03),('Graphite hardware',(.105,.125,.13),.46,.27),('Stainless hardware',(.46,.52,.53),.37,.58),('Red decorative linework',(.60,.13,.08),.54,.13),('Cream decorative linework',(.76,.71,.47),.62,.08),('Dust gray linework',(.44,.54,.52),.55,.2),('Rubber bumpers',(.035,.041,.045),.87,.02),('Red marker',(.86,.055,.04),.32,.02),('Green marker',(.055,.57,.22),.32,.02),('Pale lights',(.91,.94,.84),.42,.08),('White markings',(.91,.92,.84),.67,.02),('Maintenance grating',(.22,.25,.24),.72,.15),('Steel seam',(.19,.24,.24),.68,.13)
]:M[n]=material(n,c,r,me)
# Batch geometry by material, preserving separate smooth/flat shading.
class Batch:
 def __init__(self):self.v=[];self.f=[]
 def add(self,verts,faces):k=len(self.v);self.v.extend(verts);self.f.extend(tuple(k+i for i in f) for f in faces)
batches=defaultdict(Batch)
def add(n,vs,fs,smooth=False):batches[(n,smooth)].add(vs,fs)
def p(x,s,z):return (x,-s,z)   # Blender bow -Y -> glTF bow +Z

def box(n, center, size, angle=0):
 x,y,z=center;a,b,c=[q*.5 for q in size];ca,sa=cos(angle),sin(angle);v=[]
 for dz in [-c,c]:
  for dx,dy in [(-a,-b),(a,-b),(a,b),(-a,b)]:v.append((x+dx*ca-dy*sa,y+dx*sa+dy*ca,z+dz))
 add(n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def tube(n, A, C, radius, sides=8, radius2=None):
 A=Vector(A);C=Vector(C);d=C-A
 if d.length<1.e-5:return
 normal=d.normalized();e=normal.cross(Vector((0,0,1)))
 if e.length<.01:e=normal.cross(Vector((0,1,0)))
 e.normalize();q=normal.cross(e);r2=radius if radius2 is None else radius2
 v=[tuple(base+(e*cos(2*pi*i/sides)+q*sin(2*pi*i/sides))*r) for base,r in [(A,radius),(C,r2)] for i in range(sides)]
 f=[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]+[tuple(reversed(range(sides))),tuple(range(sides,2*sides))];add(n,v,f,True)
def cylinder(n,x,s,z,r,h,sides=12):tube(n,p(x,s,z-h/2),p(x,s,z+h/2),r,sides)
def polyline(n,coords,r=.08,sides=8):
 for a,b in zip(coords,coords[1:]):tube(n,a,b,r,sides)
def ellipsoid(n,center,size,rows=8,cols=16):
 v=[];f=[];x,y,z=center;a,b,c=size
 for i in range(rows+1):
  th=pi*i/rows
  for j in range(cols):
   t=2*pi*j/cols;v.append((x+a*sin(th)*cos(t),y+b*sin(th)*sin(t),z+c*cos(th)))
 for i in range(rows):
  for j in range(cols):f.append((i*cols+j,(i+1)*cols+j,(i+1)*cols+(j+1)%cols,i*cols+(j+1)%cols))
 add(n,v,f,True)
# Art-directed silhouette: broad rounded aft and pointed bow. The profile is
# stylized for a game asset, with clean color stripes and no internal geometry.
sections=[(-1,.59),(-.99,.73),(-.96,.88),(-.91,.96),(-.82,1),(-.67,1),(-.45,1),(-.20,1),(0,1),(.2,.995),(.42,.975),(.59,.93),(.70,.85),(.80,.72),(.89,.55),(.95,.34),(.98,.15),(1,.012)]
levels=[(-4.65,.23),(-4.5,.43),(-3.85,.74),(-2.7,.90),(-1.05,.98),(-.50,1.0),(.15,1.0),(.42,1.005),(1.13,1.007),(3.0,1.018),(5.5,1.035),(6.45,1.036)]
vs=[];faces=[];mats=[];nlev=len(levels);nsec=len(sections)
for s,b in sections:
 sheer=.85*max(0,(s-.7)/.3)**2+.19*max(0,(-s-.85)/.15)
 for side in [-1,1]:
  for z,r in levels:
   yy=s*L/2*(.977+.023*(z+4.65)/11.10);zz=z+sheer*max(0,(z+1)/7.45);vs.append(p(side*B*b*r,yy,zz))
for i in range(nsec-1):
 for side in [0,1]:
  for k in range(nlev-1):
   a=(i*2+side)*nlev+k;b=((i+1)*2+side)*nlev+k
   faces.append((a,b,b+1,a+1) if side else (a,a+1,b+1,b));mats.append(0 if k<=4 else 1 if k==5 else 2 if k==6 else 3)
 # central bottom, and top deck
 a=i*2*nlev;b=(i+1)*2*nlev;faces.append((a,b,b+nlev,a+nlev));mats.append(0)
 a=i*2*nlev+nlev-1;b=(i+1)*2*nlev+nlev-1;faces.append((a,a+nlev,b+nlev,b));mats.append(4)
for i in [0,nsec-1]:
 a=i*2*nlev;b=a+nlev
 for k in range(nlev-1):faces.append((a+k,b+k,b+k+1,a+k+1));mats.append(0 if k<=4 else 1 if k==5 else 2 if k==6 else 3)
mesh=bpy.data.meshes.new('Tanker silhouette');mesh.from_pydata(vs,[],faces);mesh.update();hull=bpy.data.objects.new('Civilian tanker exterior hull',mesh);scene.collection.objects.link(hull)
for n in ['Deep oxblood lower hull','Rust-red boot stripe','Ivory waterline','Ocean navy hull','Teal-gray deck']:mesh.materials.append(M[n])
for poly,mi in zip(mesh.polygons,mats):poly.material_index=mi;poly.use_smooth=(mi!=4)
bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update()
# Small visual seam marks, decorative rubbing edge, continuous perimeter rails.
def beam(s):
 for i in range(len(sections)-1):
  a,v=sections[i];b,w=sections[i+1]
  if a<=s<=b:return B*(v+(w-v)*(s-a)/(b-a))
 return B*.01
def zdeck(s):return 6.49+.85*max(0,(s-.7)/.3)**2+.19*max(0,(-s-.85)/.15)
for side in [-1,1]:
 pts=[p(side*beam(s)*1.035,s*L/2,zdeck(s)+.05) for s,b in sections];polyline('Deck edge steel',pts,.14,9)
 for i in range(75):
  s=-.95+i*1.9/74;w=beam(s)*.97;zz=zdeck(s)
  if w<.5:continue
  tube('Ivory rail',p(side*w,s*L/2,zz),p(side*w,s*L/2,zz+1.0),.065,6)
  if i<74:
   q=-.95+(i+1)*1.9/74;w2=beam(q)*.97
   for z in [.48,.98]:tube('Ivory rail',p(side*w,s*L/2,zz+z),p(side*w2,q*L/2,zdeck(q)+z),.042,6)
for s in [-.82,-.62,-.43,-.22,0,.21,.43,.61,.77,.86]:
 for side in [-1,1]:
  x=side*beam(s)*1.017;box('Steel seam',p(x,s*L/2,3.95),(.07,.15,2.9))
# Cargo deck decoration: a broad central low catwalk, colored exterior lines,
# repetitive blank access covers and supports. They have no modeled function.
for s in range(-43,63,8):
 box('Weathered ochre catwalk',p(0,s,7.42),(2.3,7.75,.22));box('Maintenance grating',p(0,s,7.56),(1.84,7.45,.07))
 for j in range(10):box('Graphite hardware',p(0,s-3.4+j*.75,7.61),(1.76,.055,.04))
 for x in [-1.08,1.08]:
  for z in [7.98,8.38]:tube('Ivory rail',p(x,s-3.9,z),p(x,s+3.9,z),.045,6)
  for q in [-3.8,0,3.8]:tube('Ivory rail',p(x,s+q,7.47),p(x,s+q,8.38),.05,6)
for x in [-8.0,-5.9,-3.8,3.8,5.9,8.0]:
 color=['Dust gray linework','Red decorative linework','Cream decorative linework'][int(abs(x)*10)%3]
 # Nonfunctional curved accent lines; stylized supports make dense visual detail.
 coords=[p(x,-44,7.25),p(x,-38,7.25),p(x*.95,-33,7.7),p(x*.95,43,7.7),p(x*.75,53,7.4),p(x*.75,58,7.05)];polyline(color,coords,.17 if abs(x)>6 else .22,10)
 for s in range(-34,47,9):
  for dx in [-.34,.34]:box('Deck edge steel',p(x*.95+dx,s,6.83),(.13,.32,.63))
  box('Stainless hardware',p(x*.95,s,7.23),(.87,.28,.13));cylinder('Graphite hardware',x*.95,s,7.71,.23,.1,10)
for s in range(-35,56,13):
 for x in [-10.7,-7.5,7.5,10.7]:
  box('Deck edge steel',p(x,s,6.62),(2.5,3.7,.23));box('Graphite hardware',p(x,s,6.82),(2.15,3.25,.20));box('Teal-gray deck',p(x,s,6.98),(1.95,3.05,.12))
  for dx in [-.72,.72]:box('Steel seam',p(x+dx,s,7.07),(.07,2.75,.04))
  for q in [-1.05,1.05]:cylinder('Rust-red boot stripe',x,s+q,7.11,.13,.1,8)
 for x in [-3.15,3.15]:
  cylinder('Red decorative linework',x,s,7.18,.45,1.2,14);cylinder('Stainless hardware',x,s,7.82,.53,.14,14)
  box('Graphite hardware',p(x,s,7.97),(.56,.8,.17))
# Exterior decorative handling frames and layered walkways. No functioning machinery.
for s in [-28,3,34]:
 for x in [-10,10]:
  tube('Oxide safety rails',p(x,s,6.53),p(x,s,9.65),.24,10)
  box('Ochre base' if 'Ochre base' in M else 'Weathered ochre catwalk',p(x,s,6.63),(1.2,1.2,.2))
  tube('Oxide safety rails',p(x,s-1.7,6.6),p(x,s,9.4),.11,8);tube('Oxide safety rails',p(x,s+1.7,6.6),p(x,s,9.4),.11,8)
 box('Oxide safety rails',p(0,s,9.65),(20.5,.72,.6));box('Maintenance grating',p(0,s,9.99),(20.2,1.36,.13))
 for x in range(-9,10,2):
  for q in [-.63,.63]:tube('Ivory rail',p(x,s+q,10),p(x,s+q,10.96),.045,6)
 for q in [-.63,.63]:tube('Ivory rail',p(-10,s+q,10.94),p(10,s+q,10.94),.047,6)
# Aft block: layered ivory accommodation, glazing, balconies and rooftop mast.
for s,z,w,d,h in [(-57,8.1,22.7,22.0,3.2),(-57,11.4,19.4,19.5,3.1),(-57,14.25,17,17.1,2.7),(-58.4,16.8,15.3,12.8,2.5),(-57.7,18.65,16.8,8.4,1.2)]:
 box('Offwhite superstructure',p(0,s,z),(w,d,h));box('Light trim',p(0,s,z+h/2),(w+.40,d+.38,.20));
 # repeated, dark glass strips with trim; freestanding facade details
 for side in [-1,1]:
  for q in range(-int(d/2)+1,int(d/2),2):
   box('Dark window glass',p(side*(w/2+.025),s+q,z+.2),(.08,1.37,1.06));box('Glazing reflection',p(side*(w/2+.075),s+q,z+.55),(.025,1.25,.10))
  for x in range(-int(w/2)+1,int(w/2),2):
   box('Dark window glass',p(x,s+side*(d/2+.035),z+.2),(1.33,.085,1.07));box('Glazing reflection',p(x,s+side*(d/2+.080),z+.56),(1.22,.025,.10))
 # thin railing around balcony, visible posts
 for side in [-1,1]:
  for q in range(-int(d/2)+1,int(d/2),2):tube('Ivory rail',p(side*(w/2+.11),s+q,z+h/2+.12),p(side*(w/2+.11),s+q,z+h/2+.92),.045,6)
  tube('Ivory rail',p(side*(w/2+.11),s-d/2,z+h/2+.91),p(side*(w/2+.11),s+d/2,z+h/2+.91),.048,6)
# Wing bridge observation glazing, roof trims, balcony safety rails and doors.
for x in [-9.8,9.8]:
 box('Offwhite superstructure',p(x,-56.7,18.1),(3.0,4.0,1.9));box('Dark window glass',p(x,-54.60,18.55),(2.85,.12,.74));box('Light trim',p(x,-56.7,19.11),(3.12,4.12,.17))
for side in [-1,1]:
 for s,z in [(-54,8.2),(-62,11.3),(-52,14.25)]:
  box('Graphite hardware',p(side*10.95,s,z),( .12,1.05,1.8));box('Offwhite superstructure',p(side*11.04,s,z),(.13,.89,1.63));box('Dark window glass',p(side*11.13,s,z+.35),(.035,.47,.42))
# A sculpted, purely decorative stack and companion rooftop shapes.
for x,s in [(0,-68.6)]:
 box('Offwhite superstructure',p(x,s,15.6),(7.4,8.4,4.9));box('Black funnel',p(x,s,18.8),(6.6,7.0,1.8));box('Burnt orange accent',p(x,s,18.5),(6.8,7.1,.62));box('Black funnel',p(x,s,19.7),(6.0,6.8,.60))
 for q in [-2.1,0,2.1]:cylinder('Graphite hardware',x,s+q,20.06,.82,.33,16)
# Antenna / light art, no sensors or operational instruments.
cylinder('Ivory rail',0,-56.0,21.1,.24,4.4,12)
for z,d in [(21.1,5.8),(22.4,4.0)]:
 tube('Ivory rail',p(-d/2,-56,z),p(d/2,-56,z),.105,8)
 for x in [-d/2,d/2]:cylinder('Pale lights',x,-56,z+.17,.16,.35,8)
for x in [-2.4,2.4]:
 cylinder('Pale lights',x,-59.8,20.0,.55,.35,12);ellipsoid('Light trim',p(x,-59.8,20.33),(.62,.62,.4),8,14)
for x,name in [(-10.3,'Red marker'),(10.3,'Green marker')]:
 cylinder('Graphite hardware',x,-54,19.15,.25,.4,8);ellipsoid(name,p(x,-54,19.47),(.23,.22,.28),5,12)
# Orange lifeboat art, rounded exterior silhouette and simple dark canopy glazing.
for side in [-1,1]:
 x=side*11.2;s=-64
 ellipsoid('Safety orange boats',p(x,s,12.1),(1.7,4.0,1.12),10,22)
 ellipsoid('Boat canopy',p(x,s,12.6),(1.47,3.50,.74),8,20)
 for q in [-2.0,-.55,.9,2.3]:box('Dark window glass',p(x+side*1.30,s+q,12.67),(.14,.75,.40))
 for q in [-2.65,2.65]:
  tube('Stainless hardware',p(side*9.2,s+q,11.1),p(side*12.1,s+q,14.2),.16,8);tube('Stainless hardware',p(side*12.1,s+q,14.2),p(side*13.15,s+q,13.4),.13,8)
  tube('Charcoal rail',p(side*13.0,s+q,13.65),p(x,s+q,12.66),.055,6)
# Bow details and stern art fittings, generic silhouette and ornamental chains.
for side in [-1,1]:
 x=side*3.4;s=69
 cylinder('Graphite hardware',x,s,7.03,.85,.90,16);cylinder('Stainless hardware',x,s,7.53,.9,.18,16);tube('Rust-red boot stripe',p(x-1.1,s,7.05),p(x+1.1,s,7.05),.42,12)
 for t in range(11):
  zz=7.01;ss=s+1.1+t*.78;ellipsoid('Graphite hardware',p(x*(1-t*.045),ss,zz),(.25,.51,.10),4,8)
 # stylized visible exterior anchor silhouette with no functional detail
 sx=side*beam(.86)*.90;sy=72
 tube('Stainless hardware',p(sx,sy,2.5),p(sx,sy,4.8),.15,8);tube('Stainless hardware',p(sx,sy-1.05,2.65),p(sx,sy+1.05,2.65),.14,8)
 tube('Stainless hardware',p(sx,sy-1.05,2.65),p(sx,sy-1.27,3.12),.15,8);tube('Stainless hardware',p(sx,sy+1.05,2.65),p(sx,sy+1.27,3.12),.15,8)
 for s in [-77,-72,-48,62,75]:
  x=side*beam(s/(L/2))*.82
  for q in [-.52,.52]:cylinder('Graphite hardware',x,s+q,7.0,.30,.85,12)
  box('Charcoal rail',p(x,s,6.61),(.82,2.05,.18))
# White decorative deck markings and edge stripes.
for side in [-1,1]:
 for s in range(-41,58,5):
  box('White markings',p(side*beam(s/(L/2))*.90,s,6.53),(.15,2.14,.025))
for x in [-5.9,5.9]:
 for s in [-78,-75,-72]:box('White markings',p(x,s,6.68),(.16,1.85,.025))
# Stair-like exterior walk steps on both aft flanks, decorative rails.
for side in [-1,1]:
 for j in range(10):
  s=-45-j*.43;z=6.65+j*.29;x=side*10.8
  box('Maintenance grating',p(x,s,z),(.85,.48,.14));
  if j<9:
   for q in [-.47,.47]:tube('Ivory rail',p(x+q,s,z+.85),p(x+q,s-.43,z+.29+.85),.043,6)
# Assemble material batches. Keep hull independent and all remaining exterior details grouped by material.
for (name,smooth),b in batches.items():
 if not b.f:continue
 me=bpy.data.meshes.new(name+(' smooth' if smooth else ' detail'));me.from_pydata(b.v,[],b.f);me.update();me.materials.append(M[name]);obj=bpy.data.objects.new(name+(' · curved' if smooth else ' · exterior'),me);scene.collection.objects.link(obj)
 if smooth:
  for f in me.polygons:f.use_smooth=True
# Add text as meshes, not baked photos; original fictional brand.
def text_obj(text,loc,size,rot,matname):
 curve=bpy.data.curves.new(text,'FONT');curve.body=text;curve.align_x='CENTER';curve.align_y='CENTER';curve.size=size;curve.extrude=.008
 obj=bpy.data.objects.new(text,curve);scene.collection.objects.link(obj);obj.location=loc;obj.rotation_euler=rot;obj.data.materials.append(M[matname]);bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj;bpy.ops.object.convert(target='MESH');return obj
# Stern-side distinctive original fictional name and house marking.
for side in [-1,1]:
 text_obj('MERIDIAN HORIZON',p(side*(B*1.040+.08),-35,3.3),1.65,(pi/2,0,side*pi/2),'White markings')
 text_obj('MERIDIAN',p(side*4.0,-68.5,18.55),.82,(pi/2,0,side*pi/2),'White markings')
text_obj('MERIDIAN HORIZON',p(0,-83.20,3.3),1.30,(pi/2,0,pi),'White markings')
# Rotate the entire original artwork once to match the library fleet convention:
# Blender +Y bow / glTF -Z bow. Static art only, no operational systems.
for obj in tuple(scene.objects):obj.matrix_world=Matrix.Rotation(pi,4,'Z')@obj.matrix_world
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# Export model only, without studio lights/floor. glTF -Z bow, Y up.
bpy.ops.object.select_all(action='SELECT');os.makedirs(OUT,exist_ok=True);glb=os.path.join(OUT,'Meridian-Horizon-Tanker.glb')
bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_materials='EXPORT',export_animations=False)
if os.environ.get('ATLAS_EXPORT_ONLY')=='1':
 print('EXPORT COMPLETE',glb); sys.exit(0)
# True Blender render from the same mesh. Soft white ground and softbox lights.
bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_plane_add(size=1400,location=(0,0,-4.68));floor=bpy.context.object;floor.name='Studio floor (not exported)';floor.data.materials.append(material('White studio floor',(.92,.94,.95),.82,0))
world=bpy.data.worlds.new('White studio world');scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.90,.93,.96,1);world.node_tree.nodes['Background'].inputs[1].default_value=.65
for name,loc,power,size in [('Key',(-100,-85,160),1600000,185),('Fill',(100,-30,110),900000,140),('Rim',(50,130,160),1300000,135)]:
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
camd=bpy.data.cameras.new('White studio camera');camd.type='ORTHO';camd.ortho_scale=188;cam=bpy.data.objects.new('White studio camera',camd);scene.collection.objects.link(cam);scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=int(os.environ.get('ATLAS_RENDER_SAMPLES','32'));scene.cycles.use_denoising=False;scene.render.resolution_x=int(os.environ.get('ATLAS_RENDER_WIDTH','1500'));scene.render.resolution_y=int(os.environ.get('ATLAS_RENDER_HEIGHT','950'));scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0.15
cam.location=(-142,155,102);cam.rotation_euler=(Vector((0,0,6.5))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=os.path.join(OUT,'Meridian-Horizon-bow-three-quarter.png');bpy.ops.render.render(write_still=True)
cam.location=(-137,-145,98);cam.rotation_euler=(Vector((0,0,6.5))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=os.path.join(OUT,'Meridian-Horizon-aft-three-quarter.png');bpy.ops.render.render(write_still=True)
print('COMPLETE',glb)
