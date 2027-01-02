"""Prism Raven — original static civilian sport-motorcycle exterior artwork.
Run: blender -b -t 3 --python build_raven.py. Blender +Y front; GLB -Z front and Y up.
All dimensions are arbitrary visual scene units, not engineering or functional parts.
"""
import bpy,math,hashlib,json,bmesh
from mathutils import Vector,Matrix
from collections import defaultdict
from pathlib import Path
OUT=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
def lin(h):
 c=[int(h[i:i+2],16)/255 for i in range(0,6,2)];return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c)
M={}
for n,h,r,met in [('orange','B51E2C',.30,.42),('orange_deep','6E1824',.39,.30),('paint','26323A',.39,.37),('paint_light','697982',.43,.42),('silver','B6C2C7',.37,.55),('graphite','20292F',.42,.28),('carbon','10181F',.68,.06),('tire','292C2C',.9,.0),('rubber_dark','101618',.92,.0),('rim','333E47',.29,.66),('rimhighlight','75838B',.26,.75),('steel','AAB7B9',.31,.72),('blacksteel','38434B',.36,.61),('gold','AD905D',.31,.66),('glass','13252E',.21,.32),('glasslight','648C9B',.20,.35),('headlight','D3E8E9',.24,.14),('lamp_smoke','304B55',.24,.32),('redlight','C72A31',.25,.15),('white','F1EAD9',.40,.10),('seat','20282C',.88,.0),('seatline','726F61',.8,.03),('bronze','74584B',.44,.5)]:
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*lin(h),1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=met;M[n]=m
# Each decorative material batch is one efficient draw call.
B=defaultdict(lambda:[[],[]]);smooth_mats={'tire','rim','steel','gold','glass','glasslight','bronze','blacksteel'}
def poly(m,v,f):
 verts,faces=B[m];i=len(verts);verts.extend([tuple(p) for p in v]);faces.extend([tuple(i+j for j in face) for face in f])
def box(m,x,y,z,w,l,h):
 a,b,c=w/2,l/2,h/2;poly(m,[(x+dx*a,y+dy*b,z+dz*c) for dz in (-1,1) for dy in (-1,1) for dx in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
def rod(m,a,b,r1,r2=None,n=12):
 a,b=Vector(a),Vector(b);d=b-a
 if d.length<1e-7:return
 d=d.normalized();u=d.cross(Vector((0,0,1)) if abs(d.z)<.97 else Vector((1,0,0))).normalized();v=d.cross(u).normalized();r2=r1 if r2 is None else r2;verts=[tuple(p+r*(math.cos(k*math.tau/n)*u+math.sin(k*math.tau/n)*v)) for p,r in [(a,r1),(b,r2)] for k in range(n)];faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)];poly(m,verts,faces)
def path(m,pts,r,n=8):
 for a,b in zip(pts,pts[1:]):rod(m,a,b,r,n=n)
def lathe(m,y,z,profile,n=96):
 verts=[(x,y+r*math.cos(j*math.tau/n),z+r*math.sin(j*math.tau/n)) for x,r in profile for j in range(n)];k=len(profile);f=[(i*n+j,i*n+(j+1)%n,((i+1)%k)*n+(j+1)%n,((i+1)%k)*n+j) for i in range(k) for j in range(n)];poly(m,verts,f)
def wedge_x(m,x0,x1,yz):
 n=len(yz);v=[(x,y,z) for x in (x0,x1) for y,z in yz];f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)];poly(m,v,f)
