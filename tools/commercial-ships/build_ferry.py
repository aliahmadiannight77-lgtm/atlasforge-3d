import bpy, math, os, json, hashlib, struct
from mathutils import Vector, Matrix
from math import sin, cos, pi
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials): bpy.data.materials.remove(m)
# Original fictional civilian vehicle/passenger ferry exterior; no working systems.
P={
 'Navy hull':((.035,.105,.185),.35,.33),'Deep keel':((.12,.19,.22),.29,.47),'Waterline red':((.46,.115,.09),.15,.47),'Aqua trim':((.02,.55,.53),.42,.35),
 'Ivory exterior':((.90,.92,.88),.12,.38),'Cool wall':((.65,.72,.73),.22,.43),'Charcoal deck':((.18,.24,.265),.04,.83),'Deck grey':((.42,.48,.49),.04,.77),'Light deck':((.58,.64,.65),.03,.72),
 'Window glass':((.035,.15,.225),.38,.14),'Glass highlight':((.24,.49,.58),.23,.20),'Dark openings':((.045,.074,.085),.10,.87),'Frame aluminum':((.53,.64,.68),.65,.28),
 'White rail':((.85,.88,.84),.5,.31),'Signal orange':((.96,.24,.075),.10,.43),'Seat teak':((.52,.30,.15),.03,.68),'Rubber black':((.028,.032,.035),.02,.87),
 'Warm yellow':((.94,.72,.15),.08,.53),'Porcelain white':((.95,.95,.91),.1,.33),'Vehicle blue':((.10,.26,.48),.20,.37),'Vehicle red':((.62,.12,.12),.24,.38),'Vehicle sage':((.29,.45,.36),.17,.42),'Vehicle silver':((.66,.70,.74),.37,.35),
 'Exhaust cap':((.07,.105,.12),.40,.42),'Bronze metal':((.40,.32,.19),.60,.40),'Sea green':((.12,.38,.31),.08,.57),'Door panel':((.30,.41,.44),.18,.44),'Life ring white':((.97,.93,.79),.10,.48),
}
materials={}
for name,(col,met,rough) in P.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*col,1);n.inputs['Metallic'].default_value=met;n.inputs['Roughness'].default_value=rough;materials[name]=m
B={};
def append(name,vs,fs,smooth=False):
 key=(name,smooth);b=B.setdefault(key,[[],[]]);n=len(b[0]);b[0].extend(vs);b[1].extend(tuple(n+int(i) for i in f) for f in fs)
def box(x,y,z,w,l,h,m,yaw=0):
 if min(w,l,h)<=0:return
 c,s=cos(yaw),sin(yaw);vs=[]
 for zz in [-h/2,h/2]:
  for xx,yy in [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]:vs.append((x+c*xx-s*yy,y+s*xx+c*yy,z+zz))
 append(m,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def polygon_prism(poly,z0,z1,m):
 n=len(poly);vs=[(x,y,z) for z in [z0,z1] for x,y in poly];fs=[tuple(reversed(range(n))),tuple(i+n for i in range(n))];fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];append(m,vs,fs)
def roundpoly(cx,cy,w,l,r,steps=4):
 r=min(r,w*.48,l*.48);pts=[]
 for x,y,start in [(cx+w/2-r,cy+l/2-r,0),(cx-w/2+r,cy+l/2-r,pi/2),(cx-w/2+r,cy-l/2+r,pi),(cx+w/2-r,cy-l/2+r,3*pi/2)]:
  for i in range(steps+1):a=start+i*pi/2/steps;pts.append((x+r*cos(a),y+r*sin(a)))
 return pts
