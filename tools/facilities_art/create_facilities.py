"""Original fictional civic and commercial architecture, static visual game props.
All dimensions are approximate scenic authoring units, not construction drawings."""
import bpy, math, os, json, random, sys
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
BASE=Path(__file__).resolve().parent
OUT=BASE/'models';PRE=BASE/'renders';OUT.mkdir(exist_ok=True);PRE.mkdir(exist_ok=True)
# id, name, architecture type, art footprint width/depth, approximate assembled height, palette
SPECS=[
('meridian-spire','Meridian Spire','spire',50,44,174,'ocean'),
('prism-exchange','Prism Exchange','twins',90,62,132,'ice'),
('horizon-terraces','Horizon Terraces','terraces',93,72,78,'forest'),
('vertex-headquarters','Vertex Headquarters','offset',64,60,121,'slate'),
('aurora-atrium','Aurora Atrium','atrium',90,76,58,'ice'),
('nova-trade-center','Nova Trade Center','podium',82,70,115,'bronze'),
('solstice-hotel','Solstice Hotel','oval_tower',64,56,110,'bronze'),
('central-civic-center','Central Civic Center','civic',90,64,43,'stone'),
('horizon-medical-center','Horizon Medical Center','medical',102,80,54,'ice'),
('meridian-university','Meridian University','campus',115,88,37,'brick'),
('atlas-convention-center','Atlas Convention Center','convention',112,80,39,'ocean'),
('meridian-museum','Meridian Museum','museum',86,72,35,'stone'),
('civic-library','Civic Library','library',75,65,41,'forest'),
('city-sports-arena','City Sports Arena','arena',133,110,47,'slate'),
('skyport-terminal','Skyport Terminal','terminal',140,78,35,'ice'),
('metro-interchange','Metro Interchange','metro',100,64,29,'bronze'),
('harbor-trade-hall','Harbor Trade Hall','hall',100,76,38,'brick'),
('nova-logistics-hub','Nova Logistics Hub','logistics',130,90,30,'slate'),
('nova-manufacturing','Nova Manufacturing','factory',115,85,32,'stone'),
('arc-research-campus','Arc Research Campus','research',100,85,48,'ocean'),
('nexus-data-campus','Nexus Data Campus','data',102,76,29,'slate'),
('solstice-energy-center','Solstice Energy Center','energy',100,78,38,'forest'),
('helix-science-center','Helix Science Center','science',86,68,67,'ice'),
('city-service-center','City Service Center','service',95,72,26,'brick'),
('crescent-residences','Crescent Residences','crescent',98,72,88,'bronze'),
('parkside-galleria','Parkside Galleria','retail',108,78,46,'forest'),
('skyline-parking','Skyline Parking','parking',77,58,40,'slate'),
('waterfront-tower','Waterfront Tower','waterfront',66,58,152,'ocean'),
('urban-quarter','Urban Quarter','quarter',109,85,75,'brick'),
('atlas-service-administration','Atlas Service Administration','mil_admin',91,67,46,'olive'),
('cedar-residence-hall','Cedar Residence Hall','mil_quarters',105,76,37,'sand'),
('ridge-maintenance-hall','Ridge Maintenance Hall','mil_hangar',119,87,35,'olive'),
('canyon-supply-warehouse','Canyon Supply Warehouse','mil_supply',115,79,31,'sand'),
('orion-training-campus','Orion Learning Campus','mil_academy',110,80,40,'olive'),
('sentinel-medical-pavilion','Sentinel Medical Pavilion','mil_clinic',87,69,34,'sand'),

]
PALETTES={
'ocean':((.38,.49,.56),(.035,.18,.28),(.11,.34,.45),(.75,.82,.86),(.10,.51,.65)),
'ice':((.66,.72,.74),(.10,.26,.34),(.21,.42,.49),(.86,.88,.86),(.19,.62,.65)),
'forest':((.47,.54,.49),(.065,.19,.17),(.16,.33,.28),(.74,.79,.70),(.35,.52,.32)),
'slate':((.30,.35,.40),(.055,.105,.17),(.15,.23,.32),(.69,.73,.77),(.20,.42,.65)),
'bronze':((.57,.47,.35),(.095,.17,.23),(.25,.33,.36),(.81,.75,.60),(.68,.42,.21)),
'stone':((.64,.61,.55),(.09,.17,.22),(.19,.31,.37),(.82,.79,.71),(.40,.47,.50)),
'brick':((.53,.32,.25),(.08,.18,.23),(.21,.32,.36),(.78,.70,.57),(.54,.17,.13)),
'olive':((.35,.40,.30),(.055,.105,.10),(.16,.27,.25),(.65,.68,.59),(.39,.49,.30)),
'sand':((.58,.53,.42),(.08,.14,.16),(.23,.30,.31),(.78,.73,.60),(.48,.43,.29))}
G={}
MAT={}
def mat(n,c,metal=0,rough=.52):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
def add_faces(m,v,f):
 vv,ff=G.setdefault(m,([],[]));o=len(vv);vv.extend(v);ff.extend(tuple(o+i for i in t) for t in f)
def box(x,y,z,w,d,h,m,rot=0):
 if min(w,d,h)<.008:return
 c,s=cos(rot),sin(rot)
 vs=[]
 for zz in (z,z+h):
  for xx,yy in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)):
   vs.append((x+c*xx-s*yy,y+s*xx+c*yy,zz))
 add_faces(m,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def prism(points,z,h,m):
 n=len(points);v=[(x,y,zz) for zz in (z,z+h) for x,y in points];f=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];add_faces(m,v,f)
