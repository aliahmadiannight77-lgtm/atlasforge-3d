import bpy, math, os, json, sys
from mathutils import Vector
from math import sin,cos,pi,sqrt
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'airlift_art')
OUT=os.path.join(BASE,'models'); os.makedirs(OUT,exist_ok=True)
PRE=os.path.join(BASE,'renders'); os.makedirs(PRE,exist_ok=True)
# Stylized, nonfunctional transport aircraft artwork. Values are arbitrary art units.
MODELS=[
 dict(id='boreal-21',name='Boreal 21',desc='High-wing twin-prop utility freighter.',L=11,R=.94,H=1.12,S=6.8,W=-.6,sweep=.20,eng='prop',count=2,tail='classic',palette='arctic',stripe='orange',gear=True),
 dict(id='meridian-c40',name='Meridian C40',desc='Long-bodied four-pod heavy cargo jet with tall tail.',L=15,R=1.16,H=1.32,S=9.1,W=-.4,sweep=1.1,eng='jet',count=4,tail='t',palette='silver',stripe='blue',gear=False),
 dict(id='harbor-12',name='Harbor 12',desc='Compact coastal floatplane cargo exhibit.',L=9,R=.70,H=.83,S=5.9,W=-.4,sweep=.1,eng='prop',count=1,tail='classic',palette='ivory',stripe='teal',gear=False,floats=True),
 dict(id='summit-33',name='Summit 33',desc='Wide-bodied twin-pod cargo jet with broad swept wings.',L=13.5,R=1.34,H=1.33,S=8.1,W=-.45,sweep=1.45,eng='jet',count=2,tail='classic',palette='white',stripe='orange',gear=True,low=True),
 dict(id='horizon-62',name='Horizon 62',desc='Four-prop long-range cargo aircraft artwork with twin fins.',L=14,R=1.13,H=1.22,S=8.6,W=-.65,sweep=.5,eng='prop',count=4,tail='twin',palette='sand',stripe='charcoal',gear=False),
 dict(id='raven-c19',name='Raven C19',desc='Compact rear-engined express freight jet.',L=11.8,R=.83,H=.88,S=6.6,W=.10,sweep=1.25,eng='rear',count=2,tail='t',palette='slate',stripe='blue',gear=True,low=True),
 dict(id='cedar-08',name='Cedar 08',desc='Small single-prop bush cargo aircraft with exposed wheels.',L=8.2,R=.61,H=.73,S=5.8,W=-.7,sweep=0,eng='prop',count=1,tail='classic',palette='ivory',stripe='green',gear=True),
 dict(id='aurora-c72',name='Aurora C72',desc='Bulbous cargo aircraft with elevated forward cabin and twin jet pods.',L=14.8,R=1.5,H=1.55,S=8.5,W=-.1,sweep=.85,eng='jet',count=2,tail='twin',palette='arctic',stripe='red',gear=False,low=True,bulb=True),
 dict(id='trail-44',name='Trail 44',desc='Boxy short-haul cargo airplane with twin prop pods and broad wing.',L=10.8,R=1.0,H=1.18,S=7.4,W=-.4,sweep=.08,eng='prop',count=2,tail='t',palette='sand',stripe='teal',gear=True,boxy=True)
]
VISUAL_LENGTH={'boreal-21':28,'meridian-c40':52,'harbor-12':12,'summit-33':46,'horizon-62':39,'raven-c19':19,'cedar-08':10,'aurora-c72':58,'trail-44':24}
# Nominal scene scale for fictional aviation artwork, not specifications of real aircraft.
PALETTES={'arctic':(.60,.66,.69),'silver':(.42,.48,.54),'ivory':(.85,.77,.61),'white':(.88,.89,.89),'sand':(.30,.35,.29),'slate':(.21,.29,.37)}
STRIPES={'orange':(.95,.27,.055),'blue':(.06,.29,.52),'teal':(.035,.47,.48),'charcoal':(.13,.17,.19),'green':(.11,.34,.22),'red':(.68,.10,.12)}
def mat(name,col,metal=0,rough=.42):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
def mesh(name,vs,fs,m, smooth=False,inds=None,mats=None):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for mm in (mats or [m]):me.materials.append(mm)
 for i,p in enumerate(me.polygons):
  p.use_smooth=smooth
  if inds:p.material_index=inds[i]
 return ob
