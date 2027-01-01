import bpy, math, os, json, hashlib, struct
from mathutils import Vector, Matrix
from math import sin, cos, pi
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials): bpy.data.materials.remove(m)
# Original fictional civilian vehicle/passenger ferry exterior; no working systems.
P={
 'Navy hull':((.016,.075,.14),.27,.31),'Deep keel':((.09,.13,.16),.18,.51),'Waterline red':((.35,.071,.045),.12,.52),'Aqua trim':((.012,.55,.52),.30,.29),
 'Aqua shadow':((.012,.29,.31),.34,.42),'Waterline graphite':((.026,.036,.042),.18,.48),'Hull satin lip':((.09,.20,.26),.45,.34),'Hull ivory pinstripe':((.87,.91,.86),.12,.37),
 'Deck seam':((.25,.31,.33),.10,.78),'Deck promenade':((.33,.51,.50),.05,.58),'Glazed blue':((.027,.095,.16),.40,.15),'Glazed teal':((.042,.19,.23),.37,.17),'Glazed reflection':((.21,.40,.49),.31,.18),
 'Aluminum dark':((.19,.29,.33),.55,.34),'Weather canvas':((.10,.44,.42),.08,.65),'Seat cushion':((.16,.30,.36),.04,.72),'Seat upholstery amber':((.65,.34,.10),.07,.66),
 'Headlamp glass':((.82,.89,.93),.25,.17),'Brake lamp':((.65,.025,.018),.16,.22),'Tire sidewall':((.045,.052,.056),.05,.74),
 'Plant foliage':((.11,.32,.20),.02,.78),'Paint coral':((.83,.19,.092),.19,.35),'Paint cream':((.77,.76,.64),.15,.39),
 'Ivory exterior':((.90,.92,.89),.07,.32),'Cool wall':((.57,.67,.68),.18,.44),'Charcoal deck':((.11,.16,.18),.02,.88),'Deck grey':((.30,.39,.43),.04,.74),'Light deck':((.57,.65,.66),.05,.69),
 'Window glass':((.025,.12,.19),.38,.12),'Glass highlight':((.18,.41,.51),.28,.18),'Dark openings':((.023,.041,.05),.10,.87),'Frame aluminum':((.50,.61,.65),.67,.27),
 'White rail':((.85,.88,.84),.5,.31),'Signal orange':((.96,.24,.075),.10,.43),'Seat teak':((.52,.30,.15),.03,.68),'Rubber black':((.028,.032,.035),.02,.87),
 'Warm yellow':((.94,.72,.15),.08,.53),'Porcelain white':((.95,.95,.91),.1,.33),'Vehicle blue':((.10,.26,.48),.20,.37),'Vehicle red':((.62,.12,.12),.24,.38),'Vehicle sage':((.29,.45,.36),.17,.42),'Vehicle silver':((.66,.70,.74),.37,.35),
 'Exhaust cap':((.07,.105,.12),.40,.42),'Bronze metal':((.40,.32,.19),.60,.40),'Sea green':((.12,.38,.31),.08,.57),'Door panel':((.30,.41,.44),.18,.44),'Life ring white':((.97,.93,.79),.10,.48),
}
materials={}
for name,(col,met,rough) in P.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*col,1);n.inputs['Metallic'].default_value=met;n.inputs['Roughness'].default_value=rough;
 if 'glass' in name.lower() or name.startswith('Glazed'):n.inputs['Coat Weight'].default_value=.27;n.inputs['Coat Roughness'].default_value=.17
 elif 'hull' in name.lower() or name.startswith('Aqua'):n.inputs['Coat Weight'].default_value=.15;n.inputs['Coat Roughness'].default_value=.25
 materials[name]=m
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
def softbox(x,y,z,w,l,h,r,m,bevel=.07,steps=5):
 # Keep true bevel silhouettes on large shells and seats; micro glazing and trim
 # use chamfered corners with fewer rings to avoid spending thousands of triangles.
 if r<=.06 or min(w,l,h)<.105:
  polygon_prism(roundpoly(x,y,w,l,r,1),z-h/2,z+h/2,m);return
 b=min(bevel,w*.11,l*.11,h*.3);steps=1 if r<.16 else (2 if r<.45 else 3)
 layers=[(z-h/2,w-2*b,l-2*b,max(.02,r-b)),(z-h/2+b,w,l,r),(z+h/2-b,w,l,r),(z+h/2,w-2*b,l-2*b,max(.02,r-b))];v=[]
 for zz,ww,ll,rr in layers:v.extend((a,c,zz) for a,c in roundpoly(x,y,ww,ll,rr,steps))
 n=len(v)//4;fs=[tuple(reversed(range(n))),tuple(3*n+i for i in range(n))]
 for j in range(3):
  for i in range(n):a=j*n+i;k=j*n+(i+1)%n;fs.append((a,k,k+n,a+n))
 append(m,v,fs)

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
def path_rail(points,z0,height=1.03,spacing=2.45):
 base=lambda yy:z0(yy) if callable(z0) else z0
 for i in range(len(points)-1):
  x,y=points[i];xx,yy=points[i+1];d=math.hypot(xx-x,yy-y);n=max(1,math.ceil(d/spacing))
  for j in range(n):
   f=j/n;px=x+(xx-x)*f;py=y+(yy-y)*f;b=base(py);tube((px,py,b),(px,py,b+height),.038,'White rail',8);# base mount tiny and implicit in post
  for tz in [.34,.68,1.0]:tube((x,y,base(y)+height*tz),(xx,yy,base(yy)+height*tz),.035 if tz==1 else .027,'White rail',8)
 x,y=points[-1];b=base(y);tube((x,y,b),(x,y,b+height),.038,'White rail',8)
