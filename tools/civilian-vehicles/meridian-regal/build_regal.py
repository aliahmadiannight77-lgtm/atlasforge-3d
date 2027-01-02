"""Meridian Regal, original fictional luxury sedan static exterior. Blender 4.3.
Arbitrary game-art geometry; no copied branding, internal mechanics or real specifications.
"""
import bpy, bmesh, os, math
from mathutils import Vector
from collections import defaultdict
from math import pi,sin,cos,sqrt
OUT=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
M={}
def mat(n,c,r=.4,met=.05):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=met;M[n]=m
for n,c,r,me in [('Burgundy enamel',(.055,.061,.064),.31,.64),('Warm ivory enamel',(.47,.43,.34),.31,.72),('Chrome',(.65,.65,.66),.19,.92),('Satin chrome',(.48,.50,.52),.29,.86),('Dark glass',(.016,.028,.038),.23,.18),('Glass highlight',(.095,.22,.27),.28,.28),('Black trim',(.014,.019,.025),.36,.12),('Tire rubber',(.019,.020,.022),.85,.01),('Tread rubber',(.032,.033,.035),.8,.01),('Wheel recess',(.045,.046,.052),.51,.45),('Wheel silver',(.52,.57,.61),.25,.72),('Lamp lens',(.84,.96,1.0),.19,.10),('Lamp housing',(.036,.045,.055),.44,.38),('Tail ruby',(.61,.013,.03),.21,.21),('Tail inset',(.95,.07,.045),.31,.08),('Amber detail',(.86,.35,.035),.32,.12),('Plate ivory',(.84,.85,.81),.6,.05)]:mat(n,c,r,me)
# A genuine clear-coated metallic PBR finish, not a flat cartoon palette.
for n in ['Burgundy enamel','Warm ivory enamel']:
 pbr=M[n].node_tree.nodes.get('Principled BSDF');pbr.inputs['Coat Weight'].default_value=.36;pbr.inputs['Coat Roughness'].default_value=.22;pbr.inputs['IOR'].default_value=1.47
class Batch:
 def __init__(self):self.v=[];self.f=[]
 def add(self,v,f):k=len(self.v);self.v.extend(v);self.f.extend(tuple(k+i for i in q) for q in f)
