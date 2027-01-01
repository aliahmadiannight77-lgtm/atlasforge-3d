"""AtlasForge AURORA FREIGHT fictional container-carrier exterior artwork.
Build: blender -b -t 3 --python build_container.py
Art proportions, no engineering/operating system representation. glTF Y-up,bow -Z.
"""
import bpy, math, random, os, json, hashlib
from mathutils import Vector, Matrix
from collections import defaultdict
from pathlib import Path
OUT=Path(__file__).resolve().parent
S=.855
random.seed(94)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for mat in bpy.data.materials: bpy.data.materials.remove(mat)

def color(hexs):
 c=[int(hexs[i:i+2],16)/255 for i in (0,2,4)]
 return [(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4) for v in c]
def material(name,hexs,rough=.65,metal=.12):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color(hexs),1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color(hexs),1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
M={}
def mat(n,h,r=.65,me=.12):M[n]=material(n,h,r,me)
for n,h,r,me in [('hull_navy','17384D',.42,.18),('hull_red','A73531',.57,.11),('waterline','E5D4BD',.62,.07),('deck','526D6B',.75,.10),('deck_trim','243D48',.65,.15),('white','F3F2E9',.55,.07),('edge','CBD6D9',.52,.18),('black','16212A',.62,.19),('glass','123E55',.22,.25),('glass_light','5184A1',.25,.20),('orange','F79426',.52,.08),('orange_dark','CF5B18',.58,.09),('mark','F9E3A4',.64,.05),('steel','7F8D90',.48,.25),('lashing','B6ACA0',.62,.22),('funnel','193C50',.6,.13),('emblem','E5AE53',.55,.12)]:mat(n,h,r,me)
colors=[('rust','A65041'),('cyan','32869A'),('blue','3B5F83'),('ochre','C89B4C'),('green','4B7865'),('whitecargo','B5BEC1'),('red','B04B46'),('teal','466F79'),('sand','C2B296')]
for n,h in colors:
 mat('cargo_'+n,h,.76,.10);cc=color(h);m=bpy.data.materials.new('rib_'+n);m.diffuse_color=tuple(max(0,min(1,v*.67)) for v in cc)+(1,);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color;m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.8;M['rib_'+n]=m

# Batches by material for a compact, performant export.
batches=defaultdict(lambda:[[],[]])
def poly(name,verts,faces):
 pool=batches[name];i=len(pool[0]);pool[0].extend(tuple(v) for v in verts);pool[1].extend(tuple(i+j for j in f) for f in faces)
def box(name,x,y,z,w,l,h):
 a,b,c=w/2,l/2,h/2;poly(name,[(x+dx*a,y+dy*b,z+dz*c) for dz in (-1,1) for dy in (-1,1) for dx in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
def rod(name,a,b,r,n=6):
 a,b=Vector(a),Vector(b);d=b-a
 if d.length<1e-7:return
 d=d.normalized();u=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((1,0,0))).normalized();v=d.cross(u).normalized();vs=[tuple(p+r*(math.cos(k*2*math.pi/n)*u+math.sin(k*2*math.pi/n)*v)) for p in [a,b] for k in range(n)];faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)];poly(name,vs,faces)
def line(name,pts,r=.06,n=6):
 for a,b in zip(pts,pts[1:]):rod(name,a,b,r,n)
def rail(name,pts,z,h=1.0,step=4.5):
 for a,b in zip(pts,pts[1:]):
  a=Vector((a[0],a[1],z if len(a)==2 else a[2]));b=Vector((b[0],b[1],z if len(b)==2 else b[2]));d=b-a;n=max(1,math.ceil(d.length/step));
  for j in range(n+1):
   p=a+d*(j/n);rod(name,p,p+Vector((0,0,h)),.055,5)
  for level in (.45,1.):rod(name,a+Vector((0,0,h*level)),b+Vector((0,0,h*level)),.052,5)

# Smooth lofted civilian hull, broadened stern, rounded bilges and raised prow.
stations=[(-100,7.9,8.4,-2.8),(-97,11.5,8.7,-4.4),(-90,14.3,9,-5.5),(-78,15.7,9,-6.2),(-50,16.25,9,-6.4),(0,16.35,9,-6.4),(45,16.1,9,-6.3),(64,15.3,9,-6.1),(77,12.8,9.4,-5.7),(86,9.0,10.0,-4.8),(94,4.4,10.9,-3.1),(98.5,1.35,11.5,-.7),(100,.10,11.9,3.1)]
# y station, half-beam, gunwale height, bottom height
rings=[]
for y,w,t,b in stations:
 water=max(.2,b*.35+1.0); # visual-only bilge blend
 cross=[(-.985,t),(-1,t*.47),(-.995,.50),(-.988,.18),(-.94,b*.36),(-.73,b*.78),(-.30,b),(0,b-.08),(.30,b),(.73,b*.78),(.94,b*.36),(.988,.18),(.995,.50),(1,t*.47),(.985,t)]
 rings.append([(w*x,y,z) for x,z in cross])
