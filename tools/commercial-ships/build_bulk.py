"""Original fictional civilian mega dry bulk carrier exterior. Blender 4.3.
All geometry and decorative fittings are visual game-art, arbitrary proportions.
No interior, operating mechanisms, process layouts, or engineering data.
"""
import bpy, bmesh, math, os, sys, random, json, hashlib, struct
from mathutils import Vector, Matrix
from collections import defaultdict
from math import sin, cos, pi
OUT=os.path.dirname(os.path.abspath(__file__))
L=165.0; B=14.15; random.seed(24)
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
 ('Ocean navy hull',(0.045,0.128,0.151),.46,.18),('Deep oxblood lower hull',(.43,.085,.046),.58,.11),('Rust-red boot stripe',(.45,.105,.065),.53,.1),('Ivory waterline',(.77,.79,.75),.69,.04),('Teal-gray deck',(.19,.225,.215),.79,.06),('Deck edge steel',(.18,.28,.28),.55,.13),('Oxide safety rails',(.49,.19,.09),.58,.17),('Ivory rail',(.79,.81,.76),.48,.15),('Charcoal rail',(.094,.12,.13),.53,.23),('Weathered ochre catwalk',(.58,.38,.12),.73,.06),('Offwhite superstructure',(.77,.79,.75),.54,.08),('Light trim',(.95,.95,.86),.51,.07),('Dark window glass',(.031,.086,.115),.22,.22),('Glazing reflection',(.18,.39,.45),.26,.12),('Black funnel',(.025,.032,.039),.55,.15),('Burnt orange accent',(.93,.26,.065),.52,.08),('Safety orange boats',(.93,.39,.075),.36,.09),('Boat canopy',(.93,.76,.49),.52,.03),('Graphite hardware',(.105,.125,.13),.46,.27),('Stainless hardware',(.46,.52,.53),.37,.58),('Red decorative linework',(.60,.13,.08),.54,.13),('Cream decorative linework',(.76,.71,.47),.62,.08),('Dust gray linework',(.44,.54,.52),.55,.2),('Rubber bumpers',(.035,.041,.045),.87,.02),('Red marker',(.86,.055,.04),.32,.02),('Green marker',(.055,.57,.22),.32,.02),('Pale lights',(.91,.94,.84),.42,.08),('White markings',(.91,.92,.84),.67,.02),('Maintenance grating',(.22,.25,.24),.72,.15),('Steel seam',(.19,.24,.24),.68,.13)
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
mesh=bpy.data.meshes.new('Bulk carrier silhouette');mesh.from_pydata(vs,[],faces);mesh.update();hull=bpy.data.objects.new('Civilian bulk carrier exterior hull',mesh);scene.collection.objects.link(hull)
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
# Distinctive dry-bulk deck art: seven sealed visual hatch panels, each with
# dimensional framing, ribbed cover tops and small decorative fittings. These
# are static game props without functional openings or handling systems.
M['Slate hatch cover']=material('Slate hatch cover',(.22,.35,.37),.65,.14)
M['Hatch reinforcement']=material('Hatch reinforcement',(.115,.235,.26),.54,.20)
M['Hatch edge highlight']=material('Hatch edge highlight',(.38,.47,.45),.56,.16)
M['Ochre crane art']=material('Ochre crane art',(.81,.53,.17),.55,.14)
M['Crane dark accent']=material('Crane dark accent',(.18,.20,.19),.62,.17)
for i,s0 in enumerate([-36,-21,-6,9,24,39,54]):
 w=19.8 if i<5 else 18.3 if i==5 else 15.4;d=12.2
 # raised base and dark rim under each cover, bevel-like layered geometry
 box('Deck edge steel',p(0,s0,6.73),(w+1.04,d+1.05,.53));box('Hatch reinforcement',p(0,s0,7.1),(w+.45,d+.42,.28))
 for q in [-1,1]:
  box('Slate hatch cover',p(q*(w*.25+.06),s0,7.30),(w*.49,d,.25));box('Hatch edge highlight',p(q*(w*.25+.06),s0,7.45),(w*.46,d-.45,.055))
  # small individually raised ribs catch rim lighting across cargo cover
  for j in range(11):
   zz=s0-d/2+.65+j*(d-1.3)/10
   box('Hatch reinforcement',p(q*w*.25,zz,7.51),(w*.43,.17,.105))
  for zz in [-d/2+.24,d/2-.24]:box('Hatch reinforcement',p(q*w*.25,s0+zz,7.53),(w*.49,.17,.15))
 for zz in [-d/2,d/2]:
  for x in [-w*.44,-w*.30,-w*.15,0,w*.15,w*.30,w*.44]:
   box('Graphite hardware',p(x,s0+zz,7.24),(.47,.62,.30));cylinder('Ochre crane art',x,s0+zz,7.44,.21,.12,9)
 for q in [-1,1]:
  for j in range(6):
   zz=s0-d/2+1.0+j*(d-2)/5;x=q*(w/2+.22)
   box('Hatch reinforcement',p(x,zz,7.1),(.49,.75,.24));tube('Stainless hardware',p(x,zz-.30,7.27),p(x,zz+.30,7.27),.065,8)
 # coherent walk lanes around each cargo cover
 for q in [-1,1]:
  if w<16:xx=q*9.5
  else:xx=q*11.1
  box('Maintenance grating',p(xx,s0,6.58),(1.05,d,.08))
  for j in range(14):box('Steel seam',p(xx,s0-d/2+.42+j*.84,6.65),(.94,.065,.035))
  for j in range(4):
   zz=s0-d/2+1.2+j*(d-2.4)/3
   cylinder('Ochre crane art',xx,zz,6.86,.19,.6,8)
