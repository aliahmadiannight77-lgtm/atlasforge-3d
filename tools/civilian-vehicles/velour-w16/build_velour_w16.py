"""AtlasForge Velour W16 v0.3.0 · original civilian hypercar visual artwork.
No real ship engineering, dimension plan, internal system or operational model.
Fictional exterior scene units; front +Y in Blender, -Z in glTF.
Run: blender -b -t 4 --python build_velour_w16.py -- /path/to/output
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
 'Velour azure metallic':('#155ca7',.21,.63),'Velour sapphire accents':('#244c82',.24,.70),
 'Graphite metallic':('#252c39',.24,.69),'Graphite satin':('#20282d',.51,.24),
 'Carbon graphite':('#101b24',.40,.40),'Wheel arch shadow':('#151d21',.87,.07),
 'Titanium trim':('#d1dce5',.23,.79),'Dark titanium':('#3d4a58',.32,.68),
 'Glass sapphire':('#152c42',.14,.36),'Glass tint':('#10212e',.18,.50),'Glass highlight':('#5f8ca7',.20,.31),
 'Tire rubber':('#18191c',.78,.03),'Tire tread':('#222429',.80,.04),
 'Brake disc artwork':('#8c9399',.38,.75),'Blue caliper art':('#2585c5',.29,.43),'Hub metal':('#77828c',.35,.76),
 'Grille shadow':('#0c141a',.73,.15),'Grille weave':('#3b4b57',.50,.65),
 'LED white':('#edf9ff',.18,.33),'LED housing':('#172b3a',.36,.50),'Rear LED ruby':('#f33c4d',.23,.31),
 'Rear smoked red':('#791e30',.32,.38),'Bright azure accent':('#5fa2d6',.28,.56),
 'License panel':('#d5e0e6',.65,.09),'License text':('#132d3c',.55,.10)
}
def srgb(hex):
    rgb=[int(hex[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb)+(1,)
mats={}
for name,(hex,rough,metal) in COLORS.items():
    m=bpy.data.materials.new(name);m.diffuse_color=srgb(hex);m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=m.diffuse_color;n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
    if name in ('Velour azure metallic','Velour sapphire accents','Graphite metallic'):
      n.inputs['Coat Weight'].default_value=.69;n.inputs['Coat Roughness'].default_value=.12;n.inputs['IOR'].default_value=1.46
    elif name.startswith('Glass'):
      n.inputs['Coat Weight'].default_value=.42;n.inputs['Coat Roughness'].default_value=.07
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

# Continuous, flush mesh ribbons for decorative trim. No per-segment caps.
def ribbon_strip(group,material,left,right,smooth=True):
 assert len(left)==len(right)
 v=[p for pair in zip(left,right) for p in pair]
 f=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(left)-1)]
 geom(group,material,v,f,smooth)
def clip_paint(group,points,values,matA,matB):
 # Split shared exterior polygons exactly at the color boundary rather than
 # choosing a whole grid cell material; the two-tone seam is continuous.
 for positive,material in [(True,matA),(False,matB)]:
  out=[]
  for i in range(len(points)):
   P,Q=points[i],points[(i+1)%len(points)];a,b=values[i],values[(i+1)%len(points)]
   ia=a>=0 if positive else a<0;ib=b>=0 if positive else b<0
   if ia:out.append(P)
   if ia!=ib:
    t=a/(a-b);out.append(tuple(P[k]+(Q[k]-P[k])*t for k in range(3)))
  if len(out)>=3:face(group,material,out,True)
# Authored exterior silhouette: tapered nose, muscular wheel arches, lower
# central sill and swept rear shoulders. Not a manufacturer's dimensions/plan.
REAR=-2.115;FRONT=2.125
keys=[(REAR,.895,.556,.624),(-2.02,.930,.655,.662),(-1.88,.980,.769,.701),(-1.66,1.018,.849,.716),(-1.42,1.025,.868,.710),(-1.19,1.008,.835,.707),(-.96,.980,.765,.695),(-.76,.946,.710,.675),(-.44,.925,.672,.673),(-.12,.919,.665,.681),(.23,.928,.682,.695),(.53,.951,.722,.699),(.81,.979,.788,.703),(1.11,1.013,.844,.696),(1.38,1.024,.863,.692),(1.64,1.015,.820,.668),(1.82,.995,.741,.635),(1.98,.979,.671,.612),(FRONT,.960,.611,.592)]
def sample(y):
 for k in range(len(keys)-1):
  a,b=keys[k],keys[k+1]
  if y<=b[0]+1e-8:
   t=max(0,min(1,(y-a[0])/(b[0]-a[0])));span=b[0]-a[0]
   prev=keys[max(0,k-1)];nxt=keys[min(len(keys)-1,k+2)]
   values=[]
   for j in range(1,4):
    slope=(b[j]-a[j])/span
    m0=(b[j]-prev[j])/(b[0]-prev[0]) if b[0]>prev[0] else slope
    m1=(nxt[j]-a[j])/(nxt[0]-a[0]) if nxt[0]>a[0] else slope
    if abs(slope)<1e-9:m0=m1=0
    else:
     m0=max(0,min(2.3,m0/slope))*slope;m1=max(0,min(2.3,m1/slope))*slope
    v=(2*t**3-3*t*t+1)*a[j]+(t**3-2*t*t+t)*span*m0+(-2*t**3+3*t*t)*b[j]+(t**3-t*t)*span*m1
    values.append(v)
   return tuple(values)
 return keys[-1][1:]
WHEEL_Y=(-1.40,1.40);WHEEL_Z=.365;ARCH_R=.412
def sill(y):
 floor=.155+.022*(abs(y)/2.33)**2
 for cy in WHEEL_Y:
  d=abs(y-cy)
  if d<ARCH_R:floor=max(floor,WHEEL_Z+sqrt(max(0,ARCH_R**2-d*d)))
  elif d<ARCH_R+.088:
   t=(d-ARCH_R)/.088;blend=t*t*(3-2*t);floor=max(floor,WHEEL_Z*(1-blend)+floor*blend)
 return floor
def side_x(y,z):
 w,top,center=sample(y);b=sill(y)
 if z>top:
  t=max(0,min(1,(z-top)/.38));return w*(1-.36*t)
 t=max(0,min(1,(z-b)/max(.045,top-b)))
 # deeply sculpted waist: tucked carbon sill, convex door face and circular shoulder.
 base=w*(.815+.185*sin(t*pi/2)**.63)
 r=((y+.655)/.335)**2+((z-.473)/.180)**2
 if r<1:base-=.112*(1-r)**1.23
 return base
def front_outline(f):return 2.340-.304*abs(f)**2.12
def rear_outline(f):return -2.333+.230*abs(f)**2.05
def warp_y(y,f):
 if y>1.52:
  t=max(0,min(1,(y-1.52)/(FRONT-1.52)));t=t*t*(3-2*t)
  return y+t*(front_outline(f)-FRONT)
 if y<-1.70:
  t=max(0,min(1,(-1.70-y)/(-1.70-REAR)));t=t*t*(3-2*t)
  return y+t*(rear_outline(f)-REAR)
 return y
ys=sorted(set([REAR+i*(FRONT-REAR)/196 for i in range(197)]+[cy+ARCH_R*cos(i*pi/30) for cy in WHEEL_Y for i in range(31)]+[a[0] for a in keys]))
xfracs=[-1,-.96,-.91,-.83,-.72,-.57,-.37,-.18,0,.18,.37,.57,.72,.83,.91,.96,1]
def top_point(y,f):
 w,shoulder,center=sample(y);t=abs(f)
 # subtle central crown and sculpted wheel-hump transition
 # Smooth rounded outer shoulders rather than broad flat slabs.
 fender=.027*math.exp(-((abs(y)-1.42)/.37)**2)*sin(pi*t)**2
 z=center+(shoulder-center)*(t*t*(3-2*t))+fender+.013*sin(pi*t)**2
 return (w*f,warp_y(y,f),z)
def tres(t):return .38*sin(pi*t)**.76
for a,b in zip(ys,ys[1:]):
 mid=(a+b)*.5
 for i in range(len(xfracs)-1):
  f,g=xfracs[i:i+2]
  # Dark contrasting rear deck, azure front fascia, consistent curved surface
  mat='Graphite metallic' if mid<-.76 else 'Velour azure metallic'
  face('Sculpted exterior',mat,[top_point(a,f),top_point(a,g),top_point(b,g),top_point(b,f)],True)
 for q in (-1,1):
  for j in range(7):
   t0=j/7;t1=(j+1)/7
   def side(y,t):
    w,top,_=sample(y);lo=min(top-.012,sill(y));z=lo+(top-lo)*t;return(q*side_x(y,z),warp_y(y,q),z)
   p=[side(a,t0),side(b,t0),side(b,t1),side(a,t1)]
   values=[a+.46+tres(t0),b+.46+tres(t0),b+.46+tres(t1),a+.46+tres(t1)]
   if q<0:p.reverse();values.reverse()
   clip_paint('Sculpted exterior',p,values,'Velour sapphire accents' if t1<=.15 else 'Velour azure metallic','Graphite metallic')
 # dark undertray, set inward behind wheel arch openings
 face('Underbody trim','Carbon graphite',[(-.56,a,.148),(-.56,b,.148),(.56,b,.148),(.56,a,.148)])
# Surface-matched curved front fascia, with full-width horizontal shape and
# sculpted visual apertures. Coordinates are fictional styling only.
frontWidth=sample(FRONT)[0];rearWidth=sample(REAR)[0]
def front_surface_y(x,z):
 f=max(-1,min(1,x/frontWidth));top=top_point(FRONT,f)[2]
 t=max(0,min(1,(z-.152)/max(.1,top-.152)))
 return front_outline(f)-.054*(1-t)**1.2
def rear_surface_y(x,z):
 f=max(-1,min(1,x/rearWidth));top=top_point(REAR,f)[2]
 t=max(0,min(1,(z-.158)/max(.1,top-.158)))
 return rear_outline(f)+.047*(1-t)**1.2
def nose(x,z,lift=0):return(x,front_surface_y(x,z)+lift,z)
def tail(x,z,lift=0):return(x,rear_surface_y(x,z)-lift,z)
def hole_band(x):
 t=abs(x)
 if t<=.318:
  q=t/.318;bell=sqrt(max(0,1-q*q))
  return (.351-.176*bell,.351+.174*bell,'grille')
 if .397<=t<=.902:
  u=(t-.397)/.505;bell=max(0,sin(pi*u))**.32
  middle=.314+.033*u
  return(middle-.108*bell,middle+.127*bell,'intake')
 return(.338,.338,'none')
xs=sorted(set([-frontWidth+2*frontWidth*i/212 for i in range(213)]+[-.902,-.397,-.318,0,.318,.397,.902]))
for x0,x1 in zip(xs,xs[1:]):
 lo0,hi0,k0=hole_band(x0);lo1,hi1,k1=hole_band(x1);top0=top_point(FRONT,x0/frontWidth)[2];top1=top_point(FRONT,x1/frontWidth)[2]
 # tapering lower bumper and upper fender lips; cells leave actual visible apertures.
 for z00,z01,z10,z11 in [(.151,lo0,.151,lo1),(hi0,top0,hi1,top1)]:
  for j in range(6):
   t0=j/6;t1=(j+1)/6
   p=[nose(x0,z00+(z01-z00)*t0),nose(x1,z10+(z11-z10)*t0),nose(x1,z10+(z11-z10)*t1),nose(x0,z00+(z01-z00)*t1)]
   face('Smooth broad front bumper','Velour azure metallic',p[::-1],True)
 # Each opening wall recedes into a dark inset panel, no operational components.
 if k0==k1 and k0!='none':
  m='Grille shadow' if k0=='grille' else 'Graphite satin'
  for a,b in [(lo0,lo1),(hi0,hi1)]:
   face('Front aperture bevel','Carbon graphite',[nose(x0,a),nose(x1,b),nose(x1,b,-.034),nose(x0,a,-.034)],True)
  face('Sculpted dark aperture backing',m,[nose(x0,lo0,-.038),nose(x1,lo1,-.038),nose(x1,hi1,-.038),nose(x0,hi0,-.038)],True)
# Curved rear body closure, painted shoulders and dark visual bumper panel.
rx=[-rearWidth+2*rearWidth*i/104 for i in range(105)]
for x0,x1 in zip(rx,rx[1:]):
 for j in range(12):
  t0=j/12;t1=(j+1)/12;h0=top_point(REAR,x0/rearWidth)[2];h1=top_point(REAR,x1/rearWidth)[2]
  p=[tail(x0,.157+(h0-.157)*t0),tail(x1,.157+(h1-.157)*t0),tail(x1,.157+(h1-.157)*t1),tail(x0,.157+(h0-.157)*t1)]
  face('Rounded layered rear fascia','Graphite metallic' if t0>.38 else 'Carbon graphite',p,True)
# Inner wheel arches: sculpted black liner and bright blue rolled fender lip
# across each opening; exterior art only, wheels do not move.
for q in (-1,1):
 for cy in WHEEL_Y:
  pts=[]
  for j in range(45):
   a=j*pi/44;y=cy+ARCH_R*cos(a);z=WHEEL_Z+ARCH_R*sin(a)
   x=q*(side_x(y,z)+.0015);pts.append((x,y,z))
  L=[];R=[]
  for x,y,z in pts:
   a=math.atan2(z-WHEEL_Z,y-cy)
   for row,rr in [(L,ARCH_R+.003),(R,ARCH_R+.011)]:
    yy=cy+rr*cos(a);zz=WHEEL_Z+rr*sin(a);row.append((q*(side_x(yy,zz)+.0025),yy,zz))
  ribbon_strip('Flush wheel fender lip','Velour sapphire accents',L,R)
  for i in range(len(pts)-1):
   A,B=pts[i:i+2];face('Wheel well liners','Wheel arch shadow',[A,B,(q*.69,B[1],B[2]),(q*.69,A[1],A[2])],True)
# Smooth rocker side skirt under each door, graphite carbon-looking lower edge.
for q in (-1,1):
 # Continuous close-fitting sill shell. Inner lip actually meets the sculpted
 # body skin; the outer accent is part of the connected rocker, not a floating rod.
 rows=[]
 for j in range(63):
  t=j/62;y=-.895+1.79*t;z=sill(y);x=side_x(y,z+.012)
  ext=.052+.050*sin(pi*t)**.5
  rows.append([(q*(x-.008),y,z+.018),(q*(x+ext),y,z-.003),(q*(x+ext-.012),y,z-.038),(q*(x-.025),y,z-.041)])
 for a,b in zip(rows,rows[1:]):
  for k in range(4):face('Continuous integrated rocker sill','Carbon graphite',[a[k],b[k],b[(k+1)%4],a[(k+1)%4]],True)
 for row in [rows[0],rows[-1]]:face('Continuous integrated rocker sill','Carbon graphite',row)
 ribbon_strip('Rocker edge blue accent inlay','Bright azure accent',[(r[1][0]+q*.002,r[1][1],r[1][2]-.003) for r in rows],[(r[1][0]+q*.002,r[1][1],r[1][2]-.011) for r in rows])
 # Bright C-shaped decorative side signature, authored ellipse and custom sweep.
 arc=[]
 for j in range(90):
  a=.155*pi+1.69*pi*j/89;y=-.095+.80*cos(a);z=.49+.264*sin(a)
  top=sample(y)[1];lo=sill(y);z=max(lo+.040,min(top-.028,z));arc.append((y,z))
 def flush_side_strip(group,material,halfwidth,lift):
  L=[];R=[]
  for j,(y,z) in enumerate(arc):
   prev=arc[max(0,j-1)];nxt=arc[min(len(arc)-1,j+1)];dy=nxt[0]-prev[0];dz=nxt[1]-prev[1];length=max(1e-6,sqrt(dy*dy+dz*dz));ny=-dz/length;nz=dy/length
   fade=.78+.22*sin(pi*j/(len(arc)-1))
   for row,sign in [(L,-1),(R,1)]:
    Y=y+sign*halfwidth*ny*fade;Z=z+sign*halfwidth*nz*fade;Z=max(sill(Y)+.008,min(sample(Y)[1]-.006,Z));row.append((q*(side_x(Y,Z)+lift),Y,Z))
  ribbon_strip(group,material,L,R)
 flush_side_strip('Flush side accent dark rim','Graphite satin',.014,.0045)
 flush_side_strip('Sweeping polished titanium signature','Titanium trim',.010,.0085)
 # subtle door seam visible on the lower panel and accent side intake art
 seam=[(q*(side_x(y,z)+.008),y,z) for y,z in [(.61,.37),(.38,.25),(-.37,.24),(-.66,.31),(-.72,.59)]]
 polyline('Door seam artwork','Graphite satin',seam,.0045,6)
 box('Door handle art','Dark titanium',q*.975,.19,.59,.03,.15,.028,angle=0)
 # Coherent flush dark inset artwork within the rear flank, trimmed with a
 # fine sculpted lip. Merely a visual recess surface, no functioning system.
 centerY=-.655;centerZ=.473
 def inset_point(t,r,lift):
  Y=centerY+.327*cos(t)*r;Z=centerZ+.174*sin(t)*r
  Z=max(sill(Y)+.025,min(sample(Y)[1]-.022,Z))
  return(q*(side_x(Y,Z)+lift),Y,Z)
 outer=[inset_point(2*pi*j/48,1,.006) for j in range(48)]
 inner=[inset_point(2*pi*j/48,.91,.007) for j in range(48)]
 ribbon_strip('Sculpted rear flank recess trim','Dark titanium',outer+[outer[0]],inner+[inner[0]])
 v=[(q*(side_x(centerY,centerZ)+.008),centerY,centerZ)];f=[];N=64;RN=12
 for i in range(1,RN+1):
  for j in range(N):v.append(inset_point(2*pi*j/N,.91*i/RN,.009))
 for j in range(N):f.append((0,1+j,1+(j+1)%N))
 for i in range(RN-1):
  for j in range(N):
   k=1+i*N+j;n=1+i*N+(j+1)%N;f.append((k,n,n+N,k+N))
 geom('Sculpted black side aperture art','Grille shadow',v,f,True)
 for k in range(-4,5):
  Y=centerY+k*.052;span=.135*sqrt(max(0,1-(k*.052/.295)**2));L=[];R=[]
  for j in range(13):
   Z=centerZ-span+2*span*j/12
   for row,yy in [(L,Y-.006),(R,Y+.006)]:row.append((q*(side_x(yy,Z)+.015),yy,Z))
  ribbon_strip('Rear flank inset fine vertical accents','Graphite metallic',L,R)
# Windshield / curved tinted passenger canopy: lofted sides and semi-elliptic roof.
cab=[(-1.08,.54,.723,.739),(-.97,.63,.735,.797),(-.80,.69,.738,.930),(-.61,.715,.742,1.090),(-.38,.716,.744,1.168),(-.10,.707,.742,1.198),(.17,.69,.737,1.189),(.39,.675,.730,1.143),(.57,.655,.723,1.055),(.76,.63,.713,.947),(.93,.577,.700,.808),(1.015,.49,.692,.706)]
def cabin_sample(y):
 for i in range(len(cab)-1):
  a,b=cab[i],cab[i+1]
  if y<=b[0]+1e-8:
   t=max(0,min(1,(y-a[0])/(b[0]-a[0])));u=t*t*(3-2*t);u=.35*t+.65*u;return tuple(a[k]*(1-u)+b[k]*u for k in range(1,4))
 return cab[-1][1:]
def cabin_point(y,t):
 w,base,roof=cabin_sample(y);return (w*cos(t),y,base+(roof-base)*sin(t)**.88)
cys=sorted(set([-1.08+i*2.095/84 for i in range(85)]+[c[0] for c in cab]))
angs=[pi*i/48 for i in range(49)]
for a,b in zip(cys,cys[1:]):
 for j in range(len(angs)-1):
  t=.5*(angs[j]+angs[j+1]);y=(a+b)*.5
  if -.60<y<.37 and .335*pi<t<.665*pi:mat='Graphite metallic'
  elif y>.45:mat='Glass sapphire'
  elif y<-.70:mat='Glass tint'
  else:mat='Glass sapphire' if t>.18*pi and t<.82*pi else 'Glass tint'
  face('Curved cabin shell',mat,[cabin_point(a,angs[j]),cabin_point(b,angs[j]),cabin_point(b,angs[j+1]),cabin_point(a,angs[j+1])],True)
# Flush roof/side window seams; polished graphite inlay follows canopy mesh.
for q,t in [(1,.105*pi),(-1,.895*pi)]:
 left=[];right=[]
 for y in cys:
  for row,angle in [(left,t-.010),(right,t+.010)]:
   x,Y,z=cabin_point(y,angle);row.append((x+q*.003,Y,z+.004))
 ribbon_strip('Flush lower window gasket','Carbon graphite',left,right)
 # Side B-pillar inlay only across its visible glazing, not over full roof.
 for y in [-.53,.47]:
  L=[];R=[];theta0=.105*pi if q>0 else .59*pi;theta1=.41*pi if q>0 else .895*pi
  for j in range(24):
   theta=theta0+(theta1-theta0)*j/23
   for row,Y in [(L,y-.012),(R,y+.012)]:
    x,Y2,z=cabin_point(Y,theta);row.append((x+q*.004,Y2,z+.003))
  ribbon_strip('Smooth cabin pillar inlay','Graphite metallic',L,R)
# Thin pair of roof creases + discreet mirror pods; bbox stays near width 2.05.
for q in (-1,1):
 rod('Mirror art supports','Graphite metallic',(q*.69,.56,.77),(q*.925,.53,.82),.013,12,.009)
 ellipsoid('Exterior mirror pods','Velour azure metallic',q*.94,.52,.84,.077,.109,.039,32,14)
 ellipsoid('Mirror glass artwork','Glass highlight',q*.939,.423,.84,.060,.012,.029,20,10)
# Integrated grille arch, polished slim chrome perimeter and inset lattice.
# Dark apertures are static sculptural exterior surfaces.
GX=[-.318+.636*i/72 for i in range(73)]
lo=[nose(x,hole_band(x)[0],.006) for x in GX];hi=[nose(x,hole_band(x)[1],.006) for x in GX]
gL=lo+hi[::-1];gR=[]
for x,y,z in gL:
 X=x*.956;Z=.351+(z-.351)*.956;gR.append(nose(X,Z,.010))
ribbon_strip('Integrated satin titanium grille perimeter','Titanium trim',gL+[gL[0]],gR+[gR[0]])
def inside_grille(x,z):
 if abs(x)>=.303:return False
 a,b,k=hole_band(x);return a+.012<z<b-.012
for slope in [-1,1]:
 for k in range(-22,23):
  line=[]
  for j in range(201):
   x=-.305+j*.610/200;z=.35+slope*x*1.05+k*.026
   if inside_grille(x,z):line.append(nose(x,z,-.024))
  if len(line)>1:
   # continuously curved bars inset behind the rim
   polyline('Recessed grille decorative weave','Grille weave',line[::9]+[line[-1]],.0031,6)
# Framed rounded intake openings with dark recessed horizontal art ribs.
for q in (-1,1):
 ix=[.397+.505*i/60 for i in range(61)]
 O=[];I=[]
 for value,sign in [(ix,0),(ix[::-1],1)]:
  for xx in value:
   a,b,k=hole_band(xx);z=b if sign else a
   O.append(nose(q*xx,z,.002));X=q*(.6495+(xx-.6495)*.963);Z=(a+b)*.5+(z-(a+b)*.5)*.94;I.append(nose(X,Z,-.007))
 ribbon_strip('Integrated intake dark bezel','Carbon graphite',O+[O[0]],I+[I[0]])
 for j in range(5):
  z=.256+j*.034;pts=[]
  for i in range(81):
   x=.422+.455*i/80;a,b,k=hole_band(x)
   if a+.017<z<b-.017:pts.append(nose(q*x,z,-.021))
  if len(pts)>1:polyline('Intake inset graphic horizontal ribs','Graphite metallic',pts[::7]+[pts[-1]],.005,7)
 # Sculpted lower splitter connected underneath bumper edge, not floating.
 L=[];R=[]
 for i in range(41):
  x=q*(.025+.91*i/40);L.append(nose(x,.152,.009));R.append((x,front_surface_y(x,.152)+.033,.112))
 ribbon_strip('Integrated front lower carbon blade','Carbon graphite',L,R)
 # Beautiful wide horizontal four-element lamp module across each shoulder.
 # Mapped onto the actual curved fascia (not slivers on the bonnet).
 def light_center(x):return .532+.037*((x-.37)/.52)
 XL=[.365+.54*i/56 for i in range(57)];L=[];R=[]
 for j,x in enumerate(XL):
  t=j/56;h=.043*(.71+.29*sin(pi*t));z=light_center(x)
  L.append(nose(q*x,z-h,.013));R.append(nose(q*x,z+h,.013))
 ribbon_strip('Sculpted wide horizontal headlight metallic border','Dark titanium',L,R)
 L=[];R=[]
 for j,x in enumerate(XL):
  t=j/56;h=.035*(.71+.29*sin(pi*t));z=light_center(x)
  L.append(nose(q*x,z-h,.018));R.append(nose(q*x,z+h,.018))
 ribbon_strip('Wide dark horizontal LED lens','LED housing',L,R)
 for i in range(4):
  x=.431+i*.116;w=.084;z=light_center(x);h=.0235
  L=[nose(q*(x-w/2+j*w/7),light_center(x-w/2+j*w/7)-h,.025) for j in range(8)]
  R=[nose(q*(x-w/2+j*w/7),light_center(x-w/2+j*w/7)+h,.025) for j in range(8)]
  ribbon_strip('Four broad rectangular LED elements','LED white',L,R)
  # fine cool blue reflective lens recess between projector and inner trim
  ribbon_strip('Headlamp inner glass highlights','Glass highlight',[nose(q*(x-w/2+j*w/7),light_center(x-w/2+j*w/7)-h-.007,.024) for j in range(8)],[nose(q*(x-w/2+j*w/7),light_center(x-w/2+j*w/7)-h-.003,.025) for j in range(8)])
 # Horizontal daylight edge highlight, thin and swept.
 L=[nose(q*x,light_center(x)+.026,.026) for x in XL[3:-3]]
 R=[nose(q*x,light_center(x)+.031,.026) for x in XL[3:-3]]
 ribbon_strip('Headlight continuous daylight styling line','LED white',L,R)
 # Smooth clean hood character lines converging onto the front fenders.
 L=[];R=[]
 for j in range(52):
  y=.89+(FRONT-.07-.89)*j/51;f=q*(.255+.138*j/51)
  for row,F in [(L,f-.0035),(R,f+.0035)]:
   x,Y,z=top_point(y,F);row.append((x,Y,z+.003))
 ribbon_strip('Bonnet sculpted character inlay','Velour sapphire accents',L,R)
# Small original decorative emblem; no real-world badge or logo.
ellipsoid('Original sculptural nose motif','Titanium trim',0,2.322,.562,.030,.015,.009,24,10,True)
# Broad layered rear fascia and full-width smoked red LED blade.
XX=[-.84+1.68*j/104 for j in range(105)]
def tail_z(x):return .493+.035*(abs(x)/.84)**1.5
ribbon_strip('Integrated smoked rear light housing','Rear smoked red',[tail(x,tail_z(x)-.032,.010) for x in XX],[tail(x,tail_z(x)+.032,.010) for x in XX])
ribbon_strip('Continuous crimson tail light artwork','Rear LED ruby',[tail(x,tail_z(x)-.011,.016) for x in XX],[tail(x,tail_z(x)+.011,.016) for x in XX])
for q in (-1,1):
 X=[q*(.18+.61*j/32) for j in range(33)]
 ribbon_strip('Dark sculpted rear bumper inset artwork','Grille shadow',[tail(x,.235,.013) for x in X],[tail(x,.393,.014) for x in X])
 for k in range(6):
  z=.25+k*.021
  polyline('Rear bumper inset decorative mesh','Graphite metallic',[tail(x,z,.018) for x in X[1:-1:3]],.004,6)
 # Lower tail diffuser joins underlying body; fins are decorative static exterior art.
 L=[tail(x,.162,.008) for x in X];R=[(x,rear_surface_y(x,.162)-.027,.115) for x in X]
 ribbon_strip('Integrated rear diffuser lower blade','Carbon graphite',L,R)
 for j in range(4):
  x=q*(.08+j*.145);box('Rear diffuser fins aesthetic','Graphite satin',x,rear_surface_y(x,.17)+.025,.151,.024,.13,.073)
 for j in range(2):
  x=q*(.18+j*.12);y=rear_surface_y(x,.247)
  rod('Rear ornamental aperture rim','Dark titanium',(x,y+.033,.247),(x,y-.018,.247),.043,24)
  rod('Rear ornamental dark aperture','Grille shadow',(x,y-.017,.247),(x,y-.022,.247),.032,20)
# Rear-facing display plate and original name, no real markings.
box('Fictional rear display plate','Graphite satin',0,rear_surface_y(0,.380)-.009,.380,.40,.018,.075)
text('Rear name','VELOUR',0,rear_surface_y(0,.380)-.022,.381,.057,(pi/2,0,0),'License panel')
# rear engine-cover graphic in dark glass, visual vents and sculptural spine
for q in (-1,1):
 p=[]
 for i in range(24):
  y=-1.88+i*.77/23;x,Y,z=top_point(y,q*.30);p.append((x,Y,z+.009))
 polyline('Rear cover seam','Dark titanium',p,.007,8)
 for j in range(12):
  y=-1.90+j*.044;x,Y,z=top_point(y,q*.45)
  box('Rear deck decorative vent slats','Graphite satin',x,y,z+.005,.19,.019,.012,angle=q*.10)
# Wheel construction: original dark machined rims with deep inset spokes,
# tire tread artwork, disc and caliper motifs (static display geometry).
def spin_x(group,m,cx,cy,cz,profile,n=96):
 v=[];f=[]
 for ax,r in profile:
  for j in range(n):
   a=2*pi*j/n;v.append((cx+ax,cy+r*cos(a),cz+r*sin(a)))
 for i in range(len(profile)-1):
  for j in range(n):f.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
 geom(group,m,v,f,True)
for q in (-1,1):
 for wi,cy in enumerate(WHEEL_Y):
  cx=q*.855;cz=WHEEL_Z;group='Wheel art %s%d'%('L' if q<0 else 'R',wi)
  # rounded tire carcass, realistic shoulder bevel on both faces
  prof=[(-.130,.235),(-.138,.260),(-.142,.303),(-.139,.333),(-.128,.352),(-.108,.361),(-.078,.365),(-.036,.365),(.036,.365),(.078,.365),(.108,.361),(.128,.352),(.139,.333),(.142,.303),(.138,.260),(.130,.235)]
  spin_x(group,'Tire rubber',cx,cy,cz,prof,72)
  # layered tire sidewall rings
  for side in (-1,1):
   spin_x(group,'Tire tread',cx,cy,cz,[(side*.141,.263),(side*.143,.272),(side*.142,.280)],56)
   spin_x(group,'Tire tread',cx,cy,cz,[(side*.137,.321),(side*.139,.325),(side*.137,.328)],56)
  for j in range(48):
   a=2*pi*j/48
   for k in (-1,0,1):
    off=k*.071;aa=a+k*.016;dy=cos(aa);dz=sin(aa)
    # raised micro tread bands follow circumference; not tire specs
    p1=(cx+off-.027,cy+dy*.364,cz+dz*.364)
    p2=(cx+off+.027,cy+cos(aa+.014)*.364,cz+sin(aa+.014)*.364)
    rod(group,'Tire tread',p1,p2,.0034,5)
  # machined rim deep barrel and polished lip facing outward
  outward=q
  faceX=cx+q*.137
  spin_x(group,'Dark titanium',cx,cy,cz,[(q*-.106,.236),(q*.08,.237),(q*.13,.249),(q*.145,.248),(q*.145,.229),(q*.103,.226),(q*-.106,.225)],64)
  spin_x(group,'Titanium trim',cx,cy,cz,[(q*.144,.247),(q*.149,.245),(q*.149,.239),(q*.145,.237)],64)
  rod(group,'Brake disc artwork',(cx+q*.05,cy,cz),(cx+q*.075,cy,cz),.199,56)
  # circular perforation graphic, shallow accents on disc face 
  for j in range(24):
   a=2*pi*j/24
   for rr in (.151,.177):
    yy=cy+rr*cos(a);zz=cz+rr*sin(a)
    rod(group,'Graphite satin',(cx+q*.076,yy,zz),(cx+q*.079,yy,zz),.006,7)
  # small contrasting brake-art housing inboard of wheel face 
  yy=cy+(.153 if wi==1 else -.153)
  box(group,'Blue caliper art',cx+q*.068,yy,cz,.055,.078,.13)
  # ten sculpted tapered split spokes; polygon forms, not primitive cylinders
  for j in range(5):
   a=2*pi*j/5
   for side in (-1,1):
    base=a+side*.085;end=a+side*.225
    p=[(.053,base-.14),(.083,base+.14),(.224,end+.052),(.238,end-.052)]
    vv=[]
    for x in [faceX-q*.025,faceX+q*.009]:
     for r,t in p:vv.append((x,cy+r*cos(t),cz+r*sin(t)))
    geom(group,'Dark titanium',vv,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    # thin reflective blade accent following the spoke
    rod(group,'Titanium trim',(faceX+q*.010,cy+.085*cos(base),cz+.085*sin(base)),(faceX+q*.010,cy+.219*cos(end),cz+.219*sin(end)),.004,8)
  rod(group,'Hub metal',(cx+q*.125,cy,cz),(cx+q*.159,cy,cz),.063,30)
  rod(group,'Graphite metallic',(cx+q*.159,cy,cz),(cx+q*.165,cy,cz),.042,26)
  for j in range(5):
   a=2*pi*j/5
   rod(group,'Titanium trim',(cx+q*.16,cy+.052*cos(a),cz+.052*sin(a)),(cx+q*.167,cy+.052*cos(a),cz+.052*sin(a)),.008,8)
# Consolidated material batches ensure game-ready object count; weld all large
# contiguous body/cabin patches for smooth normal interpolation.
for (group,m),(verts,faces,smooth) in batches.items():
 mesh=bpy.data.meshes.new(group+' · '+m);mesh.from_pydata(verts,[],faces);mesh.update();mesh.validate(verbose=False)
 o=bpy.data.objects.new(group+' · '+m,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(mats[m])
 if len(mesh.polygons)==len(smooth):
  for poly,sm in zip(mesh.polygons,smooth):poly.use_smooth=sm
 if group in ('Sculpted exterior','Curved cabin shell','Smooth broad front bumper','Rounded layered rear fascia'):
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);bm.to_mesh(mesh);bm.free();mesh.update()
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'velour-w16.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False)