def roundbox(x,y,z,w,l,h,r,m):polygon_prism(roundpoly(x,y,w,l,r),z-h/2,z+h/2,m)
def tapered(x,y,z0,z1,w0,l0,w1,l1,r,m):
 pts0=roundpoly(x,y,w0,l0,r);pts1=roundpoly(x,y,w1,l1,r);n=len(pts0);vs=[(a,b,z0) for a,b in pts0]+[(a,b,z1) for a,b in pts1];fs=[tuple(reversed(range(n))),tuple(i+n for i in range(n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];append(m,vs,fs)
def tube(a,b,r,m,n=10):
 a,b=Vector(a),Vector(b);d=b-a
 if d.length<1e-6:return
 d.normalize();v=d.cross(Vector((0,0,1))) if abs(d.z)<.99 else d.cross(Vector((1,0,0)));v.normalize();u=d.cross(v).normalized();vs=[]
 for q in [a,b]:
  for i in range(n):t=2*pi*i/n;vtx=q+r*(v*cos(t)+u*sin(t));vs.append(tuple(vtx))
 fs=[tuple(reversed(range(n))),tuple(i+n for i in range(n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];append(m,vs,fs,True)
def ellipsoid(x,y,z,rx,ry,rz,m,seg=16,ring=8):
 vs=[]
 for j in range(ring+1):p=pi*j/ring;rr=sin(p)
 for j in range(1,ring):
  p=pi*j/ring
  for i in range(seg):t=2*pi*i/seg;vs.append((x+rx*sin(p)*cos(t),y+ry*sin(p)*sin(t),z+rz*cos(p)))
 top=len(vs);vs.append((x,y,z+rz));bot=len(vs);vs.append((x,y,z-rz));fs=[]
 for i in range(seg):fs.append((top,i,(i+1)%seg));fs.append((bot,(ring-2)*seg+(i+1)%seg,(ring-2)*seg+i))
 for j in range(ring-2):
  for i in range(seg):a=j*seg+i;b=j*seg+(i+1)%seg;fs.append((a,a+seg,b+seg,b))
 append(m,vs,fs,True)
def ring(x,y,z,r,th,m,plane='XZ',n=20,k=8):
 vs=[]
 for i in range(n):a=2*pi*i/n
 # plane YZ for lifebuoys on hull / x-facing signs, XY fallback
 for i in range(n):
  a=2*pi*i/n
  for j in range(k):b=2*pi*j/k;u=(r+th*cos(b))*cos(a);v=(r+th*cos(b))*sin(a);ww=th*sin(b);vs.append((x+ww,y+u,z+v) if plane=='YZ' else (x+u,y+ww,z+v))
 fs=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)];append(m,vs,fs,True)
def path_rail(points,z0,height=1.03,spacing=2.7):
 for i in range(len(points)-1):
  x,y=points[i];xx,yy=points[i+1];d=math.hypot(xx-x,yy-y);n=max(1,math.ceil(d/spacing));
  for j in range(n):f=j/n;px=x+(xx-x)*f;py=y+(yy-y)*f;tube((px,py,z0),(px,py,z0+height),.035,'White rail',8)
  for tz in [.34,.68,1.0]:tube((x,y,z0+height*tz),(xx,yy,z0+height*tz),.028,'White rail',8)
 x,y=points[-1];tube((x,y,z0),(x,y,z0+height),.035,'White rail',8)
def polyline(points,r,m):
 for a,b in zip(points,points[1:]):tube(a,b,r,m,8)
# Loft hull: hand-shaped ferry silhouette. Bow points +Y (glTF -Z).
sections=[(-46.5,7.8,2.65),(-45.8,8.7,2.61),(-43,9.35,2.58),(-37,9.9,2.55),(-28,10.25,2.55),(-16,10.38,2.55),(-3,10.42,2.55),(11,10.35,2.55),(23,10.05,2.6),(33,9.55,2.70),(40,8.2,2.85),(45,5.8,3.02),(48,3.5,3.22),(49.4,1.5,3.40),(49.85,.16,3.48)]
# Interpolate rings to avoid faceted long panels; slight rounding at chine.
S=[]
for k in range(len(sections)-1):
 a,b=sections[k:k+2];steps=max(1,math.ceil((b[0]-a[0])/2.2))
 for j in range(steps):f=j/steps;S.append(tuple(a[i]+(b[i]-a[i])*f for i in range(3)))
S.append(sections[-1]);profile=[(-1,1),(-.99,.89),(-.99,.67),(-.96,.48),(-.86,.27),(-.64,.10),(-.32,.025),(0,0),(.32,.025),(.64,.10),(.86,.27),(.96,.48),(.99,.67),(.99,.89),(1,1)]
L=[]
for y,w,top in S:
 bottom=-3.2+(.72 if y<-42 else 0)+max(0,y-34)*.102
 for f,zf in profile:L.append((f*w,y,bottom+(top-bottom)*zf))
n=len(profile)
for j in range(len(S)-1):
 for k in range(n-1):
  ids=[j*n+k,(j+1)*n+k,(j+1)*n+k+1,j*n+k+1];v=[L[i] for i in ids];zf=(profile[k][1]+profile[k+1][1])*.5;m='Aqua trim' if zf>.91 else 'Navy hull' if zf>.60 else 'Waterline red' if zf>.37 else 'Deep keel';append(m,v,[(0,1,2,3)],True)
# End closures and deck surface.
for y,w,top in [S[0],S[-1]]:
 idx=0 if y==S[0][0] else (len(S)-1)*n;vs=L[idx:idx+n];append('Navy hull',vs,[tuple(reversed(range(n))) if idx==0 else tuple(range(n))])
for j in range(len(S)-1):
 a,b=S[j:j+2];vs=[(-a[1],a[0],a[2]),(a[1],a[0],a[2]),(b[1],b[0],b[2]),(-b[1],b[0],b[2])];append('Deck grey',vs,[(0,1,2,3)])
# Forward and aft viewing weather decks / passenger access. Vehicle deck is purely decorative.
roundbox(0,-2,2.69,18.7,73,.20,.65,'Charcoal deck')
roundbox(0,-2,6.12,19.2,73,.34,.75,'Ivory exterior')
# side gallery of vehicle deck openings, framed as broad rectangular windows
for q in [-1,1]:
 x=q*9.22
 box(x,-2,3.12,.26,68,.92,'Ivory exterior');box(x,-2,5.82,.26,68,.40,'Aqua trim')
 for j in range(11):
  yy=-33+j*6.1
  box(x,yy,4.50,.42,.32,2.35,'Ivory exterior');box(x-q*.03,yy,4.45,.10,.15,2.32,'Frame aluminum')
  if j%3==0:polyline([(x-q*.10,yy-.2,3.56),(x-q*.10,yy+1.1,5.68)],.045,'Frame aluminum')
 box(x,-36,4.50,.32,.55,2.7,'Ivory exterior');box(x,32,4.5,.32,.55,2.7,'Ivory exterior')
 # High contrast interior strips visible through openings
 box(q*4.6,-2,4.6,.20,68,2.35,'Dark openings')
 # prominent hull strake and white side ribs
 for yy in [-37,-29,-18,-6,5,17,28,36]:
  box(q*9.65,yy,2.15,.17,1.45,.36,'Rubber black')
# Static loading-door artwork on stern + forward partial enclosure
roundbox(0,-39.7,4.11,17.8,1.40,2.55,.3,'Ivory exterior');box(0,-40.46,4.0,13.2,.14,2.10,'Door panel')
for xx in [-5.9,-3.9,-1.95,0,1.95,3.9,5.9]:box(xx,-40.54,4.0,.055,.07,2.0,'Frame aluminum')
box(0,-40.59,3.05,13.6,.10,.16,'Warm yellow')
for xx in [-7.2,7.2]:box(xx,-40.59,4.65,.70,.14,.38,'Signal orange')
roundbox(0,34.6,4.62,16.8,5.7,3.48,.8,'Ivory exterior')
for q in [-1,1]:
 for yy in [32.8,35,37.2]:box(q*8.46,yy,4.68,.08,1.70,.58,'Window glass')
# Static vehicle deck parking details; vehicles are visual only.
for q in [-1,1]:
 for j in range(8):
  yy=-30+j*8.0;box(q*7.1,yy,2.807,3.4,.07,.013,'Warm yellow')
  box(q*5.6,yy+3.9,2.806,.055,7.8,.011,'Porcelain white')
colors=['Vehicle blue','Vehicle red','Vehicle sage','Vehicle silver','Porcelain white','Signal orange']
def car(x,y,van=False,k=0):
 col=colors[k%len(colors)];w=2.0 if van else 1.85;l=4.65 if van else 4.1
 roundbox(x,y,3.17,w,l,.72,.24,col);tapered(x,y-.18,3.47,4.15 if van else 3.98,w*.84,l*.59,w*.76,l*.46,.16,'Window glass')
 roundbox(x,y-.18,4.17 if van else 4.0,w*.78,l*.48,.085,.15,col)
 for q in [-1,1]:
  for yy in [-l*.31,l*.31]:
   tube((x+q*(w*.46),y+yy,3.06),(x+q*(w*.52+.055),y+yy,3.06),.29,'Rubber black',12);tube((x+q*(w*.53+.05),y+yy,3.06),(x+q*(w*.56+.05),y+yy,3.06),.16,'Frame aluminum',10)
  box(x+q*.55,y+l/2,3.28,.37,.07,.16,'Porcelain white');box(x+q*.55,y-l/2,3.28,.33,.07,.15,'Signal orange')
  box(x+q*w*.42,y-.1,3.75,.045,.10,.46,col)
for q in [-1,1]:
 for j,yy in enumerate([-28,-19,-10,-1,8,17,26]):car(q*(7.18 if j%3 else 7.3),yy+(1.8 if q==-1 else 0),van=(j+int(q>0))%4==0,k=j+(0 if q>0 else 2))
# Passenger superstructure: two bright tiers with recessed glazed facade.
roundbox(0,-2,6.32,18.45,70.4,.30,.80,'Deck grey')
roundbox(0,-2,7.85,16.5,60.5,2.8,.75,'Ivory exterior')
roundbox(0,-2,9.40,18.25,63.4,.32,.7,'Aqua trim')
roundbox(0,-2,9.61,18.45,63.8,.18,.75,'Light deck')
for side in [-1,1]:
 x=side*8.28
 box(x,-2,8.15,.08,57.0,1.48,'Frame aluminum')
 for i in range(23):
  yy=-29.35+i*2.47
  box(x+side*.056,yy,8.13,.07,2.13,1.26,'Window glass')
  box(x+side*.097,yy+.88,8.13,.025,.064,1.20,'Glass highlight')
  if i%6==0:box(x+side*.105,yy,8.66,.04,1.95,.054,'Glass highlight')
  box(x+side*.05,yy-1.12,8.14,.14,.085,1.48,'Ivory exterior')
 # fascia with accent line and doors on ends
 box(x+side*.04,-2,7.08,.08,59.0,.18,'Aqua trim')
 for yy in [-31.0,27.9]:
  box(x+side*.05,yy,7.75,.12,.92,1.92,'Door panel');box(x+side*.14,yy,8.04,.035,.70,.83,'Window glass');box(x+side*.15,yy+.22,7.5,.04,.11,.07,'Frame aluminum')
 for yy in [-25,-16,-7,2,11,20]:box(x+side*.12,yy,7.36,.065,.55,.13,'Cool wall')
# forward and aft passenger wall windows
for yy,sign in [(28.25,1),(-32.25,-1)]:
 for xx in [-6.3,-4.2,-2.1,0,2.1,4.2,6.3]:
  box(xx,yy+sign*.03,8.07,1.89,.095,1.31,'Window glass');box(xx+.72,yy+sign*.089,8.13,.060,.03,1.12,'Glass highlight')
# upper lounge, shorter tier
roundbox(0,6.8,10.92,13.6,44,2.42,.75,'Ivory exterior')
roundbox(0,6.8,12.25,14.4,45.0,.26,.8,'Aqua trim');roundbox(0,6.8,12.43,14.5,45.25,.14,.85,'Light deck')
for side in [-1,1]:
 for j in range(19):
  yy=-13.2+j*2.24
  box(side*6.825,yy,11.05,.065,1.91,1.23,'Window glass')
  box(side*6.871,yy+.77,11.10,.028,.065,1.1,'Glass highlight')
 for yy in [-15.0,28.1]:box(side*6.88,yy,10.61,.085,1.00,1.83,'Door panel')
# Forward bridge block with rounded/stepped panoramic front.
polygon_prism([(-7.65,23.8),(7.65,23.8),(7.65,33.5),(5.5,38.0),(-5.5,38.0),(-7.65,33.5)],12.43,15.15,'Ivory exterior')
# wraparound front and side bridge windows, individual glass panels on angular faces.
def panel_on_line(a,b,z,h,m,depth=.07):
 dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);ang=math.atan2(dy,dx);box((a[0]+b[0])/2,(a[1]+b[1])/2,z,l,depth,h,m,ang)
def window_band(a,b,count,z=14.04):
 dx,dy=b[0]-a[0],b[1]-a[1];
 for i in range(count):
  s=i/count+.04/count;t=(i+1)/count-.04/count;aa=(a[0]+dx*s,a[1]+dy*s);bb=(a[0]+dx*t,a[1]+dy*t);panel_on_line(aa,bb,z,1.48,'Window glass',.10);hh=(aa[0]+(bb[0]-aa[0])*.87,aa[1]+(bb[1]-aa[1])*.87);panel_on_line(hh,bb,z,1.38,'Glass highlight',.112)
for a,b,c in [((-5.49,38.065),(5.49,38.065),8),((5.55,38.015),(7.715,33.5),3),((-7.715,33.5),(-5.55,38.015),3),((7.715,33.5),(7.715,24.0),6),((-7.715,24.0),(-7.715,33.5),6)]:window_band(a,b,c)
polygon_prism([(-8.0,23.3),(8.0,23.3),(8.0,33.7),(5.8,38.5),(-5.8,38.5),(-8.0,33.7)],15.15,15.47,'Aqua trim')
roundbox(0,29.5,15.58,12.8,12.4,.22,1.25,'Ivory exterior')
# deck pedestrian rails and exposed promenade
for q in [-1,1]:
 path_rail([(q*9.2,-36.5),(q*9.6,-31),(q*9.6,30),(q*8.8,34.8)],6.39)
 path_rail([(q*9.0,-33.0),(q*9.1,-26),(q*9.1,25),(q*8.7,30.4)],9.70)
 path_rail([(q*8.0,24.0),(q*8.05,33.5),(q*5.65,38.5)],15.48,.77)
 path_rail([(q*7.1,-15.5),(q*7.1,19)],12.49,.90)
 path_rail([(q*7.4,-46.2),(q*8.6,-43),(q*9.0,-38.5)],2.73,.98)
path_rail([(-7.4,-46.2),(0,-46.45),(7.4,-46.2)],2.75,.98)
path_rail([(-9.15,-33),(0,-33.6),(9.15,-33)],9.70,1.0)
path_rail([(-7.0,-15.6),(0,-15.6),(7.0,-15.6)],12.49,.90)
path_rail([(-8.55,34.8),(-7,40.2),(-4.8,45),(-1.6,48.4),(0,49.2),(1.6,48.4),(4.8,45),(7,40.2),(8.55,34.8)],3.38,.94)
# Deck seating and small picnic/tables, at aft outdoor passenger lounge
for q in [-1,1]:
 for yy in [-28.0,-23.9,-19.8]:
  xx=q*5.0;box(xx,yy,10.19,2.5,.60,.13,'Seat teak');box(xx,yy-.25,10.52,2.5,.10,.54,'Seat teak')
  for u in [-1,1]:box(xx+u*.95,yy,9.96,.12,.47,.56,'Frame aluminum')
  xx=q*2.45;tube((xx,yy,9.72),(xx,yy,10.39),.07,'Frame aluminum',10);tube((xx,yy,10.38),(xx,yy,10.52),.55,'Seat teak',18)
  for s in [-1,1]:box(xx+s*.8,yy,10.10,.45,.48,.12,'Seat teak');for_y=0
 for yy in [-30,-16.7]:
  roundbox(q*7.6,yy,10.05,.64,1.28,.65,.12,'Cool wall');ellipsoid(q*7.6,yy,10.48,.4,.58,.42,'Sea green',10,6)
# small decorative ventilation hoods and funnel, civilian maritime silhouette.
for xx in [-2.35,2.35]:
 roundbox(xx,-5.0,13.92,3.55,4.6,2.82,.65,'Ivory exterior');roundbox(xx,-5,15.04,3.6,4.65,.75,.7,'Aqua trim');roundbox(xx,-5,15.53,3.75,4.7,.28,.7,'Exhaust cap')
 for y in [-5.9,-4.3]:tube((xx,y,15.5),(xx,y,15.75),.50,'Exhaust cap',14)
for xx,yy in [(-3.3,4.8),(3.3,4.8),(-3.3,11),(3.3,11),(-1.8,-11.3),(1.8,-11.3)]:
 roundbox(xx,yy,12.92,1.9,1.6,.9,.18,'Cool wall');box(xx,yy-.82,13.00,1.45,.055,.52,'Dark openings')
 for i in range(7):box(xx-.65+i*.21,yy-.866,13.00,.044,.028,.53,'Frame aluminum')
# bright ornamental lifeboat-like static shell shapes, two on side decks.
for q in [-1,1]:
 for yy in [-10.6,6.5]:
  x=q*8.0;z=10.58;ellipsoid(x,yy,z,1.0,3.10,.77,'Signal orange',20,12);ellipsoid(x,yy,z+.32,.86,2.81,.46,'Porcelain white',18,9)
  for i in [-1,0,1]:box(x-q*.80,yy+i*.75,z+.20,.045,.58,.21,'Window glass')
  for yoff in [-1.85,1.85]:
   tube((x-q*.65,yy+yoff,9.72),(x-q*.65,yy+yoff,11.43),.067,'White rail');tube((x-q*.65,yy+yoff,11.43),(x+q*.80,yy+yoff,11.43),.067,'White rail');tube((x+q*.80,yy+yoff,11.43),(x+q*.80,yy+yoff,10.90),.033,'Frame aluminum')
# Rim-mounted decorative life rings, exterior fenders and storage containers.
for q in [-1,1]:
 for yy in [-27,-18,0,18,27]:
  x=q*9.18;ring(x,yy,10.40,.31,.082,'Signal orange','YZ');
  for a in [0,pi/2,pi,3*pi/2]:box(x,yy+.31*cos(a),10.40+.31*sin(a),.055,.09,.10,'Life ring white')
 for yy in [-22,-2,22]:
  roundbox(q*8.37,yy,6.65,.55,1.12,.50,.12,'Porcelain white');box(q*8.39,yy,6.91,.48,.98,.08,'Frame aluminum')
# foredeck static mooring bollards, hatches; passenger safety railings.
for q in [-1,1]:
 for yy in [-43.4,41.1,44.0]:
  x=q*(7.4 if yy<0 else 5.6 if yy<43 else 3.8);z=2.66 if yy<0 else (2.95 if yy<43 else 3.12)
  tube((x,yy,z),(x,yy,z+.12),.32,'Deck grey',12);tube((x,yy,z+.12),(x,yy,z+.67),.19,'Navy hull',12);tube((x,yy,z+.64),(x,yy,z+.78),.29,'Navy hull',12)
for yy in [39.4,43.0]:roundbox(0,yy,3.15,2.8,1.62,.26,.20,'Door panel')
# Mast and decorative radio domes (civilian surface details, no functionality).
tube((0,30.6,15.69),(0,30.6,19.02),.115,'Frame aluminum',12);tube((-2.1,30.6,17.75),(2.1,30.6,17.75),.075,'White rail',10)
for x in [-1.75,1.75]:tube((x,30.6,17.73),(x,30.6,18.35),.043,'Frame aluminum',8);ellipsoid(x,30.6,18.36,.13,.13,.12,'Porcelain white',10,6)
roundbox(0,30.6,19.08,2.6,.35,.16,.10,'Porcelain white')
for xx in [-3.4,3.4]:
 tube((xx,27.4,15.70),(xx,27.4,16.27),.16,'Frame aluminum');ellipsoid(xx,27.4,16.50,.53,.53,.55,'Porcelain white',20,10)
for xx,yy in [(-5.4,29.0),(5.4,29.0),(-4.8,35),(4.8,35)]:box(xx,yy,15.69,.46,.48,.28,'Cool wall')
# paired navigation-like colored ornaments on outer promenade; non-functional.
for q in [-1,1]:box(q*8.55,33.0,12.80,.40,.35,.35,'Signal orange' if q==1 else 'Sea green')
# deck lane and access surface details in the broad car deck.
for yy in [-31,-25,-19,-13,-7,-1,5,11,17,23,29]:box(0,yy,2.803,.14,2.4,.012,'Warm yellow')
# Handhold ornament bars on deck, carefully scaled.
for q in [-1,1]:
 for yy in [-35.6,31.2]:
  xx=q*7.8;box(xx,yy,6.55,.82,.9,.31,'Cool wall');tube((xx-.44,yy-.39,6.42),(xx-.44,yy+.39,6.42),.045,'Frame aluminum')
# Make meshes grouped by material and appropriate normal style. Every material is an original palette.
for (m,sm),(verts,faces) in B.items():
 if not verts:continue
 mesh=bpy.data.meshes.new(m+' geometry');mesh.from_pydata(verts,[],faces);mesh.update();obj=bpy.data.objects.new(m+(' curved' if sm else ' details'),mesh);bpy.context.collection.objects.link(obj);obj.data.materials.append(materials[m]);
 if sm:
  for p in mesh.polygons:p.use_smooth=True
# Convert ornamental wordmarks to geometry; keep embedded glyph outlines in the GLB.
def label(text,loc,size,side=1,mat='Navy hull'):
 curve=bpy.data.curves.new('Original wordmark','FONT');curve.body=text;curve.align_x='CENTER';curve.align_y='CENTER';curve.size=size;curve.extrude=.005;curve.resolution_u=4
 o=bpy.data.objects.new(text,curve);bpy.context.collection.objects.link(o);o.location=loc
 # local X -> ship length; local Y -> up; local Z -> outboard
 o.rotation_euler=Matrix(((0,0,side),(side,0,0),(0,1,0))).to_euler();o.data.materials.append(materials[mat]);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
for side in [-1,1]:
 label('HARBOR LINK',(side*8.40,-2,9.05),.46,side,'Navy hull');label('PASSENGER  •  VEHICLE',(side*9.41,-2,5.90),.26,side,'Porcelain white')
# Correct outward normals for closed objects. Merge duplicate vertices in the loft
# surface batches only so longitudinal bands read continuously.
import bmesh
for obj in list(bpy.context.scene.objects):
 if obj.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.00003);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(obj.data);bm.free()