def smooth_loft(name,secs,mats,selector=None,n=24):
 # Sections are (longitudinal y, half width, center height, half height).
 verts=[]
 for y,w,z,h in secs:
  for j in range(n):
   a=j*math.tau/n;verts.append((w*math.cos(a),y,z+h*math.sin(a)))
 f=[];mi=[]
 for i in range(len(secs)-1):
  for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));mi.append(selector(i,j,n) if selector else 0)
 f.extend([tuple(range(n-1,-1,-1)),tuple(range((len(secs)-1)*n,len(secs)*n))]);mi.extend([0,0]);me=bpy.data.meshes.new(name);me.from_pydata(verts,[],f);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for m in mats:me.materials.append(M[m])
 for p,i in zip(me.polygons,mi):p.material_index=i;p.use_smooth=True
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();return ob
# Front and rear wheels, broad rear silhouette, rounded carcasses and ornamental tread.
for wheel,y,z,r,w in [('front',.69,.315,.315,.125),('rear',-.72,.326,.326,.185)]:
 h=w/2;rin=r-.085;profile=[(-h*.89,rin),(-h*.99,r-.056),(-h*.93,r-.034),(-h*.67,r-.013),(-h*.33,r-.0025),(0,r),(h*.33,r-.0025),(h*.67,r-.013),(h*.93,r-.034),(h*.99,r-.056),(h*.89,rin),(0,rin-.007)]
 lathe('tire',y,z,profile,112)
 # Visual tire tread marks: dark diagonal artwork conforming to the rounded outer arc.
 for j in range(92):
  a=j*math.tau/92
  for side in (-1,1):
   x1=side*h*.04;x2=side*h*.81;rr1=r+.0007;rr2=r-.021
   a2=a+side*.072
   v=[(x1,y+rr1*math.cos(a-.015),z+rr1*math.sin(a-.015)),(x2,y+rr2*math.cos(a2-.018),z+rr2*math.sin(a2-.018)),(x2,y+rr2*math.cos(a2+.018),z+rr2*math.sin(a2+.018)),(x1,y+rr1*math.cos(a+.015),z+rr1*math.sin(a+.015))];poly('rubber_dark',v,[(0,1,2,3)])
 # Decorative sidewall embossing and fine circumferential highlight bands.
 for side in (-1,1):
  for rad in (r-.061,r-.067):lathe('rubber_dark',y,z,[(side*h*.992,rad-.0015),(side*h*.998,rad-.0015),(side*h*.998,rad+.0015),(side*h*.992,rad+.0015)],108)
  for k in range(44):
   a=k*math.tau/44;rad=r-.048;yy=y+rad*math.cos(a);zz=z+rad*math.sin(a)
   v=[(side*h*.992,yy+.003*math.sin(a),zz-.003*math.cos(a)),(side*h*.992,yy-.003*math.sin(a),zz+.003*math.cos(a)),(side*h*.997,yy-.006*math.sin(a)+.004*math.cos(a),zz+.006*math.cos(a)+.004*math.sin(a)),(side*h*.997,yy+.006*math.sin(a)+.004*math.cos(a),zz-.006*math.cos(a)+.004*math.sin(a))];poly('rubber_dark',v,[(0,1,2,3)])
 # Satin rim barrel, bright edge pinstripe; irregular split-spoke styling.
 rw=h*.78;ro=rin+.018;ri=rin-.018
 lathe('rim',y,z,[(-rw,ri),(-rw,ro),(-rw*.7,ro+.003),(rw*.7,ro+.003),(rw,ro),(rw,ri)],84)
 for side in (-1,1):lathe('orange',y,z,[(side*(rw+.002),ro-.012),(side*(rw+.002),ro-.008),(side*(rw+.004),ro-.008),(side*(rw+.004),ro-.012)],84)
 rod('rim',( -rw*.95,y,z),(rw*.95,y,z),.067,n=24);rod('steel',(-rw*.99,y,z),(rw*.99,y,z),.025,n=16)
 for k in range(6):
  for branch in (-1,1):
   a=(k*math.tau/6)+branch*.035;b=a+branch*.20
   yz=[(y+.048*math.cos(a-.105),z+.048*math.sin(a-.105)),(y+(ro-.008)*math.cos(b-.047),z+(ro-.008)*math.sin(b-.047)),(y+(ro-.008)*math.cos(b+.036),z+(ro-.008)*math.sin(b+.036)),(y+.065*math.cos(a+.09),z+.065*math.sin(a+.09))];wedge_x('rim',-rw*.48,rw*.48,yz)
 for side in (-1,1):
  dd=side*(h+.011 if wheel=='front' else h+.005);dr=.147 if wheel=='front' else .113;ir=dr*.79
  lathe('steel',y,z,[(dd-.0025,ir),(dd-.0025,dr),(dd+.0025,dr),(dd+.0025,ir)],84)
  lathe('blacksteel',y,z,[(dd-.004,ir*.74),(dd-.004,ir),(dd+.004,ir),(dd+.004,ir*.74)],72)
  for k in range(28):
   a=k*math.tau/28;rr=dr*.90;yy=y+rr*math.cos(a);zz=z+rr*math.sin(a);rod('blacksteel',(dd-side*.003,yy,zz),(dd+side*.0038,yy,zz),.0041,n=9)
  for k in range(6):
   a=k*math.tau/6;rr=ir*.9;yy=y+rr*math.cos(a);zz=z+rr*math.sin(a);rod('steel',(dd-side*.006,yy,zz),(dd+side*.009,yy,zz),.007,n=7)
