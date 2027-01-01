"""Aurora Ro-Ro: fictional commercial vehicle carrier exterior art.
Run blender -b -t 3 --python build_ro_ro.py. GLB Y up; bow -Z. No working systems.
"""
import bpy,math,random,hashlib,json,bmesh
from mathutils import Vector,Matrix
from collections import defaultdict
from pathlib import Path
OUT=Path(__file__).resolve().parent
random.seed(41);bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)

def linear(h):
 rgb=[int(h[i:i+2],16)/255 for i in range(0,6,2)];return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in rgb)
M={}
for name,h,rough,metal in [('navy','183A4B',.48,.15),('red','A83A37',.60,.1),('waterline','DED3C3',.7,.05),('teal','278E98',.53,.13),('cream','F0EDE0',.6,.08),('creamshade','D0D3C7',.67,.08),('white','F8F7EE',.54,.06),('steel','7F9196',.55,.22),('deck','40565F',.73,.13),('decklight','597580',.66,.14),('black','182A36',.7,.11),('vent','314D59',.72,.14),('glass','1D4358',.22,.18),('glasshl','4F8096',.25,.25),('orange','EF8930',.6,.08),('darkorange','CB6319',.6,.09),('gold','E2B35C',.64,.08),('funnel','174555',.48,.1),('line','B9CCD0',.65,.12),('panel','B4BFB7',.73,.12)]:
 m=bpy.data.materials.new(name);m.diffuse_color=(*linear(h),1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;M[name]=m
B=defaultdict(lambda:[[],[]])
def poly(mat,verts,faces):
 v,f=B[mat];i=len(v);v.extend([tuple(x) for x in verts]);f.extend([tuple(i+j for j in face) for face in faces])
def box(m,x,y,z,w,l,h):
 a,b,c=w/2,l/2,h/2;poly(m,[(x+dx*a,y+dy*b,z+dz*c) for dz in (-1,1) for dy in (-1,1) for dx in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
def rod(m,a,b,r,n=6):
 a,b=Vector(a),Vector(b);d=b-a
 if d.length<1e-6:return
 d=d.normalized();u=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((1,0,0))).normalized();v=d.cross(u).normalized();verts=[tuple(p+r*(math.cos(k*math.tau/n)*u+math.sin(k*math.tau/n)*v)) for p in [a,b] for k in range(n)];faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)];poly(m,verts,faces)
def rails(pts,h=.9,step=3.5):
 for aa,bb in zip(pts,pts[1:]):
  a,b=Vector(aa),Vector(bb);d=b-a;nn=max(1,math.ceil(d.length/step))
  for j in range(nn+1):
   p=a+d*j/nn;rod('line',p,p+Vector((0,0,h)),.046,6)
  for level in (.47,1):rod('line',a+Vector((0,0,h*level)),b+Vector((0,0,h*level)),.046,6)
def loft(name,rings,mats,face_mats,smooth=True):
 n=len(rings[0]);verts=[p for r in rings for p in r];faces=[];indices=[]
 for i in range(len(rings)-1):
  for j in range(n):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));indices.append(face_mats[j])
 faces.extend([tuple(range(n-1,-1,-1)),tuple(range((len(rings)-1)*n,len(rings)*n))]);indices.extend([0,0]);me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for mat in mats:me.materials.append(M[mat])
 for f,i in zip(me.polygons,indices):f.material_index=i;f.use_smooth=smooth and i!=len(mats)-1
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();return ob
# Distinct high-sided rounded hull; base shell and enclosed deckhouse, no interior engineering.
hullstations=[(-72.5,7.8,8.5,-2.4),(-70,10.9,8.6,-3.8),(-65,12.4,8.6,-4.95),(-49,13.25,8.6,-5.25),(-15,13.45,8.6,-5.3),(20,13.5,8.65,-5.3),(45,12.95,9,-5.15),(57,10.8,9.5,-4.35),(65,7.2,10.25,-3.1),(70,3.25,11.35,-1.2),(72.5,.14,12.1,2.8)]
hr=[]
for y,w,t,b in hullstations:
 cross=[(-.97,t),(-1,t*.48),(-.99,.65),(-.98,.27),(-.91,b*.44),(-.65,b*.85),(-.22,b),(0,b-.05),(.22,b),(.65,b*.85),(.91,b*.44),(.98,.27),(.99,.65),(1,t*.48),(.97,t)];hr.append([(w*x,y,z) for x,z in cross])