def polyline(points,r,m):
 # Single capped sweep; no internal caps or independently duplicated cylinders.
 pts=[Vector(p) for p in points];n=8 if r>.045 else 6;v=[]
 axis=Vector((0,0,1)) if abs((pts[min(1,len(pts)-1)]-pts[0]).normalized().z)<.92 else Vector((1,0,0))
 for j,p in enumerate(pts):
  d=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized();u=d.cross(axis)
  if u.length<.05:u=d.cross(Vector((1,0,0)))
  u.normalize();w=d.cross(u).normalized()
  for i in range(n):v.append(tuple(p+r*(u*cos(2*pi*i/n)+w*sin(2*pi*i/n))))
 fs=[tuple(reversed(range(n))),tuple((len(pts)-1)*n+i for i in range(n))]
 for j in range(len(pts)-1):
  for i in range(n):a=j*n+i;b=j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
 append(m,v,fs,True)
# Smooth lofted double-ended ferry silhouette. Bow points +Y (glTF -Z).
sections=[(-46.5,7.8,2.65),(-46.10,8.52,2.64),(-45.1,9.01,2.61),(-43,9.48,2.58),(-37,9.94,2.55),(-28,10.24,2.55),(-16,10.38,2.55),(-3,10.42,2.55),(11,10.35,2.55),(23,10.05,2.60),(33,9.56,2.70),(39,8.58,2.82),(43,6.97,2.94),(46.2,5.05,3.08),(48.15,3.30,3.23),(49.30,1.71,3.39),(49.85,.16,3.48)]
def smooth_sample(k,dim,t):
 a,b=sections[k:k+2];dy=b[0]-a[0];slope=(b[dim]-a[dim])/dy
 prev=(a[dim]-sections[k-1][dim])/(a[0]-sections[k-1][0]) if k else slope
 nex=(sections[k+2][dim]-b[dim])/(sections[k+2][0]-b[0]) if k+2<len(sections) else slope
 # Monotone cubic slopes to preserve overall breadth and keep the end shape rounded.
 def tangent(p,q):return 2*p*q/(p+q) if p*q>0 else 0
 l=tangent(prev,slope);r=tangent(slope,nex);v=(2*t*t*t-3*t*t+1)*a[dim]+(t*t*t-2*t*t+t)*l*dy+(-2*t*t*t+3*t*t)*b[dim]+(t*t*t-t*t)*r*dy
 return min(max(v,min(a[dim],b[dim])),max(a[dim],b[dim]))