# Continuous aerodynamic fairing: sharp modern shoulders, sculpted smooth shell,
# true side openings around a dark exterior engine, and a compact swept nose.
# All geometry is original visual artwork, not a structural design.
fair_sections=[(-.35,.068,.733,.51),(-.28,.112,.791,.408),(-.19,.165,.844,.338),(-.08,.209,.872,.305),(.04,.236,.884,.300),(.18,.245,.902,.317),(.32,.243,.929,.405),(.45,.227,.946,.537),(.57,.205,.946,.675),(.69,.178,.924,.725),(.80,.143,.887,.749),(.90,.099,.853,.766),(.98,.046,.826,.784),(1.018,.011,.812,.799)]
rings=[]
for yy,ww,top,bot in fair_sections:
 h=top-bot
 cross=[(-ww*.45,top),(ww*.45,top),(ww*.77,top-h*.045),(ww,top-h*.15),(ww*.97,top-h*.43),(ww*.82,bot+h*.26),(ww*.55,bot+h*.075),(ww*.22,bot),(-ww*.22,bot),(-ww*.55,bot+h*.075),(-ww*.82,bot+h*.26),(-ww*.97,top-h*.43),(-ww,top-h*.15),(-ww*.77,top-h*.045)]
 rings.append([(x,yy,z) for x,z in cross])
n=14;verts=[v for rr in rings for v in rr];faces=[];inds=[]
for i in range(len(rings)-1):
 for j in range(n):
  # An open mid/lower fairing aperture is actual negative geometry, not a fake black decal.
  if 2<=i<=5 and j in (4,5,9,10):continue
  faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));inds.append(1 if j in (4,5,6,7,8,9,10) else 2 if j in (3,11) and i<7 else 0)
faces.extend([tuple(range(n-1,-1,-1)),tuple(range((len(rings)-1)*n,len(rings)*n))]);inds.extend([1,1]);me=bpy.data.meshes.new('Raven continuous aerodynamic exterior');me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new('Sculpted V3 supersport fairing',me);bpy.context.collection.objects.link(ob)
for m in ('orange','graphite','orange_deep'):me.materials.append(M[m])
for f,ix in zip(me.polygons,inds):f.material_index=ix;f.use_smooth=True
# Fit precise graphic surfaces and lights to the actual loft edges, no detached decals.
def facepoint(i,edge,t,side,offset=.0012):
 a,b=(edge,edge+1) if side==1 else (15-edge,14-edge)
 va,vb=Vector(rings[i][a]),Vector(rings[i][b]);v=va.lerp(vb,t);v.x+=side*offset;v.z+=offset*.25;return tuple(v)
def ribbon(m,indices,edge,side,intervals,offset=.0012):
 v=[]
 for i,(a,b) in zip(indices,intervals):v.extend((facepoint(i,edge,a,side,offset),facepoint(i,edge,b,side,offset)))
 poly(m,v,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(len(indices)-1)])
