"""AtlasForge original fictional civilian grand cruise ship exterior illustration.
No real ship engineering, dimension plan, internal system or operational model.
Coordinates are arbitrary artistic units; final library length is about 174.
Run: blender -b -t 4 --python build_solstice_voyager.py -- /path/to/output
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
 'Hull navy':('#193a55',.52,.14),'Lower dark':('#162a3a',.62,.12),'Boot coral':('#b65a4e',.66,.05),'Hull ivory':('#f4f4e9',.53,.05),
 'Hull accent':('#1d9cab',.46,.18),'Hull gold':('#d1ae66',.54,.12),'White':('#f3f0e7',.53,.05),'White shade':('#d3dddb',.55,.09),'Gray deck':('#98a9aa',.73,.04),
 'Teak':('#c3a37b',.79,.03),'Teak dark':('#9c8065',.75,.03),'Deck dark':('#526771',.72,.06),'Rail ivory':('#f6f2df',.43,.2),
 'Glass navy':('#234457',.31,.24),'Glass blue':('#66a0b0',.30,.26),'Glass green':('#8cbac1',.34,.18),'Glass dark':('#173342',.40,.15),
 'Pool water':('#49bfc9',.25,.12),'Pool edge':('#e3f4ed',.38,.06),'Pool blue':('#1787a9',.52,.09),'Pool stripe':('#9bdcdb',.52,.02),
 'Lifeboat orange':('#f77b29',.44,.06),'Lifeboat base':('#c94d22',.58,.05),'Lifeboat white':('#e8e8de',.5,.06),'Metal trim':('#92a8ac',.45,.30),
 'Funnel teal':('#1d7886',.48,.12),'Funnel dark':('#284555',.5,.17),'Funnel white':('#f6f0dc',.5,.05),'Sun canvas':('#f3e5bf',.71,.02),
 'Sun coral':('#e5836f',.62,.03),'Sun aqua':('#65c5c5',.64,.04),'Palm green':('#5f896d',.76,.03),'Planter':('#c7cbc1',.66,.04),
 'Safety yellow':('#dcb649',.65,.03),'Graphic ivory':('#fcf6e6',.6,.02),'Graphic dark':('#25485b',.61,.04),'Signal red':('#d95147',.4,.05),'Signal green':('#57b88b',.4,.04)}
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

# Original sculpted cruise hull, art units only. Blender +Y is bow.
stations=[(-87,.13,4.5,12.1),(-86,4.5,3.1,12),(-83,8.2,1.5,11.8),(-79,11.1,.5,11.8),(-72,12.8,.15,11.8),(-58,13.6,0,11.8),(-38,13.8,0,11.8),(-14,13.9,0,11.8),(14,13.9,0,11.8),(38,13.7,0,11.8),(57,13.1,.1,12),(68,11.9,.4,12.3),(76,9.5,1.1,12.7),(82,6.2,2.7,13.2),(86,2.3,4.9,13.6),(87,.08,6.2,13.8)]
levels=[(0,.48),(.14,.77),(.30,.95),(.39,.997),(.435,1.002),(.49,1.003),(.76,1.0),(.94,.99),(1,.96)]
bands=['Lower dark','Hull navy','Hull navy','Boot coral','Hull accent','Hull ivory','Hull ivory','Hull ivory']
def P(st,j,q):
 y,w,b,d=st;t,f=levels[j];return(w*f*q,y,b+t*(d-b))
for a,b in zip(stations,stations[1:]):
 for q in (-1,1):
  for j,m in enumerate(bands):
   v=[P(a,j,q),P(b,j,q),P(b,j+1,q),P(a,j+1,q)]
   face('Hull',m,v if q>0 else v[::-1],True)
 face('Hull','Lower dark',[P(a,0,-1),P(b,0,-1),P(b,0,1),P(a,0,1)],True)
 face('Deck','Gray deck',[P(a,-1,-1),P(a,-1,1),P(b,-1,1),P(b,-1,-1)])
for st,q in [(stations[0],1),(stations[-1],-1)]:
 for j,m in enumerate(bands):
  v=[P(st,j,-1),P(st,j,1),P(st,j+1,1),P(st,j+1,-1)]
  face('Hull',m,v if q>0 else v[::-1])
for q in (-1,1):
 pts=[(w*.96*q,y,d+.02) for y,w,b,d in stations]
 railing('Hull promenade rail',pts[1:-1],0,.85,2.5)
 # Thin teal graphic ribbon above the lower side stripe.
 for a,b in zip(stations,stations[1:]):
  v=[(a[1]*.998*q,a[0],a[2]+.74*(a[3]-a[2])),(b[1]*.998*q,b[0],b[2]+.74*(b[3]-b[2]))]
  rod('Hull colored accents','Hull gold',v[0],v[1],.075,6)
 # fictitious hull typography, no real brand
 text('Hull name '+str(q),'S O L S T I C E    V O Y A G E R',q*13.86,4,10,1.35,(pi/2,0,q*pi/2),'Graphic dark')
 text('Bow label '+str(q),'SOLSTICE',q*12.91,58,10.8,1.05,(pi/2,0,q*pi/2),'Graphic dark')
 # round decorative porthole bands and more prominent lower suite windows
 for y in range(-61,62,3):
  box('Hull lower glazing','Glass navy',q*13.66,y,9.05,.075,1.35,.53)
  box('Hull lower glazing','Glass blue',q*13.715,y-.34,9.18,.021,.42,.17)

# Curved tier plan. The superstructure is layered with wide promenades,
# rounded front corners and a receding stern, not a solid rectangular block.
def outline(w,y0,y1,r=4):
 x=w/2;d=min(r,(y1-y0)/4,x*.4);pts=[]
 for cx,cy,start in [(x-d,y1-d,0),(-x+d,y1-d,90),(-x+d,y0+d,180),(x-d,y0+d,270)]:
  for j in range(5):
   a=math.radians(start+j*22.5);pts.append((cx+d*cos(a),cy+d*sin(a)))
 return pts
def tapered_body(group,material,w0,w1,y0,y1,z0,z1,corner=4):
 low=outline(w0,y0,y1,corner);high=outline(w1,y0+.35,y1-.35,corner);n=len(low)
 verts=[(x,y,z0) for x,y in low]+[(x,y,z1) for x,y in high]
 faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 geom(group,material,verts,faces)
def thin_deck(group,w,y0,y1,z,material='White'):
 tapered_body(group,material,w,w,y0,y1,z-.10,z+.10,4)

# Embarkation level, wide blue glazing just below upper balcony decks.
tapered_body('Lower promenade','White',25.5,25.0,-69,62,11.9,14.3,5.5)
thin_deck('Lower promenade cap',26.25,-70,63,14.39,'White shade')
for q in (-1,1):
 for y in range(-61,59,2):
  box('Promenade glazing','Glass navy',q*12.55,y,13.16,.08,1.40,1.34)
  box('Promenade highlights','Glass blue',q*12.605,y-.40,13.49,.025,.4,.37)
 # 8 orange display lifeboats per side, each on a visually distinct shelf
 for i,y in enumerate(range(-50,56,14)):
  x=q*13.1;z=14.60
  box('Lifeboat display ledge','White shade',x,y,z-.84,2.75,8.5,.37)
  ellipsoid('Lifeboat orange shells','Lifeboat base',x,y,z,1.15,3.80,.70,16,9)
  ellipsoid('Lifeboat orange shells','Lifeboat orange',x,y,z+.22,1.18,3.75,.82,16,8,True)
  box('Lifeboat glazed detail','Glass dark',x,y+2.08,z+.75,1.24,1.50,.30)
  for yy in [y-3.2,y+3.2]:
   rod('Lifeboat frame artwork','Metal trim',(x-q*1.18,yy,z-.70),(x-q*.55,yy,z+1.90),.105,8)
   rod('Lifeboat frame artwork','Metal trim',(x-q*.55,yy,z+1.90),(x+q*.64,yy,z+1.55),.105,8)

# Five main guest floors. Each includes a genuine modeled balcony with
# deck slabs, stanchions, inset door glass, rail panels and central posts.
# Aft setbacks progressively expose multi-level outdoor terraces.
tiers=[
 (14.55,25.0,24.7,-64,62),(17.0,24.7,24.5,-60,61),
 (19.45,24.3,24.0,-56,60),(21.90,23.8,23.5,-51,58),
 (24.35,23.0,22.5,-46,56),(26.80,21.8,21.5,-40,53)]
for k,(z,w,wt,y0,y1) in enumerate(tiers):
 group='Guest tier %02d'%k
 tapered_body(group,'White',w,wt,y0,y1,z,z+2.18,4.4)
 thin_deck(group+' cap',w+1.05,y0-.65,y1+.38,z+2.21,'White')
 # Actual individual suites and narrow balcony walkways, laid out rhythmically.
 for q in (-1,1):
  xx=q*(w*.5+.27)
  y=y0+4.8
  while y<y1-4.8:
   # Deep blue panes visually set back from edge; ivory side dividers.
   box('Guest cabin glazing','Glass navy',q*(w*.5+.018),y,z+1.09,.09,1.62,1.55)
   box('Guest balcony floors','White shade',xx,y,z+.16,.72,2.03,.23)
   box('Guest balcony side panels','White',q*(w*.5+.34),y-1.04,z+.69,.65,.075,1.05)
   box('Guest balcony rail panels','Glass green',q*(w*.5+.66),y,z+.68,.075,1.99,.85)
   box('Guest balcony top rail','Rail ivory',q*(w*.5+.69),y,z+1.12,.13,2.03,.075)
   y+=2.14
  # Curved corners retain wrap-around glass art and slender rail.
  for end,sgn in [(y0,-1),(y1,1)]:
   for x in range(-8,9,2):
    box('Guest end glazing','Glass navy',x,end+sgn*.035,z+1.12,1.48,.075,1.38)
 # Rear step-terrace with wooden accent and a soft curved guardrail.
 terrace_y=y0-1.65
 box('Aft tiered terraces','Teak',0,terrace_y,z+.10,w*.84,3.2,.20)
 railing('Aft terrace rail',[(x,y,z+.20) for x,y in outline(w*.84,terrace_y-1.60,terrace_y+1.60,.7)],0,.92,2.2,True)
 for q in (-1,1):
  for x in [q*(w*.29),q*(w*.15)]:
   box('Terrace benches','White shade',x,terrace_y,z+.47,1.6,.75,.58)
   box('Terrace benches','Sun aqua',x,terrace_y,z+.81,1.55,.72,.12)

# Forward wraparound panoramic bridge, distinct curved window band.
tapered_body('Panoramic lounge base','White',22.1,22.4,38,63,28.92,31.45,5)
thin_deck('Panoramic bridge visor',23.2,37.1,64,31.54,'White')
for x in range(-8,9,2):
 box('Panoramic forward glazing','Glass navy',x,62.70,30.39,1.78,.12,1.55)
 box('Panoramic glass accents','Glass blue',x-.47,62.775,30.74,.52,.04,.45)
for q in (-1,1):
 for y in range(43,60,2):
  box('Panoramic side glazing','Glass navy',q*11.12,y,30.35,.09,1.72,1.52)
  box('Panoramic side glazing','Glass blue',q*11.18,y-.50,30.70,.02,.48,.45)
 wingx=q*12.25
 box('Bridge observation wings','White shade',wingx,55,29.63,3.15,4.8,.44)
 railing('Bridge wing rails',[(wingx-q*1.1,57.4,29.86),(wingx+q*1.6,57.4,29.86),(wingx+q*1.6,52.7,29.86)],0,.95,1.45)
# Two elegant radar-like decorative white domes and mast (non-operational art).
for x in [-5.5,5.5]:
 rod('Roof artwork','White shade',(x,52,31.65),(x,52,32.45),.55,16)
 ellipsoid('Roof ornaments','White',x,52,32.70,.95,.95,.88,24,12)
rod('Roof slender mast','Rail ivory',(0,56,31.65),(0,56,36.45),.16,10,.08)
rod('Roof slender mast','Rail ivory',(-1.8,56,34.7),(1.8,56,34.7),.07,8)
box('Roof colored markers','Signal red',-1.8,56,34.82,.19,.2,.22);box('Roof colored markers','Signal green',1.8,56,34.82,.19,.2,.22)
# Large open top leisure area, fine plank accents, central and aft pools.
thin_deck('Sun deck',22.75,-43.0,38.0,29.11,'Teak')
for y in range(-41,38,2):
 box('Sun deck board pattern','Teak dark',0,y,29.225,21.5,.035,.025)
for q in (-1,1):
 railing('Sun deck perimeter',[(q*10.95,-39,29.24),(q*11.23,-30,29.24),(q*11.23,28,29.24),(q*10.55,36,29.24)],0,1.02,1.9)
 # A subtle promenade jogging strip on each side.
 box('Jogging promenade accent','Sun aqua',q*9.95,-1,29.25,.35,71.2,.025)
 for y in range(-33,34,6):box('Jogging promenade accent','Rail ivory',q*9.95,y,29.28,.20,1.20,.022)
def pool_rect(x,y,w,d,z):
 box('Pool rim','Pool edge',x,y,z,w+.65,d+.65,.27)
 box('Pool water','Pool water',x,y,z+.15,w,d,.045)
 for xx in [-1,0,1]:
  box('Pool mosaic artwork','Pool blue',x+xx*w*.25,y,z+.18,.035,d*.78,.024)
 for yy in [-1,1]:
  for j in range(3):
   box('Pool steps art','White shade',x,y+yy*(d*.5-.30-j*.28),z+.20+j*.035,w*.32,.26,.07)
pool_rect(0,13,6.9,12.8,29.31)
# Smaller rounded aft recreation pool, surrounded by a contrasting deck collar.
rod('Aft pool rim','Pool edge',(0,-33.5,29.24),(0,-33.5,29.45),3.25,44)
rod('Aft pool water','Pool water',(0,-33.5,29.44),(0,-33.5,29.48),2.93,44)
ring('Aft pool trim','Pool blue',0,-33.5,29.5,2.48,.055,44)
for q in (-1,1):
 for y in [-25,-21,-3,1,5,9,13,17,21,25,30]:
  x=q*6.65
  box('Sun lounger frames','White',x,y,29.47,1.08,2.63,.37,angle=q*.04)
  box('Sun lounger cushions','Sun aqua' if y%2 else 'Sun coral',x,y,29.69,1.02,1.78,.10,angle=q*.04)
  # headrest stylized angled finish
  rod('Sun lounger trim','White',(x-.43,y+.82,29.56),(x-.43,y+1.23,30.10),.045,6)
  rod('Sun lounger trim','White',(x+.43,y+.82,29.56),(x+.43,y+1.23,30.10),.045,6)
  box('Sun lounger cushions','Sun aqua',x,y+1.02,29.94,1.00,.56,.16)
 for y in [-28,-15,2,14,26]:
  x=q*8.6
  rod('Sun parasol frames','Metal trim',(x,y,29.28),(x,y,31.52),.055,8)
  ellipsoid('Sun parasols','Sun canvas' if y!=14 else 'Sun coral',x,y,31.42,1.42,1.42,.42,20,8,True)
  rod('Sun parasol tip','White',(x,y,31.83),(x,y,31.96),.075,8)
# Small stylized outdoor cafe and garden furniture around forward pool.
for q in (-1,1):
 for y in [-6,32]:
  x=q*3.9
  rod('Cafe tables','Sun canvas',(x,y,29.26),(x,y,30.03),.12,10)
  rod('Cafe tables','White',(x,y,30.02),(x,y,30.14),.58,18)
  for angle in [0,pi/2,pi,pi*1.5]:
   xx=x+.90*cos(angle);yy=y+.90*sin(angle)
   box('Cafe chairs','Sun aqua',xx,yy,29.56,.53,.55,.60,angle)
 for y in [-38,35]:
  box('Sun deck planters','Planter',q*9.4,y,29.60,1.20,1.55,.65)
  for j in range(3):
   ellipsoid('Sun deck planters','Palm green',q*9.4,y+(.4*j-.4),30.04,.38,.43,.52,12,8)
# Sculptural split smokestack exterior as an original cruise-line motif.
tapered_body('Funnel pedestal','White',12.4,11.8,-22,-9,29.30,30.6,2)
def sculpt_stack(q):
 # lean toward the aft without an operational design: simply a sculpted shape
 group='Decorative funnel fin '+str(q)
 rows=[(30.45,4.6,5.6,-14.9),(31.8,4.5,5.3,-15.2),(34.1,4.0,4.8,-16.0),(35.8,3.25,4.03,-17.2),(36.6,2.8,3.56,-17.7)]
 verts=[];n=24
 for z,w,d,y in rows:
  for i in range(n):
   a=2*pi*i/n;verts.append((q*3.15+w*.5*cos(a),y+d*.5*sin(a),z))
 faces=[]
 for j in range(len(rows)-1):
  for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 geom(group,'Funnel teal',verts,faces,True)
 top=rows[-1];rod(group,'Funnel dark',(q*3.15,top[3],top[0]-.05),(q*3.15,top[3],top[0]+.34),1.30,24)
 box(group,'Funnel white',q*3.15,-16.0,34.1,4.16,.36,.30)
sculpt_stack(-1);sculpt_stack(1)
# Bronzed observation platform and aft glass sky lounge.
tapered_body('Aft sky lobby','White',14.4,13.8,-42,-38,29.3,31.2,2.4)
thin_deck('Aft sky lobby roof',15.2,-42.5,-37.5,31.35,'White shade')
for x in range(-5,6,2):box('Sky lobby glazing','Glass navy',x,-42.02,30.25,1.57,.08,1.27)
for q in (-1,1):
 for y in range(-41,-38,2):box('Sky lobby side glazing','Glass blue',q*7.12,y,30.25,.08,1.52,1.27)
# Stern public terrace with outward steps and curved deck accents.
for z,w,y0,y1 in [(12.0,22.7,-79,-67),(14.6,20.8,-73,-65),(17.1,19.0,-68,-60)]:
 thin_deck('Stern promenade',w,y0,y1,z,'Teak')
 pts=[(x,y,z+.13) for x,y in outline(w,y0,y1,3.0)]
 railing('Stern curved railing',pts,0,.9,2.2,True)
 for q in (-1,1):
  for x in [q*3.6,q*6.9]:
   box('Stern seating','White shade',x,(y0+y1)/2,z+.43,2.05,.78,.50)
   box('Stern seating','Sun coral',x,(y0+y1)/2,z+.73,2.00,.72,.11)
# Bow foredeck artwork and rounded leisure viewing area.
tapered_body('Bow viewing terrace','White shade',15.2,14.8,63,75,12.4,13.3,4)
thin_deck('Bow viewing deck',15.4,63,76,13.37,'Teak')
railing('Bow viewing rail',[(x,y,13.49) for x,y in outline(15.4,63,76,4)],0,.95,2.0,True)
for q in (-1,1):
 for y in [78,81,84]:
  x=q*(5.5 if y<82 else 3.0)
  rod('Decorative foredeck fixtures','Metal trim',(x,y,13.15),(x,y,13.95),.34,12)
  rod('Decorative foredeck fixtures','White shade',(x,y,13.95),(x,y,14.12),.45,14)
 # static stylized anchor icon (not a working mechanism).
 x=q*10.22;y=72.2;z=8.7
 rod('Anchor symbol','Graphic dark',(x,y,z+1.3),(x,y,z-.9),.15,8)
 rod('Anchor symbol','Graphic dark',(x,y-.65,z+.9),(x,y+.65,z+.9),.14,8)
 polyline('Anchor symbol','Graphic dark',[(x,y-.92,z-.2),(x,y-.76,z-.95),(x,y,z-1.23),(x,y+.76,z-.95),(x,y+.92,z-.2)],.13,8)
# Decorative forward marker mast with subtle red/green ornaments.
rod('Bow mast artwork','Rail ivory',(0,81.3,13.4),(0,81.3,19.7),.11,8,.065)
rod('Bow mast artwork','Rail ivory',(-1.05,81.3,18.2),(1.05,81.3,18.2),.055,8)
# Efficient semantic material batching. Weld contiguous hull faces for smooth silhouette.
for (group,m),(verts,faces,smooth) in batches.items():
 mesh=bpy.data.meshes.new(group+' · '+m);mesh.from_pydata(verts,[],faces);mesh.update();mesh.validate(verbose=False)
 o=bpy.data.objects.new(group+' · '+m,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(mats[m])
 if len(mesh.polygons)==len(smooth):
  for poly,sm in zip(mesh.polygons,smooth):poly.use_smooth=sm
 if group in ('Hull','Deck'):
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);bm.to_mesh(mesh);bm.free();mesh.update()
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'solstice-voyager.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False)