loft('Rounded civilian hull',hr,['navy','red','waterline','deck'],[0,0,2,1,1,1,1,1,1,1,1,2,0,0,3])
# Tall slab-sided vehicle-deck block, broad uninterrupted cream silhouette.
body_st=[(-67.4,11.7,23),(-64,12.6,23.4),(-50,12.95,23.4),(-22,13.03,23.4),(12,13.05,23.4),(39,12.8,23.4),(52,11.85,23.8),(60,9.5,24.1),(63.5,5.9,23.8)]
br=[]
for y,w,t in body_st:
 # Chamfer roof and lower edge, color belts are art graphics only.
 cross=[(-w*.97,8.2),(-w,9.5),(-w,10.6),(-w,11.35),(-w,t-1.25),(-w*.94,t),(-w*.82,t+.12),(w*.82,t+.12),(w*.94,t),(w,t-1.25),(w,11.35),(w,10.6),(w,9.5),(w*.97,8.2)];br.append([(x,y,z) for x,z in cross])
loft('Enclosed vehicle-deck body',br,['cream','navy','teal','deck'],[1,1,2,0,0,0,3,0,0,0,2,1,1,1],smooth=False)
# Continuous top deck border and upper catwalk safety rails.
for side in (-1,1):
 pts=[(side*w*.96,y,t+.13) for y,w,t in body_st]
 for a,b in zip(pts,pts[1:]):rod('steel',a,b,.10,8)
 rails(pts,.79,3.2)
 lower=[(side*w*.965,y,t+.08) for y,w,t,b in hullstations]
 rails(lower,.78,4.)
# Upper and lower deck bands with repeating vent artwork, windows and panels.
for side in (-1,1):
 x=side*13.09
 # Big slab-side clean panels, vertical seams along exterior (not structural layout).
 for y in range(-48,43,6):
  box('creamshade',x,y,18.0,.045,.075,10.0)
 for z in (13.1,21.25):
  box('creamshade',x,0,z,.06,91,.09)
 # Two distinct lines of recessed dark grill artwork with individual slats.
 for y in range(-45,46,9):
  for z in (13.9,20.55):
   box('panel',x,y,z,.08,3.8,.97);box('vent',x+side*.055,y,z,.06,3.52,.69)
   for j in range(-5,6):box('steel',x+side*.102,y+j*.27,z,.045,.055,.53)
   for end in (-1,1):box('line',x+side*.12,y+end*1.65,z,.04,.075,.65)
 # Small decorative panel/door shapes at aft, with rounded-look borders.
 for y in (-43,-28,33):
  box('creamshade',x,y,16.0,.055,1.6,2.1);box('white',x+side*.04,y,16.0,.055,1.44,1.93);box('glass',x+side*.08,y,16.45,.055,.48,.35);box('steel',x+side*.08,y+.51,15.85,.07,.10,.15)
 # Colored art stripe and small emblem mark.
 for j in range(3):
  yy=-33+j*3.8;poly('teal',[(x+side*.14,yy-2.1,17.9),(x+side*.14,yy+1.5,17.9),(x+side*.14,yy+2.55,15.25),(x+side*.14,yy-1.05,15.25)],[(3,2,1,0)] if side==1 else [(0,1,2,3)])
 # Fine lower trim and decorative safety stripe at accessible side ledges.
 for y in range(-48,43,6):box('gold',x+side*.08,y,11.78,.06,1.6,.14)
# Roof panel seams and banks of stylized air grills; lids decorative and nonfunctional.
for y in range(-54,42,8):
 box('decklight',0,y,23.63,21.2,.12,.065)