for side in (-1,1):
 # Deep graphite opening lip and sculptural silver frame visible through aperture.
 jj=4 if side==1 else 11;kk=6 if side==1 else 9
 path('carbon',[rings[i][jj] for i in range(2,7)],.0037,10);path('carbon',[rings[i][kk] for i in range(2,7)],.0037,10)
 path('carbon',[rings[2][jj],rings[2][5 if side==1 else 10],rings[2][kk]],.0037,10);path('carbon',[rings[6][jj],rings[6][5 if side==1 else 10],rings[6][kk]],.0037,10)
 # Fine flowing blade and contrasting satin side line conform exactly to curved shoulder.
 ribbon('silver',list(range(1,10)),2,side,[(.80,.83),(.69,.76),(.59,.68),(.50,.60),(.43,.55),(.40,.50),(.47,.53),(.59,.64),(.68,.70)])
 ribbon('carbon',list(range(6,11)),3,side,[(.18,.25),(.25,.44),(.32,.53),(.43,.61),(.51,.54)])
 # Angular layered intake artwork on forward shoulder, within the integrated cowl.
 ribbon('carbon',list(range(7,10)),4,side,[(.28,.45),(.23,.68),(.46,.58)],.002)
 for i in range(7,9):
  for t in (.4,.53):
   a=Vector(facepoint(i,4,t,side,.003));b=Vector(facepoint(i+1,4,t+.04,side,.003));rod('blacksteel',a,b,.0021,n=8)
 # Smoked twin lamp housings forward, narrow white LED signatures, not big pale panels.
 ribbon('carbon',list(range(9,14)),2,side,[(.66,.73),(.39,.85),(.30,.82),(.21,.70),(.41,.56)],.0024)
 ribbon('lamp_smoke',list(range(9,14)),2,side,[(.68,.71),(.44,.79),(.35,.75),(.27,.64),(.44,.54)],.0030)
 ribbon('headlight',list(range(9,14)),2,side,[(.68,.69),(.46,.52),(.38,.44),(.30,.36),(.46,.48)],.0038)
 ribbon('glasslight',list(range(10,14)),2,side,[(.70,.75),(.66,.71),(.56,.59),(.50,.53)],.0038)
 # Sculpted black inlet below the lamps, dark inset with fine decorative transverse ribs.
 ribbon('carbon',list(range(10,14)),4,side,[(.32,.41),(.19,.72),(.22,.77),(.42,.56)],.0022)
 for i in (10,11,12):
  aa=Vector(facepoint(i,4,.4,side,.003));bb=Vector(facepoint(i,4,.63,side,.003));rod('blacksteel',aa,bb,.002,n=7)
# Sculpted central nose ridge and body-tone cockpit foundation, continuously attached.
poly('carbon',[(-.017,.997,.824),(-.008,1.021,.814),(.008,1.021,.814),(.017,.997,.824),(.025,.875,.876),(-.025,.875,.876)],[(0,1,2,3,4,5)])
smooth_loft('Integrated low cockpit base',[(.23,.049,.912,.026),(.34,.104,.956,.043),(.43,.127,.972,.037),(.52,.116,.962,.033),(.62,.093,.932,.024),(.70,.035,.923,.011)],['graphite'],n=26)
# Sculpted fuel-tank styling, high shoulder taper and contrasting cap.
tanksecs=[(-.405,.048,.78,.024),(-.325,.102,.806,.053),(-.23,.141,.832,.071),(-.13,.165,.859,.083),(-.03,.174,.876,.087),(.065,.163,.883,.081),(.15,.143,.876,.071),(.24,.103,.852,.052),(.33,.044,.833,.022),(.39,.012,.82,.01)]
smooth_loft('Sculpted fuel tank exterior',tanksecs,['orange','graphite'],lambda i,j,n:1 if math.sin((j+.5)*math.tau/n)<-.38 else 0,n=36)
# Compute graphic directly on the same discrete ellipse ring edges as smooth_loft.
def flush_ribbon(sections,side,n,lo,hi,material='silver'):
 verts=[]
 for k,(yy,w,zz,h) in enumerate(sections):
  l=lo+(hi-lo)*.45 if k in (0,len(sections)-1) else lo;u=lo+(hi-lo)*.55 if k in (0,len(sections)-1) else hi
  for deg in (l,u):
   a=deg/360*n;j=int(a);t=a-j;v0=j*math.tau/n;v1=(j+1)*math.tau/n
   x=w*((1-t)*math.cos(v0)+t*math.cos(v1));z=zz+h*((1-t)*math.sin(v0)+t*math.sin(v1));verts.append((side*(x+.0009),yy,z+.0004))
 poly(material,verts,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(len(sections)-1)])