def sphere(n,loc,sc,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc);o=bpy.context.object;o.name=n;o.scale=sc;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def cyl(n,loc,r,depth,m,axis='x',verts=32):
 rot={'x':(0,pi/2,0),'y':(pi/2,0,0),'z':(0,0,0)}[axis];bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc,rotation=rot)
 o=bpy.context.object;o.name=n;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def tube(n,points,rad,m):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=rad;c.bevel_resolution=1
 s=c.splines.new('POLY');s.points.add(len(points)-1)
 for pp,co in zip(s.points,points):pp.co=(*co,1)
 o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
def profile(cfg,t):
 # Aesthetic silhouettes only, no measurements or flight model.
 shapes={
 'boreal-21':[(-.5,.015,-.05),(-.47,.65,-.04),(-.42,.90,.02),(-.32,1,0),(.15,.98,0),(.29,.92,.035),(.40,.60,.24),(.48,.20,.43),(.5,.015,.44)],
 'meridian-c40':[(-.5,.015,-.20),(-.47,.50,-.13),(-.41,.84,.025),(-.34,.99,.02),(-.12,1.04,0),(.19,1,0),(.32,.95,.08),(.44,.55,.47),(.49,.15,.65),(.5,.015,.65)],
 'harbor-12':[(-.5,.035,.01),(-.47,.50,.02),(-.38,.88,.05),(-.22,1,.05),(.14,.83,.03),(.30,.58,.08),(.45,.22,.11),(.5,.015,.13)],
 'summit-33':[(-.5,.015,-.24),(-.46,.51,-.14),(-.39,.89,.02),(-.27,1,.015),(.22,1,0),(.33,.86,.07),(.45,.36,.25),(.5,.015,.32)],
 'horizon-62':[(-.5,.015,-.03),(-.47,.56,.01),(-.39,.88,.02),(-.26,1,0),(.24,.98,0),(.36,.78,.08),(.46,.37,.31),(.5,.015,.42)],
 'raven-c19':[(-.5,.015,-.34),(-.46,.35,-.18),(-.37,.78,.01),(-.22,1,0),(.16,.98,.01),(.32,.83,.08),(.44,.43,.20),(.5,.015,.28)],
 'cedar-08':[(-.5,.12,.02),(-.46,.52,.025),(-.37,.68,.02),(-.26,1,.06),(-.10,.99,.04),(.13,.74,.03),(.32,.42,.09),(.47,.19,.15),(.5,.015,.20)],
 'aurora-c72':[(-.5,.015,-.20),(-.47,.62,-.13),(-.40,1.02,-.05),(-.32,1.03,0),(-.21,1.26,.15),(.12,1.21,.13),(.31,1.10,.16),(.42,.68,.32),(.49,.17,.48),(.5,.015,.48)],
 'trail-44':[(-.5,.045,-.04),(-.465,.69,-.03),(-.40,.91,.01),(-.31,1,.01),(.19,1,0),(.33,.94,.06),(.43,.58,.28),(.49,.19,.45),(.5,.015,.48)]
 }
 rings=shapes[cfg['id']]
 for i in range(len(rings)-1):
  a,b=rings[i],rings[i+1]
  if a[0]<=t<=b[0]:
   f=(t-a[0])/(b[0]-a[0]);f2=f*f;f3=f2*f
   l=rings[max(i-1,0)];r=rings[min(i+2,len(rings)-1)]
   def herm(k):
    ma=(b[k]-l[k])/(b[0]-l[0])*(b[0]-a[0]);mb=(r[k]-a[k])/(r[0]-a[0])*(b[0]-a[0])
    return (2*f3-3*f2+1)*a[k]+(f3-2*f2+f)*ma+(-2*f3+3*f2)*b[k]+(f3-f2)*mb
   return max(.015,herm(1)),herm(2)
 return .015,0
def surf(cfg,x,ang,push=0):
 t=x/cfg['L'];q,z=profile(cfg,t);r=cfg['R'];h=cfg['H']
 y=cos(ang); zz=sin(ang)
 if cfg.get('boxy') or cfg['id'] in ['trail-44','boreal-21','cedar-08']:
  power=.64 if cfg.get('boxy') else .79
  y=math.copysign(abs(y)**power,y);zz=math.copysign(abs(zz)**power,zz)
 # Large upper cargo volume and narrow lower silhouette for the Aurora, as stylized artwork.
 if cfg.get('bulb'):zz*=1.23 if zz>0 else .82
 return (x,(q*r+push)*y,(q*h+push)*zz+z*h)