def ellipse(x,y,z,rx,ry,h,m,n=40):
 prism([(x+rx*cos(i*2*pi/n),y+ry*sin(i*2*pi/n)) for i in range(n)],z,h,m)
def linebox(a,b,z,thick,h,m):
 x=(a[0]+b[0])/2;y=(a[1]+b[1])/2;w=math.hypot(b[0]-a[0],b[1]-a[1]);box(x,y,z,w,thick,h,m,math.atan2(b[1]-a[1],b[0]-a[0]))
def panel_on_edge(a,b,z,h,depth,m,trim=True):
 # Build glass cladding and trim directly on the exterior surface as decorative geometry.
 n=max(1,round(math.hypot(b[0]-a[0],b[1]-a[1])/3.4))
 dx=(b[0]-a[0])/n;dy=(b[1]-a[1])/n;length=math.hypot(dx,dy);angle=math.atan2(dy,dx)
 ox=sin(angle)*depth;oy=-cos(angle)*depth
 for k in range(n):
  xx=a[0]+dx*(k+.5)+ox;yy=a[1]+dy*(k+.5)+oy
  shade=random.choices(['glass','glass2','glass3','windowlit'],[55,30,13,2])[0] if m=='glass' else m
  box(xx,yy,z,length*.94,.11,h,shade,angle)
  if trim:box(xx-dx*.48,yy-dy*.48,z-.08,.085,.20,h+.16,'frame',angle)