# Embed complete art source. Export standard glTF upright with +Y bow -> -Z.
scene=bpy.context.scene;scene['asset']='Harbor Link · Passenger and Vehicle Ferry';scene['purpose']='Fictional civilian exterior for games and art; static nonfunctional props';scene['author']='AtlasForge original procedural art'
# Save and export; no cameras, lights, external textures or animation required.
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'harbor-link.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'harbor-link.glb'),export_format='GLB',export_yup=True,export_animations=False,export_apply=True,export_normals=True,export_materials='EXPORT',export_cameras=False,export_lights=False)
# GLB validation (header and accessor counts, actual scene-space bounds)
f=os.path.join(OUT,'harbor-link.glb');data=open(f,'rb').read();magic,ver,total=struct.unpack_from('<4sII',data);assert (magic,ver,total)==(b'glTF',2,len(data));n,typ=struct.unpack_from('<II',data,12);assert typ==0x4e4f534a;g=json.loads(data[20:20+n]);triangles=0;vertices=0;primitives=0
for mesh in g['meshes']:
 for prim in mesh['primitives']:
  assert prim.get('mode',4)==4;vertices+=g['accessors'][prim['attributes']['POSITION']]['count'];triangles+=g['accessors'][prim['indices']]['count']//3;primitives+=1
verts=[]
for o in bpy.context.scene.objects:
 if o.type=='MESH':verts.extend(o.matrix_world@v.co for v in o.data.vertices)
bounds=[[min(v[i] for v in verts) for i in range(3)],[max(v[i] for v in verts) for i in range(3)]]
stats={'name':'Harbor Link · Passenger and Vehicle Ferry','file':'harbor-link.glb','bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'triangles':triangles,'vertices':vertices,'materials':len(g.get('materials',[])),'mesh_primitives':primitives,'bbox_blender':bounds,'bbox_gltf':[[bounds[0][0],bounds[0][2],-bounds[1][1]],[bounds[1][0],bounds[1][2],-bounds[0][1]]],'dimensions':[bounds[1][i]-bounds[0][i] for i in range(3)],'bow':'Blender +Y / glTF -Z'}
open(os.path.join(OUT,'harbor-link-stats.json'),'w').write(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2))