S=[]
for k in range(len(sections)-1):
 a,b=sections[k:k+2];steps=max(2,math.ceil((b[0]-a[0])/.87))
 for j in range(steps):f=j/steps;S.append((a[0]+(b[0]-a[0])*f,smooth_sample(k,1,f),smooth_sample(k,2,f)))
S.append(sections[-1])
def hull_top(y):
 for (a,wa,ta),(b,wb,tb) in zip(S,S[1:]):
  if a<=y<=b:return ta+(tb-ta)*(y-a)/(b-a)
 return S[0][2] if y<S[0][0] else S[-1][2]
half=[(0,0),(.22,.012),(.43,.043),(.62,.085),(.74,.13),(.84,.195),(.902,.275),(.944,.35),(.961,.39),(.974,.43),(.987,.53),(.996,.65),(1,.79),(1,.86),(1,.905),(1,.93),(1,.953),(1,1)]
profile=[(-x,z) for x,z in reversed(half[1:])]+half
L=[]
def bottom_at(y):
 a=max(0,min(1,(-y-41)/5.5));b=max(0,min(1,(y-31)/18.85));return -3.2+.72*a*a*(3-2*a)+1.65*b*b*(3-2*b)
for y,w,top in S:
 bottom=bottom_at(y)
 for f,zf in profile:L.append((f*w,y,bottom+(top-bottom)*zf))
n=len(profile)
for j in range(len(S)-1):
 for k in range(n-1):
  ids=[j*n+k,(j+1)*n+k,(j+1)*n+k+1,j*n+k+1];v=[L[i] for i in ids];zf=(profile[k][1]+profile[k+1][1])*.5
  m='Deep keel' if zf<.13 else 'Waterline red' if zf<.39 else 'Waterline graphite' if zf<.43 else 'Navy hull' if zf<.86 else 'Aqua trim' if zf<.93 else 'Hull ivory pinstripe' if zf<.953 else 'Navy hull';append(m,v,[(0,1,2,3)],True)
# Continuous sheer strake and thin waterline trim follow the actual curved surface.
for q in [-1,1]:
 polyline([(q*(w+.008),y,top-.075) for y,w,top in S],.070,'Hull satin lip')
 polyline([(q*(w+.004),y,bottom_at(y)+(top-bottom_at(y))*.905) for y,w,top in S],.024,'Aqua shadow')
# Subtle dark circular scuppers and small shallow hull plating seams (pure surface art).
for q in [-1,1]:
 for yy in [-39,-31,-23,-15,-7,1,9,17,25,33,40]:
  w=next(w for y,w,t in sorted(S,key=lambda a:abs(a[0]-yy)));x=q*(w+.015);box(x,yy,1.98,.037,.40,.16,'Waterline graphite');box(x,yy,2.05,.045,.44,.06,'Hull satin lip')
# End closures and deck surface.
for y,w,top in [S[0],S[-1]]:
 idx=0 if y==S[0][0] else (len(S)-1)*n;vs=L[idx:idx+n];append('Navy hull',vs,[tuple(reversed(range(n))) if idx==0 else tuple(range(n))])
for j in range(len(S)-1):
 a,b=S[j:j+2];vs=[(-a[1],a[0],a[2]),(a[1],a[0],a[2]),(b[1],b[0],b[2]),(-b[1],b[0],b[2])];append('Deck grey',vs,[(0,1,2,3)])