for x in (-8.2,-3.3,3.3,8.2):
 for y in (-53,-42,-31,-20,-9,2,13,24,35):
  box('creamshade',x,y,24.06,3.4,4.4,.64);box('vent',x,y,24.41,3.11,4.07,.095)
  for j in range(-5,6):box('line',x,y+j*.34,24.5,2.85,.09,.075)
# Long decorative walkway line markings and rooftop rails.
for side in (-1,1):
 for yy in range(-55,41,6):box('gold',side*11.1,yy,23.65,.13,2.5,.035)
 rails([(side*10.3,-59,23.75),(side*10.3,40,23.75)],.74,4.8)
# Front panoramic bridge integrated above high body (a distinguishing silhouette).
for z,w,l,y in [(24.65,18.5,12.4,46.8),(26.25,19.7,13.1,47.1),(28.2,21.2,12.5,47.9)]:
 box('white',0,y,z,w,l,1.72);box('creamshade',0,y,z+.88,w+.30,l+.28,.16)
 for side in (-1,1):
  for k in (-4,-2,0,2,4):box('glass',side*(w/2+.025),y+k,z+.1,.065,1.1,.58)
# Dark wrap panoramic bridge stripe, spaced white mullions, projecting wings.
box('glass',0,54.19,28.35,19.7,.12,1.06)
for i in range(-6,7):box('white',i*1.52,54.25,28.35,.135,.13,1.16)
for side in (-1,1):
 box('glass',side*10.63,47.9,28.35,.12,11.1,1.06)
 for j in range(-3,4):box('white',side*10.69,47.9+j*1.53,28.35,.14,.12,1.16)
 box('white',side*11.05,48.6,27.4,2,6.1,.18);rails([(side*11.95,45.8,27.52),(side*11.95,51.3,27.52),(side*10.1,51.3,27.52)],.74,2.2)
box('white',0,47.9,29.26,21.8,13.1,.31);rails([(-10.6,41.8,29.44),(-10.6,54,29.44),(10.6,54,29.44),(10.6,41.8,29.44),(-10.6,41.8,29.44)],.69,3)
rod('white',(0,48,29.46),(0,48,34),.15,8);rod('line',(-3.0,48,31.65),(3.0,48,31.65),.11,8)
for side in (-1,1):rod('line',(side*2.8,48,31.65),(side*2.8,48,32.6),.045,6)
box('glasshl',0,47.8,32.84,3.6,.38,.26)
# Aft funnel and several decorative roof housing silhouettes.
box('cream',0,-48,25.0,12,8.8,3.25);box('funnel',0,-48,27.7,7.8,6.3,5.3);box('teal',0,-48,29.2,7.95,6.5,.95);box('black',0,-48,30.55,8.15,6.78,.5)
for x in (-2.1,0,2.1):box('steel',x,-48,31.05,.98,1.12,.8)
for side in (-1,1):box('white',side*7.5,-48,24.6,3.65,8.1,1.5)
# Static decorative lifeboats in orange for a readable civilian silhouette.
def lifeboat(s,y,z):
 x=s*13.15;length=7.8;rings=[]
 for dy,k in [(-3.9,.1),(-2.65,.76),(0,1),(2.65,.76),(3.9,.1)]:rings.append([(x+math.cos(j*math.tau/12)*1.25*k,y+dy,z+math.sin(j*math.tau/12)*.75*k) for j in range(12)])
 vv=[p for r in rings for p in r];ff=[(i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j) for i in range(4) for j in range(12)];ff.extend([tuple(range(11,-1,-1)),tuple(range(48,60))]);poly('orange',vv,ff)
 for yy in (-1.8,0,1.8):box('glass',x+s*1.01,y+yy,z+.16,.05,.62,.35)
 for yy in (-2.4,2.4):
  rod('line',(x-s*1.3,y+yy,z+1.1),(x+s*.95,y+yy,z+1.1),.085,6);rod('line',(x-s*1.3,y+yy,z-.8),(x-s*1.3,y+yy,z+1.1),.085,6)
for side in (-1,1):
 box('decklight',side*12.85,-48,18.55,2.0,9.0,.25);lifeboat(side,-48,19.4)