# Two distinct bridge-style decorative deck cranes with a third smaller aft
# frame. They are solid static artwork, no rigged motion, no working mechanisms.
for index,s0 in enumerate([-28.5,1.5,31.5]):
 x=-9.55 if index%2==0 else 9.55
 cylinder('Crane dark accent',x,s0,6.68,.95,.36,16);cylinder('Ochre crane art',x,s0,8.7,.66,4.0,14)
 cylinder('Crane dark accent',x,s0,10.67,.93,.45,14)
 box('Ochre crane art',p(x,s0,12.05),(1.8,2.5,2.2));box('Crane dark accent',p(x,s0,13.25),(1.98,2.69,.2));
 # Contrasting dark cabin glazing and a nonmoving stylized lattice silhouette
 for q in [-1,1]:box('Dark window glass',p(x+q*.94,s0+.3,12.51),(.05,1.14,.8))
 ex=x+(10.8 if x<0 else -10.8);es=s0+5.8;ez=16.7
 for q in [-1,1]:
  tube('Ochre crane art',p(x+q*.62,s0,13.05),p(ex+q*.44,es,ez),.18,10)
  tube('Ochre crane art',p(x+q*.62,s0,11.1),p(ex+q*.44,es,ez-1.05),.16,10)
 for j in range(9):
  f=j/8;xx=x+(ex-x)*f;ss=s0+(es-s0)*f;z=13.05+(ez-13.05)*f
  tube('Ochre crane art',p(xx-.55,ss,z),p(xx+.55,ss,z),.12,8)
  tube('Ochre crane art',p(xx,ss,z-1.25),p(xx,ss,z),.1,8)
  if j<8:
   ff=(j+1)/8;xx2=x+(ex-x)*ff;ss2=s0+(es-s0)*ff;z2=13.05+(ez-13.05)*ff
   tube('Ochre crane art',p(xx,ss,z-1.25),p(xx2,ss2,z2),.085,8)
 # decorative thin overhead line that terminates in a colored visual block
 tube('Charcoal rail',p(ex,es,ez-.35),p(ex,es,ez-2.35),.055,6);box('Ochre crane art',p(ex,es,ez-2.48),(.40,.55,.35))
 # short ornamental maintenance platform and rails at crane base
 box('Maintenance grating',p(x,s0,10.75),(2.8,3.2,.12))
 for q in [-1,1]:
  for z in [-1.35,0,1.35]:tube('Ivory rail',p(x+q*1.34,s0+z,10.8),p(x+q*1.34,s0+z,11.62),.05,6)
  tube('Ivory rail',p(x+q*1.34,s0-1.35,11.62),p(x+q*1.34,s0+1.35,11.62),.045,6)
# Continuous visual white edge markers and low rectangular deck equipment.
for side in [-1,1]:
 for s0 in range(-42,61,5):
  x=side*beam(s0/(L/2))*.88;box('White markings',p(x,s0,6.54),(.12,1.8,.022))
 for s0 in [-47,-39,-24,-9,6,21,36,51,61]:
  x=side*min(11.7,beam(s0/(L/2))*.78);box('Deck edge steel',p(x,s0,6.7),(1.22,1.65,.35));box('Graphite hardware',p(x,s0,7.0),(.87,1.12,.32));box('Hatch edge highlight',p(x,s0,7.19),(.90,1.15,.07))
# Aft block: layered ivory accommodation, glazing, balconies and rooftop mast.
for s,z,w,d,h in [(-61,8.1,22.7,20.0,3.2),(-61,11.4,19.4,17.9,3.1),(-61,14.25,17,16.6,2.7),(-61.2,16.8,15.3,12.8,2.5),(-60.8,18.65,16.8,8.4,1.2)]:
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
 box('Offwhite superstructure',p(x,-59.7,18.1),(3.0,4.0,1.9));box('Dark window glass',p(x,-57.60,18.55),(2.85,.12,.74));box('Light trim',p(x,-59.7,19.11),(3.12,4.12,.17))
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
 x=side*11.2;s=-65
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
 text_obj('MERIDIAN BULK',p(side*(B*1.040+.08),-35,3.3),1.65,(pi/2,0,side*pi/2),'White markings')
 text_obj('BULK',p(side*4.0,-68.5,18.55),.82,(pi/2,0,side*pi/2),'White markings')
text_obj('MERIDIAN BULK',p(0,-83.20,3.3),1.30,(pi/2,0,pi),'White markings')
# Rotate the entire original artwork once to match the library fleet convention:
# Blender +Y bow / glTF -Z bow. Static art only, no operational systems.
for obj in tuple(scene.objects):obj.matrix_world=Matrix.Rotation(pi,4,'Z')@obj.matrix_world
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# Export only the original visual mesh. All objects are static; no animations or systems.
bpy.ops.object.select_all(action='SELECT');os.makedirs(OUT,exist_ok=True);glb=os.path.join(OUT,'Meridian-Bulk.glb')
bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_materials='EXPORT',export_animations=False)
print('COMPLETE',glb)
