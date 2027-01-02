"""Apex V12 v0.4.0: original fictional civilian angular exotic supercar exterior.
Unbranded, independently authored decorative game artwork. Blender +Y forward.
Run Blender in background to create editable source and optimized GLB:
  blender -b -t 4 --python build_apex.py
"""
import bpy, math, json, hashlib, struct, random
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi
out=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def mat(name,c,metal=0,rough=.45):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if 'metallic' in name or 'copper' in name or 'shoulder' in name:
  p.inputs['Coat Weight'].default_value=.38;p.inputs['Coat Roughness'].default_value=.19
 if name.startswith('Jewel'):
  p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=.5
 return m
paint=mat('Molten solar orange metallic',(.82,.115,.008),.56,.23)
gold=mat('Golden shoulder highlight',(.91,.18,.012),.56,.24)
darkOrange=mat('Burnt copper facets',(.42,.046,.007),.59,.28)
carbon=mat('Graphite carbon artwork',(.017,.020,.024),.25,.34)
carbonEdge=mat('Graphite polished edge',(.061,.065,.073),.52,.29)
intake=mat('Deep intake grille',(.014,.018,.021),.13,.54)
glass=mat('Tinted midnight blue glass',(.018,.042,.060),.24,.115)
glassBlue=mat('Windshield reflection',(.045,.091,.123),.32,.13)
glassDark=mat('Side privacy glazing',(.022,.050,.069),.22,.15)
rubber=mat('Satin tire rubber',(.025,.027,.029),.02,.82)
rubberSide=mat('Tire sidewall',(.035,.038,.041),.02,.70)
groove=mat('Tire tread shadow',(.012,.013,.015),.02,.83)
rim=mat('Forged anthracite wheels',(.085,.095,.118),.83,.19)
rimFace=mat('Machined titanium rim edge',(.32,.35,.39),.72,.23)
disc=mat('Brushed brake disc artwork',(.30,.32,.33),.82,.35)
red=mat('Vermilion brake accents',(.63,.035,.021),.55,.28)
chrome=mat('Satin exhaust trim',(.40,.44,.46),.9,.19)
lampDark=mat('Dark optical bezel',(.024,.031,.038),.42,.2)
lampGlass=mat('Crystal blue optical surface',(.18,.31,.36),.45,.15)
white=mat('Jewel ice white light',(.82,.95,1),.24,.17)
redLamp=mat('Jewel ruby red light',(.92,.022,.012),.34,.18)
amber=mat('Jewel amber marker',(.96,.28,.025),.22,.2)
silver=mat('Silver badge art',(.68,.72,.73),.84,.16)

def mesh(name,vs,fs,materials,ids=None,smooth=False):
 d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update();o=bpy.data.objects.new(name,d);scene.collection.objects.link(o)
 for m in materials:d.materials.append(m)
 for p in d.polygons:
  p.use_smooth=smooth
  if ids is not None:p.material_index=ids[p.index]
 return o

def recalc(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');o.select_set(False)
def bevel(o,w=.012,seg=2):
 if w:
  b=o.modifiers.new('Soft sculpted highlights','BEVEL');b.width=w;b.segments=seg;b.limit_method='ANGLE'
  n=o.modifiers.new('Weighted highlight normals','WEIGHTED_NORMAL');n.keep_sharp=True;n.weight=45
 return o
def box(name,loc,dim,m,be=.007,rot=None):
 x,y,z=[q/2 for q in dim];v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 o=mesh(name,v,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],[m]);o.location=loc
 if rot:o.rotation_euler=rot
 return bevel(o,be,2)
def solidpoly(name,points,m,thickness=.012,axis=(0,0,1),be=.004):
 p=[Vector(v)for v in points];off=Vector(axis).normalized()*thickness;n=len(p);vs=[tuple(v)for v in p]+[tuple(v+off)for v in p];fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
 for i in range(n):fs.append((i,(i+1)%n,(i+1)%n+n,i+n))
 return bevel(mesh(name,vs,fs,[m]),be,2)
