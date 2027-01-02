import bpy, math, json, os, hashlib, struct
from mathutils import Matrix, Vector
from math import sin,cos,pi
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
# Original fictional bicycle art. All components are static artistic geometry.
P={
 'Deep teal frame':((.011,.033,.036),.37,.37),'Teal satin accent':((.012,.37,.29),.45,.30),'Petrol shadow':((.009,.048,.046),.29,.43),
 'Frame highlight':((.025,.30,.23),.47,.30),'Metal charcoal':((.07,.09,.10),.62,.39),'Frame weld':((.026,.058,.058),.43,.40),'Carbon weave':((.028,.037,.043),.16,.50),'Tread crown':((.035,.036,.037),.025,.89),'Dark anodized':((.11,.15,.17),.66,.31),'Cushion panel':((.036,.047,.056),.03,.72),'Chain bronze side':((.48,.41,.25),.69,.44),
 'Carbon satin panel':((.032,.050,.053),.32,.39),'Jade enamel':((.013,.29,.23),.46,.28),'Lime pinline':((.40,.68,.19),.18,.42),'Shock anodized':((.16,.24,.25),.72,.30),'Shock bronze':((.55,.32,.10),.72,.31),'Shock coil':((.12,.17,.17),.51,.30),'Spoke blackened steel':((.095,.13,.15),.74,.35),'Grip soft graphite':((.027,.036,.039),.03,.84),
 'Graphite composite':((.022,.030,.036),.14,.49),'Graphite powder':((.040,.054,.062),.23,.41),'Brushed alloy':((.45,.54,.59),.78,.29),'Polished alloy':((.63,.69,.71),.82,.22),
 'Rubber main':((.014,.016,.018),.015,.90),'Rubber sidewall':((.026,.028,.030),.025,.84),'Tread blocks':((.020,.023,.025),.02,.93),'Saddle leather':((.028,.038,.044),.03,.66),
 'Orange artwork':((.95,.31,.055),.25,.39),'Silver print':((.78,.85,.82),.15,.44),'Dull black hardware':((.055,.065,.075),.44,.44),'Rotor steel':((.58,.63,.64),.83,.28),
 'Hub steel blue':((.08,.14,.19),.64,.33),'Cable sheath':((.022,.027,.03),.07,.68),'Pedal pins':((.57,.60,.54),.63,.41),'Amber reflector':((.94,.56,.07),.05,.32),
 'Grip ribs':((.042,.058,.067),.03,.78),'Chain rollers':((.47,.48,.44),.70,.37),'Chain sides':((.30,.34,.34),.68,.40),
 'Alloy bolt dark':((.20,.25,.28),.78,.37),'Dusty tan detail':((.36,.32,.25),.05,.80),
}
materials={}
for name,(col,metal,rough) in P.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*col,1);n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=rough
 if 'frame' in name.lower() or 'teal' in name.lower():n.inputs['Coat Weight'].default_value=.19;n.inputs['Coat Roughness'].default_value=.31
 materials[name]=m
B={}
def mesh(m,vs,fs,smooth=False):
 b=B.setdefault((m,smooth),[[],[]]);n=len(b[0]);b[0].extend(tuple(v) for v in vs);b[1].extend(tuple(n+i for i in f) for f in fs)
def box(x,y,z,w,l,h,m,yaw=0):
 c,s=cos(yaw),sin(yaw);vs=[]
 for zz in [-h/2,h/2]:
  for xx,yy in [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]:vs.append((x+c*xx-s*yy,y+s*xx+c*yy,z+zz))
 mesh(m,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def sweep(points,radii,m,n=12,axis=(1,0,0),caps=True):
 pts=[Vector(p) for p in points];vs=[];axis=Vector(axis)
 for j,p in enumerate(pts):
  d=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized();u=axis-d*axis.dot(d)
  if u.length<1e-6:
   u=Vector((0,0,1))-d*d.z
  u.normalize();v=d.cross(u).normalized();r=radii[j] if isinstance(radii,list) else radii;rx,ry=r if isinstance(r,tuple) else (r,r)
  for i in range(n):a=2*pi*i/n;vs.append(p+u*(rx*cos(a))+v*(ry*sin(a)))
 fs=[]
 if caps:fs=[tuple(reversed(range(n))),tuple((len(pts)-1)*n+i for i in range(n))]
 for j in range(len(pts)-1):
  for i in range(n):a=j*n+i;b=j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
 mesh(m,vs,fs,True)
def tube(a,b,r,m,n=10):sweep([a,b],r,m,n)
def bezier(p0,p1,p2,p3,n=12):
 a,b,c,d=map(Vector,[p0,p1,p2,p3]);return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d) for t in [i/n for i in range(n+1)]]