# Stylized closed stern loading-panel artwork: fixed flush panel and perimeter.
# No hinge, drive, hydraulics or operational subsystem represented.
box('navy',0,-68.2,15.0,13.4,.65,8.7);box('panel',0,-68.56,15.0,12.9,.18,8.1);box('decklight',0,-68.7,15.0,12.3,.10,7.55)
for x in (-5,-2.5,0,2.5,5):box('steel',x,-68.77,15,.09,.06,7.25)
for z in (11.5,18.5):box('line',0,-68.79,z,12.1,.08,.09)
for side in (-1,1):
 for j in range(5):box('gold',side*(5.4-j*.28),-68.83,11.3+j*.2,.22,.07,.28)
# Stern/bow static rail and surface furniture; deck forepart rises with stem.
for y,w in [(65,12.3),(68,7.3)]:box('decklight',0,y,11,w,.3,.12)
for side in (-1,1):
 for y,x,z in [(63,8.0,10.4),(67,5.1,11.1),(-69,8.1,8.8)]:
  box('steel',side*x,y,z,.78,1.1,.25);rod('black',(side*x,y,z),(side*x,y,z+.58),.29,8)
rod('white',(0,69,11.4),(0,69,15.4),.12,8);rod('line',(-1.4,69,14.4),(1.4,69,14.4),.075,6)
# Exterior brand text as actual mesh lettering (no real company logo).
def text(name,title,loc,size,side=0,col='navy'):
 cr=bpy.data.curves.new(name,'FONT');cr.body=title;cr.align_x='CENTER';cr.align_y='CENTER';cr.size=size;cr.extrude=.011;cr.resolution_u=4;ob=bpy.data.objects.new(name,cr);bpy.context.collection.objects.link(ob);ob.location=loc;cr.materials.append(M[col]);
 if side==1:ob.rotation_euler=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler()
 elif side==-1:ob.rotation_euler=Matrix(((0,0,-1),(-1,0,0),(0,1,0))).to_euler()
 else:ob.rotation_euler=(math.pi/2,0,0)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
for side in (-1,1):
 text('Aurora RO-RO side name '+str(side),'AURORA RO-RO',(side*13.22,2,18.32),3.2,side,'navy')
 text('Vehicle carrier legend '+str(side),'VEHICLE CARRIER',(side*13.22,2,16.3),1.31,side,'teal')
 text('Small bow call sign '+str(side),'AF 27',(side*12.81,38,12.2),.82,side,'navy')
text('Stern fleet insignia','AURORA', (0,-68.95,20.6),1.6,0,'navy')
# Merge all decorative geometry per material to minimize GLB draw calls.
for name,(verts,faces) in B.items():
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name.replace('_',' ').title(),me);bpy.context.collection.objects.link(ob);me.materials.append(M[name])
models=[o for o in bpy.context.scene.objects if o.type=='MESH'];bpy.context.view_layer.update();bpy.ops.object.select_all(action='DESELECT')
for o in models:o.select_set(True)
path=OUT/'aurora-ro-ro.glb';bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_yup=True,export_materials='EXPORT',export_animations=False)
pts=[o.matrix_world@Vector(v) for o in models for v in o.bound_box];mn=[min(p[i] for p in pts) for i in range(3)];mx=[max(p[i] for p in pts) for i in range(3)];stats={'slug':'aurora-ro-ro','name':'Aurora Ro-Ro · Vehicle Carrier','art':'Original fictional civilian external static vehicle carrier','meshes':len(models),'triangles_source':sum(sum(max(0,len(p.vertices)-2) for p in o.data.polygons) for o in models),'bbox_gltf':{'min':[mn[0],mn[2],-mx[1]],'max':[mx[0],mx[2],-mn[1]],'size':[mx[0]-mn[0],mx[2]-mn[2],mx[1]-mn[1]]},'glb_bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()};(OUT/'stats.json').write_text(json.dumps(stats,indent=2)+'\n');print('FINAL MODEL',json.dumps(stats),flush=True)