def footprint(x,y,w,d,chamfer=0):
 if chamfer<=0:return [(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]
 q=chamfer
 return [(x-w/2+q,y-d/2),(x+w/2-q,y-d/2),(x+w/2,y-d/2+q),(x+w/2,y+d/2-q),(x+w/2-q,y+d/2),(x-w/2+q,y+d/2),(x-w/2,y+d/2-q),(x-w/2,y-d/2+q)]
def detailed_volume(points,z,h,style='curtain',floor=3.7,roof=True):
 prism(points,z,h,'wall' if style!='curtain' else 'glassbase')
 n=max(1,round(h/floor));st=h/n
 for i in range(n):
  hglass=st*(.79 if style in ['curtain','ribbon','fin'] else .61)
  wz=z+i*st+st*.13
  for k,a in enumerate(points):
   b=points[(k+1)%len(points)]
   panel_on_edge(a,b,wz,hglass,.16,'glass')
   if style in ['ribbon','stone','brick','fin']:
    linebox(a,b,z+i*st+.01,.26,st*.14,'trim' if style!='brick' else 'wall2')
   if style=='curtain' and i%4==0:
    linebox(a,b,z+i*st+.025,.35,.32,'trim')
   if style in ['stone','brick'] and i%3==0:
    linebox(a,b,z+i*st+.02,.38,.28,'accent')

   if style=='fin' and i%2==0:
    dx=b[0]-a[0];dy=b[1]-a[1];r=max(1,int(math.hypot(dx,dy)/5))
    angle=math.atan2(dy,dx)
    for k2 in range(r+1):
     xx=a[0]+dx*k2/r+sin(angle)*.34;yy=a[1]+dy*k2/r-cos(angle)*.34
     box(xx,yy,z+i*st,.26,.65,st*1.98,'trim',angle)
 if roof:
  prism(points,z+h,.40,'roof')
  for k,a in enumerate(points):linebox(a,points[(k+1)%len(points)],z+h,.45,1.05,'trim')
  if h>16:
   for a in points[::max(1,len(points)//4)]:
    xx,yy=a;box(xx,yy,z+h-.3,.65,.65,1.65,'metal')

def block(x,y,z,w,d,h,style='curtain',floor=3.7,corner=0,roof=True):
 detailed_volume(footprint(x,y,w,d,corner),z,h,style,floor,roof)
def roofplant(x,y,z,w,d,amount=3):
 # generic ornamental rooftop furniture and service enclosures, not infrastructure plans.
 for i in range(amount):
  dx=(i-(amount-1)/2)*w/(amount+1);ww=max(1.7,w/(amount+1)*.52);dd=max(1.5,d*.20)
  box(x+dx,y,z,ww,dd,1.35,'metal')
  box(x+dx,y,z+1.35,ww+.12,dd+.12,.15,'roof')
  for j in range(5):box(x+dx+(j-2)*ww/6,y-dd/2-.035,z+.21,ww/20,.06,.86,'frame')
def entrance(x,y,z,w,depth=3.8,h=3.6):
 # storefront glass double doors and sculpted entry canopy.
 box(x,y-.05,z,w,.18,h,'glass2')
 for i in range(5):box(x+(i-2)*w/4,y-.13,z,.075,.09,h,'frame')
 box(x,y-.14,z+h*.50,w,.09,.09,'frame')
 box(x,y-depth*.38,z+h+.14,w+2.0,depth,.35,'trim')
 for sd in [-1,1]:
  ellipse(x+sd*(w*.48+.4),y-depth*.66,z,.16,.16,h+.14,'metal',12)
def signage(label,x,y,z,width,color='trim'):
 # Label is decorative original lettering. Converted to static geometry on export.
 c=bpy.data.curves.new('Facade signage','FONT');c.body=label;c.align_x='CENTER';c.align_y='CENTER';c.size=1;c.extrude=.016;c.resolution_u=3
 ob=bpy.data.objects.new('Facade · '+label,c);bpy.context.collection.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler=(pi/2,0,0)
 bpy.context.view_layer.update();factor=width/max(ob.dimensions.x,.01);ob.scale=(factor,factor,factor);c.materials.append(MAT[color])
def tree(x,y,z=0,scale=1):
 ellipse(x,y,z,.12*scale,.12*scale,2.0*scale,'trunk',10)
 # several organic faceted shapes, game-art vegetation.
 for dx,dy,dz,r in [(0,0,2.0,1.20),(.5,0,2.45,.95),(-.42,.25,2.35,.90),(0,-.35,2.75,.85)]:
  pts=[];faces=[];K=12;N=5
  for j in range(N+1):
   a=pi*j/N
   for k in range(K):
    b=2*pi*k/K;pts.append((x+(dx+r*sin(a)*cos(b))*scale,y+(dy+r*sin(a)*sin(b))*scale,z+(dz+r*cos(a))*scale))
  for j in range(N):
   for k in range(K):faces.append((j*K+k,j*K+(k+1)%K,(j+1)*K+(k+1)%K,(j+1)*K+k))
  add_faces('leaf' if dz<2.6 else 'leaf2',pts,faces)
def plaza(w,d,trees=True):
 # A compact site plinth provides scale cues without a large scene.
 box(0,0,-.42,w+8,d+8,.42,'base')
 box(0,0,-.03,w+6,d+6,.045,'paving')
 # paving joint pattern on the front and sides
 for i in range(int(w/4)+1):
  x=-w/2+i*4;box(x,-d/2-2.0,.018,.035,3.8,.015,'joint')
 for i in range(3):box(0,-d/2-3.5+i*1.25,.019,w+.4,.035,.015,'joint')
 # Subtle paving insets, architectural strips and benches, with a coherent meter-scale site.
 for sd in [-1,1]:
  box(sd*(w/2+2.3),0,.02,1.15,d+2,.055,'trim')
  for k in range(max(2,round(d/5))):
   yy=-d/2+k*d/max(2,round(d/5));box(sd*(w/2+1.6),yy,.019,2.4,.035,.02,'joint')
 for i in range(7):
  box((i-3)*.65,-d/2-3.1,.033,.33,1.8,.025,'trim')
 for sd in [-1,1]:
  x=sd*w*.19;y=-d/2-2.4
  box(x,y,.23,3.8,.85,.18,'trim')
  box(x-1.42,y,.02,.22,.52,.24,'metal');box(x+1.42,y,.02,.22,.52,.24,'metal')
  box(x,y+.31,.40,3.8,.16,.60,'wall2')
 if trees:
  for sd in [-1,1]:
   for i in range(max(2,round(w/25))):
    x=sd*(w/2-4-i*5);y=-d/2-2
    box(x,y,.02,3.2,2.6,.24,'trim');box(x,y,.28,2.85,2.25,.09,'soil');tree(x,y,.35,.85)
def canopy_curve(x,y,z,w,d,rise,n=12):
 # A sculpted segmented canopy; no structural specifications.
 for i in range(n):
  a=-w/2+i*w/n;b=-w/2+(i+1)*w/n;za=z+rise*(1-(2*a/w)**2);zb=z+rise*(1-(2*b/w)**2)
  vs=[(x+a,y-d/2,za),(x+b,y-d/2,zb),(x+b,y+d/2,zb),(x+a,y+d/2,za)]
  add_faces('roof',vs+[(a,b,c-.35) for a,b,c in vs],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)])
  box(x+(a+b)/2,y-d/2-.05,min(za,zb)-.12,w/n,.2,max(.18,abs(za-zb)+.18),'frame')
def solar(x,y,z,w,d,rows=3):
 for row in range(rows):
  yy=y+(row-(rows-1)/2)*d/rows
  for k in range(6):
   xx=x+(k-2.5)*w/6
   box(xx,yy,z,w/6*.86,d/rows*.72,.10,'glassbase')
   box(xx,yy,z+.10,w/6*.88,d/rows*.74,.035,'glass2')
   for j in [-1,0,1]:box(xx+j*w/24,yy,z+.135,.02,d/rows*.70,.015,'frame')
def shopfront(x,y,z,w,d=5):entrance(x,y,z,w,d,3.9)
def architecture(t,w,d,h):
 # Each design has deliberately different massing. Visual dimensions only.
 if t=='spire':
  block(0,0,0,w*.91,d*.88,13,'stone',4.2,3)
  for i,(f,hf) in enumerate([(1,.28),(.85,.28),(.67,.22),(.49,.15)]):
   z=13+sum((h-13)*q for _,q in [(1,.28),(.85,.28),(.67,.22),(.49,.15)][:i]);block(0,0,z,w*.67*f,d*.73*f,(h-13)*hf,'fin',4.1,2)
  z=h*.943;block(0,0,z,w*.23,d*.24,h-z-1,'curtain',4,1);roofplant(0,0,h-1,w*.15,d*.2,1);entrance(0,-d*.44,0,w*.28);signage('MERIDIAN',0,-d*.44-.21,9,w*.31)
 elif t=='twins':
  block(0,0,0,w*.91,d*.82,12,'stone',4.2,2)
  for sd,fac in [(-1,1),(1,.81)]:
   x=sd*w*.24;block(x,0,12,w*.34,d*.58,h*fac-13,'curtain',4,3);roofplant(x,0,h*fac-1,w*.25,d*.4)
  block(0,0,h*.53,w*.26,d*.28,10,'curtain',4.6,1);entrance(0,-d*.41,0,w*.24);signage('PRISM EXCHANGE',0,-d*.41-.2,8,w*.3)
 elif t=='terraces':
  block(0,0,0,w*.95,d*.84,9,'stone',4.5,2)
  for i in range(5):
   ww=w*(.82-i*.12);dd=d*(.71-i*.10);zz=9+i*(h-9)/5
   block(-w*.035*i,d*.03*i,zz,ww,dd,(h-9)/5-.4,'ribbon',3.9,2)
   top=zz+(h-9)/5;yy=d*.03*i-dd/2+1.6
   for k in range(3):
    xx=-w*.035*i+(k-1)*ww*.28
    box(xx,yy,top-.10,2.4,1.6,.33,'trim');box(xx,yy,top+.23,2.05,1.25,.09,'soil');tree(xx,yy,top+.30,.62)
  entrance(0,-d*.42,0,w*.25);signage('HORIZON',0,-d*.42-.16,6.7,w*.26)
 elif t=='offset':
  block(0,0,0,w*.87,d*.82,11,'stone',4.2,1.5)
  z=11
  for i in range(4):
   ww=w*(.66-.04*i);dd=d*(.62-.025*i);x=(-1)**i*w*.07
   block(x,(-1)**(i+1)*d*.045,z,ww,dd,(h-11)/4-.4,'curtain',4.1,2);z+=(h-11)/4
  roofplant(-w*.04,0,h,w*.32,d*.4);entrance(0,-d*.41,0,w*.30);signage('VERTEX',0,-d*.41-.2,8,w*.22)
 elif t=='atrium':
  for sd in [-1,1]:block(sd*w*.32,0,0,w*.29,d*.79,h*.94,'fin',4.1,3)
  block(0,d*.25,0,w*.37,d*.29,h*.87,'ribbon',4,1)
  block(0,-d*.16,0,w*.37,d*.40,h*.65,'curtain',5.3,1)
  canopy_curve(0,-d*.16,h*.65,w*.37,d*.39,h*.10)
  entrance(0,-d*.36,0,w*.24,4.6,5);signage('AURORA',0,-d*.36-.2,10,w*.26)
 elif t=='podium':
  block(0,0,0,w*.92,d*.88,18,'stone',4.5,3)
  block(-w*.11,d*.04,18,w*.53,d*.58,h-19,'curtain',4,2)
  block(w*.29,d*.06,18,w*.23,d*.45,(h-18)*.49,'fin',4,1.5)
  roofplant(-w*.11,d*.04,h-1,w*.40,d*.4);entrance(0,-d*.44,0,w*.40,5,5);signage('NOVA TRADE',0,-d*.44-.18,11,w*.36)
 elif t=='oval_tower':
  block(0,0,0,w*.88,d*.82,12,'stone',4)
  pts=[(w*.29*cos(i*pi/12),d*.30*sin(i*pi/12)) for i in range(24)]
  detailed_volume(pts,12,h-14,'curtain',3.5)
  ellipse(0,0,h-2,w*.29,d*.3,1.1,'trim');roofplant(0,0,h-1,w*.33,d*.35,2);entrance(0,-d*.41,0,w*.25);signage('SOLSTICE HOTEL',0,-d*.41-.19,8,w*.34)
 elif t=='civic':
  block(0,d*.06,0,w*.90,d*.68,h*.80,'stone',5,4)
  block(0,-d*.23,0,w*.49,d*.28,h*.53,'curtain',5.2,2)
  canopy_curve(0,-d*.20,h*.54,w*.50,d*.32,3)
  for i in range(9):ellipse((i-4)*w*.052,-d*.40,0,.33,.33,h*.45,'trim',16)
  entrance(0,-d*.38,0,w*.28,4,5);roofplant(0,d*.14,h*.80,w*.6,d*.3);signage('CIVIC CENTER',0,-d*.365-.2,h*.46,w*.27)
 elif t=='medical':
  block(0,d*.11,0,w*.90,d*.59,h*.70,'ribbon',4)
  for sd in [-1,1]:block(sd*w*.29,-d*.18,0,w*.29,d*.43,h*.94,'fin',4,1)
  block(0,-d*.27,0,w*.28,d*.30,h*.32,'curtain',4.6)
  entrance(0,-d*.42,0,w*.24,5.5,4.8);signage('MEDICAL CENTER',0,-d*.42-.2,9,w*.27)
  for sd in [-1,1]:roofplant(sd*w*.29,-d*.18,h*.94,w*.25,d*.32)
 elif t=='campus':
  block(0,d*.19,0,w*.91,d*.39,h*.78,'brick',4,2)
  for sd in [-1,1]:block(sd*w*.33,-d*.17,0,w*.23,d*.46,h*.64,'ribbon',4.2,1.5)
  block(0,-d*.13,0,w*.29,d*.30,h*.92,'curtain',5,2)
  entrance(0,-d*.28,0,w*.21,4,4.5);signage('MERIDIAN UNIVERSITY',0,-d*.28-.16,9,w*.30)
  for sd in [-1,1]:tree(sd*w*.18,-d*.36,.02,1.5)
 elif t=='convention':
  block(0,d*.07,0,w*.93,d*.72,h*.60,'ribbon',5,3)
  canopy_curve(0,d*.07,h*.60,w*.92,d*.72,h*.29,18)
  block(0,-d*.35,0,w*.71,d*.19,h*.40,'curtain',5)
  entrance(0,-d*.445,0,w*.32,5,5);signage('ATLAS CONVENTION',0,-d*.445-.18,8,w*.34)
 elif t=='museum':
  block(0,0,0,w*.91,d*.73,h*.31,'stone',4.5,5)
  for sd in [-1,1]:
   points=[(sd*w*.08,-d*.28),(sd*w*.36,-d*.25),(sd*w*.43,d*.18),(sd*w*.20,d*.35),(sd*w*.05,d*.18)]
   if sd<0:points.reverse()
   detailed_volume(points,h*.31,h*.56,'stone',5.2)
  block(0,0,h*.31,w*.24,d*.67,h*.48,'curtain',5.5,4);entrance(0,-d*.366,0,w*.27,4.2,5);signage('MERIDIAN MUSEUM',0,-d*.366-.18,8,w*.38)
 elif t=='library':
  block(0,0,0,w*.88,d*.79,h*.57,'stone',4.7,3)
  block(0,d*.12,h*.57,w*.76,d*.52,h*.39,'curtain',4.0,4)
  for sd in [-1,1]:block(sd*w*.33,-d*.18,h*.57,w*.18,d*.23,h*.22,'fin',4)
  canopy_curve(0,-d*.29,h*.42,w*.60,d*.18,2.5);entrance(0,-d*.395,0,w*.28,4.3,4.5);signage('CIVIC LIBRARY',0,-d*.395-.18,8,w*.34)
 elif t=='arena':
  pts=[(w*.45*cos(i*pi/24),d*.44*sin(i*pi/24)) for i in range(48)]
  detailed_volume(pts,0,h*.57,'fin',5)
  # closed sculpted oval dome layered in artistic rings
  for i in range(8):
   f=math.sqrt(max(.08,1-(i/8)**2));ellipse(0,0,h*.57+i*h*.047,w*.455*f,d*.445*f,h*.052,'roof' if i%2==0 else 'trim',48)
  ellipse(0,0,h*.96,w*.12,d*.13,.7,'glass2',40)
  entrance(0,-d*.44,0,w*.25,6,5.5);signage('CITY ARENA',0,-d*.444-.15,10,w*.22)
 elif t=='terminal':
  block(0,d*.09,0,w*.94,d*.58,h*.50,'curtain',5,2)
  canopy_curve(0,d*.09,h*.5,w*.96,d*.60,h*.38,22)
  for sd in [-1,1]:
   block(sd*w*.33,d*.28,h*.5,w*.18,d*.21,h*.20,'ribbon',4)
  block(0,-d*.32,0,w*.7,d*.20,h*.33,'curtain',4.5);entrance(0,-d*.42,0,w*.46,5.4,4.5);signage('SKYPORT TERMINAL',0,-d*.42-.18,7.5,w*.36)
 elif t=='metro':
  block(0,d*.04,0,w*.92,d*.64,h*.53,'brick',4.4,2)
  for sd in [-1,1]:canopy_curve(sd*w*.23,d*.04,h*.53,w*.45,d*.65,h*.32,10)
  block(0,-d*.30,0,w*.53,d*.21,h*.38,'curtain',4.4,2);entrance(0,-d*.405,0,w*.36,4.3,4.2);signage('METRO INTERCHANGE',0,-d*.405-.18,7,w*.36)
 elif t=='hall':
  block(0,0,0,w*.91,d*.75,h*.62,'brick',5,2)
  canopy_curve(0,0,h*.62,w*.93,d*.76,h*.26,16)
  block(0,-d*.27,0,w*.57,d*.20,h*.41,'curtain',4.7);entrance(0,-d*.37,0,w*.31,4.5,4.5);signage('HARBOR TRADE',0,-d*.37-.18,8,w*.32)
 elif t in ('logistics','factory','data','service'):
  # Large civilian industrial exterior, individual architectural form, decorative loading portals.
  main_h=h*(.82 if t=='data' else .59 if t=='factory' else .72)
  box(0,d*.09,0,w*.91,d*.64,main_h,'wall')
  box(0,d*.09,main_h,w*.93,d*.66,.5,'roof')
  # Architectural ribbing, high clerestory glass and colored accent band on large facades.
  for sd in [-1,1]:
   yy=d*.09+sd*d*.322
   for k in range(1,round(w/4)):
    xx=-w*.455+k*w*.91/round(w/4)
    box(xx,yy,.3,.20,.17,main_h-.5,'wall2')
   box(0,yy,main_h*.81,w*.91,.15,main_h*.075,'trim')
   for k in range(8):
    xx=(k-3.5)*w*.101
    box(xx,yy+sd*.10,main_h*.67,w*.069,.17,main_h*.105,'glass2')
   xx=sd*w*.456
   for k in range(1,round(d/4)):
    yy2=d*.09-d*.32+k*d*.64/round(d/4)
    box(xx,yy2,.3,.17,.18,main_h-.5,'wall2')
   box(xx,d*.09,main_h*.81,.18,d*.64,main_h*.075,'trim')
   for k in range(5):
    yy2=d*.09+(k-2)*d*.117
    box(xx+sd*.10,yy2,main_h*.65,.18,d*.075,main_h*.13,'glass2')
  for sd in [-1,1]:
   box(sd*w*.39,-d*.29,0,w*.11,.95,main_h*.42,'trim')
   box(sd*w*.39,-d*.325,main_h*.42,w*.14,d*.1,.38,'roof')

  for i in range(4 if t=='factory' else 6):
   xx=(i-(1.5 if t=='factory' else 2.5))*w/(4.8 if t=='factory' else 7)
   box(xx,-d*.235,0,w*.085,.15,main_h*.47,'frame');box(xx,-d*.34,0,w*.12,d*.14,.25,'paving')
   for q in range(6):box(xx,-d*.324,q*main_h*.062,w*.076,.07,.07,'metal')
  block(-w*.16,-d*.34,0,w*.59,d*.19,h*(.42 if t!='data' else .59),'curtain',4.5,1.2)
  if t=='factory':
   for i in range(4):canopy_curve((i-1.5)*w*.225,d*.09,main_h,w*.22,d*.65,h*.24,9)
  elif t=='data':
   for i in range(12):box(-w*.40+i*w*.072,d*.415,h*.22,w*.055,.65,h*.43,'metal')
   roofplant(0,d*.1,main_h+.5,w*.82,d*.45,6)
  else:
   box(0,d*.09,main_h,w*.93,d*.67,.8,'trim');roofplant(0,d*.09,main_h+.8,w*.7,d*.35,4)
   for sd in [-1,1]:
    box(0,d*.09+sd*d*.20,main_h+.82,w*.67,2.1,.24,'glass2')
    for j in range(12):box(-w*.32+j*w*.058,d*.09+sd*d*.20,main_h+1.06,.08,2.1,.06,'frame')
  entrance(-w*.16,-d*.435,0,w*.22,4.2,4.2)
  signage({'logistics':'NOVA LOGISTICS','factory':'NOVA WORKS','data':'NEXUS DATA','service':'CITY SERVICES'}[t],-w*.16,-d*.435-.2,7,w*.28)
  if t=='service':
   for sd in [-1,1]:box(sd*w*.31,-d*.34,0,w*.16,d*.19,h*.42,'wall2')
 elif t=='research':
  for sd in [-1,1]:
   block(sd*w*.29,d*.08,0,w*.32,d*.69,h*.88,'fin',4,2);roofplant(sd*w*.29,d*.08,h*.88,w*.26,d*.35)
  block(0,d*.06,0,w*.25,d*.40,h*.60,'curtain',5,1);block(0,-d*.03,h*.59,w*.25,d*.20,h*.16,'curtain',4)
  entrance(0,-d*.14,0,w*.22,4,4);signage('ARC RESEARCH',0,-d*.14-.2,8,w*.22)
 elif t=='energy':
  block(0,d*.10,0,w*.89,d*.62,h*.61,'ribbon',4.2,2)
  solar(0,d*.10,h*.61+.6,w*.75,d*.48,5)
  for sd in [-1,1]:
   block(sd*w*.31,-d*.28,0,w*.26,d*.20,h*.34,'curtain',4.5,2)
  canopy_curve(0,-d*.28,h*.34,w*.35,d*.22,h*.10);entrance(0,-d*.39,0,w*.25,4.5,4);signage('SOLSTICE ENERGY',0,-d*.39-.2,7.5,w*.28)
 elif t=='science':
  block(0,0,0,w*.89,d*.77,10,'stone',5,3)
  for i in range(3):
   pts=[(w*(.30-i*.036)*cos(k*pi/8)+w*.07*(-1)**i,d*(.29-i*.032)*sin(k*pi/8)) for k in range(16)]
   detailed_volume(pts,10+i*(h-10)/3,(h-10)/3-.4,'curtain',4.2)
  entrance(0,-d*.385,0,w*.25,4.4,4.5);signage('HELIX SCIENCE',0,-d*.385-.2,7.5,w*.30)
 elif t=='crescent':
  n=11
  for k in range(n):
   a=-pi*.73+k*pi*1.46/(n-1);cx=w*.29*cos(a);cy=d*.29*sin(a)
   aw=w*.20;ad=d*.17;hh=h*(.62+.36*(.5+.5*cos(a)))
   pts=footprint(0,0,aw,ad,1);pts=[(cx+px*cos(a)-py*sin(a),cy+px*sin(a)+py*cos(a)) for px,py in pts]
   detailed_volume(pts,0,hh,'ribbon',3.4)
  block(0,-d*.31,0,w*.58,d*.21,7,'stone',3.5);entrance(0,-d*.415,0,w*.18);signage('CRESCENT',0,-d*.415-.2,5.4,w*.20)
 elif t=='retail':
  block(0,d*.07,0,w*.91,d*.69,h*.66,'stone',5,3)
  block(0,-d*.29,0,w*.74,d*.25,h*.52,'curtain',5,2)
  canopy_curve(0,-d*.29,h*.52,w*.74,d*.25,h*.17)
  for sd in [-1,1]:block(sd*w*.29,d*.16,h*.66,w*.23,d*.29,h*.29,'fin',4)
  entrance(0,-d*.415,0,w*.34,6,5);signage('PARKSIDE GALLERIA',0,-d*.415-.18,10,w*.35)
 elif t=='parking':
  for i in range(8):
   z=i*h/8;box(0,0,z,w*.89,d*.78,.43,'trim')
   for sd in [-1,1]:
    box(0,sd*d*.37,z+1.03,w*.89,.21,1.10,'wall')
    for j in range(9):box((j-4)*w*.096,sd*d*.40,z+.45,.46,.54,h/8-.5,'frame')
   for sd in [-1,1]:
    for j in range(5):box(sd*w*.42,(j-2)*d*.14,z+.45,.55,.45,h/8-.5,'frame')
  block(-w*.32,-d*.19,0,w*.18,d*.36,h*.99,'curtain',4,2)
  box(0,0,h,w*.91,d*.80,.5,'trim');solar(w*.18,0,h+.5,w*.4,d*.6,3)
  entrance(0,-d*.39,0,w*.22,4.5,4);signage('SKYLINE PARKING',0,-d*.39-.18,7,w*.31)
 elif t=='waterfront':
  block(0,0,0,w*.92,d*.80,14,'stone',4.7,3)
  for i in range(4):
   pts=[(w*(.28-i*.025)*cos(k*pi/12)+w*.045*i,d*(.30-i*.025)*sin(k*pi/12)) for k in range(24)]
   detailed_volume(pts,14+i*(h-14)/4,(h-14)/4-.4,'fin',4.3)
  roofplant(w*.13,0,h,w*.3,d*.4,2);entrance(0,-d*.40,0,w*.34,4.8,5);signage('WATERFRONT',0,-d*.40-.18,9,w*.30)
 elif t=='quarter':
  block(0,0,0,w*.90,d*.76,9,'stone',4.5,3)
  for ix in [-1,0,1]:
   for iy in [-1,1]:
    if ix==0 and iy==-1:continue
    hh=h*(.65+.08*(ix+1)+.09*(iy+1))
    block(ix*w*.28,iy*d*.22,9,w*.22,d*.31,hh-9,'brick',3.45,1)
    roofplant(ix*w*.28,iy*d*.22,hh,w*.17,d*.25,2)
  entrance(0,-d*.38,0,w*.25,4.2,4.4);signage('URBAN QUARTER',0,-d*.38-.18,6.7,w*.30)
 # Military-themed visual art: subdued fictional service architecture with decorative stencils only.
 elif t=='mil_admin':
  block(0,d*.08,0,w*.86,d*.64,h*.82,'fin',4.2,2)
  block(0,-d*.28,0,w*.48,d*.22,h*.43,'curtain',4.5,2)
  for sd in [-1,1]:
   block(sd*w*.32,-d*.05,0,w*.20,d*.42,h*.58,'ribbon',4,1)
   roofplant(sd*w*.32,-d*.05,h*.58,w*.15,d*.25,2)
  entrance(0,-d*.39,0,w*.25,4,4.4);signage('ATLAS ADMINISTRATION',0,-d*.39-.18,8,w*.32)
  box(0,d*.36,h*.82+.45,w*.56,.65,1.0,'accent')
 elif t=='mil_quarters':
  for sd in [-1,1]:
   block(sd*w*.27,-d*.03,0,w*.39,d*.58,h*.72,'ribbon',3.65,1.2)
   canopy_curve(sd*w*.27,-d*.03,h*.72,w*.39,d*.58,h*.14,12)
  block(0,d*.16,0,w*.23,d*.35,h*.63,'stone',3.7,1)
  block(0,-d*.34,0,w*.37,d*.19,h*.32,'curtain',4.0,1.0)
  entrance(0,-d*.435,0,w*.23,4,4);signage('CEDAR QUARTERS',0,-d*.435-.18,7,w*.26)
  for sd in [-1,1]:tree(sd*w*.15,-d*.34,.02,1.3)
 elif t=='mil_hangar':
  box(0,d*.09,0,w*.91,d*.66,h*.56,'wall');canopy_curve(0,d*.09,h*.56,w*.92,d*.67,h*.39,22)
  for k in range(4):
   x=(k-1.5)*w*.19;box(x,-d*.244,.1,w*.172,.30,h*.41,'metal')
   for j in range(9):box(x,-d*.25,j*h*.045+.2,w*.169,.08,.08,'frame')
  box(0,-d*.249,h*.47,w*.90,.44,.70,'trim')
  for sd in [-1,1]:
   x=sd*w*.46
   for k in range(9):box(x,-d*.18+k*d*.065,.2,.26,.18,h*.54,'wall2')
  block(-w*.26,-d*.35,0,w*.37,d*.18,h*.26,'curtain',4,1)
  entrance(-w*.26,-d*.44,0,w*.17,3.2,3.7);signage('RIDGE SERVICE',-w*.26,-d*.44-.18,6,w*.23)
 elif t=='mil_supply':
  box(0,d*.10,0,w*.91,d*.64,h*.68,'wall')
  box(0,d*.10,h*.68,w*.93,d*.66,.70,'roof')
  for i in range(7):
   x=(i-3)*w*.118;box(x,-d*.224,0,w*.10,.27,h*.42,'metal')
   for k in range(8):box(x,-d*.237,k*h*.052+.25,w*.096,.08,.08,'frame')
   box(x,-d*.275,h*.42,w*.11,d*.10,.36,'trim')
  for sd in [-1,1]:
   xx=sd*w*.455
   for i in range(12):box(xx,-d*.21+i*d*.052,.2,.18,.22,h*.66,'wall2')
   for i in range(5):box(xx+sd*.1,-d*.14+i*d*.11,h*.52,.17,d*.075,h*.11,'glass2')
   box(xx,d*.1,h*.64,.22,d*.63,.50,'accent')
  block(-w*.19,-d*.35,0,w*.49,d*.18,h*.30,'curtain',4,1)
  entrance(-w*.19,-d*.44,0,w*.22,3.4,3.8);signage('CANYON SUPPLY',-w*.19,-d*.44-.18,6,w*.27)
  roofplant(0,d*.10,h*.68+.70,w*.70,d*.40,4)
 elif t=='mil_academy':
  block(0,d*.18,0,w*.90,d*.35,h*.86,'ribbon',4.2,2)
  for sd in [-1,1]:
   block(sd*w*.31,-d*.13,0,w*.27,d*.46,h*.64,'stone',4.2,1.3)
  block(0,-d*.17,0,w*.32,d*.28,h*.57,'curtain',4.5,2)
  entrance(0,-d*.31,0,w*.25,4.4,4.5);signage('ORION LEARNING',0,-d*.31-.18,8,w*.25)
  box(0,d*.36,h*.86+.45,w*.68,.55,1,'accent')
  for sd in [-1,1]:tree(sd*w*.17,-d*.34,.03,1.2)
 elif t=='mil_clinic':
  block(0,d*.11,0,w*.88,d*.61,h*.88,'ribbon',4,2)
  block(0,-d*.25,0,w*.60,d*.30,h*.42,'curtain',4.3,1)
  for sd in [-1,1]:
   block(sd*w*.30,-d*.12,0,w*.26,d*.34,h*.64,'fin',4,1)
  entrance(0,-d*.40,0,w*.35,5,4.4);signage('SENTINEL MEDICAL',0,-d*.40-.18,8,w*.32)
  roofplant(0,d*.11,h*.88,w*.65,d*.38,3)
def create(spec):
 global G,MAT
 id,name,t,w,d,h,pal=spec;random.seed(id)
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for m in list(bpy.data.materials):
  if m.users==0:bpy.data.materials.remove(m)
 G={};wall,glass,g2,trim,accent=PALETTES[pal]
 colors={'wall':wall,'wall2':tuple(v*.76 for v in wall),'glass':glass,'glass2':g2,'glass3':tuple(v*.73 for v in g2),'glassbase':tuple(v*.64 for v in glass),'windowlit':(.48,.53,.44),'frame':(.105,.13,.15),'trim':trim,'accent':accent,'roof':(.34,.38,.42),'metal':(.48,.51,.52),'base':(.29,.33,.35),'paving':(.68,.69,.66),'joint':(.41,.44,.44),'soil':(.19,.17,.13),'leaf':(.18,.31,.17),'leaf2':(.31,.43,.22),'trunk':(.21,.15,.10)}
 MAT={k:mat(k,co,.42 if k.startswith('glass') else .24 if k in ['metal','frame','trim'] else 0,.22 if k.startswith('glass') else .62) for k,co in colors.items()}
 for k in ['wall','glass','glass2','glass3','roof','paving']:
  texture_path=BASE/'textures'/f'{pal}-{k}.jpg'
  if texture_path.exists():
   m=MAT[k];tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(texture_path),check_existing=True);tex.image.pack();m.node_tree.links.new(tex.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);m.node_tree.nodes.active=tex

 plaza(w,d,trees=t not in ['logistics','factory','data','service','terminal']);architecture(t,w,d,h)
 # site furniture, architectural outdoor lights, original accents
 for sd in [-1,1]:
  x=sd*(w*.43);y=-d*.48-2
  ellipse(x,y,0,.11,.11,4.5,'frame',10);box(x,y+.24,4.28,.19,.66,.16,'trim')
 for k,(vs,fs) in G.items():
  mesh=bpy.data.meshes.new(k+' architectural surfaces');mesh.from_pydata(vs,[],fs);mesh.update();ob=bpy.data.objects.new(k+' surfaces',mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(MAT[k])
  # Tile-space UV coordinates for every polygon; geometry remains a lightweight mesh batch.
  uv=mesh.uv_layers.new(name='SurfaceUV')
  for poly in mesh.polygons:
   normal=poly.normal;axis=max(range(3),key=lambda j:abs(normal[j]));a,b=[i for i in range(3) if i!=axis]
   for lp in poly.loop_indices:
    co=mesh.vertices[mesh.loops[lp].vertex_index].co;uv.data[lp].uv=(co[a]/5,co[b]/5)
 bpy.context.view_layer.objects.active=next(iter(bpy.context.scene.objects));bpy.ops.object.select_all(action="SELECT");bpy.ops.object.convert(target="MESH");bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 points=[o.matrix_world@Vector(v) for o in bpy.context.scene.objects if o.type=='MESH' for v in o.bound_box]
 lo=Vector(tuple(min(v[i] for v in points) for i in range(3)));hi=Vector(tuple(max(v[i] for v in points) for i in range(3)));dim=hi-lo
 out=OUT/id;out.mkdir(exist_ok=True);fn=name.replace(' ','-')+'.glb';bpy.ops.export_scene.gltf(filepath=str(out/fn),export_format='GLB',export_apply=True,export_yup=True)
 scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=760;scene.render.resolution_y=600;scene.render.resolution_percentage=100
 sh=scene.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='TEXTURE';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.2;sh.curvature_valley_factor=1.05;sh.show_specular_highlight=True;sh.background_type='WORLD';scene.world.color=(.9,.9,.9);scene.render.film_transparent=True
 center=Vector((0,0,(lo.z+hi.z)/2));size=max(dim.x,dim.y,dim.z)
 bpy.ops.object.camera_add(location=center+Vector((-1.15,-1.7,1.0))*size);cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';q=cam.rotation_euler.to_quaternion().inverted();projs=[q@(v-center) for v in points];cam.data.ortho_scale=2*max(max(abs(v.x) for v in projs),max(abs(v.y) for v in projs)*scene.render.resolution_x/scene.render.resolution_y)*1.10;scene.camera=cam
 scene.render.image_settings.file_format='PNG';scene.render.filepath=str(PRE/(id+'.png'));bpy.ops.render.render(write_still=True)
 data={'id':id,'name':name,'type':t,'visualDimensionsMeters':{'width':round(dim.x,1),'depth':round(dim.y,1),'height':round(dim.z,1)}}
 (out/'model.json').write_text(json.dumps(data));print('BUILT',id,data['visualDimensionsMeters'],flush=True)
for spec in SPECS:
 if '--' not in sys.argv or spec[0] in sys.argv[sys.argv.index('--')+1:]:create(spec)