def ellipsoid(x,y,z,rx,ry,rz,m,seg=18,ring=10):
 vs=[]
 for j in range(1,ring):
  p=pi*j/ring
  for i in range(seg):t=2*pi*i/seg;vs.append((x+rx*sin(p)*cos(t),y+ry*sin(p)*sin(t),z+rz*cos(p)))
 top=len(vs);vs.append((x,y,z+rz));bot=len(vs);vs.append((x,y,z-rz));fs=[]
 for i in range(seg):fs.extend([(top,i,(i+1)%seg),(bot,(ring-2)*seg+(i+1)%seg,(ring-2)*seg+i)])
 for j in range(ring-2):
  for i in range(seg):a=j*seg+i;b=j*seg+(i+1)%seg;fs.append((a,a+seg,b+seg,b))
 mesh(m,vs,fs,True)
def wheelring(x,y,z,profile,m,N=112,smooth=True):
 # Profile positions are axial X and radial distance from a wheel's center.
 vs=[]
 for j in range(N):
  a=j*2*pi/N
  for ax,r in profile:vs.append((x+ax,y+r*cos(a),z+r*sin(a)))
 n=len(profile);fs=[]
 for j in range(N):
  for i in range(n):fs.append((j*n+i,((j+1)%N)*n+i,((j+1)%N)*n+(i+1)%n,j*n+(i+1)%n))
 mesh(m,vs,fs,smooth)
def radial_box(x,y,z,a,r,w,depth,height,m,slant=0):
 # Contoured tread lugs have a tiny chamfer, staggered like trail-tire art.
 vs=[];corner=.18
 outline=[(-.5+corner,-.5),(.5-corner,-.5),(.5,-.5+corner),(.5,.5-corner),(.5-corner,.5),(-.5+corner,.5),(-.5,.5-corner),(-.5,-.5+corner)]
 for rr,scale in [(-height/2,1),(height/2,.71)]:
  for xx,tt in outline:
   xx*=w*scale;tt*=depth*scale;xx2=xx*cos(slant)-tt*sin(slant);tt2=xx*sin(slant)+tt*cos(slant);vs.append((x+xx2,y+(r+rr)*cos(a)-tt2*sin(a),z+(r+rr)*sin(a)+tt2*cos(a)))
 faces=[tuple(reversed(range(8))),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)];mesh(m,vs,faces)