for side in (-1,1):
 flush_ribbon(tanksecs[2:8],side,36,37,42,'silver')
 flush_ribbon(tanksecs[1:6],side,36,0,26,'carbon')
rod('blacksteel',(0,.03,.962),(0,.03,.970),.037,n=28);rod('steel',(0,.03,.970),(0,.03,.973),.029,n=24)
# Angular tail body and stepped seat, distinct tapered race silhouette.
tailsecs=[(-1.048,.012,.913,.009),(-.985,.052,.905,.021),(-.88,.087,.878,.031),(-.75,.114,.833,.039),(-.61,.133,.789,.043),(-.47,.118,.754,.034),(-.355,.056,.739,.018)]
smooth_loft('Tapered rear cowl',tailsecs,['orange','graphite'],lambda i,j,n:1 if math.sin((j+.5)*math.tau/n)<-.35 else 0,n=28)
for side in (-1,1):flush_ribbon(tailsecs[1:5],side,28,20,27,'silver')
smooth_loft('Rider saddle',[(-.82,.063,.877,.012),(-.74,.095,.866,.018),(-.61,.116,.822,.022),(-.48,.118,.790,.024),(-.36,.104,.78,.025),(-.29,.057,.787,.014)],['seat'],n=28)
smooth_loft('Rear pillion pad',[(-.975,.023,.923,.009),(-.918,.048,.926,.012),(-.85,.063,.902,.012),(-.80,.038,.877,.008)],['seat'],n=20)
# Sculpted texture seam and raised seat edge stripes.
for s in (-1,1):path('seatline',[(s*.074,-.77,.882),(s*.101,-.69,.855),(s*.111,-.56,.82),(s*.111,-.42,.804),(s*.078,-.32,.799)],.0026,6)
# Thin tail lamp wedge, license-display plate as abstract rectangle (no real identifiers).
box('redlight',-.023,-1.024,.914,.035,.012,.009);box('redlight',.023,-1.024,.914,.035,.012,.009)
# Small integrated dark tail undertray, visually continuous below elevated cowl.
smooth_loft('Tail undertray',[(-.99,.036,.881,.018),(-.86,.075,.84,.025),(-.71,.097,.798,.025),(-.49,.071,.751,.016)],['carbon'],n=20)
# Front fender, sculpted arc over tire, distinct orange crown.
cy=.69;cz=.315
for m,arange,width in [('orange',(.62,2.45),.071),('graphite',(.52,.62),.071),('graphite',(2.45,2.59),.071)]:
 a0,a1=arange;n=44;v=[]
 for i in range(n+1):
  a=a0+(a1-a0)*i/n
  for x,r in [(-width,.329),(-width*.85,.339),(0,.346),(width*.85,.339),(width,.329)]:v.append((x,cy+r*math.cos(a),cz+r*math.sin(a)))
 f=[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(n) for j in range(4)];poly(m,v,f)
# Static visual fork legs and frame struts, no functioning suspension geometry.
for s in (-1,1):
 x=s*.092;rod('steel',(x,.69,.315),(x,.545,.612),.015,.014,24);rod('gold',(x,.555,.594),(x,.425,.888),.021,.020,24);rod('blacksteel',(x,.69,.315),(x,.647,.41),.024,.022,20);rod('rim',(x,.548,.612),(x,.535,.64),.024,.023,20)
 wedge_x('blacksteel',min(s*.091,s*.141),max(s*.091,s*.141),[(-.752,.319),(-.44,.376),(-.23,.48),(-.22,.526),(-.32,.519),(-.51,.445),(-.74,.362)])
 wedge_x('rim',min(s*.141,s*.146),max(s*.141,s*.146),[(-.702,.343),(-.48,.409),(-.31,.478),(-.344,.484),(-.51,.445),(-.69,.373)])
 rod('rim',(s*.127,-.28,.525),(s*.127,-.68,.354),.018,.014,16)
 rod('steel',(s*.137,-.72,.326),(s*.149,-.72,.326),.017,n=16)
 wedge_x('rim',min(s*.115,s*.157),max(s*.115,s*.157),[(-.43,.718),(-.19,.596),(.13,.727),(.21,.766),(.06,.744),(-.19,.652),(-.42,.747)])
 path('blacksteel',[(s*.145,-.425,.72),(s*.15,-.19,.63),(s*.131,.12,.716)],.0085,12)
 rod('steel',(s*.149,-.19,.625),(s*.161,-.19,.625),.016,n=18)
 rod('blacksteel',(s*.15,-.21,.47),(s*.198,-.21,.47),.012,n=10);rod('rubber_dark',(s*.198,-.21,.47),(s*.233,-.21,.47),.015,n=12)