# Forward and aft viewing weather decks / passenger access. Vehicle deck is purely decorative.
roundbox(0,-2,2.69,18.7,73,.20,.65,'Charcoal deck')
softbox(0,-2,6.12,19.2,73,.36,.90,'Ivory exterior',.10)
softbox(0,-2,6.26,19.0,72.9,.11,.85,'Aqua trim',.028)
# side gallery of vehicle deck openings: recessed swept jambs, lower bulwark, layered reveals and shadowed soffits.
for q in [-1,1]:
 x=q*9.22
 softbox(x,-2,3.18,.38,68,1.03,.12,'Ivory exterior',.055);box(x+q*.20,-2,3.61,.10,68,.09,'Aqua shadow')
 softbox(x,-2,5.78,.42,68,.45,.14,'Aqua trim',.055);box(x-q*.28,-2,5.64,.55,68,.19,'Aluminum dark');box(x+q*.24,-2,5.94,.08,68,.095,'Hull ivory pinstripe')
 for j in range(12):
  yy=-35.55+j*5.99
  softbox(x,yy,4.58,.57,.45,2.08,.12,'Ivory exterior',.045);box(x+q*.29,yy,4.54,.10,.18,2.01,'Frame aluminum');box(x-q*.38,yy,4.53,.12,.28,2.07,'Aluminum dark')
  softbox(x-q*.03,yy,3.76,.55,.78,.34,.11,'Cool wall',.05);softbox(x-q*.02,yy,5.46,.55,.78,.33,.11,'Cool wall',.05)
  if j<11:
   # Tiny ceiling light and shadowed interior support panels.
   box(x-q*1.28,yy+2.99,5.80,1.06,2.35,.10,'Frame aluminum');box(x-q*1.33,yy+2.99,5.73,.26,1.25,.055,'Headlamp glass')
   tube((x+q*.215,yy+.28,3.91),(x+q*.215,yy+5.71,3.91),.032,'Frame aluminum',8)
  if j%3==0:polyline([(x-q*.19,yy-.18,3.79),(x-q*.20,yy+.82,5.45)],.055,'Frame aluminum')
 softbox(x,-36.7,4.50,.50,1.26,2.70,.23,'Ivory exterior',.08);softbox(x,32.2,4.5,.50,1.23,2.7,.23,'Ivory exterior',.08)
 box(q*4.6,-2,4.6,.20,68,2.35,'Dark openings')
 for yy in [-32,-20,-8,4,16,28]:
  box(q*4.45,yy,4.61,.25,.50,2.2,'Door panel');box(q*4.31,yy,4.61,.07,.10,1.95,'Frame aluminum')
 for yy in [-37,-29,-18,-6,5,17,28,36]:
  softbox(q*9.68,yy,2.13,.23,1.72,.40,.10,'Rubber black',.06);box(q*9.82,yy,2.12,.045,1.35,.18,'Tire sidewall')