def tube(name,pts,r,m,res=2):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=1;d.bevel_depth=r;d.bevel_resolution=res
 s=d.splines.new('POLY');s.points.add(len(pts)-1)
 for p,v in zip(s.points,pts):p.co=(*v,1)
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);d.materials.append(m);return o
def cyl(name,a,b,r,m,n=32):
 a,b=Vector(a),Vector(b);axis=(b-a).normalized();q=axis.to_track_quat('Z','Y');L=(b-a).length
 v=[]
 for z in [0,L]:
  for i in range(n):v.append(tuple(a+q@Vector((r*cos(i*2*pi/n),r*sin(i*2*pi/n),z))))
 f=[tuple(reversed(range(n))),tuple(n+i for i in range(n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 o=mesh(name,v,f,[m]);forpol=o.data.polygons
 for p in forpol:p.use_smooth=len(p.vertices)==4
 return o
def ringwheel(name,cx,cy,cz,profile,mats,ids=None,n=72):
 # profile in (axial coordinate, radius); circumferential static art.
 vs=[];fs=[];mi=[]
 for x,r in profile:
  for j in range(n):
   a=j*2*pi/n;vs.append((cx+x,cy+r*cos(a),cz+r*sin(a)))
 for i in range(len(profile)-1):
  for j in range(n):
   fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));mi.append((ids or [0]*len(profile))[i])
 return mesh(name,vs,fs,mats,mi,True)
# Longitudinal sculpted shoulder shoulders, angular front wedge, broad rear.
# Arbitrary scene art measurements, not manufacturer CAD.
stations=[(-2.43,.87,.61,.62),(-2.36,.98,.69,.70),(-2.18,1.02,.755,.745),(-1.95,1.052,.815,.80),(-1.70,1.064,.835,.80),(-1.48,1.067,.845,.815),(-1.20,1.052,.823,.77),(-.93,1.005,.775,.742),(-.60,.965,.711,.729),(-.08,.937,.675,.724),(.45,.949,.69,.735),(.88,.985,.731,.701),(1.13,1.034,.79,.69),(1.45,1.053,.805,.673),(1.72,1.044,.77,.625),(1.95,1.018,.705,.566),(2.12,.989,.629,.513),(2.31,.958,.512,.457),(2.43,.90,.424,.414)]
def cat(p0,p1,p2,p3,t):
 return .5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
def smooth_fields(rows,y):
 for i,(a,b) in enumerate(zip(rows,rows[1:])):
  if a[0]<=y<=b[0]:
   p0=rows[max(0,i-1)];p3=rows[min(len(rows)-1,i+2)];t=(y-a[0])/(b[0]-a[0])
   return tuple(max(min(a[k],b[k])-.016,min(max(a[k],b[k])+.016,cat(p0[k],a[k],b[k],p3[k],t))) for k in range(1,len(a)))
 return rows[-1][1:] if y>rows[-1][0] else rows[0][1:]
dense=[]
for a,b in zip(stations,stations[1:]):
 for i in range(8):
  y=a[0]+(b[0]-a[0])*i/8;dense.append((y,*smooth_fields(stations,y)))
dense.append(stations[-1])
def section(y):return smooth_fields(stations,y)
def top_samples(w,outer,top):
 # Broad upper plane crowns gently across the bonnet, with an outer sharp
 # shoulder crease rather than a separate bubble over each front wheel.
 return [(0,top+.009),(.20*w,top+.006),(.40*w,top-.002),(.57*w,top-.005+max(0,outer-top)*.13),(.73*w,outer+(top-outer)*.37),(.85*w,outer+.002),(.93*w,outer+.004),(.975*w,outer-.012),(.993*w,outer-.042),(w,max(.25,outer-.11))]
def smooth_xy(points,sub=3):
 out=[]
 for i,(a,b) in enumerate(zip(points,points[1:])):
  p0=points[max(0,i-1)];p3=points[min(len(points)-1,i+2)]
  for k in range(sub):
   t=k/sub;x=a[0]+(b[0]-a[0])*t;z=cat(p0[1],a[1],b[1],p3[1],t);out.append((x,z))
 out.append(points[-1]);return out
def hood_height(x,y):
 w,outer,top=section(y);a=abs(x);samples=smooth_xy(top_samples(w,outer,top),3)
 for (xa,za),(xb,zb) in zip(samples,samples[1:]):
  if xa<=a<=xb:return za+(zb-za)*(a-xa)/max(1e-8,xb-xa)
 return samples[-1][1]
def body_half(w,outer,top):
 low=[(0,.126),(.61*w,.112),(.84*w,.112),(.925*w,.135),(.969*w,.188),(.99*w,.26)]
 # Follow actual upper body with smooth subdivisions, then back to center hood.
 ridge=list(reversed(smooth_xy(top_samples(w,outer,top),3)))
 # side midsection rounds into the fender rather than forming faceted rectangular planes
 sideA=(.999*w,max(.265,outer-.18));sideB=ridge[0]
 mid=[(low[-1][0]+(sideA[0]-low[-1][0])*k/3,low[-1][1]+(sideA[1]-low[-1][1])*k/3)for k in range(1,4)]
 return low+mid+ridge
# closed cross section: low floor, faceted sills, wide shoulders and crowned hood.
v=[];f=[];ids=[]
# coefficients indicate x fraction, height blend between floor/outer shoulder/hood top.
for y,w,outer,top in dense:
 half=body_half(w,outer,top)
 v.extend([(x,y,z)for x,z in half]+[(-x,y,z)for x,z in reversed(half[1:-1])])
n=len(body_half(*dense[0][1:]))*2-2
for k in range(len(dense)-1):
 for j in range(n):
  f.append((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j))
  p=min(j,n-j-1);ids.append(2 if p<3 else 0)
f.extend([tuple(reversed(range(n))),tuple((len(dense)-1)*n+i for i in range(n))]);ids.extend([0,0])
body=mesh('Sculpted wedge body',v,f,[paint,gold,darkOrange],ids,True);recalc(body);print('BODY_BEFORE',len(body.data.vertices),len(body.data.polygons),flush=True)
# Open visual wheel arches cut from the body; decorative dark inner liners.
wheelY=[-1.48,1.45]
for s in [-1,1]:
 for y in wheelY:
  r=.390 if y<0 else .374
  cut=cyl('Temporary wheel arch', (s*.705,y,.365),(s*1.22,y,.365),r,carbon,64)
  bpy.context.view_layer.objects.active=body;mod=body.modifiers.new('Open wheel arch','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
  bpy.ops.object.modifier_apply(modifier=mod.name);print('ARCH',s,y,len(body.data.vertices),flush=True);assert len(body.data.vertices)>100; bpy.data.objects.remove(cut,do_unlink=True)
# Negative-space styling: cut shallow sealed recesses into the original static
# body mesh. The dark backing surfaces show real depth inside the exterior.
def cut_poly(label,points,offset):
 cutter=solidpoly(label,points,carbon,thickness=Vector(offset).length,axis=offset,be=0);recalc(cutter)
 bpy.context.view_layer.objects.active=body;mod=body.modifiers.new(label,'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
 bpy.ops.object.modifier_apply(modifier=mod.name);print('RECESS',label,len(body.data.vertices),flush=True);assert len(body.data.vertices)>100;bpy.data.objects.remove(cutter,do_unlink=True)
for sgn in [-1,1]:
 # Side recess ends before the rear arch, making the scoop a true inset.
 side=[(sgn*.825,-.04,.48),(sgn*.825,-.72,.685),(sgn*.825,-.995,.61),(sgn*.825,-.89,.30),(sgn*.825,-.48,.252),(sgn*.825,-.18,.30)]
 cut_poly('Temporary side styling recess',side,(sgn*.40,0,0))
 # The nose relief is formed as a sealed visual inset bezel below.
bevel(body,.0045,2)
# Dark underfloor and shaped splitters, separate distinct exterior materials.
solidpoly('Front sculpted lower lip',[(-1.002,2.17,.134),(-.913,2.423,.114),(-.61,2.465,.112),(.61,2.465,.112),(.913,2.423,.114),(1.002,2.17,.134),(.80,2.08,.145),(-.80,2.08,.145)],carbon,.045,(0,0,-1),.01)
solidpoly('Rear sculpted lower lip',[(-.89,-2.26,.125),(-.69,-2.44,.11),(.69,-2.44,.11),(.89,-2.26,.125),(.83,-2.09,.135),(-.83,-2.09,.135)],carbon,.045,(0,0,-1),.009)
box('Satin undertray artwork',(0,-.02,.145),(1.48,3.60,.095),carbon,.02)
# The tapered cabin is built as intentional angular panels, not a rectangular cap.
# rings contain shoulder, roof, taper sections. windshield at front y positive.
canopy=[(-1.42,.51,.790,.811),(-1.19,.60,.797,.865),(-.97,.65,.79,.985),(-.76,.66,.77,1.067),(-.53,.655,.755,1.102),(-.26,.642,.743,1.109),(.00,.62,.731,1.094),(.24,.633,.729,1.024),(.46,.656,.731,.925),(.70,.685,.726,.812),(.88,.69,.716,.724)]
def cabin_half(w,bottom,top):
 h=top-bottom
 pts=[(0,bottom),(.82*w,bottom),(.98*w,bottom+.02),(.985*w,bottom+.08*h),(.90*w,bottom+.48*h),(.79*w,bottom+.74*h),(.68*w,top-.015),(.43*w,top-.004),(.19*w,top),(0,top)]
 # Four continuous intermediary points smooth the windshield transverse roll.
 out=[]
 for a,b in zip(pts,pts[1:]):
  for k in range(3):
   t=k/3;out.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
 out.append(pts[-1]);return out
crows=[]
for a,b in zip(canopy,canopy[1:]):
 for i in range(7):
  y=a[0]+(b[0]-a[0])*i/7;crows.append((y,*smooth_fields(canopy,y)))
crows.append(canopy[-1])
cv=[];cf=[];cm=[]
for y,w,bottom,top in crows:
 half=cabin_half(w,bottom,top);cv.extend([(x,y,z)for x,z in half]+[(-x,y,z)for x,z in reversed(half[1:-1])])
cn=len(cabin_half(*crows[0][1:]))*2-2
for i in range(len(crows)-1):
 y=(crows[i][0]+crows[i+1][0])*.5
 for j in range(cn):
  cf.append((i*cn+j,i*cn+(j+1)%cn,(i+1)*cn+(j+1)%cn,(i+1)*cn+j))
  p=min(j,cn-j-1)
  # Integrated painted roof, tinted side window and curved windshield/rear glass.
  if p<6:mi=0
  elif p<9:mi=1
  elif p<19:mi=2 if -.99<y<.11 else 3
  elif -.85<y<.02:mi=0 if p>=23 else 2
  else:mi=3 if y>0 else 2
  cm.append(mi)
cf.extend([tuple(reversed(range(cn))),tuple((len(crows)-1)*cn+i for i in range(cn))]);cm.extend([2,3])
cabin=mesh('Curved panoramic canopy integrated roof',cv,cf,[paint,carbon,glassDark,glassBlue],cm,True);recalc(cabin);bevel(cabin,.002,2)
# Very fine flush pillar ribbons hug the canopy (no projecting tubular orange bars).
for side in [-1,1]:
 def cp(y,ratio=.925,offset=.006):
  w,bottom,top=smooth_fields(canopy,y);return (side*w*ratio,y,bottom+(top-bottom)*.48+offset)
 pass
 pts=[]
 for y in [.73,.62,.51,.40,.29,.18,.10]:
  w,bt,tp=smooth_fields(canopy,y);pts.append((side*w*.84,y,bt+(tp-bt)*.64+.008))
 pass
 pts=[]
 for y in [-1.32,-1.25,-1.15,-1.05,-.96,-.88,-.79]:
  w,bt,tp=smooth_fields(canopy,y);pts.append((side*w*.84,y,bt+(tp-bt)*.64+.008))
 pass
 # Side window B pillar is a low relief dark line along the inclined window.
 w,bt,tp=smooth_fields(canopy,-.42)
 pass
# Side character line and air-scoop art, separate angular black surfaces.
for s in [-1,1]:
 def pt(x,y,z):return (s*x,y,z)
 def surf(y,z,extra=.009):
  w,o,t=section(y);return (s*(w+extra),y,z)
 # Real angular side inlet reveals a layered inset and darker inner ribs.
 solidpoly('Deep side intake backing',[pt(.834,-.045,.48),pt(.834,-.72,.680),pt(.834,-.985,.604),pt(.834,-.884,.308),pt(.834,-.48,.26),pt(.834,-.18,.307)],intake,.004,(s,0,0),.003)
 for k in range(7):
  y=-.86+k*.106
  tube('Side inlet recessed diagonal ribs',[(s*.846,y,.33),(s*.846,y-.12,.52)],.008,carbonEdge,2)
 # Inlet's diagonal blade and contrast carbon lower rocker give the side a
 # genuine silhouette. Shapes run along the actual shell, not outside it.
 solidpoly('Sculptural side lower carbon blade',[pt(.935,.76,.175),pt(.959,.44,.17),pt(.949,-.11,.15),pt(.997,-.86,.16),pt(1.04,-1.07,.215),pt(.978,-.83,.259),pt(.945,-.12,.255),pt(.944,.51,.236)],carbon,.012,(s,0,0),.008)
 solidpoly('Copper rocker highlight',[pt(.946,.62,.242),pt(.952,.34,.245),pt(.973,-.26,.251),pt(1.00,-.78,.279),pt(.989,-.81,.29),pt(.96,-.25,.272),pt(.942,.34,.264)],darkOrange,.004,(s,0,0),.004)
 # A sharp rising edge above the side ingress connects the shoulder to the rear.
 tube('Upper metallic character edge',[(s*.966,.73,.633),(s*.942,.35,.63),(s*.949,-.07,.635),(s*.975,-.47,.682),(s*1.006,-.88,.737)],.0055,gold,2)
 # Actual shell side profile inverse for nearly flush door seams and handle.
 def shell_side(y,z):
  w,o,t=section(y);h=body_half(w,o,t);xs=[]
  for (x1,z1),(x2,z2) in zip(h,h[1:]):
   if min(z1,z2)-1e-8<=z<=max(z1,z2)+1e-8 and abs(z2-z1)>1e-7:xs.append(x1+(x2-x1)*(z-z1)/(z2-z1))
  return max(xs) if xs else w*.98
 seam=[(.70,.59),(.64,.43),(.55,.32),(.37,.255),(-.34,.248),(-.46,.315),(-.08,.583)]
 tube('Fine independent door seam',[(s*(shell_side(y,z)+.003),y,z)for y,z in seam],.0027,carbon,2)
 hx=s*(shell_side(-.09,.608)+.009)
 box('Flush satin door handle',(hx,-.09,.608),(.018,.145,.024),carbonEdge,.004)
 # Aerodynamic mirror pods: smooth taper generated, not box props.
 cyl('Mirror support',(s*.63,.33,.81),(s*.856,.335,.822),.020,carbon,12)
 def ellipsoid(name,loc,radii,material,N=36,M=16):
  vs=[];fs=[]
  for i in range(M+1):
   t=pi*i/M
   for j in range(N):
    a=2*pi*j/N;vs.append((loc[0]+radii[0]*sin(t)*cos(a),loc[1]+radii[1]*sin(t)*sin(a),loc[2]+radii[2]*cos(t)))
  for i in range(M):
   for j in range(N):fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
  return mesh(name,vs,fs,[material],smooth=True)
 ellipsoid('Sculpted mirror pod',(s*.903,.345,.834),(.12,.068,.040),paint)
 ellipsoid('Mirror reflective inset',(s*.915,.292,.834),(.082,.014,.028),glassBlue,24,12)
# Front jewel lamp graphics and polygonal dark housings; no borrowed logos or exact lamp symbols.
for s in [-1,1]:
 def q(x,y,z):return(s*x,y,z)
 def lamp(x,y,offset=.006):return q(x,y,hood_height(x,y)+offset)
 # Original, broader polygonal optics inspired by the angular exotic design
 # language; the custom running-light motif is not copied from a production car.
 p0=(.475,2.31);p1=(.906,2.20);p2=(.948,1.93);p3=(.62,2.20)
 def map_lamp(u,t,offset):
  x=(p0[0]*(1-u)+p1[0]*u)*(1-t)+(p3[0]*(1-u)+p2[0]*u)*t
  y=(p0[1]*(1-u)+p1[1]*u)*(1-t)+(p3[1]*(1-u)+p2[1]*u)*t
  return lamp(x,y,offset)
 def lamp_patch(name,material,margin,offset):
  verts=[];faces=[]
  for i in range(15):
   t=margin+(1-2*margin)*i/14
   for j in range(9):
    u=margin+(1-2*margin)*j/8;verts.append(map_lamp(u,t,offset))
  for i in range(14):
   for j in range(8):faces.append((i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j))
  return mesh(name,verts,faces,[material],smooth=True)
 lamp_patch('Broad angular low-profile optical bezel',lampDark,0,.0065)
 lamp_patch('Smoked polyhedral headlamp lens',lampDark,.07,.009)
 # two LED branches meet at inward jewel; lower run and fork form distinctive sharp Y-like motif.
 def line(name,coords,r,mat):
  pts=[]
  for a,b in zip(coords,coords[1:]):
   for i in range(7):
    t=i/7;pts.append(map_lamp(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,.018))
  pts.append(map_lamp(coords[-1][0],coords[-1][1],.018));tube(name,pts,r,mat,3)
 line('Original angular white LED sweep',[(.09,.24),(.48,.22),(.83,.27),(.86,.85)],.0085,white)
 line('Second LED fork',[(.66,.25),(.67,.66),(.58,.85)],.005,white)
 # Recessed crystal islands behind the signature for visible optical detail.
 for u in [.40,.54,.67]:
  a=map_lamp(u,.65,.014)
  box('Small optical jewel',a,(.029,.026,.010),white,.004)
 # Large angular front intake with real beveled dark surround and inset shadow.
 shape=[(.20,.164),(.838,.164),(.886,.261),(.803,.338),(.43,.354),(.25,.285)]
 center=(.53,.26);outer=[(center[0]+(x-center[0])*1.10,center[1]+(z-center[1])*1.09)for x,z in shape]
 vs=[q(x,2.432,z)for x,z in outer]+[q(x,2.462,z)for x,z in outer]+[q(x,2.448,z)for x,z in shape]+[q(x,2.433,z)for x,z in shape]
 m=len(shape);ff=[];im=[]
 for k in range(3):
  for i in range(m):ff.append((k*m+i,k*m+(i+1)%m,(k+1)*m+(i+1)%m,(k+1)*m+i));im.append(0 if k==0 else 1)
 mesh('Front angular inset fascia depth',vs,ff,[darkOrange,carbon],im,True)
 solidpoly('Large shadowed intake backing',[q(x,2.435,z)for x,z in shape],intake,.003,(0,1,0),.002)
 for j in range(11):
  x=.325+j*.041
  tube('Deep front grille vertical detail',[q(x,2.442,.206),q(x+.034,2.442,.302)],.0055,carbonEdge,1)
 # diagonal splitter vane gives the visible intake a coherent muscular design.
 solidpoly('Front sculptural diagonal air blade',[q(.24,2.452,.178),q(.34,2.456,.182),q(.66,2.456,.356),q(.59,2.452,.362)],carbonEdge,.006,(0,1,0),.003)
 # hood sculpted line sweeps toward windshield
 tube('Hood chamfer highlight',[lamp(x,y,.007) for x,y in [(.39,2.28),(.35,2.03),(.32,1.75),(.32,1.41),(.35,1.13),(.44,.9)]],.0027,darkOrange,2)
solidpoly('Central broad lower intake',[(-.21,2.438,.16),(.21,2.438,.16),(.19,2.444,.295),(-.19,2.444,.295)],carbon,.010,(0,1,0),.006)
# Surface-following trim on the bonnet and rear deck.
def conform_patch(name, corners, sign, material, off=.008, nx=12, ny=24):
 ps=[];fs=[]
 for j in range(ny+1):
  t=j/ny
  for i in range(nx+1):
   u=i/nx
   x=(corners[0][0]*(1-u)+corners[1][0]*u)*(1-t)+(corners[3][0]*(1-u)+corners[2][0]*u)*t
   y=(corners[0][1]*(1-u)+corners[1][1]*u)*(1-t)+(corners[3][1]*(1-u)+corners[2][1]*u)*t
   ps.append((sign*x,y,hood_height(x,y)+off))
 for j in range(ny):
  for i in range(nx):
   k=j*(nx+1)+i;fs.append((k,k+1,k+nx+2,k+nx+1))
 return mesh(name,ps,fs,[material],smooth=True)
for sign in [-1,1]:
 conform_patch('Contoured dark bonnet inset',[(.39,1.16),(.53,1.13),(.51,1.42),(.43,1.64)],sign,carbon,.009)
# Original badge motif, not a real logo.
solidpoly('Apex badge abstract diamond',[(x,y,hood_height(x,y)+.007) for x,y in [(0,2.07),(.034,2.11),(0,2.145),(-.034,2.11)]],silver,.003,(0,0,1),.003)
# Rear view: integrated lip, wide satin carbon fascia, distinctive thin
# diamond-tail light motif, sculpted diffuser and dark hexagonal art apertures.
for s in [-1,1]:
 def q(x,y,z):return(s*x,y,z)
 def rearpt(x,y,offset=.008):return q(x,y,hood_height(x,y)+offset)
 # Twin recessed-looking rear cover slats, fitted to the actual upper surface.
 panel=[(.15,-1.19),(.56,-1.20),(.65,-1.90),(.22,-2.10)]
 conform_patch('Rear dark dorsal intake',panel,s,carbon,.009)
 for i in range(8):
  yy=-1.30-i*.080
  tube('Rear deck dark fin',[rearpt(.23+.30*k/16,yy-.05*k/16,.017)for k in range(17)],.006,carbonEdge,2)
 # Cohesive dark rear lower fascia and broad angular shoulder frame.
 solidpoly('Rear black fascia wing',[q(.105,-2.434,.265),q(.80,-2.434,.28),q(.817,-2.434,.54),q(.61,-2.434,.575),q(.22,-2.434,.548)],carbon,.008,(0,-1,0),.006)
 solidpoly('Rear red optical inset',[q(.27,-2.447,.47),q(.72,-2.447,.48),q(.785,-2.447,.53),q(.68,-2.447,.56),q(.36,-2.447,.545)],lampDark,.004,(0,-1,0),.003)
 # original red blade and diamond-like branches.
 tube('Rear red optical blade',[q(.30,-2.455,.505),q(.55,-2.455,.51),q(.73,-2.455,.527)],.011,redLamp,3)
 for x in [.43,.55,.67]:
  tube('Rear diamond red jewel',[q(x-.034,-2.457,.491),q(x,-2.457,.530),q(x+.040,-2.457,.503)],.007,redLamp,2)
 # Broad black diffuser volumes and strong vertical fins.
 solidpoly('Rear aero diffuser side',[q(.24,-2.438,.14),q(.79,-2.438,.14),q(.85,-2.438,.32),q(.63,-2.438,.35),q(.28,-2.438,.286)],carbon,.012,(0,-1,0),.008)
 for i in range(4):
  x=s*(.21+i*.16)
  solidpoly('Rear diffuser sculpted vertical fin',[(x,-2.448,.105),(x,-2.07,.132),(x,-2.07,.226),(x,-2.46,.259)],carbonEdge,.025,(s,0,0),.004)
 # A small inactive metallic aperture art pair near center.
 x=s*.15;z=.396
 cyl('Decorative center rear aperture rim',(x,-2.42,z),(x,-2.463,z),.069,chrome,12)
 cyl('Dark sealed aperture face',(x,-2.465,z),(x,-2.469,z),.052,intake,12)
 # Integrated monochrome tail lip: part of body silhouette, no tall spoiler.
 tube('Low integrated rear deck lip',[rearpt(.84*i/24,-2.34,.008)for i in range(25)],.012,carbon,3)
solidpoly('Rear center satin strip',[(-.12,-2.438,.468),(.12,-2.438,.468),(.14,-2.438,.52),(-.14,-2.438,.52)],carbonEdge,.004,(0,-1,0),.004)
# Four detailed wheels: modeled tire sidewall, tread art, alloy split-spokes and brake disks.
for s in [-1,1]:
 for yy in wheelY:
  rear=yy<0;R=.365 if rear else .347;bc=s*.867;zc=R+.018
  # tire shape with dozens of curved longitudinal rings, detailed shoulders and relief
  prof=[(-.142,R*.76),(-.142,R*.87),(-.133,R*.94),(-.117,R*.985),(-.086,R),(.086,R),(.117,R*.985),(.133,R*.94),(.142,R*.87),(.142,R*.76),(-.142,R*.76)]
  tire=ringwheel('Sculpted tire rubber and sidewall',bc,yy,zc,prof,[rubber,rubberSide],[1,1,0,0,0,0,0,1,1,0],96)
  # Three thin grooves placed circumferentially across tread; fine sidewall ring.
  for u in [-.072,0,.072]:
   ringwheel('Circumferential tread groove',bc,yy,zc,[(u-.012,R+.001),(u-.005,R+.003),(u+.005,R+.003),(u+.012,R+.001)],[groove],n=96)
  for u in [-.138,.138]:
   ringwheel('Sidewall brushed ring',bc,yy,zc,[(u,R*.80),(u+s*.003,R*.83),(u,R*.85)],[rubberSide],n=80)
  # Subtle sidewall relief segments and fine shallow radial bands.
  facePos=bc+s*.143
  for k in range(12):
   a=2*pi*k/12
   pts=[(facePos,yy+R*.875*cos(a+j*.035),zc+R*.875*sin(a+j*.035))for j in range(4)]
   tube('Matte rubber sidewall relief',pts,.0025,rubberSide,1)
  # Angular tread relief pattern, batched geometry, on outer curve. No physics.
  vs=[];fs=[]
  for j in range(64):
   a=j*2*pi/64
   for lane in [-1,1]:
    th=a+lane*.026;u=lane*.046
    for xa,aa in [(u-.034,th-.028),(u+.034,th-.01),(u+.034,th+.009),(u-.034,th-.012)]:
     vs.append((bc+xa,yy+(R+.002)*cos(aa),zc+(R+.002)*sin(aa)))
    k=len(vs)-4;fs.append((k,k+1,k+2,k+3))
  mesh('Diagonal tire tread accents',vs,fs,[groove],smooth=True)
  faceX=bc+s*.148
  rr=R*.785
  ringwheel('Alloy rim barrel',bc,yy,zc,[(-.128,rr),(-.128,rr+.016),(.128,rr+.016),(.128,rr)],[rim],n=96)
  for u in [-.139,.139]:
   ringwheel('Machined wheel lip',bc,yy,zc,[(u,rr-.014),(u+s*.006,rr+.004),(u,rr+.017),(u-s*.012,rr+.019)],[rimFace],n=96)
  # Brake disc artwork behind spokes and subtle perforated visual details.
  axle=(bc+s*.085,yy,zc)
  cyl('Brake rotor art',(bc+s*.063,yy,zc),(bc+s*.088,yy,zc),rr*.82,disc,72)
  ringwheel('Rotor edge highlight',bc,yy,zc,[(s*.088,rr*.72),(s*.090,rr*.80),(s*.088,rr*.82)],[chrome],n=96)
  for j in range(28):
   a=2*pi*j/28
   cyl('Rotor artwork drill pattern', (bc+s*.091,yy+rr*.68*cos(a),zc+rr*.68*sin(a)),(bc+s*.094,yy+rr*.68*cos(a),zc+rr*.68*sin(a)),.010,carbon,8)
  box('Sculpted bright brake accent',(bc+s*.092,yy+.128,zc+.048),(.063,.092,.151),red,.018,(0,0,s*.13))
  # Ten distinctive split V spokes, layered polished edge and dark face.
  for j in range(5):
   a=2*pi*j/5
   for branch in [-1,1]:
    def polar(r,angle,x):return(faceX+x,yy+r*cos(angle),zc+r*sin(angle))
    points=[polar(rr*.19,a+branch*.065,0),polar(rr*.34,a+branch*.18,0),polar(rr*.89,a+branch*.245,0),polar(rr*.965,a+branch*.125,0),polar(rr*.65,a+branch*.025,0),polar(rr*.31,a-branch*.065,0)]
    solidpoly('Forged alloy split spoke',points,rim,.012,(-s,0,0),.0045)
    tube('Machined spoke highlight',[polar(rr*.38,a+branch*.12,s*.004),polar(rr*.87,a+branch*.21,s*.004)],.0075,rimFace,2)
  cyl('Wheel center sculpted hub',(faceX-s*.015,yy,zc),(faceX+s*.018,yy,zc),rr*.23,rim,36)
  cyl('Wheel center emblem blank',(faceX+s*.019,yy,zc),(faceX+s*.023,yy,zc),rr*.091,carbon,24)
  for i in range(5):
   a=i*2*pi/5
   cyl('Polished decorative lug',(faceX+s*.020,yy+rr*.153*cos(a),zc+rr*.153*sin(a)),(faceX+s*.027,yy+rr*.153*cos(a),zc+rr*.153*sin(a)),.012,rimFace,12)
# Flat masked side glass silhouette and rear small badge art intentional no official logos.
for x in [-.055,0,.055]:
 box('Original abstract rear badge',(x,-2.414,.645),(.037,.012,.019),silver,.0015)
# save editable scene, then material-batch only exported copy.
bpy.context.view_layer.update()
source=out/'apex-v12.blend';dest=out/'apex-v12.glb';bpy.ops.wm.save_as_mainfile(filepath=str(source))
bpy.ops.object.select_all(action='DESELECT')
objects=[ob for ob in scene.objects if ob.type in ('MESH','CURVE','FONT')]
for ob in objects:ob.select_set(True)
bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.select_all(action='DESELECT')
groups={}
for ob in list(scene.objects):
 if ob.type=='MESH':
  k=tuple(m.name if m else 'none' for m in ob.data.materials);groups.setdefault(k,[]).append(ob)
for key,objs in groups.items():
 for ob in objs:ob.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 if len(objs)>1:bpy.ops.object.join()
 ob=bpy.context.view_layer.objects.active;ob.name='Static exterior | '+' / '.join(key);ob.select_set(False)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_extras=False)
b=dest.read_bytes();size,kind=struct.unpack_from('<I4s',b,12);j=json.loads(b[20:20+size]);assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b)
tris=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']if p.get('mode',4)==4)
bounds=[ob.matrix_world@v.co for ob in scene.objects if ob.type=='MESH'for v in ob.data.vertices]
mins=[min(v[i]for v in bounds)for i in range(3)];maxs=[max(v[i]for v in bounds)for i in range(3)]
assert not j.get('animations') and not j.get('skins')
stats={'version':'0.4.0','slug':'apex-v12','name':'Apex V12 · Lamborghini-inspired Supercar','asset':dest.name,'source':source.name,'generator':Path(__file__).name,'triangles':tris,'meshes':len(j['meshes']),'materials':len(j['materials']),'blender_bounds':[mins,maxs],'gltf_bounds':[[mins[0],mins[2],-maxs[1]],[maxs[0],maxs[2],-mins[1]]],'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'static_art':True,'front':'Blender +Y / glTF -Z'}
(out/'stats.json').write_text(json.dumps(stats,indent=2)+'\n');print('APEX_STATS',json.dumps(stats),flush=True)