# Cohesive compact engine exterior styling, with sculpted cases exposed in the fairing recess.
smooth_loft('Dark engine case sculpture',[(-.30,.075,.455,.065),(-.24,.137,.464,.088),(-.12,.149,.486,.116),(.04,.139,.495,.105),(.15,.099,.524,.067),(.20,.037,.536,.025)],['blacksteel'],n=28)
for side in (-1,1):
 # Unified side cover and small dark fins integrated in the case, not isolated bright blocks.
 x=side*.132;rod('rim',(x-side*.012,-.18,.463),(x+side*.024,-.18,.463),.092,n=28);rod('blacksteel',(x+side*.024,-.18,.463),(x+side*.029,-.18,.463),.072,n=28)
 for k in range(8):
  a=k*math.tau/8;yy=-.18+.079*math.cos(a);zz=.463+.079*math.sin(a);rod('steel',(x+side*.027,yy,zz),(x+side*.031,yy,zz),.004,n=7)
 for i in range(8):
  zz=.449+i*.016;yy=.032-i*.006;box('blacksteel',side*.151,yy,zz,.019,.158,.008)
  box('steel',side*.162,yy,zz+.001,.003,.138,.0025)
 rod('blacksteel',(side*.105,.105,.39),(side*.155,.105,.39),.051,n=22);rod('steel',(side*.155,.105,.39),(side*.159,.105,.39),.035,n=22)
 # Small textured exterior trim guard with thin pin details.
 for j in range(9):box('rim',side*.148,-.01+j*.012,.598-j*.002,.016,.007,.038)
# Stylized swept exhaust sculpture on right side; closed cap only, no internals.
path('bronze',[(.09,.10,.365),(.117,-.035,.285),(.144,-.25,.273),(.168,-.38,.311)],.016,20)
rod('blacksteel',(.168,-.38,.311),(.185,-.442,.331),.031,.042,20);rod('steel',(.185,-.442,.331),(.223,-.727,.40),.043,.035,20);rod('rim',(.223,-.727,.40),(.228,-.772,.412),.035,.029,20);rod('carbon',(.228,-.772,.412),(.229,-.779,.414),.020,n=20);rod('carbon',(.19,-.472,.339),(.194,-.505,.347),.045,.044,20)
# Thin tinted windscreen: flowing, narrow, attached directly to cockpit foundation.
rows=[(.603,.105,.944,.021),(.552,.111,.979,.033),(.50,.105,1.018,.038),(.442,.088,1.058,.033),(.401,.067,1.088,.024),(.382,.053,1.103,.017)]
v=[];n=20
for yy,w,zz,curve in rows:
 for i in range(n+1):
  t=i*2/n-1;v.append((w*t,yy+curve*(1-t*t),zz-curve*.44*t*t))