verts=[v for ring in rings for v in ring];n=len(rings[0]);faces=[];mi=[]
for k in range(len(rings)-1):
 for j in range(n):
  jj=(j+1)%n;faces.append((k*n+j,k*n+jj,(k+1)*n+jj,(k+1)*n+j));mi.append(2 if j in (2,11) else 1 if 3<=j<=10 else 3 if j==n-1 else 0)
faces.extend((tuple(range(n-1,-1,-1)),tuple(range((len(rings)-1)*n,len(rings)*n))));mi.extend((0,0));mesh=bpy.data.meshes.new('Aurora sculpted hull');mesh.from_pydata([(x*S,y*S,z*S) for x,y,z in verts],[],faces);mesh.update();obj=bpy.data.objects.new('Hull · sculpted navy / oxide-red',mesh);bpy.context.collection.objects.link(obj)
for nmat in ['hull_navy','hull_red','waterline','deck']:mesh.materials.append(M[nmat])
for f,ix in zip(mesh.polygons,mi):f.material_index=ix;f.use_smooth=(ix!=3)
# Recalculate closed hull normals outward.
import bmesh
bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
# Slim continuous gunwale cap and outer deck guardrails.
for side in [-1,1]:
 pts=[(side*w*.971,y,t+.05) for y,w,t,b in stations[:-1]]
 line('deck_trim',pts,.15,7);rail('edge',pts,0,h=.95,step=5.4)
# Deck walkways, railings and hatch-like visual separations.
for side in [-1,1]:
 box('deck_trim',side*14.6,0,9.17,1.25,126,.22)
 for y in range(-60,64,12):box('mark',side*14.6,y,9.32,.24,3.3,.035)
for y in (-63,-51,-39,-27,-15,-3,9,21,33,45,57,69):
 box('deck_trim',0,y,9.22,26.7,.52,.36)
# Container fields. Real visual variety; no loading plan or engineering spec.
xs=[-11.55,-8.25,-4.95,-1.65,1.65,4.95,8.25,11.55]
ys=[-57,-45,-33,-21,-9,3,15,27,39,51,63]
stack={};names=[n for n,h in colors]
for iy,y in enumerate(ys):
 for ix,x in enumerate(xs):
  base=5 if 1<=iy<=8 else 4
  if ix in (0,7):base-=1
  if iy==10:base-=1
  if iy>=9 and ix in (0,7):base-=1
  stack[ix,iy]=max(2,min(6,base+random.choice([0,0,0,1,-1])))
# Artfully grouped carrier colors, each cargo block distinct in the silhouette.
counts=0
for iy,y in enumerate(ys):
 for ix,x in enumerate(xs):
  levels=stack[ix,iy]
  for k in range(levels):
   n=random.choice(names);col='cargo_'+n;rib='rib_'+n
   w,l,h=3.06,10.96,2.43;z=9.47+h/2+k*2.47;box(col,x,y,z,w,l,h);counts+=1
   # The following decorative details are limited to surfaces visible outside the stack.
   top=k==levels-1
   for side in (-1,1):
    other=stack.get((ix+side,iy),0)
    if k>=other:
     xx=x+side*(w/2+.015)
     for j in range(-4,5):box(rib,xx,y+j*1.08,z,.045,.075,h*.83)
     box(rib,xx,y,z+h*.445,.07,l,.09);box(rib,xx,y,z-h*.445,.07,l,.09)
     # Tiny decorative corner casting and generic cargo label rectangles.
     for end in (-1,1):
      for t in (-1,1):box('lashing',xx,y+end*(l*.47),z+t*h*.445,.09,.16,.13)
     if (ix+iy+k)%4==0:box('white',xx,y-l*.27,z+h*.19,.06,.95,.14)
   # Front/back container doors and seam visible through bay gaps (simple geometry).
   for end in (-1,1):
    if top or iy in (0,len(ys)-1) or ix in (0,7):
     yy=y+end*(l/2+.015);box(rib,x,yy,z,.072,.06,h*.84)
     for side in (-1,1):
      box(rib,x+side*w*.30,yy,z,.065,.065,h*.8)
      if top or iy in (0,len(ys)-1):box('lashing',x+side*w*.22,yy,z-h*.13,.075,.08,.15)
   if top:
    for j in range(-4,5):box(rib,x,y+j*1.08,z+h/2+.025,w*.91,.055,.05)
    # Shallow top corner detail.
    for sx in (-1,1):
     for sy in (-1,1):box('lashing',x+sx*w*.45,y+sy*l*.46,z+h/2+.02,.17,.23,.08)