def fuselage(cfg,body,belly,accent):
 L=cfg['L'];N=168;K=96;vs=[];fs=[]
 for i in range(N+1):
  x=L*(-.5+i/N)
  for k in range(K):vs.append(surf(cfg,x,k*2*pi/K))
 for i in range(N):
  for k in range(K):fs.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
 fs.extend([tuple(reversed(range(K))),tuple(N*K+k for k in range(K))])
 paint=mat('UV painted fuselage / PBR',tuple(body.diffuse_color[:3]),.08,.40)
 nodes=paint.node_tree.nodes;links=paint.node_tree.links;bs=nodes.get('Principled BSDF')
 tex=nodes.new('ShaderNodeTexImage');tex.label='Original livery with weathered panel texture';tex.image=bpy.data.images.load(os.path.join(BASE,'textures',cfg['id']+'-paint.jpg'),check_existing=True);tex.image.pack();links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 rough=nodes.new('ShaderNodeTexImage');rough.label='Paint roughness';rough.image=bpy.data.images.load(os.path.join(BASE,'textures',cfg['id']+'-roughness.jpg'),check_existing=True);rough.image.colorspace_settings.name='Non-Color';rough.image.pack();links.new(rough.outputs['Color'],bs.inputs['Roughness'])
 nodes.active=tex
 ob=mesh('Painted exterior hull with UV map',vs,fs,paint,True)
 uv=ob.data.uv_layers.new(name='SurfaceArtUV')
 for face in ob.data.polygons:
  if face.index>=N*K:
   for lp in face.loop_indices:uv.data[lp].uv=(0 if face.index==N*K else 1,.5)
   continue
  i,k=divmod(face.index,K)
  for lp,co in zip(face.loop_indices,[(i/N,k/K),(i/N,(k+1)/K),((i+1)/N,(k+1)/K),((i+1)/N,k/K)]):uv.data[lp].uv=co
 return ob
def patch(cfg,n,x1,x2,a1,a2,m,push=.016):
 vs=[surf(cfg,x1+(x2-x1)*i/8,a1+(a2-a1)*j/6,push) for i in range(9) for j in range(7)]
 fs=[(i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j) for i in range(8) for j in range(6)]
 return mesh(n,vs,fs,m,True)
def panel(cfg,n,x1,x2,a1,a2,m,push=.024):
 pts=[]
 for i in range(13):pts.append(surf(cfg,x1+(x2-x1)*i/12,a1,push))
 for i in range(9):pts.append(surf(cfg,x2,a1+(a2-a1)*i/8,push))
 for i in range(13):pts.append(surf(cfg,x2+(x1-x2)*i/12,a2,push))
 for i in range(9):pts.append(surf(cfg,x1,a2+(a1-a2)*i/8,push))
 return tube(n,pts,.007,m)
def glazed(cfg,n,x1,x2,a1,a2,frame,glass):
 def form(inset,push,matl):
  cx=(x1+x2)/2;ca=(a1+a2)/2;wx=(x2-x1)/2*(1-inset);wa=(a2-a1)/2*(1-inset)
  # rounded rectangle curved over the hull, with a styled swept pane edge.
  pts=[surf(cfg,cx,ca,push)]
  for i in range(32):
   t=2*pi*i/32;u=math.copysign(abs(cos(t))**.35,cos(t));v=math.copysign(abs(sin(t))**.35,sin(t))
   pts.append(surf(cfg,cx+wx*(u+.19*v),ca+wa*v,push))
  return mesh(n,pts,[(0,i+1,(i+1)%32+1) for i in range(32)],matl,True)
 form(0,.026,frame);form(.12,.031,glass)
def curved_text(cfg,name,label,side,cx,angle,width,m):
 c=bpy.data.curves.new(name,'FONT');c.body=label;c.align_x='CENTER';c.align_y='CENTER';c.size=1;c.resolution_u=4
 ob=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(ob)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
 vs=ob.data.vertices
 span=max(v.co.x for v in vs)-min(v.co.x for v in vs)
 fac=width/max(span,.01);sgn=1 if side<0 else -1
 for v in vs:
  v.co=surf(cfg,cx+sgn*v.co.x*fac,angle+(-1 if side<0 else 1)*v.co.y*fac/cfg['H'],.035)
 ob.data.materials.append(m)
 return ob