f=[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(len(rows)-1) for j in range(n)]
poly('glass',v,f)
for side in (-1,1):path('graphite',[(side*w,yy,zz-curve*.44) for yy,w,zz,curve in rows],.003,8)
path('glasslight',[(x,y,z) for x,y,z in v[-(n+1):]],.0014,6)
box('graphite',0,.325,.969,.117,.058,.016);box('glasslight',0,.315,.979,.068,.023,.003)
# Handlebars and mirrors are static exterior cues only.
for s in (-1,1):
 rod('blacksteel',(s*.05,.31,.96),(s*.265,.26,.972),.011,n=12);rod('rubber_dark',(s*.215,.272,.970),(s*.276,.263,.974),.016,n=14)
 rod('steel',(s*.20,.31,.969),(s*.267,.337,.974),.0045,n=8)
 path('graphite',[(s*.128,.413,.954),(s*.215,.40,1.004),(s*.31,.394,1.031)],.007,12)
 # Mirror casing sculpted as a shallow faceted plate facing rider.
 cx=s*.313;yy=.389;zz=1.031;shape=[(-.046,-.010),(-.036,-.019),(.024,-.018),(.052,-.003),(.043,.013),(.016,.021),(-.03,.017),(-.052,.004)];mv=[(cx+s*dx*sc,yy+off,zz+dz*sc) for off,sc in [(-.017,.91),(-.009,1.),(.015,.92),(.026,.52)] for dx,dz in shape];mf=[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(3) for j in range(8)];mf.append(tuple(range(24,32)));poly('graphite',mv,mf);poly('glasslight',[(cx+s*dx*.82,yy-.0175,zz+dz*.82) for dx,dz in shape],[tuple(range(8))])
# Tiny decorative fairing seam relief on exact body surfaces and rear hugger.
for side in (-1,1):
 for i,t in [(2,.52),(4,.57),(6,.3),(8,.7)]:
  a=Vector(facepoint(i,3,t,side,.001));b=a+Vector((side*.004,0,0));rod('rim',a,b,.0035,n=9)
cy=-.72;cz=.326;v=[];nn=28
for i in range(nn+1):
 ang=.38+(1.42-.38)*i/nn
 for x,r in [(-.087,.34),(0,.349),(.087,.34)]:v.append((x,cy+r*math.cos(ang),cz+r*math.sin(ang)))
f=[(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j) for i in range(nn) for j in range(2)];poly('graphite',v,f)
# Brand badge text mounted on small angular logo blade, original fictional design.
def text(name,title,loc,size,side):
 cr=bpy.data.curves.new(name,'FONT');cr.body=title;cr.align_x='CENTER';cr.align_y='CENTER';cr.size=size;cr.extrude=.0007;cr.resolution_u=4;ob=bpy.data.objects.new(name,cr);bpy.context.collection.objects.link(ob);ob.location=loc;cr.materials.append(M['white']);ob.rotation_euler=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler() if side==1 else Matrix(((0,0,-1),(-1,0,0),(0,1,0))).to_euler();bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
for s in (-1,1):
 box('carbon',s*.169,-.095,.862,.003,.069,.018);text('Raven side badge '+str(s),'RAVEN',(s*.171,-.095,.862),.014,s)
# Commit batched static decorative geometry, smoothing circular trim.
for name,(verts,faces) in B.items():
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name.replace('_',' ').title(),me);bpy.context.collection.objects.link(ob);me.materials.append(M[name]);
 if name in smooth_mats:
  for f in me.polygons:f.use_smooth=True
models=[o for o in bpy.context.scene.objects if o.type=='MESH'];bpy.context.view_layer.update();pts=[o.matrix_world@Vector(v) for o in models for v in o.bound_box];minz=min(p.z for p in pts)
# Place actual lower wheel contact on ground, preserving all visual geometry.
for o in models:o.location.z-=minz
bpy.context.view_layer.update();pts=[o.matrix_world@Vector(v) for o in models for v in o.bound_box];mn=[min(p[i] for p in pts) for i in range(3)];mx=[max(p[i] for p in pts) for i in range(3)];bpy.ops.object.select_all(action='DESELECT')
for o in models:o.select_set(True)
p=OUT/'prism-raven.glb';bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',use_selection=True,export_yup=True,export_materials='EXPORT',export_animations=False)
stats={'slug':'prism-raven','name':'Prism Raven · Sport Motorcycle','art':'Prism Raven V3 reshaped original supersport exterior art, static civilian model','meshes':len(models),'triangles_source':sum(sum(max(0,len(x.vertices)-2) for x in o.data.polygons) for o in models),'bbox_gltf':{'min':[mn[0],mn[2],-mx[1]],'max':[mx[0],mx[2],-mn[1]],'size':[mx[0]-mn[0],mx[2]-mn[2],mx[1]-mn[1]]},'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};(OUT/'stats.json').write_text(json.dumps(stats,indent=2)+'\n');print('FINAL MODEL',json.dumps(stats),flush=True)