# Static loading-door artwork on stern + forward partial enclosure
softbox(0,-39.7,4.11,17.8,1.40,2.55,.30,'Ivory exterior',.11);softbox(0,-40.46,4.0,13.2,.14,2.10,.07,'Door panel',.025)
box(0,-40.57,4.96,13.1,.12,.14,'Aluminum dark');box(0,-40.59,4.00,.14,.08,1.92,'Aluminum dark')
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
colors=['Vehicle blue','Vehicle red','Vehicle sage','Vehicle silver','Porcelain white','Paint coral','Paint cream']
def sculpted_coachwork(x,y,w,l,col,van=False):
 # Smoothed low-poly car silhouette with raised bonnet and sculpted lower skirts.
 # Each longitudinal section has its own width and belt-line height.
 body_sections=[(-.5,.70,3.05,3.32),(-.46,.91,3.01,3.43),(-.39,.99,2.99,3.49),(-.25,1,2.99,3.53),(.12,1,3.00,3.57),(.32,1,3.01,3.53),(.44,.89,3.03,3.48),(.5,.70,3.07,3.34)]
 pp=[(-.79,0),(-.96,.14),(-1,.30),(-1,.66),(-.94,.86),(-.70,.99),(0,1),(.70,.99),(.94,.86),(1,.66),(1,.30),(.96,.14),(.79,0)]
 v=[]
 for f,ww,z0,z1 in body_sections:
  for xx,t in pp:v.append((x+xx*w*.5*ww,y+f*l,z0+(z1-z0)*t))
 n=len(pp);faces=[tuple(reversed(range(n))),tuple((len(body_sections)-1)*n+i for i in range(n))]
 for j in range(len(body_sections)-1):
  for i in range(n):a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
 append(col,v,faces,True)
 # Glazed canopy, sloped windshield/rear glass and a rounded painted roof.
 top=4.25 if van else 4.02;f0=-.36 if van else -.29;f1=.33 if van else .23
 pts=[(-.42,f0,3.47),(.42,f0,3.47),(.43,f1,3.51),(-.43,f1,3.51),(-.37,f0+.04,top),(.37,f0+.04,top),(.35,f1-.12,top),(-.35,f1-.12,top)]
 vs=[(x+xx*w,y+yy*l,z) for xx,yy,z in pts];append('Glazed blue',vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 softbox(x,y+(f0+f1-.08)*l/2,top+.023,w*.76,(f1-f0-.11)*l,.105,.17,col,.025)
 for q in [-1,1]:
  for t in [f0+.045,(f0+f1)*.5,f1-.055]:tube((x+q*.427*w,y+t*l,3.52),(x+q*.355*w,y+(t-.025)*l,top-.01),.036,col,8)
  # Character belt-line, door seam & mirror stem.
  box(x+q*w*.501,y,3.38,.03,l*.62,.031,'Aluminum dark');box(x+q*w*.506,y-.20,3.22,.022,.029,.37,'Aluminum dark')
  softbox(x+q*w*.53,y+.34,3.73,.23,.32,.13,.075,col,.027);box(x+q*w*.622,y+.34,3.73,.032,.20,.09,'Glazed reflection')
 return top

def car(x,y,van=False,k=0):
 col=colors[k%len(colors)];w=2.0 if van else 1.86;l=4.65 if van else 4.15
 sculpted_coachwork(x,y,w,l,col,van)
 softbox(x,y,3.02,w*.88,l*.86,.20,.14,'Rubber black',.04)
 # 16-sided tires, metal hubs, subtle fender arch shadows.
 for q in [-1,1]:
  for yy in [-l*.305,l*.305]:
   cx=x+q*w*.48;z=3.09;r=.31
   tube((cx-q*.075,y+yy,z),(cx+q*.112,y+yy,z),r,'Rubber black',14)
   tube((cx+q*.111,y+yy,z),(cx+q*.135,y+yy,z),.180,'Aluminum dark',12);tube((cx+q*.135,y+yy,z),(cx+q*.147,y+yy,z),.135,'Frame aluminum',10)
   for i in range(5):
    a=2*pi*i/5;v=[(cx+q*.152,y+yy+cos(a+b)*rr,z+sin(a+b)*rr) for rr,b in [(.04,-.18),(.14,-.15),(.14,.15),(.04,.18)]];append('Aluminum dark',v,[(0,1,2,3)])
   # Thin sculpted upper wheel lip around the tire, not a rectangular box.
   polyline([(x+q*w*.508,y+yy+.343*cos(i*pi/14),z+.343*sin(i*pi/14)) for i in range(15)],.022,col)
  softbox(x+q*.55,y+l/2-.012,3.35,.43,.11,.16,.06,'Headlamp glass',.022);softbox(x+q*.55,y-l/2+.01,3.34,.42,.11,.15,.06,'Brake lamp',.022)
  box(x+q*w*.503,y+.22,3.44,.026,.24,.059,'Frame aluminum')
 softbox(x,y+l/2-.035,3.19,w*.72,.14,.12,.06,'Aluminum dark',.029);softbox(x,y-l/2+.045,3.19,w*.74,.12,.12,.06,'Aluminum dark',.029)
 box(x,y+l/2+.039,3.20,.41,.025,.13,'Porcelain white');box(x,y-l/2-.039,3.20,.41,.025,.13,'Porcelain white')
for q in [-1,1]:
 for j,yy in enumerate([-28,-19,-10,-1,8,17,26]):car(q*(7.18 if j%3 else 7.3),yy+(1.8 if q==-1 else 0),van=(j+int(q>0))%4==0,k=j+(0 if q>0 else 2))
# Passenger superstructure: two bright tiers with recessed glazed facade.
roundbox(0,-2,6.32,18.45,70.4,.30,.80,'Deck grey')
softbox(0,-2,7.85,16.5,60.5,2.80,.95,'Ivory exterior',.14)
softbox(0,-2,6.48,17.0,60.7,.19,1.03,'Cool wall',.04)
softbox(0,-2,9.40,18.25,63.4,.36,.95,'Aqua trim',.09)
softbox(0,-2,9.61,18.45,63.8,.18,.95,'Light deck',.04)
for side in [-1,1]:
 x=side*8.28
 box(x,-2,8.15,.12,57.5,1.61,'Aluminum dark')
 box(x+side*.07,-2,8.91,.13,57.5,.13,'Frame aluminum');box(x+side*.12,-2,7.40,.21,57.6,.13,'Cool wall')
 for i in range(23):
  yy=-29.35+i*2.47
  softbox(x+side*.072,yy,8.13,.10,2.22,1.39,.045,'Glazed blue' if i%4 in [0,3] else 'Glazed teal',.018)
  box(x+side*.132,yy+.93,8.13,.026,.055,1.27,'Glazed reflection');box(x+side*.12,yy-.50,8.71,.024,.83,.045,'Glass highlight')
  if i%6==0:box(x+side*.105,yy,8.66,.04,1.95,.054,'Glass highlight')
  softbox(x+side*.124,yy-1.17,8.13,.15,.10,1.51,.025,'Frame aluminum',.018)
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
softbox(0,6.8,10.92,13.6,44,2.42,.98,'Ivory exterior',.12)
softbox(0,6.8,12.25,14.4,45.0,.26,1.01,'Aqua trim',.07);softbox(0,6.8,12.43,14.5,45.25,.14,1.12,'Light deck',.03)
for side in [-1,1]:
 box(side*6.835,6.96,11.06,.12,42.9,1.50,'Aluminum dark');box(side*6.925,6.96,11.82,.12,42.9,.10,'Frame aluminum');box(side*6.95,6.96,10.33,.22,42.9,.10,'Cool wall')
 for j in range(19):
  yy=-13.2+j*2.24
  softbox(side*6.92,yy,11.05,.09,1.99,1.30,.045,'Glazed teal' if j%3 else 'Glazed blue',.018);box(side*6.97,yy-1.06,11.06,.095,.09,1.43,'Frame aluminum')
  box(side*6.981,yy+.82,11.10,.022,.072,1.09,'Glass highlight')
 for yy in [-15.0,28.1]:box(side*6.88,yy,10.61,.085,1.00,1.83,'Door panel')
# Forward bridge block with rounded/stepped panoramic front.
polygon_prism([(-7.65,23.8),(7.65,23.8),(7.65,33.5),(5.5,38.0),(-5.5,38.0),(-7.65,33.5)],12.43,15.15,'Ivory exterior')
# wraparound front and side bridge windows, individual glass panels on angular faces.
def panel_on_line(a,b,z,h,m,depth=.07):
 dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);ang=math.atan2(dy,dx);box((a[0]+b[0])/2,(a[1]+b[1])/2,z,l,depth,h,m,ang)