def rivets(cfg,label,x1,x2,ang,n,metal):
 vs=[];fs=[]
 for j in range(n):
  x=x1+(x2-x1)*j/max(n-1,1);cx=len(vs);vs.append(surf(cfg,x,ang,.019))
  for k in range(6):
   t=k*pi/3;vs.append(surf(cfg,x+.014*cos(t),ang+.013*sin(t),.019))
  fs.extend((cx,cx+1+k,cx+1+(k+1)%6) for k in range(6))
 return mesh(label,vs,fs,metal,True)
def blade(n,x,y,z,span,chord,sweep,thick,base,tip,vertical=False,side=1):
 # Smoothed decorative surfaces, artistically shaped, without functional or physical models.
 stations=[(0,0,1),(.10,.10,.97),(.27,.27,.87),(.58,.58,.67),(.83,.83,.49),(1,1,.24)]
 pts=[];faces=[];idx=[];K=32
 for s,b,c in stations:
  for j in range(K):
   ang=2*pi*j/K; xx=x+s*sweep+chord*c*(.45+.50*cos(ang))
   hh=thick*c*sin(ang)
   if not vertical: pts.append((xx,y+side*s*span,z+hh+.10*s))
   else: pts.append((xx,y+hh,z+s*span))
 for i in range(len(stations)-1):
  for j in range(K):faces.append((i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j));idx.append(1 if i==len(stations)-2 else 2 if not vertical and i in [1,2,3] and j in [0,1,2,3,28,29,30,31] else 0)
 faces += [tuple(reversed(range(K))),tuple((len(stations)-1)*K+j for j in range(K))];idx += [0,1]
 trim=bpy.data.materials.get('Paint | wing panel') or mat('Paint | wing panel',tuple(v*.78 for v in base.diffuse_color[:3]),.12,.42)
 o=mesh(n,pts,faces,base,True,idx,[base,tip,trim])
 return o
def pod_shell(n,x,y,z,r,d,body,metal,accent,jet):
 sections=[(-.70,.86),(-.62,.97),(-.50,1),(-.20,1),(.18,.93),(.44,.79),(.66,.59),(.74,.48)] if jet else [(-.72,.23),(-.60,.55),(-.37,.83),(-.12,1),(.18,.96),(.40,.74),(.70,.40),(.76,.11)]
 K=48;vs=[];faces=[];mi=[]
 for f,q in sections:
  for k in range(K):
   a=k*2*pi/K;vs.append((x+d*f,y+q*r*cos(a),z+q*r*sin(a)))
 for i in range(len(sections)-1):
  for k in range(K):
   faces.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k));mi.append(1 if i==0 or (jet and i==len(sections)-2) else 0)
 faces.extend((tuple(reversed(range(K))),tuple((len(sections)-1)*K+k for k in range(K))));mi.extend([1,1])
 mesh(n,vs,faces,body,True,mi,[body,metal])
 for f,q in sections[2:3]+sections[-3:-2]:
  tube('Cosmetic nacelle panel line',[(x+d*f,y+(q*r+.008)*cos(k*pi/24),z+(q*r+.008)*sin(k*pi/24)) for k in range(49)],.009,metal)
def engine(cfg,x,y,z,r,body,metal,dark,accent,jet):
 # Solid decorative shells and nonfunctional insets.
 d=2.6*r if jet else 3.2*r
 pod_shell('Painted pod shell',x,y,z,r,d,body,metal,accent,jet)
 if jet:
  cyl('Metallic front trim',(x-d*.70,y,z),r*.86,.075*r,metal)
  cyl('Dark decorative intake disk',(x-d*.748,y,z),r*.76,.04*r,dark)
  sphere('Decorative hub',(x-d*.777,y,z),(.11*r,.18*r,.18*r),metal)
  cyl('Rear painted endcap',(x+d*.75,y,z),r*.46,.05*r,dark)
 else:
  px=x-d*.71
  sphere('Polished decorative spinner',(px,y,z),(.34*r,.30*r,.30*r),metal)
  nb=5 if cfg['id'] in ['boreal-21','trail-44'] else 4 if cfg['count']>1 else 3
  for b in range(nb):
   a=b*2*pi/nb+.45
   vv=[]
   for rr,ww in [(r*.20,.09*r),(r*.65,.16*r),(r*1.35,.20*r),(r*2.00,.15*r),(r*2.38,.09*r),(r*2.52,.025*r)]:
    for w in [-ww,ww]:
     vv.append((px-.03*r, y+rr*cos(a)-(w+.10*rr)*sin(a),z+rr*sin(a)+(w+.10*rr)*cos(a)))
   ob=mesh('Static painted propeller art',vv,[(i,i+1,i+3,i+2) for i in range(0,10,2)],dark,False,[0,0,0,0,1],[dark,accent])
   sol=ob.modifiers.new('Art thickness','SOLIDIFY');sol.thickness=.045*r