# Visible decorative crossbars/guards on exposed gangways.
for side in [-1,1]:
 for y in ys:
  box('steel',side*13.45,y,9.65,.18,.62,.8)
  rod('lashing',(side*13.6,y-2.6,9.6),(side*13.6,y+2.6,11.3),.055,5)
  rod('lashing',(side*13.6,y+2.6,9.6),(side*13.6,y-2.6,11.3),.055,5)
# Stepped aft accommodation and high bridge; white silhouette against cargo fields.
for z,w,l,yy in [(10.8,25,24,-82),(13.45,23.6,22,-82),(16.1,22,19.5,-81.7),(18.75,21,17.8,-81),(21.4,20,16.7,-80.4),(24.05,19,15.5,-79.8)]:
 box('white',0,yy,z,w,l,2.5);box('edge',0,yy,z+1.28,w+.45,l+.4,.18)
 # Distinct cabin windows on front and two sides; dark glazing + mullions.
 for side in (-1,1):
  for wy in (-6,-3,0,3,6):
   box('glass',side*(w/2+.025),yy+wy,z+.24,.06,1.3,.66)
 for ix in range(-4,5):box('glass',ix*2.05,yy+l/2+.026,z+.24,1.12,.065,.72)
# Wide bridge cap/continuous panoramic windows, including projecting wings.
box('white',0,-77.8,26.9,27.3,14.1,3.03);box('glass',0,-70.67,27.16,24.8,.12,1.48)
for ix in range(-7,8):box('white',ix*1.69,-70.58,27.16,.13,.18,1.58)
for side in (-1,1):
 box('glass',side*13.72,-77.75,27.16,.12,11.4,1.48)
 for j in range(-3,4):box('white',side*13.79,-77.75+j*1.61,27.16,.17,.12,1.58)
 box('white',side*14.15,-76,25.45,2.15,9.1,.22);rail('edge',[(side*15.14,-80.1),(side*15.14,-71.7),(side*13.2,-71.7)],25.6,.8,2.3)
box('edge',0,-77.8,28.56,28,14.7,.36);box('white',0,-77.8,29.02,12.3,9.4,.8)
rail('edge',[(-13.6,-85),(-13.6,-70.4),(13.6,-70.4),(13.6,-85),(-13.6,-85)],28.76,.8,3.2)
# Graphic mast and nonfunctional dome ornaments.
rod('white',(0,-77,29.5),(0,-77,35.1),.19,8);rod('edge',(-4,-77,32.5),(4,-77,32.5),.12,8)
for sx in (-1,1):
 rod('edge',(sx*3.8,-77,32.5),(sx*3.8,-77,33.8),.065,6)
 rod('edge',(sx*2.6,-79,29.5),(sx*.2,-77,32.3),.085,6)
box('white',0,-77,34.25,4.25,.82,.28);box('glass_light',0,-76.6,34.3,2.7,.12,.22)
# Decorative aft funnel in brand livery.
box('funnel',0,-91,26.3,8.8,7.5,7.2);box('orange',0,-91,28.25,8.9,7.6,.83);box('black',0,-91,30.22,9.25,7.95,.65)
for x in (-2.6,0,2.6):box('steel',x,-91,30.8,1.18,1.35,.85)
# Orange life capsule display: tapered visual-only shells and simple brackets.
def capsule(side,y,z):
 x=side*13.9;w=2.75;l=8.6;h=1.95;sy=[(-l/2,.06),(-l*.35,.68),(0,1),(l*.35,.68),(l/2,.08)];vv=[]
 for yy,sw in sy:
  for j in range(10):
   ang=j*2*math.pi/10;vv.append((x+math.cos(ang)*w/2*sw,y+yy,z+math.sin(ang)*h/2*sw))
 ff=[]
 for i in range(len(sy)-1):
  for j in range(10):ff.append((i*10+j,i*10+(j+1)%10,(i+1)*10+(j+1)%10,(i+1)*10+j))
 ff.extend((tuple(range(9,-1,-1)),tuple(range(40,50))));poly('orange',vv,ff)
 for yy in (-1.8,.0,1.8):box('glass',x+side*1.07,y+yy,z+.24,.08,.88,.47)
 for yy in (-2.7,2.7):
  rod('edge',(x-side*1.2,y+yy,z+1.5),(x+side*1.1,y+yy,z+1.5),.12,6);rod('edge',(x-side*1.2,y+yy,z-.9),(x-side*1.2,y+yy,z+1.5),.12,6)