def ring_band(x,y,z,rad,thick,m,n=80):wheelring(x,y,z,[(-thick*.5,rad-.003),(-thick*.5,rad+.003),(thick*.5,rad+.003),(thick*.5,rad-.003)],m,n)
R=.341;zc=.348;rear=-.56;front=.56
for j,y in enumerate([rear,front]):
 # Curved rubber tire, fine sidewall lines and fine low-profile sculpted tread.
 profile=[(.035*cos(2*pi*i/14),.308+.034*sin(2*pi*i/14)) for i in range(14)]
 wheelring(0,y,zc,profile,'Rubber main',112)
 for s in [-1,1]:
  wheelring(0,y,zc,[(s*.031,.304),(s*.035,.312),(s*.034,.326),(s*.030,.330)],'Rubber sidewall',96)
  wheelring(0,y,zc,[(s*.0341,.312),(s*.0350,.312),(s*.0350,.313),(s*.0341,.313)],'Dusty tan detail',80)
  wheelring(0,y,zc,[(s*.032,.324),(s*.0325,.324),(s*.0325,.325),(s*.032,.325)],'Rubber sidewall',112)
 for i in range(68):
  a=i*2*pi/68
  # Mix chevrons and staggered shoulder blocks for natural tread texture.
  radial_box((-.0045 if i%2 else .0045),y,zc,a,.3435,.022,.018,.006,'Tread blocks',(.32 if i%2 else -.32))
  if i%4==0:radial_box((.010 if i%2 else -.010),y,zc,a+.044,.343,.014,.009,.005,'Tread crown',(-.25 if i%2 else .25))
  for s in [-1,1]:
   radial_box(s*.025,y,zc,a+(.025 if (s>0)==(i%2==0) else -.024),.335,.017,.019,.007,'Tread blocks',s*(.29 if i%2 else .55))
 # Deep graphite rim rim channel, brushed lip and subtle orange decals.
 wheelring(0,y,zc,[(-.026,.275),(-.027,.295),(-.023,.306),(-.017,.312),(.017,.312),(.023,.306),(.027,.295),(.026,.275),(.019,.267),(-.019,.267)],'Graphite composite',96)
 for s in [-1,1]:
  wheelring(0,y,zc,[(s*.026,.286),(s*.027,.290),(s*.026,.296),(s*.025,.296)],'Brushed alloy',96)
  # Decorative repeating rim logo sliver (not a sticker texture).
  for i in range(4):
   aa=.42+i*pi/2;v=[]
   for u in [0,.15]:
    for rr in [.279,.285]:v.append((s*.0275,y+rr*cos(aa+u),zc+rr*sin(aa+u)))
   mesh('Lime pinline',v,[(0,1,3,2)])
 # Compact hub and evenly spaced metallic thin spokes; static art.
 sweep([(-.049,y,zc),(-.031,y,zc),(-.014,y,zc),(.014,y,zc),(.031,y,zc),(.049,y,zc)],[.017,.026,.019,.019,.026,.017],'Hub steel blue',28,axis=(0,0,1))
 for s in [-1,1]:
  tube((s*.021,y,zc),(s*.026,y,zc),.038,'Dull black hardware',20);tube((s*.025,y,zc),(s*.031,y,zc),.030,'Brushed alloy',20);tube((s*.044,y,zc),(s*.061,y,zc),.013,'Polished alloy',16)
  for i in range(16):
   a=(i+.25*(s+1))*2*pi/16;alpha=a+(.39 if i%2 else -.39)*s
   u=(s*.032,y+.032*cos(alpha),zc+.032*sin(alpha));v=(s*.016,y+.271*cos(a),zc+.271*sin(a));sweep([u,tuple((Vector(u)+Vector(v))*.5),v],[.00143,.00120,.00150],'Spoke blackened steel',7)
   tube((s*.016,y+.265*cos(a),zc+.265*sin(a)),(s*.016,y+.278*cos(a),zc+.278*sin(a)),.0029,'Alloy bolt dark',8)
 # Perforated floating rotor art: thin outer ring with large visual relief gaps.
 x=-.049
 wheelring(x,y,zc,[(-.0017,.083),(-.0017,.091),(.0017,.091),(.0017,.083)],'Rotor steel',80)
 wheelring(x,y,zc,[(-.0016,.067),(-.0016,.073),(.0016,.073),(.0016,.067)],'Rotor steel',64)
 for i in range(16):
  a=2*pi*i/16;v=[]
  for dx in [-.0016,.0016]:
   for rr,ang in [(.071,a-.065),(.085,a-.095),(.090,a+.040),(.084,a+.133),(.071,a+.095)]:v.append((x+dx,y+rr*cos(ang),zc+rr*sin(ang)))
  mesh('Rotor steel',v,[(0,1,2,3,4),(9,8,7,6,5)]+[(k,(k+1)%5,(k+1)%5+5,k+5) for k in range(5)])
 for i in range(6):
  a=2*pi*i/6;vs=[]
  for dx in [-.0017,.0017]:
   for rr,ang in [(.020,a-.16),(.037,a-.10),(.071,a+.12),(.071,a+.31),(.039,a+.12),(.020,a+.16)]:vs.append((x+dx,y+rr*cos(ang),zc+rr*sin(ang)))
  mesh('Alloy bolt dark',vs,[(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(k,(k+1)%6,(k+1)%6+6,k+6) for k in range(6)])
  tube((x-.002,y+.029*cos(a),zc+.029*sin(a)),(x-.005,y+.029*cos(a),zc+.029*sin(a)),.0031,'Polished alloy',10)
 # Axle end fastener visual caps.
 for s in [-1,1]:tube((s*.060,y,zc),(s*.075,y,zc),.012,'Polished alloy',14)
# All-new Solstice trail silhouette, inspired by contemporary full-suspension
# bicycle artwork. Sculpted curves lower the stand-over height and merge into
# a broad integrated head cluster; linkage and shock are static ornamental forms.
bb=(0,-.09,.401);seat=(0,-.282,.758);headupper=(0,.355,.930);headlower=(0,.393,.802)
# Main top beam sweeps low near the seat, rising to head through a broad flattened section.
pts=bezier((0,-.282,.758),(0,-.072,.756),(0,.157,.851),(0,.352,.929),18)
rads=[(.026+.012*sin(pi*i/18)+.009*i/18,.024+.017*sin(pi*i/18)+.011*i/18) for i in range(19)]
sweep(pts,rads,'Deep teal frame',32)
# Lower beam is carved into an emphatic curved shape, flared at both main junctions.
pts=bezier((0,-.090,.405),(0,.006,.400),(0,.275,.653),(0,.392,.809),19)
rads=[(.049-.017*sin(pi*i/19)+.004*i/19,.058+.013*sin(pi*i/19)-.008*i/19) for i in range(20)]
sweep(pts,rads,'Deep teal frame',32)
# Sculpted seat mast bends toward the lower cluster, with smoothly integrated wide lower body.
pts=bezier((0,-.09,.410),(0,-.230,.479),(0,-.250,.622),(0,-.282,.758),17)
sweep(pts,[(.034-.011*sin(pi*i/17)-.009*i/17,.043-.013*sin(pi*i/17)-.011*i/17) for i in range(18)],'Deep teal frame',28)
# Integrated head tube is a faceted-smooth, large oval blend, not a ring on a stick.
sweep([(0,.396,.793),(0,.389,.815),(0,.380,.859),(0,.364,.906),(0,.353,.944)],[(.040,.037),(.047,.047),(.046,.047),(.041,.044),(.032,.033)],'Deep teal frame',32)
for p,r in [((0,-.09,.405),(.050,.058,.047)),((0,-.281,.755),(.030,.037,.029)),((0,.378,.862),(.042,.046,.055))]:ellipsoid(*p,*r,'Deep teal frame',28,12)
# Teal side armor and fine pinstripes follow the organic primary shape.
for q in [-1,1]:
 # Broad glossy jade side trim, tapering into the lower main frame.
 # Separate trim sections leave an uncluttered central wordmark zone.
 pts=bezier((q*.044,-.047,.427),(q*.041,-.018,.439),(q*.037,.018,.457),(q*.035,.048,.479),8)
 sweep(pts,[(.003+.0015*sin(pi*i/8),.009-.003*i/8) for i in range(9)],'Jade enamel',12)
 pts=bezier((q*.037,.264,.660),(q*.039,.301,.704),(q*.043,.339,.745),(q*.046,.363,.772),8)
 sweep(pts,[(.003+.0015*sin(pi*i/8),.008+.002*sin(pi*i/8)) for i in range(9)],'Jade enamel',12)
 pts=bezier((q*.031,-.272,.765),(q*.030,-.080,.770),(q*.034,.136,.854),(q*.043,.321,.921),15)
 sweep(pts,[(.004,.006+.004*sin(pi*i/15)) for i in range(16)],'Teal satin accent',10)
 # A restrained lime line highlights the upper beam, rather than a bright whole frame.
 pts=bezier((q*.033,-.155,.784),(q*.037,-.020,.810),(q*.039,.095,.852),(q*.043,.173,.883),10);sweep(pts,.0018,'Lime pinline',8)
 # Independent sculptural rear triangle: broad lower chainstay and swept upper swingarm.
 pts=bezier((q*.043,-.105,.407),(q*.063,-.208,.393),(q*.078,-.437,.359),(q*.071,rear,.348),13)
 sweep(pts,[(.016-.005*i/13,.023-.005*i/13) for i in range(14)],'Carbon satin panel',18)
 pts=bezier((q*.042,-.248,.689),(q*.064,-.342,.647),(q*.076,-.481,.434),(q*.071,rear,.348),15)
 sweep(pts,[(.013,.018-.005*i/15) for i in range(16)],'Carbon satin panel',18)
 # Rear arm has a clean dark satin surface; accent lives on actual rocker below.
 # Rear decorative joint caps and stylized split linkage rocker, slab chamfers.
 ellipsoid(q*.071,rear,.348,.016,.029,.024,'Deep teal frame',18,10)
 tube((q*.042,-.157,.465),(q*.064,-.157,.465),.019,'Dark anodized',20)
 tube((q*.064,-.157,.465),(q*.067,-.157,.465),.013,'Brushed alloy',16)
 poly=[(-.281,.756),(-.304,.692),(-.269,.652),(-.218,.672),(-.230,.733)]
 v=[(q*x,y,z) for x in [.030,.048] for y,z in poly];n=len(poly)
 mesh('Jade enamel',v,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
 for yy,zz,r in [(-.280,.746,.014),(-.269,.676,.015),(-.230,.707,.010)]:
  tube((q*.048,yy,zz),(q*.052,yy,zz),r,'Dark anodized',18);tube((q*.052,yy,zz),(q*.055,yy,zz),r*.56,'Polished alloy',12)
 if q>0:
  sweep([(q*.056,-.184,.394),(q*.069,-.275,.384),(q*.076,-.416,.365)],[(.014,.013),(.013,.012),(.010,.009)],'Carbon weave',16)
  for j in range(7):t=j/7;box(q*(.058+.017*t),-.188-.21*t,.404-.027*t,.023,.009,.003,'Graphite powder')
# Static shock ornament in the new frame opening. This visually suggests a
# contemporary trail bike and contains no moving mechanism or design equations.
a=Vector((0,.096,.810));b=Vector((0,-.252,.685));d=b-a;L=d.length;d.normalize()
# Broad end mount and dark center cylinder with bronze trim and stylized external coil.
for t,r,l,mat in [(0,.025,.035,'Deep teal frame'),(.035,.021,.023,'Dark anodized'),(.064,.018,.035,'Shock bronze'),(.115,.020,.070,'Shock anodized'),(.180,.018,.040,'Shock coil'),(.218,.011,.054,'Polished alloy'),(.290,.019,.037,'Dark anodized'),(.331,.023,.045,'Deep teal frame')]:
 p=a+d*t;q=p+d*l;tube(p,q,r,mat,22)
# Nonfunctional decorative helical coil artwork, artist-produced silhouette only.
axis=Vector((1,0,0));u=(axis-d*axis.dot(d)).normalized();v=d.cross(u).normalized();coil=[]
for i in range(121):
 t=i/120;ang=2*pi*6.2*t;coil.append(tuple(a+d*(.075+.19*t)+u*(.026*cos(ang))+v*(.026*sin(ang))))
sweep(coil,.0037,'Shock coil',10)
for q in [-1,1]:
 tube((q*.014,.096,.810),(q*.023,.096,.810),.010,'Dark anodized',16);tube((q*.019,-.252,.685),(q*.028,-.252,.685),.010,'Dark anodized',16)
 # Space-filling art frame gusset around lower suspension partner.
 v=[(q*.027,-.106,.430),(q*.030,-.160,.471),(q*.032,-.191,.548),(q*.030,-.134,.509)];mesh('Carbon satin panel',v,[(0,1,2,3)])
# Housing and lower frame fittings.
tube((-.051,-.09,.401),(.051,-.09,.401),.036,'Graphite powder',28)
for q in [-1,1]:tube((q*.048,-.09,.401),(q*.058,-.09,.401),.029,'Brushed alloy',24)
# Integrated seat post, clamp and premium shaped saddle with nose and side seams.
sweep([(0,-.282,.758),(0,-.287,.855),(0,-.295,.947),(0,-.301,.970)],[(.016,.016),(.016,.016),(.011,.011),(.011,.011)],'Graphite composite',24)
sweep([(0,-.282,.756),(0,-.284,.786)],.019,'Graphite powder',22);tube((.018,-.283,.771),(.025,-.283,.771),.0048,'Polished alloy',12)
sweep([(0,-.286,.853),(0,-.288,.869)],.015,'Brushed alloy',20)
box(0,-.297,.962,.045,.035,.021,'Dark anodized')
# Custom loft saddle: broad taper rear, upturned lip, thin nose, rounded cushion.
saddle=[(-.130,.031,.986),(-.117,.050,.991),(-.099,.059,.994),(-.068,.055,.993),(-.032,.043,.990),(.016,.027,.983),(.062,.019,.981),(.103,.017,.982),(.124,.015,.986),(.131,.009,.987)]
vs=[];N=20
for sy,w,z in saddle:
 for i in range(N):
  a=2*pi*i/N;vs.append((w*cos(a),-.298+sy,z+.012*sin(a)+(.0015 if i%2 else 0)))
fs=[tuple(reversed(range(N))),tuple((len(saddle)-1)*N+i for i in range(N))]
for j in range(len(saddle)-1):
 for i in range(N):a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
mesh('Saddle leather',vs,fs,True)
for q in [-1,1]:
 sweep([(q*.026,-.397,.978),(q*.022,-.355,.956),(q*.016,-.277,.952),(q*.013,-.205,.968)],.005,'Brushed alloy',10)
 sweep([(q*.044,-.410,.984),(q*.067,-.368,.988),(q*.033,-.278,.982),(q*.016,-.170,.986)],.0015,'Petrol shadow',8)
# Shallow saddle comfort insert and underside shell trim.
sweep([(0,-.386,1.003),(0,-.343,1.001),(0,-.284,.994),(0,-.236,.993)],[(.014,.002),(.012,.002),(.009,.002),(.006,.0015)],'Cushion panel',14)
for q in [-1,1]:sweep([(q*.035,-.414,.985),(q*.053,-.374,.992),(q*.046,-.335,.990),(q*.021,-.241,.985),(q*.014,-.177,.986)],.0015,'Petrol shadow',8)
# Front fork crown and twin dark lowers with metallic exposed inner tubes.
headbase=(0,.391,.798)
sweep([(0,.395,.815),(0,.406,.778),(0,.425,.750)],[(.027,.029),(.030,.027),(.030,.024)],'Graphite powder',22)
for q in [-1,1]:
 sweep([(q*.012,.413,.772),(q*.045,.428,.753),(q*.060,.438,.738)],[(.025,.023),(.025,.025),(.023,.023)],'Graphite powder',18)
 sweep([(q*.062,.439,.738),(q*.062,.464,.655),(q*.062,.482,.594)],[(.014,.015),(.014,.015),(.014,.015)],'Dark anodized',20)
 sweep([(q*.063,.479,.605),(q*.064,.500,.537),(q*.068,.526,.438),(q*.072,.552,.360),(q*.073,front,.348)],[(.024,.027),(.023,.025),(.021,.023),(.018,.019),(.015,.018)],'Graphite composite',22)
 sweep([(q*.063,.485,.590),(q*.064,.492,.574)],.025,'Graphite powder',20)
 ellipsoid(q*.072,.553,.350,.016,.025,.025,'Graphite powder',20,10)
 # orange brand strips in fork lowers; subtle vertical raised geometry.
 sx=q*.087;v=[(sx,.507,.526),(sx,.512,.499),(sx,.532,.436),(sx,.528,.461)];mesh('Jade enamel',v,[(0,1,2,3)])
 # Non-functional holder shapes near rotor.
 if q<0:box(-.065,.529,.423,.027,.034,.038,'Graphite powder');tube((-.080,.53,.424),(-.086,.53,.424),.004,'Brushed alloy',10)
# Static sculpted fork brace accent arches over the front tire.
sweep(bezier((-.063,.492,.585),(-.060,.501,.779),(.060,.501,.779),(.063,.492,.585),20),[(.012,.009) for _ in range(21)],'Graphite composite',16,axis=(0,1,0))
for q in [-1,1]:
 sweep([(q*.065,.509,.531),(q*.067,.523,.478),(q*.069,.539,.416)],.0016,'Carbon weave',8)
 tube((q*.072,.555,.353),(q*.079,.555,.353),.009,'Dark anodized',14)
 # subtle lower fork identifying orange and silver stripes
 v=[(q*.087,.507,.526),(q*.087,.512,.499),(q*.085,.524,.465),(q*.085,.520,.493)];mesh('Lime pinline',v,[(0,1,2,3)])
# Integrated headset and handlebar assembly.
sweep([(0,.353,.934),(0,.344,.958),(0,.336,.986)],[(.033,.033),(.030,.030),(.020,.020)],'Graphite powder',24)
sweep([(0,.336,.985),(0,.363,1.002),(0,.407,1.014)],[(.021,.019),(.024,.020),(.017,.018)],'Graphite composite',24)
box(0,.412,1.017,.040,.038,.039,'Graphite powder')
for q in [-1,1]:
 for zz in [1.005,1.028]:tube((q*.014,.431,zz),(q*.014,.434,zz),.0037,'Brushed alloy',12)
for q in [-1,1]:
 # sculpted wide trail/gravel bar, swept-back ends.
 pts=[(0,.407,1.014),(q*.10,.413,1.024),(q*.20,.396,1.037),(q*.270,.359,1.047),(q*.325,.346,1.049)]
 sweep(pts,[(.017,.017),(.015,.015),(.012,.012),(.011,.011),(.011,.011)],'Graphite composite',20)
 sweep([(q*.236,.380,1.044),(q*.255,.367,1.046),(q*.289,.355,1.048),(q*.325,.346,1.049)],[(.016,.016),(.018,.017),(.018,.017),(.015,.015)],'Rubber main',24)
 for i in range(15):
  f=i/15;xx=q*(.241+f*.080);yy=.381-.034*f;zz=1.044+.005*f;tube((xx-q*.0008,yy+.0004,zz),(xx+q*.0008,yy-.0004,zz),.0178,'Grip ribs',14)
 tube((q*.325,.346,1.049),(q*.331,.344,1.049),.016,'Jade enamel',20)
 # sculpted decorative brake lever and small hood; not a working linkage.
 sweep([(q*.221,.397,1.045),(q*.214,.408,1.048),(q*.207,.419,1.044)],[(.016,.017),(.017,.019),(.013,.015)],'Graphite powder',16)
 sweep(bezier((q*.221,.410,1.045),(q*.237,.438,1.035),(q*.270,.430,1.022),(q*.284,.405,1.012),10),[(.0048,.0062),(.0047,.0057),(.0044,.0053),(.0041,.0045),(.0041,.0042),(.0041,.0040),(.0040,.0040),(.0041,.0039),(.0040,.0038),(.0040,.0038),(.0040,.0039)],'Brushed alloy',12)
 tube((q*.221,.401,1.045),(q*.221,.401,1.055),.004,'Polished alloy',10)
# Subtle decorative cable housing follows the front cluster, with flush art ports.
for q in [-1,1]:
 pts=bezier((q*.221,.405,1.045),(q*.14,.515,1.018),(q*.082,.462,.942),(q*.033,.387,.875),14);sweep(pts,.0026,'Cable sheath',10)
 pts=bezier((q*.033,.387,.875),(q*.040,.354,.827),(q*.036,.277,.738),(q*.033,.228,.684),13);sweep(pts,.0024,'Cable sheath',10)
 ellipsoid(q*.033,.228,.684,.004,.008,.007,'Graphite powder',12,6)
 # cable guides and short colored casing patches at endpoints, not functioning systems.
 tube((q*.043,.366,.848),(q*.043,.359,.841),.0038,'Dull black hardware',10)
# Right chainstay sheath detail toward the small rear visual cluster.
sweep(bezier((.032,-.102,.438),(.058,-.239,.401),(.065,-.449,.392),(.075,-.544,.320),16),.0024,'Cable sheath',10)
# Original artwork of crankset and chainring: static polygonic detail.
ybb,zbb=bb[1],bb[2];cx=.067
# A broad decorative chainring with cut-out web and small beveled tooth silhouette.
def gear(x,y,z,rad,n,m):
 vs=[]
 for xx in [x-.004,x+.004]:
  for i in range(n*3):
   a=i*2*pi/(n*3);r=rad+(.004 if i%3==1 else -.001);vs.append((xx,y+r*cos(a),z+r*sin(a)))
 k=n*3;fs=[]
 # visible ring, not a filled disc
 for layer in [0,1]:
  for i in range(k):
   a=i*2*pi/k;vs.append((x+(-.004 if layer==0 else .004),y+(rad-.012)*cos(a),z+(rad-.012)*sin(a)))
 for i in range(k):j=(i+1)%k;fs.extend([(i,j,j+k,i+k),(2*k+i,3*k+i,3*k+j,2*k+j),(i,2*k+i,2*k+j,j),(k+i,k+j,3*k+j,3*k+i)])
 mesh(m,vs,fs)
gear(cx,ybb,zbb,.074,28,'Dull black hardware')
for i in range(5):
 a=2*pi*i/5;vs=[]
 for xx in [cx-.003,cx+.003]:
  for rr,an in [(.019,a-.27),(.032,a-.19),(.068,a+.05),(.065,a+.24),(.031,a+.20),(.019,a+.22)]:vs.append((xx,ybb+rr*cos(an),zbb+rr*sin(an)))
 mesh('Graphite powder',vs,[(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(k,(k+1)%6,(k+1)%6+6,k+6) for k in range(6)])
 a+=.13;tube((cx+.004,ybb+.030*cos(a),zbb+.030*sin(a)),(cx+.006,ybb+.030*cos(a),zbb+.030*sin(a)),.005,'Polished alloy',12)
# Shaped rear cassette ornament: layered concentric cog silhouettes on drive-side hub.
for n,rad,x in [(26,.060,.036),(23,.053,.044),(20,.046,.052),(17,.039,.060),(14,.032,.068)]:gear(x,rear,zc,rad,n,'Chain rollers' if n%2==0 else 'Dark anodized')
# Rear decorative shifting-cluster sculpture: compact knuckle, guard and guide-ring shapes.
# Pure static artwork, no mechanical design calculations or functional linkage.
cy1,cz1=-.545,.282;cy2,cz2=-.508,.206;x=.075
ellipsoid(x,-.563,.313,.019,.032,.031,'Graphite powder',20,10)
sweep([(x,-.566,.313),(x+.006,-.548,.287),(x+.008,-.529,.274)],[(.011,.014),(.009,.012),(.008,.009)],'Dark anodized',16)
for q in [-1,1]:
 xx=x+q*.010
 sweep([(xx,cy1,cz1),(xx,-.538,.258),(xx,-.523,.232),(xx,cy2,cz2)],[(.004,.008),(.004,.008),(.004,.007),(.004,.009)],'Graphite powder',14)
 for yy,zz in [(cy1,cz1),(cy2,cz2)]:tube((xx-.006,yy,zz),(xx+.006,yy,zz),.012,'Dull black hardware',16)
for yy,zz,rad in [(cy1,cz1,.022),(cy2,cz2,.021)]:
 gear(x,yy,zz,rad,10,'Graphite powder');tube((x+.010,yy,zz),(x+.014,yy,zz),.006,'Polished alloy',14)
box(x,-.526,.249,.023,.030,.011,'Orange artwork')
# Decorative chain: separate tiny link plates and cylinders around a single static
# sculpted visible loop. The guide cluster merely enriches the silhouette.
pts=[]
for j in range(28):
 a=-pi/2+j*pi/27;pts.append((cx,ybb+.076*cos(a),zbb+.076*sin(a)))
for j in range(1,46):t=j/46;pts.append((cx+(x-cx)*t,ybb+(rear-ybb)*t,zbb+.075+(zc+.061-zbb-.075)*t))
for j in range(18):a=pi/2+j*1.18*pi/17;pts.append((x,rear+.061*cos(a),zc+.061*sin(a)))
for j in range(1,8):t=j/8;pa,pb=Vector(pts[-1]),Vector((x,cy1-.023,cz1));pts.append(tuple(pa.lerp(pb,t*.20)))
for j in range(10):a=pi-j*pi/9;pts.append((x,cy1+.023*cos(a),cz1+.023*sin(a)))
for j in range(1,7):t=j/7;pts.append((x,cy1+(cy2-cy1)*t+.023,cz1+(cz2-cz1)*t))
for j in range(18):a=0-j*pi/17;pts.append((x,cy2+.022*cos(a),cz2+.022*sin(a)))
for j in range(1,45):t=j/45;pts.append((x+(cx-x)*t,cy2-.022+(ybb-(cy2-.022))*t,cz2+(zbb-.076-cz2)*t))
pts.append(pts[0]);sweep(pts,.0024,'Chain rollers',8,caps=False)
for j in range(len(pts)-1):
 a=Vector(pts[j]);b=Vector(pts[j+1]);d=b-a
 if d.length<.001:continue
 # alternating short pill-like outlines and distinct rivet end caps, compact.
 for q in [-1,1]:
  off=Vector((q*.003,0,0));sweep([tuple(a+off),tuple(b+off)],.00142,'Chain bronze side' if j%2 else 'Chain sides',6)
 if j%2==0:tube((a.x-.0038,a.y,a.z),(a.x+.0038,a.y,a.z),.0016,'Chain rollers',8)
# Crankarms and detailed compact flat pedals, positioned opposite for static composition.
for s in [-1,1]:
 a=-.57+(pi if s<0 else 0);p=(s*.093,ybb+.145*cos(a),zbb+.145*sin(a));
 sweep([(s*.055,ybb,zbb),(s*.068,ybb+.028*cos(a),zbb+.028*sin(a)),(s*.080,ybb+.075*cos(a),zbb+.075*sin(a)),p],[(.012,.019),(.012,.017),(.010,.014),(.008,.011)],'Graphite powder',20)
 sweep([(s*.084,ybb+.066*cos(a),zbb+.066*sin(a)),(s*.090,ybb+.115*cos(a),zbb+.115*sin(a))],.0019,'Dark anodized',8)
 tube((s*.053,ybb,zbb),(s*.064,ybb,zbb),.017,'Polished alloy',16)
 tube((s*.087,p[1],p[2]),(s*.145,p[1],p[2]),.006,'Brushed alloy',12)
 x=s*.143;yy=p[1];zz=p[2]
 for q in [-1,1]:box(x+q*.039,yy,zz,.012,.084,.016,'Graphite powder');box(x,yy+q*.038,zz,.091,.012,.016,'Graphite powder')
 for q in [-1,1]:
  box(x+q*.025,yy,zz,.010,.061,.014,'Graphite composite');box(x+q*.025,yy,zz+.008,.012,.047,.004,'Grip ribs')
 for j in [-1,0,1]:box(x+j*.028,yy,zz+.007,.011,.059,.004,'Graphite composite')
 for u in [-1,1]:
  box(x,yy+u*.045,zz,.053,.005,.008,'Amber reflector')
  for j in [-1,0,1]:tube((x+j*.030,yy+u*.032,zz+.006),(x+j*.030,yy+u*.032,zz+.013),.0019,'Pedal pins',8)
# Small original geometric head-tube badge, attached to front surface.
mesh('Orange artwork',[(0,.416,.869),(.012,.410,.854),(0,.416,.837),(-.012,.410,.854)],[(0,1,2,3)])
# Batched mesh construction for efficient rendering.
for (m,sm),(v,f) in B.items():
 if not v:continue
 data=bpy.data.meshes.new(m+' geometry');data.from_pydata(v,[],f);data.update();ob=bpy.data.objects.new(m+(' curves' if sm else ' details'),data);bpy.context.collection.objects.link(ob);ob.data.materials.append(materials[m])
 if sm:
  for p in data.polygons:p.use_smooth=True
# Subtle original wordmarks, engraved-look geometric type on both sides of the frame.
def label(text,loc,size,side,direction=(0,.73,.68),mat='Silver print'):
 curve=bpy.data.curves.new('Original lettering','FONT');curve.body=text;curve.size=size;curve.align_x='CENTER';curve.align_y='CENTER';curve.extrude=.00022;curve.resolution_u=3
 ob=bpy.data.objects.new(text,curve);bpy.context.collection.objects.link(ob);ob.location=loc
 a=Vector(direction).normalized()*side;n=Vector((side,0,0));v=n.cross(a).normalized();ob.rotation_euler=Matrix((a,v,n)).transposed().to_euler();ob.data.materials.append(materials[mat]);bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.convert(target='MESH');ob.select_set(False)
for s in [-1,1]:
 label('SOLSTICE',(s*.041,.149,.551),.032,s,(0,.72,.69),'Silver print')
 label('TRAIL',(s*.035,-.052,.803),.013,s,(0,1,.28),'Lime pinline')
# Consistent normals and reduced duplicate vertices.
import bmesh
for ob in bpy.context.scene.objects:
 if ob.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.000025);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(ob.data);bm.free()
# Save standalone original source model and export GLB. Blender +Y -> glTF -Z.
scene=bpy.context.scene;scene['asset']='Solstice Cycle · Mountain Bicycle';scene['version']='0.3.0';scene['purpose']='Fictional civilian static game art; no functional simulation';scene['author']='AtlasForge original procedural art'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'solstice-cycle.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'solstice-cycle.glb'),export_format='GLB',export_yup=True,export_animations=False,export_apply=True,export_normals=True,export_materials='EXPORT',export_cameras=False,export_lights=False)
f=os.path.join(OUT,'solstice-cycle.glb');d=open(f,'rb').read();assert struct.unpack_from('<4sII',d)==(b'glTF',2,len(d));n,typ=struct.unpack_from('<II',d,12);assert typ==0x4e4f534a;g=json.loads(d[20:20+n]);tris=verts=prim=0
for m in g['meshes']:
 for p in m['primitives']:
  assert p.get('mode',4)==4;verts+=g['accessors'][p['attributes']['POSITION']]['count'];tris+=g['accessors'][p['indices']]['count']//3;prim+=1
coords=[]
for ob in bpy.context.scene.objects:
 if ob.type=='MESH':coords.extend(ob.matrix_world@v.co for v in ob.data.vertices)
bounds=[[min(v[i] for v in coords) for i in range(3)],[max(v[i] for v in coords) for i in range(3)]]
stats={'name':'Solstice Cycle · Mountain Bicycle','version':'0.3.0','file':'solstice-cycle.glb','bytes':len(d),'sha256':hashlib.sha256(d).hexdigest(),'triangles':tris,'vertices':verts,'materials':len(g['materials']),'mesh_primitives':prim,'bbox_blender':bounds,'bbox_gltf':[[bounds[0][0],bounds[0][2],-bounds[1][1]],[bounds[1][0],bounds[1][2],-bounds[0][1]]],'dimensions':[bounds[1][i]-bounds[0][i] for i in range(3)],'front':'Blender +Y / glTF -Z'}
open(os.path.join(OUT,'solstice-cycle-stats.json'),'w').write(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2))