def window_band(a,b,count,z=14.04):
 dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);nx,ny=-dy/l,dx/l
 # continuous dark panoramic belt, then subtly varied glazed panes and solid mullions.
 panel_on_line(a,b,z,1.65,'Aluminum dark',.15)
 for i in range(count):
  s=i/count+.045/count;t=(i+1)/count-.045/count;aa=(a[0]+dx*s,a[1]+dy*s);bb=(a[0]+dx*t,a[1]+dy*t)
  vv=[(aa[0]+nx*.12,aa[1]+ny*.12,z-.72),(bb[0]+nx*.12,bb[1]+ny*.12,z-.72),(bb[0]+nx*.085,bb[1]+ny*.085,z+.72),(aa[0]+nx*.085,aa[1]+ny*.085,z+.72)]
  append('Glazed blue' if i%3!=1 else 'Glazed teal',vv,[(0,1,2,3)])
  p=(a[0]+dx*(i/count),a[1]+dy*(i/count));tube((p[0]+nx*.14,p[1]+ny*.14,z-.8),(p[0]+nx*.105,p[1]+ny*.105,z+.8),.058,'Frame aluminum',8)
  hh=(aa[0]+(bb[0]-aa[0])*.86,aa[1]+(bb[1]-aa[1])*.86);panel_on_line((hh[0]+nx*.103,hh[1]+ny*.103),(bb[0]+nx*.103,bb[1]+ny*.103),z+.27,.68,'Glazed reflection',.018)
 for zz in [z-.83,z+.83]:panel_on_line((a[0]+nx*.08,a[1]+ny*.08),(b[0]+nx*.08,b[1]+ny*.08),zz,.09,'Frame aluminum',.10)
 p=b;tube((p[0]+nx*.14,p[1]+ny*.14,z-.8),(p[0]+nx*.105,p[1]+ny*.105,z+.8),.055,'Frame aluminum',8)