B=defaultdict(Batch)
def add(n,v,f,s=False):B[(n,s)].add(v,f)
def box(n,c,size):
 x,y,z=c;a,b,d=(q*.5 for q in size);v=[(x+dx,y+dy,z+dz) for dz in [-d,d] for dx,dy in [(-a,-b),(a,-b),(a,b),(-a,b)]];add(n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def tube(n,a,b,r,sides=10,r2=None):
 a=Vector(a);b=Vector(b);d=b-a
 if d.length<1e-7:return
 d.normalize();e=d.cross(Vector((0,0,1)))
 if e.length<.02:e=d.cross(Vector((0,1,0)))
 e.normalize();q=d.cross(e);r2=r if r2 is None else r2;v=[tuple(p+(e*cos(2*pi*i/sides)+q*sin(2*pi*i/sides))*rr) for p,rr in [(a,r),(b,r2)] for i in range(sides)];f=[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]+[tuple(reversed(range(sides))),tuple(range(sides,2*sides))];add(n,v,f,True)
def line(n,pts,r=.009,ss=8):
 for a,b in zip(pts,pts[1:]):tube(n,a,b,r,ss)
def lerp_table(table,y):
 if y<=table[0][0]:return table[0][1:]
 if y>=table[-1][0]:return table[-1][1:]
 for i,(a,b) in enumerate(zip(table,table[1:])):
  if a[0]<=y<=b[0]:
   h=b[0]-a[0];t=(y-a[0])/h;vals=[]
   for k in range(1,len(a)):
    d=(b[k]-a[k])/h
    da=d if i==0 else (a[k]-table[i-1][k])/(a[0]-table[i-1][0]);db=d if i+2==len(table) else (table[i+2][k]-b[k])/(table[i+2][0]-b[0])
    # Monotonic cubic Hermite: smooth derivatives with no overshoot.
    m0=0 if da*d<=0 else 2*da*d/(da+d);m1=0 if db*d<=0 else 2*db*d/(db+d)
    vals.append((2*t**3-3*t*t+1)*a[k]+(t**3-2*t*t+t)*h*m0+(-2*t**3+3*t*t)*b[k]+(t**3-t*t)*h*m1)
   return tuple(vals)
# Body loft. Broad front wings and crisp long bonnet, softly rounded rear.
# Rows (art coordinates) give a silhouette only, not engineering data.
profile=[(-2.8,.80,.91),(-2.72,.91,.965),(-2.48,.981,.993),(-2.01,1.00,1.012),(-1.50,.999,1.025),(-.55,.985,1.023),(.55,.992,1.022),(1.15,1.006,1.025),(1.85,1.025,1.025),(2.40,1.015,1.02),(2.68,.96,1.017),(2.8,.835,1.005)]
WHEEL_Y=[-1.75,1.80];WHEEL_R=.42;WHEEL_Z=.43
# Smooth open wheel arches along lower side surface.
def arch(y):
 z=.255
 for c in WHEEL_Y:
  d=abs(y-c);r=.457
  if d<r:
   alpha=min(1,max(0,(r-d)/.06));alpha=alpha*alpha*(3-2*alpha)
   z=max(z,.255+alpha*(WHEEL_Z+sqrt(max(0,r*r-d*d))-.255))
 return z
N=152;ys=[-2.8+5.6*i/N for i in range(N+1)];bands=12
def cap_y(y,x,w):
 # Broad curving fascia gradually joins the longitudinal side/fender surfaces.
 q=min(1,abs(x)/max(.01,w));f=max(0,min(1,(abs(y)-2.38)/.42));return y-(1 if y>0 else -1)*.145*f*f*q**3.0
def side_x(w,t,y=0):
 wheel=max(0,1-min(abs(y-c) for c in WHEEL_Y)/.68)
 return w*(.885+.120*sin(pi*t*.95)-.005*t**3+.060*wheel*(1-t))
def hood_z(y,x,ex,top):
 q=x/ex;front=max(0,min(1,(y-.82)/.65))*max(0,min(1,(2.80-y)/.36));return top+.039*(1-q*q)+.043*front*(1-q*q)**2
# Continuous connected body strips share vertices, keeping curved reflections smooth.
for side in [-1,1]:
 for k0,k1,n in [(0,2,'Black trim'),(2,bands,'Burgundy enamel')]:
  vs=[];fs=[];stride=k1-k0+1
  for y in ys:
   w,top=lerp_table(profile,y);lo=arch(y)
   for k in range(k0,k1+1):
    t=k/bands;z=lo+(top-lo)*t;x=side*side_x(w,t,y);vs.append((x,cap_y(y,x,w),z))
  for i in range(N):
   for k in range(stride-1):u=i*stride+k;q=u+stride;fs.append((u,q,q+1,u+1) if side>0 else (u,u+1,q+1,q))
  add(n,vs,fs,True)
 pts=[]
 for y in ys:
  w,top=lerp_table(profile,y);lo=arch(y);t=8/bands;x=side*side_x(w,t,y);pts.append((x+side*.004,cap_y(y,x,w),lo+(top-lo)*t))
 line('Satin chrome',pts,.0028,6)
 for yc in WHEEL_Y:
  pts=[]
  for j in range(41):
   a=pi*j/40;y=yc+.455*cos(a);z=arch(y);w,top=lerp_table(profile,y);x=side*side_x(w,0,y);pts.append((x+side*.003,y,z))
  line('Burgundy enamel',pts,.012,8);line('Black trim',[(x+side*.006,y,z-.006) for x,y,z in pts],.004,6)
# Flowing bonnet crown arches upward toward the center while fenders stay round.
vs=[];fs=[];across=30
for y in ys:
 w,top=lerp_table(profile,y);ex=side_x(w,1,y)
 for j in range(across+1):
  x=(2*j/across-1)*ex;vs.append((x,cap_y(y,x,w),hood_z(y,x,ex,top)))
for i in range(N):
 for j in range(across):u=i*(across+1)+j;q=u+across+1;fs.append((u,u+1,q+1,q))
add('Warm ivory enamel',vs,fs,True)
box('Black trim',(0,0,.28),(1.55,4.9,.16))
# One seamless rounded front/rear cap with integrated low dark valance.
def fy(x,z,front):
 y=2.8 if front else -2.8;w,top=lerp_table(profile,y);return cap_y(y,x,w)-(1 if front else -1)*.024*max(0,1-(z-.235)/(top-.235))
def fascia(front):
 y=2.8 if front else -2.8;w,top=lerp_table(profile,y);nx=44;nz=18
 for k0,k1,n in [(0,3,'Black trim'),(3,14,'Burgundy enamel'),(14,nz,'Warm ivory enamel')]:
  v=[];f=[]
  for k in range(k0,k1+1):
   t=k/nz;z=.235+(top-.235)*t;ex=side_x(w,t,y)
   for j in range(nx+1):
    q=2*j/nx-1;x=q*ex;zz=z+.055*(1-q*q)*t**7;v.append((x,fy(x,z,front),zz))
  for k in range(k1-k0):
   for j in range(nx):u=k*(nx+1)+j;face=(u,u+1,u+nx+2,u+nx+1);f.append(face if not front else tuple(reversed(face)))
  add(n,v,f,True)
fascia(True);fascia(False)
def panel(n,x,z,w,h,front,offset=.004):
 a=w*.5;b=h*.5;r=min(.027,a*.16,b*.30);sg=1 if front else -1;vs=[];fs=[];nx=16;ny=5
 for i in range(nx+1):
  dx=-a+2*a*i/nx;corner=max(0,abs(dx)-(a-r));half=b-r+sqrt(max(0,r*r-corner*corner)) if corner>0 else b
  for j in range(ny+1):
   dz=-half+2*half*j/ny;vs.append((x+dx,fy(x+dx,z+dz,front)+sg*offset,z+dz))
 for i in range(nx):
  for j in range(ny):
   k=i*(ny+1)+j;q=k+ny+1;f=(k,q,q+1,k+1);fs.append(f if not front else tuple(reversed(f)))
 add(n,vs,fs,True)
# Tapered limousine cabin, swept rear/front glazing and a curved crowned roof.
# This side silhouette is intentionally sculptural rather than a box.
cab=[(-2.07,.68,1.032,.62,1.035),(-1.94,.75,1.035,.64,1.16),(-1.77,.79,1.039,.655,1.35),(-1.56,.81,1.043,.68,1.47),(-1.31,.82,1.043,.69,1.515),(-.78,.825,1.043,.695,1.53),(-.15,.825,1.044,.695,1.53),(.27,.817,1.043,.69,1.515),(.51,.80,1.041,.67,1.46),(.72,.78,1.037,.64,1.28),(1.00,.72,1.028,.63,1.047)]
C=104;cy=[-2.07+3.07*i/C for i in range(C+1)]
def cabin_side(y,t,side):
 w,z,u,q=lerp_table(cab,y);xx=w+(u-w)*t+.012*sin(pi*t);zz=z+(q-z)*t;return side*xx,y,zz
for side in [-1,1]:
 # connected curved window shell and body-color perimeter band
 for t0,t1,n in [(0,.13,'Burgundy enamel'),(.13,.87,'Dark glass'),(.87,1,'Warm ivory enamel')]:
  vs=[];fs=[];K=7
  for y in cy:
   for j in range(K+1):vs.append(cabin_side(y,t0+(t1-t0)*j/K,side))
  for i in range(C):
   for j in range(K):u=i*(K+1)+j;q=u+K+1;fs.append((u,q,q+1,u+1) if side>0 else (u,u+1,q+1,q))
  add(n,vs,fs,True)
 for t in [.13,.87]:line('Satin chrome',[(x+side*.003,y,z) for x,y,z in [cabin_side(y,t,side) for y in cy]],.005,8)
 # Lean tapered body-colored pillars with slender bright edge; side glass is divided into four doors.
 for yy,wid,slant in [(-1.63,.13,-.045),(-.54,.098,0),(.50,.12,.055)]:
  vs=[];fs=[];K=16
  for j in range(K+1):
   t=j/K
   for k in range(5):
    y=yy+slant*(t-.5)-wid/2+wid*k/4;x,y,z=cabin_side(y,t,side);vs.append((x+side*.004,y,z))
  for j in range(K):
   for k in range(4):u=j*5+k;fs.append((u,u+1,u+6,u+5) if side<0 else (u,u+5,u+6,u+1))
  add('Burgundy enamel',vs,fs,True)
  for q in [-1,1]:line('Satin chrome',[(x+side*.007,y,z) for x,y,z in [cabin_side(yy+slant*(t-.5)+q*wid*.42,t,side) for t in [j/20 for j in range(21)]]],.0035,7)
# Wraparound curved fore/aft glass and rounded crown; shared vertices in each sheet.
for y0,y1,n in [(-2.07,-1.50,'Dark glass'),(-1.50,.49,'Warm ivory enamel'),(.49,1.00,'Dark glass')]:
 vs=[];fs=[];K=max(20,int((y1-y0)*46));X=32
 for i in range(K+1):
  y=y0+(y1-y0)*i/K;w,z,u,q=lerp_table(cab,y)
  for j in range(X+1):
   t=2*j/X-1;vs.append((u*t,y,q+.047*(1-t*t)))
 for i in range(K):
  for j in range(X):u=i*(X+1)+j;q=u+X+1;fs.append((u,u+1,q+1,q))
 add(n,vs,fs,True)
# Realistic body-following door panel seams and small sculpted handles.
def sidepos(y,z,side,off=.004):
 w,top=lerp_table(profile,y);lo=arch(y);t=max(0,min(1,(z-lo)/max(.01,top-lo)));x=side*(side_x(w,t,y)+off);return x,cap_y(y,x,w),z
for side in [-1,1]:
 for left,right in [(-1.45,-.48),(-.48,.60)]:
  # a full flowing outline for each of four doors
  pts=[]
  for j in range(22):
   t=j/21;y=left+.035*(1-t);z=max(.38,arch(y)+.05)+(.945-max(.38,arch(y)+.05))*t;pts.append(sidepos(y,z,side,.006))
  for j in range(26):
   y=left+(right-left)*j/25;pts.append(sidepos(y,.945,side,.006))
  for j in range(22):
   t=1-j/21;y=right-.025*(1-t);z=max(.38,arch(y)+.05)+(.945-max(.38,arch(y)+.05))*t;pts.append(sidepos(y,z,side,.006))
  for j in range(26):
   y=right-.025+(left-right+.06)*j/25;pts.append(sidepos(y,max(.38,arch(y)+.05),side,.006))
  line('Black trim',pts,.0038,7)
 for yy in [-1.10,-.11]:
  pts=[sidepos(yy-.083+j*.166/18,.881+.005*sin(pi*j/18),side,.014) for j in range(19)];line('Chrome',pts,.011,10)
 # Fine chrome rocker and beltline continuity, no bulky bars.
 line('Chrome',[sidepos(y,.31,side,.008) for y in [-1.25+j*2.49/80 for j in range(81)]],.0065,8)
 line('Satin chrome',[sidepos(y,.96,side,.005) for y in [-2.43+j*4.90/106 for j in range(107)]],.0035,7)
# Subtle central hood sculpture and outer panel seams; trunk lid seam defines the rear deck.
for side in [-1,1]:
 pts=[]
 for j in range(68):
  y=1.03+j*1.62/67;w,top=lerp_table(profile,y);x=side*(.48+.075*sin(pi*j/67));ex=side_x(w,1,y);pts.append((x,cap_y(y,x,w),hood_z(y,x,ex,top)+.003))
 line('Satin chrome',pts,.0023,6)
 pts=[]
 for j in range(40):
  y=-2.65+j*.61/39;w,top=lerp_table(profile,y);x=side*.63;ex=side_x(w,1,y);pts.append((x,cap_y(y,x,w),hood_z(y,x,ex,top)+.003))
 line('Black trim',pts,.003,6)
# A very fine central crease catches light on the long flat bonnet, not a raised bar.
pts=[]
for j in range(68):
 y=1.07+j*1.61/67;w,top=lerp_table(profile,y);pts.append((0,y,hood_z(y,0,side_x(w,1,y),top)+.0025))
line('Satin chrome',pts,.0018,6)
# Rounded teardrop mirror housings with curved dark reflective backs.
def ellipsoid(n,c,sc,rows=12,cols=32):
 v=[];f=[];x,y,z=c;a,b,d=sc
 for i in range(rows+1):
  th=pi*i/rows
  for j in range(cols):
   q=2*pi*j/cols;v.append((x+a*sin(th)*cos(q),y+b*sin(th)*sin(q),z+d*cos(th)))
 for i in range(rows):
  for j in range(cols):f.append((i*cols+j,(i+1)*cols+j,(i+1)*cols+(j+1)%cols,i*cols+(j+1)%cols))
 add(n,v,f,True)
for side in [-1,1]:
 tube('Black trim',(side*.76,.59,1.073),(side*.97,.64,1.104),.027,12);ellipsoid('Burgundy enamel',(side*.995,.685,1.105),(.112,.119,.050),14,36)
 ellipsoid('Dark glass',(side*.995,.585,1.107),(.090,.020,.035),9,32);tube('Satin chrome',(side*1.10,.625,1.10),(side*1.105,.666,1.10),.005,6)
# Integrated curved, upright original grille with slim polished outline.
panel('Chrome',0,.675,.81,.612,True,.009);panel('Black trim',0,.675,.746,.554,True,.018)
for j in range(23):
 x=-.344+j*.688/22;z0=.414;z1=.936;line('Satin chrome',[(x,fy(x,z0,True)+.03,z0),(x,fy(x,z1,True)+.03,z1)],.0045,7)
# Modern flush rectangular lighting, subtle polished surrounds and dark inserts.
for side in [-1,1]:
 x=side*.61;panel('Chrome',x,.846,.36,.145,True,.010);panel('Lamp housing',x,.846,.336,.119,True,.017);panel('Dark glass',x,.846,.322,.106,True,.022)
 for dx in [-.078,.078]:panel('Lamp lens',x+dx,.849,.127,.057,True,.029)
 line('Lamp lens',[(x-.14+i*.28/12,fy(x-.14+i*.28/12,.883,True)+.027,.883) for i in range(13)],.0053,7)
 panel('Amber detail',x+side*.115,.812,.037,.014,True,.026)
 panel('Black trim',side*.54,.414,.28,.096,True,.013)
 for front in [True,False]:
  line('Chrome',[(side*(.39+i*.31/18),fy(side*(.39+i*.31/18),.347,front)+(1 if front else -1)*.015,.347) for i in range(19)],.010,8)
 # Rear lamp is a slender horizontal ruby band, not a separate rectangular block.
 x=side*.60;panel('Chrome',x,.850,.33,.095,False,.010);panel('Tail ruby',x,.850,.309,.076,False,.020)
 for j in range(2):panel('Tail inset',x,.835+j*.033,.275,.012,False,.031)
line('Chrome',[(-.65+i*1.30/40,fy(-.65+i*1.30/40,.793,False)-.014,.793) for i in range(41)],.006,8)
line('Tail ruby',[(-.42+i*.84/40,fy(-.42+i*.84/40,.821,False)-.019,.821) for i in range(41)],.006,8)
panel('Black trim',0,.507,.42,.14,False,.013);panel('Plate ivory',0,.507,.36,.112,False,.026)
# Visually detailed wheels. Rounded tire sidewalls, rim rings, multiple spokes and subtle tread.
def torus_x(n,c,major,minor,segments=88,minorseg=12):
 x,y,z=c;v=[];f=[]
 for i in range(segments):
  a=2*pi*i/segments
  for j in range(minorseg):
   b=2*pi*j/minorseg;rr=major+minor*cos(b);v.append((x+minor*sin(b),y+rr*cos(a),z+rr*sin(a)))
 for i in range(segments):
  for j in range(minorseg):f.append((i*minorseg+j,((i+1)%segments)*minorseg+j,((i+1)%segments)*minorseg+(j+1)%minorseg,i*minorseg+(j+1)%minorseg))
 add(n,v,f,True)
def ring(n,c,profile,segments=96):
 x,y,z=c;v=[];f=[];k=len(profile)
 for i in range(segments):
  a=2*pi*i/segments
  for dx,r in profile:v.append((x+dx,y+r*cos(a),z+r*sin(a)))
 for i in range(segments):
  for j in range(k-1):f.append((i*k+j,((i+1)%segments)*k+j,((i+1)%segments)*k+j+1,i*k+j+1))
 add(n,v,f,True)
for side in [-1,1]:
 for yy in WHEEL_Y:
  xx=side*.861;zz=WHEEL_Z
  ring('Tire rubber',(xx,yy,zz),[(-.125,.288),(-.132,.338),(-.114,.385),(-.080,.412),(-.042,.420),(.042,.420),(.080,.412),(.114,.385),(.132,.338),(.125,.288)],84)
  # sidewall fine rings, tread blocks on the outer crown, no functioning components
  for s in [-1,1]:torus_x('Tread rubber',(xx+s*.131,yy,zz),.340,.005,72,6)
  for i in range(40):
   a=2*pi*i/40
   for k in [-1,1]:
    aa=a+k*.033;A=(xx+k*.071,yy+.419*cos(aa),zz+.419*sin(aa));B2=(xx+k*.071,yy+.419*cos(aa+.046),zz+.419*sin(aa+.046));tube('Tread rubber',A,B2,.004,5)
  out=xx+side*.137;inn=xx-side*.10
  tube('Wheel recess',(inn,yy,zz),(out,yy,zz),.291,72)
  torus_x('Chrome',(out+side*.002,yy,zz),.282,.017,88,8);torus_x('Satin chrome',(out+side*.004,yy,zz),.237,.009,80,6)
  for i in range(14):
   a=2*pi*i/14;ca,sa=cos(a),sin(a);r0=.062;r1=.254
   for k in [-.025,.025]:
    P=(out+side*.009,yy+r0*ca-k*sa,zz+r0*sa+k*ca);Q=(out+side*.011,yy+r1*ca-k*.55*sa,zz+r1*sa+k*.55*ca);tube('Wheel silver',P,Q,.014,10)
  tube('Chrome',(out,yy,zz),(out+side*.024,yy,zz),.064,48)
  for i in range(5):a=2*pi*i/5;tube('Wheel recess',(out+side*.024,yy+.041*cos(a),zz+.041*sin(a)),(out+side*.029,yy+.041*cos(a),zz+.041*sin(a)),.009,9)
# Build material-batched static mesh objects, outward normals for closed forms.
for (n,smooth),b in B.items():
 if not b.f:continue
 me=bpy.data.meshes.new(n+' geometry');me.from_pydata(b.v,[],b.f);me.update();me.materials.append(M[n]);obj=bpy.data.objects.new(n+' exterior',me);scene.collection.objects.link(obj)
 if smooth:
  for poly in me.polygons:poly.use_smooth=True
# GLTF viewers see both sides of deliberately open outer surface panels.
for n,m in M.items():m.use_backface_culling=False
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'Meridian-Regal.glb'),export_format='GLB',use_selection=True,export_apply=True,export_animations=False,export_yup=True);print('COMPLETE')