for side in (-1,1):capsule(side,-83,15.1)
# Foredeck and stern visual accents, abstract non-functional deck furniture.
for y,w in [(77,19),(83,14),(89,8.5)]:box('deck_trim',0,y,9.6,w,.28,.12)
for side in (-1,1):
 for y,x in [(75,10.5),(83,7.6),(90,4.3),(-94,8.6)]:
  base=10.2 if y>83 else 9.4;box('steel',side*x,y,base,.78,1.2,.3);rod('black',(side*x,y,base),(side*x,y,base+.68),.31,8)
# Foredeck graphic marker/adornment.
for j in range(40):
 a=j*2*math.pi/40;b=(j+1)*2*math.pi/40;rod('mark',(3.2*math.cos(a),83+3.2*math.sin(a),10.38),(3.2*math.cos(b),83+3.2*math.sin(b),10.38),.066,5)
rod('white',(0,90,10.8),(0,90,15.6),.14,8);rod('white',(-1.5,90,14.2),(1.5,90,14.2),.09,6)
# Side brand stripes and stylized chevrons as surface artwork.
for side in (-1,1):
 x=side*16.42
 for yy in (-47,-39,-31):poly('emblem',[(x,yy-3.4,6.8),(x,yy+2.9,6.8),(x,yy+4.5,4.3),(x,yy-1.8,4.3)],[(0,1,2,3)] if side==1 else [(3,2,1,0)])
# Flush cargo vessel wordmark, original fictional lettering.
def text_mesh(name,text,loc,size,side=None):
 curve=bpy.data.curves.new(name,'FONT');curve.body=text;curve.align_x='CENTER';curve.align_y='CENTER';curve.size=size*S;curve.extrude=.014*S;curve.resolution_u=4;ob=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(ob);ob.location=tuple(v*S for v in loc);curve.materials.append(M['white'])
 if side==1:ob.rotation_euler=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler()
 elif side==-1:ob.rotation_euler=Matrix(((0,0,-1),(-1,0,0),(0,1,0))).to_euler()
 else:ob.rotation_euler=(math.pi/2,0,0)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
for side in (-1,1):text_mesh('Aurora hull lettering '+str(side),'AURORA FREIGHT',(side*16.46,8,5.8),2.65,side)
# Commit geometry batches. Positions scaled directly; efficient material group meshes.
for name,(vv,ff) in batches.items():
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x*S,y*S,z*S) for x,y,z in vv],[],ff);mesh.update();ob=bpy.data.objects.new(name.replace('_',' ').title(),mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(M[name]);
# All objects are meshes representing only exterior artwork.
models=[o for o in bpy.context.scene.objects if o.type=='MESH'];bpy.ops.object.select_all(action='DESELECT')
for o in models:o.select_set(True)
# Export selected model only. No camera, floor, lights, interior systems.
glb=OUT/'aurora-freight-container.glb';bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_materials='EXPORT',export_animations=False)
triangles=sum(sum(max(0,len(p.vertices)-2) for p in o.data.polygons) for o in models);points=[o.matrix_world@Vector(v) for o in models for v in o.bound_box];mn=[min(p[i] for p in points) for i in range(3)];mx=[max(p[i] for p in points) for i in range(3)];stats={'name':'Aurora Freight','type':'fictional civilian container carrier exterior','art_scale':S,'container_shapes':counts,'mesh_objects':len(models),'triangles_source':triangles,'bbox_blender':{'min':mn,'max':mx,'size':[mx[i]-mn[i] for i in range(3)]},'bbox_gltf':{'min':[mn[0],mn[2],-mx[1]],'max':[mx[0],mx[2],-mn[1]],'size':[mx[0]-mn[0],mx[2]-mn[2],mx[1]-mn[1]]},'glb_bytes':glb.stat().st_size,'sha256':hashlib.sha256(glb.read_bytes()).hexdigest()};(OUT/'stats.json').write_text(json.dumps(stats,indent=2)+'\n');print('MODEL STATS',json.dumps(stats),flush=True)