for a,b,c in [((-5.49,38.065),(5.49,38.065),8),((5.55,38.015),(7.715,33.5),3),((-7.715,33.5),(-5.55,38.015),3),((7.715,33.5),(7.715,24.0),6),((-7.715,24.0),(-7.715,33.5),6)]:window_band(a,b,c)
polygon_prism([(-8.0,23.3),(8.0,23.3),(8.0,33.7),(5.8,38.5),(-5.8,38.5),(-8.0,33.7)],15.15,15.47,'Aqua trim')
softbox(0,29.5,15.60,12.95,12.55,.28,1.4,'Ivory exterior',.08)
softbox(0,29.5,15.82,11.7,11.2,.20,1.28,'Cool wall',.055)
for q in [-1,1]:softbox(q*7.52,28.5,12.86,1.48,8.2,.30,.3,'Cool wall',.06)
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
path_rail([(-8.55,34.8),(-7,40.2),(-4.8,45),(-1.6,48.4),(0,49.2),(1.6,48.4),(4.8,45),(7,40.2),(8.55,34.8)],hull_top,.94)
# Deck seating and small picnic/tables, at aft outdoor passenger lounge
for q in [-1,1]:
 for yy in [-28.0,-23.9,-19.8]:
  xx=q*5.0;box(xx,yy,10.19,2.5,.60,.13,'Seat teak');box(xx,yy-.25,10.52,2.5,.10,.54,'Seat teak')
  for u in [-1,1]:box(xx+u*.95,yy,9.96,.12,.47,.56,'Frame aluminum')
  xx=q*2.45;tube((xx,yy,9.72),(xx,yy,10.39),.07,'Frame aluminum',10);tube((xx,yy,10.38),(xx,yy,10.52),.55,'Seat teak',18)
  for s in [-1,1]:box(xx+s*.8,yy,10.10,.45,.48,.12,'Seat teak');for_y=0
 for yy in [-30,-16.7]:
  roundbox(q*7.6,yy,10.05,.64,1.28,.65,.12,'Cool wall');ellipsoid(q*7.6,yy,10.48,.4,.58,.42,'Sea green',10,6)
# Original deck promenade artwork: texture bands, teak slats, shade canopy and cafe seats.
for q in [-1,1]:
 for yy in range(-30,27,3):
  box(q*8.75,yy,9.718,.47,2.7,.014,'Deck promenade')
  if yy%6==0:box(q*8.75,yy-.95,9.731,.48,.052,.01,'Deck seam')
 for yy in range(-15,22,3):box(q*6.9,yy,12.515,.34,2.63,.013,'Deck promenade')
 for yy in [-28,-24,-20]:
  for i in range(8):box(q*5.0-1.1+i*.31,yy+.01,10.265,.043,.55,.026,'Frame aluminum')
  for dx in [-.8,.8]:softbox(q*2.45+dx,yy,10.18,.47,.47,.13,.09,'Seat upholstery amber',.035)
  softbox(q*2.45,yy,10.53,1.13,1.13,.085,.53,'Seat teak',.018)
 # Added bench backs and two compact greenery troughs.
 for yy in [-14.1,-32.0]:
  softbox(q*7.9,yy,10.03,.50,1.30,.61,.12,'Cool wall',.06);softbox(q*7.9,yy,10.35,.44,1.20,.10,.09,'Seat teak',.025)
  for j in [-1,0,1]:ellipsoid(q*7.9,yy+j*.34,10.64,.22,.27,.31,'Plant foliage',10,6)
# Small elegant open canopy over aft lounge with arched soft-edged roof.
for x in [-3.55,3.55]:
 for yy in [-31.2,-23.4]:tube((x,yy,9.71),(x,yy,12.22),.078,'Frame aluminum',10)
