"""AtlasForge original nonfunctional, unarmed, fictional aerial-exhibit artwork.
All shapes are arbitrary sculpture units. No actual aircraft specifications, functional
propulsion, avionics, guidance, weapons, targeting, construction or flight physics.
"""
import bpy, math, random, json, sys, os
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
A=Path(__file__).resolve().parent;OUT=A/'models';PRE=A/'renders';OUT.mkdir(exist_ok=True);PRE.mkdir(exist_ok=True)
FAMILIES=[
('quill','Quill','quad','Compact unarmed four-disc survey-inspired display sculpture'),
('wren','Wren','micro','Small rounded indoor exhibit with protective decorative rings'),
('cedar','Cedar','hex','Rounded six-disc field-survey-inspired decorative model'),
('harbor','Harbor','octo','Broad eight-disc aerial photography-inspired exhibition art'),
('iris','Iris','duct','Enclosed circular-pod aerial concept display artwork'),
('drift','Drift','glider','Rounded civilian environmental glider-inspired exterior artwork'),
('finch','Finch','twin','Twin-tail recreational glider-inspired static sculpture'),
('cloud','Cloud','hybrid','Rounded hybrid aerial concept exterior with decorative rings'),
('reed','Reed','rotor','Civilian rotorcraft-inspired decorative exterior model')]
PALETTES=[
('graphite',(.22,.26,.28),(.07,.075,.085),(.83,.52,.17)),
('sage',(.33,.39,.30),(.12,.17,.14),(.77,.82,.60)),
('sand',(.58,.53,.40),(.25,.26,.21),(.87,.66,.34)),
('slate',(.31,.39,.45),(.085,.13,.18),(.20,.55,.73)),
('arctic',(.71,.75,.74),(.20,.29,.34),(.18,.58,.64)),
('olive',(.27,.34,.24),(.10,.15,.08),(.66,.67,.52)),
('steel',(.52,.57,.59),(.17,.22,.25),(.78,.35,.14)),
('charcoal',(.17,.20,.23),(.065,.09,.125),(.48,.62,.70)),
('ochre',(.53,.43,.29),(.25,.21,.14),(.90,.73,.36)),
('fog',(.62,.66,.69),(.30,.35,.39),(.08,.30,.48)),
('field',(.42,.43,.33),(.16,.18,.14),(.75,.40,.18))]
G={};MAT={}
def mat(n,c,metal=0,rough=.45):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
def add(m,v,f,smooth=False):
 vv,ff,ss=G.setdefault(m,([],[],[]));o=len(vv);vv.extend(v);ff.extend(tuple(o+i for i in t) for t in f);ss.extend([smooth]*len(f))