def gear(loc,br,metal,dark,hub):
 x,y,z=loc
 cyl('Display gear strut',(x,y,z+.20),br*.30,.62,metal,'z',16)
 cyl('Display wheel',(x,y,z-.15),br,.24,dark,'y',48)
 for sd in [-1,1]:
  bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=(x,y+sd*.10,z-.15),rotation=(pi/2,0,0),major_radius=br*.81,minor_radius=br*.17)
  bpy.context.object.name='Rounded tire shoulder';bpy.context.object.data.materials.append(dark)
 for s in [-1,1]:cyl('Wheel hub',(x,y+s*.13,z-.15),br*.47,.035,hub,'y',24)
def build(cfg):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for m in list(bpy.data.materials):
  if m.users==0:bpy.data.materials.remove(m)
 L,R,H,S,W=map(cfg.get,['L','R','H','S','W'])
 col=PALETTES[cfg['palette']];body=mat('Paint | fuselage',col,.10,.38);belly=mat('Paint | underside',tuple(v*({'silver':.57,'arctic':.69,'white':.44,'sand':.76,'slate':.62,'ivory':.78}[cfg['palette']]) for v in col),.08);accent=mat('Operator livery',STRIPES[cfg['stripe']],.05);dark=mat('Graphite',(.037,.055,.067),.16);glass=mat('Cockpit glazing',(.014,.044,.075),.45,.14);metal=mat('Brushed alloy',(.49,.53,.57),.62,.30);line=mat('Panel seams',tuple(v*.59 for v in col),.05);white=mat('Warm white markings',(.94,.94,.90));red=mat('Port navigation paint',(.66,.03,.035));green=mat('Starboard navigation paint',(.04,.55,.19))
 fuselage(cfg,body,belly,accent)
 # Dark cockpit glazing follows curvature, several divided front and side panes.
 for s in [0,1]:
  windshield=[(-.467,-.421,.62,1.40),(-.416,-.375,.54,1.02),(-.369,-.341,.42,.89)]
  if cfg['id'] in ['cedar-08','harbor-12']: windshield=[(-.403,-.346,.72,1.40),(-.340,-.278,.49,1.10),(-.272,-.226,.43,.91)]
  if cfg['id']=='raven-c19': windshield=[(-.447,-.403,.66,1.41),(-.397,-.344,.47,1.03),(-.339,-.300,.38,.82)]
  for j,(xs,xe,aa,ab) in enumerate(windshield):
   a1,a2=(aa,ab) if s==0 else (pi-ab,pi-aa)
   glazed(cfg,'Framed cockpit glazing '+str(j),L*xs,L*xe,a1,a2,dark,glass)
  a1,a2=(.08,.27) if s==0 else (pi-.27,pi-.08)
  for i in range(4 if cfg['id'] in ['cedar-08','harbor-12','raven-c19'] else 2):
   xx=-.20+i*.042
   glazed(cfg,'Framed cabin window',L*xx,L*(xx+.019),a1,a2,line,glass)
  v1,v2=(-.48,.39) if s==0 else (pi-.39,pi+.48)
  panel(cfg,'Cargo hatch outline',L*-.10,L*.13,v1,v2,line,push=.012)
  panel(cfg,'Cabin access outline',L*-.34,L*-.29,v1,v2,line)
  if cfg['tail']!='twin':panel(cfg,'Aft service hatch',L*.22,L*.27,v1,v2,line)
  a=0 if s==0 else pi
  for i in range(4):
   p=surf(cfg,L*(-.24+i*.045),a+.05 if s==0 else a-.05,.028)
   sphere('Latch detail',p,(.045,.018,.027),metal)
  side=-1 if s==1 else 1
  centerangle=pi-.55 if side<0 else .55
  label=cfg['name'].upper()
  curved_text(cfg,'Painted freight operator lettering',label,side,L*-.185,centerangle,L*.155,accent)
  curved_text(cfg,'Painted registration',cfg['id'].split('-')[-1].upper(),side,L*.30,centerangle,L*.055,white if cfg['palette'] in ['slate','sand'] else dark)
  for angle in ([.21,-.51] if s==0 else [pi-.21,pi+.51]):
   rivets(cfg,'Decorative panel rivet line',L*-.16,L*.24,angle,24,line)
   # Fine nonfunctional exterior markings and separate flush service panels.
  if s==0: hatchangles=(-.48,-.17); tagangle=-.21
  else: hatchangles=(pi+.17,pi+.48);tagangle=pi+.21
  for q in [-.05,.17,.22]:
   panel(cfg,'Flush service access panel',L*q,L*(q+.025),*hatchangles,line,.010)
  curved_text(cfg,'Small exterior CARGO lettering','CARGO',side,L*.16,tagangle,L*.073,white if cfg['palette'] in ['slate','sand'] else dark)
  # Thin fuselage seam ring made separately below.
 for t in [-.33,.26,.38]:
  tube('Fuselage panel ring',[surf(cfg,L*t,j*2*pi/64,.012) for j in range(65)],.010,line)
 # The rear graphic is a closed exterior panel, without mechanisms or cargo functionality.
 if cfg['count']>1:
  panel(cfg,'Closed aft exterior cargo panel',L*.29,L*.455,pi*1.10,pi*1.90,line,.012)
  for side in [-1,1]:
   aa=pi-.22 if side<0 else .22
   for j in range(5):
    patch(cfg,'Decorative service vent mark',L*(.185+j*.014),L*(.191+j*.014),aa-.06,aa+.06,dark,.020)
 for side in [-1,1]:
  ang=pi+.13 if side<0 else -.13
  lamp=surf(cfg,-L*.43,ang,.032)
  sphere('Glazed nose marker',(lamp[0],lamp[1],lamp[2]),(.08,.028,.05),white)
  z=-H*.48 if cfg.get('low') else H*.58
 chord=L*({'boreal-21':.22,'meridian-c40':.27,'harbor-12':.18,'summit-33':.27,'horizon-62':.23,'raven-c19':.19,'cedar-08':.17,'aurora-c72':.27,'trail-44':.26}[cfg['id']])
 for side in [-1,1]:
  blade('Main wing',W,side*R*.55,z,S-R*.55,chord,cfg['sweep'],.14*H,body,accent,side=side)
  tip=(W+cfg['sweep']+chord*.11,side*S,z+.10);sphere('Wingtip navigation light',tip,(.105,.065,.055),red if side<0 else green)
  if cfg['id'] in ['meridian-c40','summit-33','raven-c19','aurora-c72']:
   blade('Sculpted wingtip accent',W+cfg['sweep'],side*S,z+.04,H*.57,chord*.24,.12,.045,accent,accent,vertical=True)
  # Decorative trailing panel seam.


 # Paint a row of angled service stripes and an ID tag on the aft flank, conforming to the curved hull.
 for sd in [0,1]:
  a1,a2=(.18,.45) if sd==0 else (pi-.45,pi-.18)
  for k in range(3):
   xx=L*(.12+k*.023)
   patch(cfg,'Livery service stripe',xx,xx+L*.014,a1,a2,accent,.016)
 # Shape-specific tails.
 tz=H*.53
 if cfg['tail']=='t':
  blade('Tall fin',L*.32,0,tz,H*2.05,L*.17,L*.075,.10*H,body,accent,vertical=True)
  tz+=H*1.85
 elif cfg['tail']=='twin':
  for sd in [-1,1]:blade('Twin-tail fin',L*.33,sd*S*.25,tz,H*1.5,L*.13,L*.05,.10*H,body,accent,vertical=True)
 else:blade('Tail fin',L*.31,0,tz,H*1.87,L*.17,L*.08,.10*H,body,accent,vertical=True)
 for side in [-1,1]:blade('Tailplane',L*.31,0,tz,S*.32,L*.135,L*.07,.09*H,body,accent,side=side)
 if cfg['count']==1:engine(cfg,-L*.48,0,.05*H,R*.43,body,metal,dark,accent,False)
 else:
  for side in [-1,1]:
   for frac in ([.33,.61] if cfg['count']==4 else [.43]):
    ey=side*S*frac; ex=W+.25*cfg['sweep']-(.35 if cfg['eng']=='prop' else .02)
    ez=z-H*(.57 if cfg['eng']=='jet' else .13)
    r=H*(.47 if cfg['eng'] in ['jet','rear'] else .37)
    if cfg['eng']=='rear':ex=L*.23;ey=side*R*1.12;ez=H*.30
    if cfg['eng']!='rear':sphere('Decorative pod fairing',(ex+.17,ey,(ez+z)*.5),(.45,.18,abs(ez-z)*.7+.17),body)
    engine(cfg,ex,ey,ez,r,body,metal,dark,accent,cfg['eng']!='prop')
 if cfg.get('floats'):
  for sd in [-1,1]:
   yy=sd*R*1.55; zz=-H*1.7
   sphere('Float exhibit',(0,yy,zz),(L*.34,R*.42,H*.36),belly)
   sphere('Float nose',(-L*.31,yy,zz+.10),(L*.10,R*.36,H*.25),body)
   for x in [-L*.15,L*.15]:tube('Float display support',[(x,sd*R*.6,-H*.55),(x,yy,zz+.18)],.06,metal)
 if cfg.get('gear'):
  for sd in [-1,1]:
   gear((L*.07,sd*R*.97,-H*1.27),H*.27,metal,dark,white)
   if cfg['id'] in ['summit-33','trail-44','boreal-21']:
    gear((L*.115,sd*R*.97,-H*1.27),H*.27,metal,dark,white)
    sphere('Exterior wheel bay fairing',(L*.08,sd*R*.79,-H*.70),(L*.075,R*.22,H*.25),belly)
  gear((-L*.31,0,-H*1.30),H*.21,metal,dark,white)
 # Small painted exterior identification accents and exhibition lights.
 sphere('Upper display lamp',(L*.17,0,surf(cfg,L*.17,pi/2,.045)[2]),(.08,.055,.045),red)
 sphere('Underbody display lamp',(L*.10,0,surf(cfg,L*.10,-pi/2,.04)[2]),(.065,.05,.045),white)
  # Apply transformations and convert curves for robust GLB export.
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.convert(target='MESH')
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 # Normalize complete artwork to one common scene-unit convention (meters).
 objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 pts=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box]
 lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
 scene_scale=VISUAL_LENGTH[cfg['id']]/(hi.x-lo.x)
 for o in objs:
  o.location*=scene_scale;o.scale*=scene_scale
 bpy.context.view_layer.update()
 cfg['visualDimensionsMeters']={'length':round((hi.x-lo.x)*scene_scale,1),'span':round((hi.y-lo.y)*scene_scale,1),'height':round((hi.z-lo.z)*scene_scale,1)}
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  # Export only model meshes. No rig, weapon, simulation, or functional system.
 assetdir=os.path.join(OUT,cfg['id']);os.makedirs(assetdir,exist_ok=True)
 filename=cfg['name'].replace(' ','-')+'.glb'
 bpy.ops.export_scene.gltf(filepath=os.path.join(assetdir,filename),export_format='GLB',export_yup=True,export_apply=True)
 # Render directly from exported source scene, using fast studio lighting.
 scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1250;scene.render.resolution_y=870;scene.render.resolution_percentage=100
 sh=scene.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='TEXTURE';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.25;sh.curvature_valley_factor=1.0;sh.show_specular_highlight=True;sh.background_type='WORLD';scene.world.color=(.87,.89,.92);scene.render.film_transparent=True
 bpy.ops.object.camera_add(location=(-L*.68*scene_scale,-S*1.55*scene_scale,L*.47*scene_scale));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=max(L,S*1.67)*1.27*scene_scale;scene.camera=cam
 scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.join(PRE,cfg['id']+'.png');bpy.ops.render.render(write_still=True)
 # A true side-view silhouette derived from the exact same mesh and scene-unit scale.
 cam.location=Vector((0,-S*2.7*scene_scale,0));cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=L*1.35*scene_scale
 scene.render.resolution_x=1000;scene.render.resolution_y=480;scene.render.filepath=os.path.join(PRE,cfg['id']+'-side.png');bpy.ops.render.render(write_still=True)
 print('BUILT',cfg['id'],cfg['visualDimensionsMeters'],flush=True)
for cfg in MODELS:
 if "--" not in sys.argv or cfg["id"] in sys.argv[sys.argv.index("--")+1:]:build(cfg)
open(os.path.join(BASE,'models.json'),'w').write(json.dumps(MODELS,indent=2))