softbox(0,-27.3,12.25,7.85,9.02,.27,.9,'Weather canvas',.07)
for yy in [-31.1,-29.25,-27.4,-25.55,-23.7]:tube((-3.77,yy,12.13),(3.77,yy,12.13),.038,'White rail',8)
# Exterior skylights and nonfunctional architectural ventilation details on top deck.
for yy in [0.8,9.4,16.6]:
 for q in [-1,1]:
  softbox(q*2.0,yy,12.68,1.78,3.10,.42,.27,'Cool wall',.07);softbox(q*2.0,yy,12.91,1.51,2.82,.12,.23,'Glazed teal',.026)
  for j in [-1,0,1]:box(q*2.0,yy+j*.74,12.982,1.47,.047,.037,'Frame aluminum')
# Fine deck grooves near bow / stern; visual panel lines only.
for yy in [-45,-44,-42,40,42,44,46,47.5]:
 w=min((2.0 if yy>46 else 6.2),min(q[1] for q in sorted(S,key=lambda a:abs(a[0]-yy))[:1])*.83);z=hull_top(yy)+.012
 box(0,yy,z,w*2,.045,.016,'Deck seam')
# small decorative ventilation hoods and funnel, civilian maritime silhouette.
for xx in [-2.35,2.35]:
 tapered(xx,-5.0,12.55,15.18,3.65,4.95,3.30,4.15,.78,'Ivory exterior');softbox(xx,-5,14.98,3.45,4.36,.66,.74,'Aqua trim',.085);softbox(xx,-5,15.46,3.52,4.43,.34,.79,'Exhaust cap',.08)
 for k in [-1,1]:softbox(xx+k*1.70,-5,14.77,.10,1.88,.58,.10,'Aqua shadow',.025)
 for y in [-5.9,-4.3]:tube((xx,y,15.5),(xx,y,15.75),.50,'Exhaust cap',14)
for xx,yy in [(-3.3,4.8),(3.3,4.8),(-3.3,11),(3.3,11),(-1.8,-11.3),(1.8,-11.3)]:
 roundbox(xx,yy,12.92,1.9,1.6,.9,.18,'Cool wall');box(xx,yy-.82,13.00,1.45,.055,.52,'Dark openings')
 for i in range(7):box(xx-.65+i*.21,yy-.866,13.00,.044,.028,.53,'Frame aluminum')
# bright ornamental lifeboat-like static shell shapes, two on side decks.
for q in [-1,1]:
 for yy in [-10.6,6.5]:
  x=q*8.0;z=10.58;ellipsoid(x,yy,z,1.0,3.10,.77,'Signal orange',22,12);ellipsoid(x,yy,z+.30,.89,2.87,.47,'Porcelain white',20,10);softbox(x,yy,z+.69,1.16,3.2,.12,.33,'Paint cream',.035)
  for j in [-1,0,1]:softbox(x+q*.82,yy+j*.79,z+.44,.06,.54,.25,.026,'Glazed blue',.012)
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
 label('HARBOR LINK',(side*10.435,-1.5,.96),.92,side,'Hull ivory pinstripe');label('HARBOR LINK',(side*8.40,-2,9.05),.40,side,'Navy hull');label('PASSENGER  /  VEHICLE',(side*9.50,-2,5.90),.25,side,'Porcelain white')
# Correct outward normals for closed objects. Merge duplicate vertices in the loft
# surface batches only so longitudinal bands read continuously.
import bmesh
for obj in list(bpy.context.scene.objects):
 if obj.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.00003);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(obj.data);bm.free()
# Embed complete art source. Export standard glTF upright with +Y bow -> -Z.
scene=bpy.context.scene;scene['asset']='Harbor Link · Passenger and Vehicle Ferry';scene['version']='0.2.0';scene['purpose']='Fictional civilian exterior for games and art; static nonfunctional props';scene['author']='AtlasForge original procedural art'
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
stats={'name':'Harbor Link · Passenger and Vehicle Ferry','version':'0.2.0','file':'harbor-link.glb','bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'triangles':triangles,'vertices':vertices,'materials':len(g.get('materials',[])),'mesh_primitives':primitives,'bbox_blender':bounds,'bbox_gltf':[[bounds[0][0],bounds[0][2],-bounds[1][1]],[bounds[1][0],bounds[1][2],-bounds[0][1]]],'dimensions':[bounds[1][i]-bounds[0][i] for i in range(3)],'bow':'Blender +Y / glTF -Z'}
open(os.path.join(OUT,'harbor-link-stats.json'),'w').write(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2))