def box(c,sc,m,rot=0):
 x,y,z=c;w,d,h=sc;q,r=cos(rot),sin(rot)
 v=[]
 for zz in [-h/2,h/2]:
  for xx,yy in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]:v.append((x+xx*q-yy*r,y+xx*r+yy*q,z+zz))
 add(m,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def ellipsoid(c,sc,m,n=24,k=12):
 x,y,z=c;rx,ry,rz=sc;v=[];f=[]
 for j in range(k+1):
  a=pi*j/k
  for i in range(n):
   b=2*pi*i/n;v.append((x+rx*sin(a)*cos(b),y+ry*sin(a)*sin(b),z+rz*cos(a)))
 for j in range(k):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 add(m,v,f,True)
def tube(a,b,r,m,n=12,r2=None):
 a,b=Vector(a),Vector(b);v=b-a;length=v.length
 if length<.00001:return
 q=v.normalized();u=q.cross(Vector((0,0,1))) if abs(q.z)<.9 else q.cross(Vector((0,1,0)));u.normalize();w=q.cross(u);w.normalize();r2=r if r2 is None else r2
 vs=[tuple(pt+ra*(u*cos(i*2*pi/n)+w*sin(i*2*pi/n))) for pt,ra in [(a,r),(b,r2)] for i in range(n)]
 f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 add(m,vs,f,True)
def torus(c,r,t,m,n=40,k=10):
 x,y,z=c;v=[];f=[]
 for i in range(n):
  a=2*pi*i/n
  for j in range(k):
   b=2*pi*j/k;v.append((x+(r+t*cos(b))*cos(a),y+(r+t*cos(b))*sin(a),z+t*sin(b)))
 for i in range(n):
  for j in range(k):f.append((i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j))
 add(m,v,f,True)
def hull(x,y,z,L,W,H,style=0):
 # decorative longitudinal sculpture, varied rounded silhouettes; not an airframe specification.
 sections=[(-.50,.05,-.03),(-.44,.59,-.015),(-.32,.91,.025),(-.14,1,.04),(.16,.97,.04),(.34,.78,.02),(.47,.38,0),(.50,.06,0)]
 if style%3==1:sections=[(-.5,.05,0),(-.46,.73,.02),(-.33,1,.035),(.08,1,.035),(.32,.83,.0),(.47,.48,0),(.5,.07,0)]
 if style%3==2:sections=[(-.50,.07,-.02),(-.40,.65,.03),(-.25,.94,.04),(0,1,0),(.30,.90,0),(.45,.45,.04),(.50,.04,.04)]
 K=48;v=[];fs=[]
 for i in range(61):
  u=-.5+i/60
  for j in range(len(sections)-1):
   a,b=sections[j],sections[j+1]
   if a[0]<=u<=b[0]:
    f=(u-a[0])/(b[0]-a[0]);q=a[1]+f*(b[1]-a[1]);dz=a[2]+f*(b[2]-a[2]);break
  for k in range(K):
   angle=2*pi*k/K;v.append((x+u*L,y+W*.5*q*cos(angle),z+H*.5*q*sin(angle)+dz*H))
 for i in range(60):
  for k in range(K):fs.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
 add('paint',v,fs,True)
 # contrasting sculpted cover and painted stripes, all solid ornamental surfaces.
 ellipsoid((x-L*.12,y,z+H*.39),(L*.25,W*.35,H*.12),'panel',28,12)
 # Exterior decorative seam and recessed-looking painted cover, not a functional enclosure.
 for sd in [-1,1]:
  for j in range(16):
   a=2*pi*j/16;aa=2*pi*(j+1)/16
   p1=(x-L*.12+L*.256*cos(a),y+W*.36*sin(a),z+H*.435)
   p2=(x-L*.12+L*.256*cos(aa),y+W*.36*sin(aa),z+H*.435)
   tube(p1,p2,H*.018,'belly',6)
  for j in range(4):
   xx=x-L*.22+j*L*.14;yy=y+sd*W*.20
   ellipsoid((xx,yy,z+H*.45),(L*.012,W*.018,H*.025),'metal',12,6)
 if style%2==0:
  ellipsoid((x-L*.33,y,z+H*.08),(L*.14,W*.33,H*.16),'belly',24,10)
  ellipsoid((x-L*.36,y,z+H*.12),(L*.10,W*.25,H*.10),'panel',24,10)

 ellipsoid((x+L*.12,y,z-H*.30),(L*.30,W*.35,H*.24),'belly',24,12)
 for sd in [-1,1]:
  box((x-L*.04,y+sd*W*.405,z+H*.12),(L*.32,W*.045,H*.16),'accent')
  for j in range(3):ellipsoid((x+L*(.07+j*.075),y+sd*W*.43,z-.01),(L*.018,W*.02,H*.035),'metal',12,6)
def painted_disc(x,y,z,r,blade_count,angle,guard=False):
 # Solid artistic disc housing, cosmetic static rotors. No functional motor components.
 ellipsoid((x,y,z-.045*r),(r*.27,r*.27,r*.15),'shell',20,10)
 ellipsoid((x,y,z+.085*r),(r*.20,r*.20,r*.09),'metal',20,8)
 for j in range(blade_count):
  a=angle+2*pi*j/blade_count
  pts=[];fs=[]
  for rr,ww in [(r*.17,r*.045),(r*.42,r*.10),(r*.76,r*.09),(r*.96,r*.035)]:
   for d in [-ww,ww]:
    pts.append((x+rr*cos(a)-(d+.09*rr)*sin(a),y+rr*sin(a)+(d+.09*rr)*cos(a),z+.10*r))
  # A tiny thickness is for display shading only, not blade design.
  pts2=pts+[(x,y,z-r*.025) for x,y,z in pts]
  add('blade',pts2,[(0,1,3,2),(2,3,5,4),(4,5,7,6),(8,10,11,9),(10,12,13,11),(12,14,15,13),(0,2,10,8),(2,4,12,10),(4,6,14,12),(1,9,11,3),(3,11,13,5),(5,13,15,7),(6,7,15,14)])

  # colored end stripe on the decorative silhouette
  add('accent',[(x,y,z+r*.003) for x,y,z in pts[-4:]],[(0,1,3,2)])
 if guard:
  torus((x,y,z+.10*r),r*1.08,r*.058,'shell',40,8)
  torus((x,y,z+.10*r),r*1.09,r*.025,'accent',40,6)
def arm(a,b,r,m='shell',flat=False):
 if flat:
  dx=b[0]-a[0];dy=b[1]-a[1];box(((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2),(math.hypot(dx,dy),r*2,r*.9),m,math.atan2(dy,dx))
 else:tube(a,b,r,m,12)
def skid_pair(L,W,z=-.24):
 for s in [-1,1]:
  a=(-L*.34,s*W*.40,z);b=(L*.34,s*W*.40,z)
  tube(a,b,W*.024,'shell');tube((a[0],a[1],z+.16*W),a,W*.022,'metal');tube((b[0],b[1],z+.16*W),b,W*.022,'metal')
def wing(x,y,z,span,chord,sweep,side,kind):
 # A rounded, display-only ornamental wing silhouette, without aerodynamic modeling.
 stations=[(0,1),(.16,.94),(.56,.68),(.85,.48),(1,.23)]
 v=[];K=24
 for frac,k in stations:
  for j in range(K):
   a=j*2*pi/K;v.append((x+frac*sweep+chord*k*(.38+.45*cos(a)),y+side*span*frac,z+.07*chord*k*sin(a)+.03*frac))
 fs=[]
 for i in range(len(stations)-1):
  for j in range(K):fs.append((i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j))
 add('paint',v,fs[:(len(stations)-2)*K],True);add('accent',v,fs[(len(stations)-2)*K:],True);add('accent',v[-K:],[tuple(range(K))],True)
def fin(x,y,z,h,chord,lean):
 v=[]
 for rr in [0,.4,.78,1]:
  for i in range(24):
   a=i*2*pi/24;v.append((x+lean*rr+chord*(1-.62*rr)*(.38+.5*cos(a)),y+.07*chord*sin(a),z+h*rr))
 add('panel',v,[(j*24+i,j*24+(i+1)%24,(j+1)*24+(i+1)%24,(j+1)*24+i) for j in range(3) for i in range(24)],True)
def plate(c,sc,label):
 # Tiny geometric decorative white stripe/registration tablet, no real unit markings.
 box(c,sc,'panel');x,y,z=c
 for i in range(3):box((x+(i-1)*sc[0]*.22,y,z+sc[2]*.54),(sc[0]*.13,sc[1]*.64,sc[2]*.06),'accent')
def construct(kind,i):
 # Arbitrary visual proportions, varied across the eleven design variants of each family.
 L=1.00+(i%4)*.14;W=.58+(i%5)*.055;H=.24+(i%3)*.04
 if kind in ['quad','micro','hex','octo','duct']:
  count={'quad':4,'micro':4,'hex':6,'octo':8,'duct':4 if i%2==0 else 6}[kind]
  radius=(.95+(i%4)*.12)*(1 if count<=4 else 1.18);rad=(.37+(i%3)*.045)*(1 if count<=4 else .91)
  if kind=='micro':L*=.70;W*=1.12;H*=.88;radius*=.70;rad*=.90
  if kind=='duct':L*=1.25;W*=1.18;rad*=1.12
  hull(0,0,.19,L,W,H,i)
  for k in range(count):
   a=2*pi*k/count+(pi/4 if count==4 else pi/6 if count==6 else pi/8)+.06*(i%3)
   xx=radius*cos(a)*(1+.045*(i%3));yy=radius*sin(a);z=.22+.03*((i+k)%2)
   arm((L*.18*cos(a),W*.32*sin(a),.18),(xx,yy,z),.075 if i%2 else .062,'shell',i%3==0)
   if kind=='micro':
    ellipsoid((xx*.58,yy*.58,.19),(.18,.18,.10),'paint',20,10)
   elif kind=='duct':
    torus((xx,yy,z+.05),rad*1.08,rad*.10,'panel',40,10)
    ellipsoid((xx,yy,z-.06),(rad*.89,rad*.89,.045),'belly',24,8)
   else:
    arm((xx*.58,yy*.58,.22),(xx*.83,yy*.83,.22),.045,'accent',True)
   ellipsoid((xx,yy,z-.025),(.14,.14,.09),'paint',18,8)
   painted_disc(xx,yy,z,rad,2+(i%2),.2+k*.35,guard=(kind in ['micro','duct'] or (kind in ['quad','hex'] and i%4==0)))
   ellipsoid((xx,yy,z-.11),(.09,.075,.035),'accent',16,8)
  if kind in ['quad','micro','duct']:
   if i%2:skid_pair(L,W,.00)
   else:
    for sd in [-1,1]:
     for xx in [-L*.27,L*.27]:ellipsoid((xx,sd*W*.39,.025),(.08,.08,.055),'belly',18,8)
  else:
   skid_pair(L,W,.00);box((0,0,.025),(L*.43,W*.49,.13),'belly')
  plate((L*.12,0,.19+H*.5),(.30,.17,.015),'exhibit')
 elif kind in ['glider','twin','hybrid']:
  L=1.85+(i%4)*.22;W=.49+(i%3)*.08;H=.30+(i%4)*.04
  hull(0,0,.30,L,W,H,i)
  span=1.22+(i%5)*.12;chord=.52+(i%3)*.10
  for sd in [-1,1]:
   wing(-L*.17,sd*W*.23,.31,span,chord,.10+(i%4)*.06,sd,kind)
   if kind=='twin':
    xx=-.21;yy=sd*span*.52
    arm((xx,yy,.31),(L*.45,yy,.32),.055,'shell',False)
    fin(L*.38,yy,.32,.28+(i%3)*.055,.27,.10)
   else:
    wing(L*.34,0,.35,span*.33,.26,.10,sd,kind)
   if kind=='hybrid':
    for xx in [-.24,.27]:
     yy=sd*(span*.69+.15)
     ellipsoid((xx,yy,.30),(.19,.13,.10),'panel',18,10)
     painted_disc(xx,yy,.38,.29+(i%3)*.025,3,.5+i*.08,True)
  if kind=='twin':
   wing(L*.36,0,.36,span*.49,.23,.05,1,kind);wing(L*.36,0,.36,span*.49,.23,.05,-1,kind)
  else:fin(L*.31,0,.39,.32+(i%3)*.07,.32,.13)
  skid_pair(L*.72,W,.04)
  # Decorative tinted top cover and registration tablet, without sensor assembly.
  plate((-L*.12,0,.30+H*.47),(.46,.22,.018),'exhibit')
  for sd in [-1,1]:box((-.14,sd*W*.43,.34),(L*.28,.035,.055),'accent')
 elif kind=='rotor':
  L=1.56+(i%4)*.17;W=.58+(i%3)*.11;H=.40+(i%4)*.035
  hull(-.12,0,.35,L,W,H,i);arm((L*.30,0,.35),(L*.72,0,.40),.05,'shell')
  fin(L*.54,0,.39,.33,.20,.07);painted_disc(-.12,0,.70,1.05+(i%3)*.11,2+(i%3),.2+i*.17,i%5==0)
  arm((-.12,0,.35),(-.12,0,.70),.055,'metal')
  # Decorative tail-end accent only; no real flight-control mechanism.
  ellipsoid((L*.73,0,.42),(.08,.08,.08),'accent',20,10)
  skid_pair(L*.8,W,.02);plate((-.25,0,.35+H*.46),(.30,.17,.015),'exhibit')
def make(f,i):
 global G,MAT
 base,label,kind,desc=f;idx=i+1;id=f'{base}-art-{idx:02d}';name=f'{label} {idx:02d}'
 random.seed(id)
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 G={};pal,c,b,a=PALETTES[i]
 cols={'paint':c,'belly':b,'accent':a,'panel':tuple(v*.72 for v in c),'shell':tuple(v*.62 for v in c),'metal':(.42,.45,.47),'blade':(.06,.08,.09)}
 MAT={k:mat(k+' art finish',co,.28 if k in ['metal','shell'] else .10,.33 if k in ['paint','panel'] else .50) for k,co in cols.items()}
 for k in ['paint','panel','shell']:
  texpath=A/'textures'/f'{pal}-{k}.jpg'
  if texpath.exists():
   m=MAT[k];tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(texpath),check_existing=True);tex.image.pack();m.node_tree.links.new(tex.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);m.node_tree.nodes.active=tex

 construct(kind,i)
 for k,(v,f,ss) in G.items():
  me=bpy.data.meshes.new(k+' artwork');me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(k+' artwork',me);bpy.context.collection.objects.link(ob);me.materials.append(MAT[k]);uv=me.uv_layers.new(name='ArtUV')
  for poly,smooth in zip(me.polygons,ss):
   poly.use_smooth=smooth;axis=max(range(3),key=lambda j:abs(poly.normal[j]));p,q=[j for j in range(3) if j!=axis]
   for lp in poly.loop_indices:
    co=me.vertices[me.loops[lp].vertex_index].co;uv.data[lp].uv=(co[p],co[q])
 c=bpy.data.curves.new('Original art registration','FONT');c.body='AF '+label[:2].upper()+'-'+str(idx).zfill(2);c.align_x='CENTER';c.align_y='CENTER';c.size=.065 if kind in ['quad','micro','duct','hex','octo'] else .095;c.extrude=.001;c.resolution_u=2
 ob=bpy.data.objects.new('Painted exhibition registration',c);bpy.context.collection.objects.link(ob);c.materials.append(MAT['metal'])
 # Just a small display decal above the central sculpted cover.
 ob.location=(-.16,0,.19+(.24+(i%3)*.04)*.52+.025 if kind in ['quad','micro','duct','hex','octo'] else .30+(.30+(i%4)*.04)*.53+.018 if kind!='rotor' else .35+(.40+(i%4)*.035)*.51+.025)
 bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.convert(target='MESH')
 points=[o.matrix_world@Vector(v) for o in bpy.context.scene.objects if o.type=='MESH' for v in o.bound_box];lo=Vector(tuple(min(v[i] for v in points) for i in range(3)));hi=Vector(tuple(max(v[i] for v in points) for i in range(3)));dim=hi-lo;center=(lo+hi)/2
 # All visual shells use arbitrary display units; no real vehicle measurements.
 out=OUT/id;out.mkdir(exist_ok=True);fn=name.replace(' ','-')+'.glb'
 bpy.ops.export_scene.gltf(filepath=str(out/fn),export_format='GLB',export_yup=True,export_apply=True)
 scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=640;scene.render.resolution_y=480;scene.render.resolution_percentage=100
 sh=scene.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='TEXTURE';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.2;sh.curvature_valley_factor=1.;sh.show_specular_highlight=True;sh.background_type='WORLD'
 scene.world.color=(.87,.89,.91);scene.render.film_transparent=True
 size=max(dim);bpy.ops.object.camera_add(location=center+Vector((-1.2,-1.45,1.12))*size);cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';q=cam.rotation_euler.to_quaternion().inverted();projs=[q@(v-center) for v in points];cam.data.ortho_scale=2*max(max(abs(v.x) for v in projs),max(abs(v.y) for v in projs)*640/480)*1.17;scene.camera=cam
 scene.render.image_settings.file_format='PNG';scene.render.filepath=str(PRE/(id+'.png'));bpy.ops.render.render(write_still=True)
 (out/'model.json').write_text(json.dumps({'id':id,'name':name,'family':label,'type':kind,'description':desc+'. Original fictional, unarmed, static artwork; not a real UAV replica.','palette':pal}))
 print('BUILT',id,flush=True)
for f in FAMILIES:
 if '--' not in sys.argv or f[0] in sys.argv[sys.argv.index('--')+1:]:
  for i in range(11):make(f,i)
