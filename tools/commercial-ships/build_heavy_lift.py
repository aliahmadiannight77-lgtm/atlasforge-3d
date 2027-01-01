"""Atlas Heavy Lift – fictional commercial exterior artwork, not engineering data.
Blender +Y bow, +Z up; glTF -Z bow, +Y up. All booms and loads are static sculpture.
Run: blender -b -t 3 --python build_heavy_lift.py
"""
from pathlib import Path
from collections import defaultdict
import bpy, math, json, hashlib, random
from mathutils import Vector
OUT=Path(__file__).resolve().parent
random.seed(131)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
def rgb(h):
    x=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in x)
colors={
  'hull':'102F42','lower':'9C3E31','stripe':'E6B85C','deck':'4B5B60','trim':'273E49',
  'white':'EDE9DD','steel':'A8B8BA','dark':'19282E','rubber':'161D22','glass':'163E53',
  'blueglass':'578A9B','orange':'EFA331','yellow':'F4C04D','rust':'BA6A3D','sand':'B4A78D',
  'cargo_green':'598B79','cargo_blue':'49748A','cargo_red':'A75144','cargo_grey':'A5ACAE',
  'cargo_dark':'586C74','red':'CE4D42','green':'3C9A79','light':'FEDBA2','line':'B8BDB5',
}
M={}
for n,h in colors.items():
    m=bpy.data.materials.new(n);m.diffuse_color=(*rgb(h),1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Metallic'].default_value=.27 if n in ('steel','trim','hull','orange','yellow') else .08
    p.inputs['Roughness'].default_value=.25 if 'glass' in n else .64
    M[n]=m
B=defaultdict(lambda:[[],[]])
def mesh(n,vs,fs):
    p=B[n];i=len(p[0]);p[0].extend(tuple(v) for v in vs);p[1].extend(tuple(i+x for x in f) for f in fs)
def cube(n,x,y,z,w,l,h):
    a,b,c=w/2,l/2,h/2
    mesh(n,[(x+dx*a,y+dy*b,z+dz*c) for dz in (-1,1) for dy in (-1,1) for dx in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
def rod(n,a,b,r=.1,N=8):
    a,b=Vector(a),Vector(b);d=b-a
    if d.length<1e-6:return
    d.normalize();u=d.cross(Vector((0,0,1)) if abs(d.z)<.93 else Vector((1,0,0))).normalized();v=d.cross(u).normalized()
    verts=[p+r*(math.cos(k*2*math.pi/N)*u+math.sin(k*2*math.pi/N)*v) for p in (a,b) for k in range(N)]
    faces=[tuple(range(N-1,-1,-1)),tuple(range(N,N*2))]+[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)]
    mesh(n,verts,faces)
def line(n,pts,r=.08,N=7):
    for a,b in zip(pts,pts[1:]):rod(n,a,b,r,N)
def profile(y):
    # Sculpted surface widths, not engineering proportions.
    stations=[(-64,.55),(-61,6.9),(-56,10.4),(-44,11.4),(-29,11.6),(25,11.6),(39,10.7),(49,8.5),(57,5.5),(62,2.3),(64,.1)]
    for (a,w),(b,v) in zip(stations,stations[1:]):
        if a<=y<=b:
            t=(y-a)/(b-a);return w+(v-w)*t
    return 0.1
def deckz(y):
    return 5.0+max(0,y-44)*.095+max(0,-y-56)*.044
# Long rounded hull with tapered bow; layered boot stripe and reddish lower paint.
ys=sorted(set([-64,-63,-62,-61,-59,-56,-52,-48,-44,-39,-34,-29,-23,-17,-11,-5,1,7,13,19,25,31,37,39,43,46,49,53,57,60,62,63,64]))
levels=[(-5.2,.07),(-4.8,.45),(-3.8,.68),(-2.0,.82),(-.2,.91),(.15,.932),(.48,.95),(.82,.966),(2.4,.99),(3.8,1.0),(5.0,1.0)]
def surf(y,h,f,sign):
    z=h
    if h>=.82:z+=(deckz(y)-5)*(h-.82)/(5-.82)
    if h<-.2:
        z+=max(0,abs(y)-44)*.15
    w=profile(y)*f
    if y>=62 and h<0:w*=.55
    return (sign*w,y,z)
for side in (-1,1):
    for i,(ha,fa) in enumerate(levels[:-1]):
        hb,fb=levels[i+1]
        n='lower' if i<4 else ('stripe' if 4<=i<=5 else 'hull')
        for a,b in zip(ys,ys[1:]):
            vs=[surf(a,ha,fa,side),surf(b,ha,fa,side),surf(b,hb,fb,side),surf(a,hb,fb,side)]
            mesh(n,vs,[(0,1,2,3) if side==1 else (3,2,1,0)])
# Close upper/deck and keel, with deck margin and gunwale.
for a,b in zip(ys,ys[1:]):
    mesh('deck',[(-profile(a),a,deckz(a)),(profile(a),a,deckz(a)),(profile(b),b,deckz(b)),(-profile(b),b,deckz(b))],[(0,1,2,3)])
    mesh('lower',[surf(a,-5.2,.07,-1),surf(b,-5.2,.07,-1),surf(b,-5.2,.07,1),surf(a,-5.2,.07,1)],[(0,1,2,3)])
for y in (-64,64):
    for i in range(len(levels)-1):
        h,f=levels[i];k,g=levels[i+1]
        mesh('hull',[surf(y,h,f,-1),surf(y,h,f,1),surf(y,k,g,1),surf(y,k,g,-1)],[(0,1,2,3)])
def rail(pts,zfunc,spacing=2.1,h=1.0):
    for a,b in zip(pts,pts[1:]):
        a,b=Vector(a),Vector(b);dist=(b-a).length;k=max(1,round(dist/spacing))
        for i in range(k):
            p=a+(b-a)*(i/k);z=zfunc(p.y);rod('steel',(p.x,p.y,z),(p.x,p.y,z+h),.057,6)
        for t in (.45,1):rod('steel',(a.x,a.y,zfunc(a.y)+h*t),(b.x,b.y,zfunc(b.y)+h*t),.04,6)
for s in (-1,1):
    pts=[(s*(profile(y)-.18),y,0) for y in ys]
    line('trim',[(s*profile(y),y,deckz(y)+.11) for y in ys],.17,8)
    rail(pts,lambda y:deckz(y)+.10)
    # Gold thin exterior accent under the gunwale.
    line('stripe',[(s*(profile(y)*.985+.01),y,3.55+max(0,y-44)*.06) for y in ys],.055,6)
# Broad open deck, cargo hatch panels and painted walk bands.
for y,l in [(-27,22),(0,25),(28,21)]:
    cube('trim',0,y,5.19,14.3,l,.42);cube('steel',0,y,5.43,13.8,l-.55,.17)
    cube('cargo_dark',0,y,5.57,13.4,l-.95,.12)
    for j in range(-3,4):
        cube('trim',j*1.75,y,5.68,.11,l-.7,.13)
    for z in [y-l/2+.55,y+l/2-.55]:
        for x in (-5.5,-2.7,0,2.7,5.5):
            cube('yellow',x,z,5.75,.48,.33,.18)
for s in (-1,1):
    cube('stripe',s*8.55,0,5.025,.17,85,.045)
    for y in range(-40,45,4):
        cube('line',s*9.65,y,5.03,.75,.13,.055)
    for y in (-41,-30,-19,-8,3,14,25,36,44):
        cube('trim',s*10.15,y,5.35,.7,.75,.60)
        rod('steel',(s*10.15,y,5.6),(s*10.15,y,5.94),.20,14)
# Aft accommodation stepped mass with colored glass rows and bridge roof.
def cabin(x,y,z,w,l,h):
    cube('white',x,y,z,w,l,h)
    cube('trim',x,y,z-h/2+.14,w+.14,l+.14,.20)
    cube('white',x,y,z+h/2+.14,w+.55,l+.5,.28)
def side_windows(x,y,z,l,count=9):
    for j in range(count):
        yy=y-l/2+(j+.5)*l/count
        cube('trim',x,yy,z,.14,l/count*.79,1.03);cube('glass',x+(.075 if x>0 else -.075),yy,z,.07,l/count*.59,.77)
        cube('blueglass',x+(.12 if x>0 else -.12),yy-.15,z+.19,.04,l/count*.43,.065)
for z,w,l,y in [(7.30,17,20,-51),(11.0,15.3,17,-52),(14.2,13.7,13,-53.2),(16.9,15.2,9.4,-51.9)]:
    h=3.1 if z<16 else 2.5;cabin(0,y,z,w,l,h)
    for s in (-1,1):side_windows(s*(w/2+.06),y,z+.28,l-.8,8 if l>13 else 6)
    for sy in (-1,1):
        yy=y+sy*(l/2+.06)
        for j in range(8):
            xx=-w/2+(j+.5)*w/8
            cube('trim',xx,yy,z+.3,w/8*.77,.12,.88);cube('glass',xx,yy+sy*.075,z+.3,w/8*.57,.055,.66)
    # overhanging deck rail
    pts=[(-w/2-.15,y-l/2-.12,0),(w/2+.15,y-l/2-.12,0),(w/2+.15,y+l/2+.12,0),(-w/2-.15,y+l/2+.12,0),(-w/2-.15,y-l/2-.12,0)]
    rail(pts,lambda yy,z=z,h=h:z+h/2+.27,spacing=1.7,h=.75)
cube('hull',0,-52,18.52,15.9,10.2,.46)
for s in (-1,1):
    cube('white',s*8.3,-51.2,17.2,2.1,5.9,.52);cube('glass',s*8.3,-48.25,17.42,1.75,.11,.52)
    for y in (-46,-52,-58):
        # Exterior doors and visual stair treads.
        cube('steel',s*7.73,y,10.86,.12,.81,1.63)
        cube('dark',s*7.85,y+.28,10.89,.12,.10,.36)
    for i in range(12):
        cube('steel',s*8.6,-45-i*.48,6.1+i*.235,.83,.45,.10)
    line('steel',[(s*9.08,-45,6.8),(s*9.08,-50.5,9.4)],.055,6)
# Funnel, rooftop aerial shapes and ornamental lifeboats.
cube('trim',0,-57.4,20.15,4.25,3.85,4.15);cube('hull',0,-57.4,21.4,4.42,4.05,2.15)
cube('stripe',0,-57.4,21.75,4.51,4.14,.53);cube('dark',0,-57.4,22.59,4.68,4.25,.34)
for x in (-.95,.95):
    rod('dark',(x,-57.4,22.65),(x,-57.4,22.95),.34,16)
rod('steel',(0,-49,18.75),(0,-49,23.8),.12,10)
rod('steel',(-2.2,-49,22.35),(2.2,-49,22.35),.075,8)
rod('dark',(-1.55,-49,23.05),(1.55,-49,23.05),.12,8)
for x in (-1.8,1.8):
    rod('light',(x,-49,22.35),(x,-49,22.65),.13,10)
for s in (-1,1):
    x=s*9.2;y=-53.4
    # Bright enclosed sculptural boat silhouette.
    for j in range(12):
        a=2*math.pi*j/12;b=2*math.pi*(j+1)/12
        # elongated oval ring, peaked top
        mesh('orange',[(x+1.05*math.cos(a),y+4.0*math.sin(a),9.0),(x+1.05*math.cos(b),y+4.0*math.sin(b),9.0),(x+.76*math.cos(b),y+3.44*math.sin(b),10.13),(x+.76*math.cos(a),y+3.44*math.sin(a),10.13)],[(0,1,2,3)])
        mesh('orange',[(x+.76*math.cos(a),y+3.44*math.sin(a),10.13),(x+.76*math.cos(b),y+3.44*math.sin(b),10.13),(x,y,10.46)],[(0,1,2)])
        mesh('white',[(x+1.05*math.cos(a),y+4*math.sin(a),9),(x+1.05*math.cos(b),y+4*math.sin(b),9),(x,y,8.52)],[(2,1,0)])
    for yy in (-55.7,-53.4,-51.1):cube('glass',x+s*.9,yy,9.63,.045,1.05,.42)
    for yy in (-56.4,-50.3):
        rod('steel',(x-s*1.35,yy,8),(x-s*1.35,yy,11.15),.18,10)
        rod('steel',(x-s*1.35,yy,11.1),(x+s*.85,yy,10.85),.15,10)
# Static heavy cargo sculptures. Crate ribs and inset panels.
def crate(x,y,z,w,l,h,c):
    cube(c,x,y,z+h/2,w,l,h)
    for s in (-1,1):
        for k in range(int(l/.73)+1):
            yy=y-l/2+.28+k*.73
            if yy<=y+l/2-.18:cube('cargo_dark',x+s*(w/2+.035),yy,z+h/2,.075,.10,h*.88)
        for k in range(int(w/.7)+1):
            xx=x-w/2+.25+k*.7
            if xx<=x+w/2-.15:cube('cargo_dark',xx,y+s*(l/2+.035),z+h/2,.095,.07,h*.87)
    for dx in (-w/2,w/2):
        for dy in (-l/2,l/2):cube('steel',x+dx*.985,y+dy*.985,z+h/2,.14,.14,h+.04)
    for q in (-1,1):
        cube('steel',x,y+q*l/2,z+h+.04,w,.15,.12)
        cube('steel',x+q*w/2,y,z+h+.04,.14,l,.12)
    for k in range(int(l/1.2)):
        cube('cargo_dark',x,y-l/2+.6+k*1.2,z+h+.025,w-.3,.10,.055)
for x,y,w,l,h,c in [(-3.6,-26,6.2,15.2,3.0,'cargo_blue'),(3.6,-26,6,15.2,3.1,'cargo_green'),(-3.75,-7.8,5.7,9,2.9,'cargo_red'),(3.3,18,6.5,11.7,4.0,'cargo_grey'),(-3.5,29,6.2,13.7,3.4,'sand')]:
    crate(x,y,5.78,w,l,h,c)
# Tall static truss crane art. Geometry intentionally decorative, no mechanism.
def tower(x,y,tip):
    p=(x,y,5.1);rod('trim',(x,y,5.16),(x,y,6),2.15,24)
    rod('orange',(x,y,6),(x,y,10.8),1.25,20)
    rod('dark',(x,y,10.7),(x,y,11.15),1.57,24)
    cube('orange',x,y,13.12,3.4,4.25,4.1)
    cube('trim',x,y,15.23,3.55,4.45,.31)
    for s in (-1,1):
        cube('glass',x+s*1.73,y,14.1,.08,2.65,.92)
        line('steel',[(x+s*1.85,y-1.8,11.5),(x+s*1.85,y+1.8,11.5)],.065)
    start=Vector((x,y,15.35));end=Vector(tip);d=end-start;u=d.normalized().cross(Vector((0,0,1))).normalized();v=u.cross(d.normalized()).normalized()
    pts=[]
    N=9
    for i in range(N+1):
        t=i/N;p=start+d*t;size=1.52*(1-t)+.48*t
        pts.append([p+u*(sx*size/2)+v*(sz*size/2) for sx,sz in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    for ring in pts:
        for i in range(4):rod('orange',ring[i],ring[(i+1)%4],.115,8)
    for r,s in zip(pts,pts[1:]):
        for i in range(4):
            rod('yellow',r[i],s[i],.145,8);rod('orange',r[i],s[(i+1)%4],.095,8)
    # Fixed ornamental cable silhouette and a decorative load frame.
    rod('dark',tip,(tip[0],tip[1],tip[2]-5.2),.07,6)
    endz=tip[2]-5.2
    for s in (-1,1):
        rod('steel',(tip[0],tip[1],endz),(tip[0]+s*1.7,tip[1],endz-1.1),.065,6)
        rod('steel',(tip[0]+s*1.7,tip[1],endz-1.1),(tip[0]+s*1.7,tip[1],endz-1.35),.08,6)
    cube('orange',tip[0],tip[1],endz-1.45,3.65,1.1,.22)
    # Non-moving display pallet, with cross-ribbed face.
    crate(tip[0],tip[1],endz-3.0,3.25,4.7,1.38,'cargo_blue')
tower(-8.25,-12,(2.2,6.4,26.0))
tower(8.25,15,(-1,34.4,26.8))
# Bow deck mooring decorative blocks and painted broad markings.
for y in (46,49,53,57):
    w=profile(y);z=deckz(y)
    cube('trim',0,y,z+.15,max(1,w*.80),.77,.24)
    for s in (-1,1):
        x=s*w*.62;cube('dark',x,y,z+.22,.82,1.15,.43)
        rod('yellow',(x,y,z+.42),(x,y,z+.65),.20,12)
for s in (-1,1):
    for y in (45,48):cube('stripe',s*4.0,y,deckz(y)+.04,.38,2.0,.05)
# Bow mast and visual deck equipment.
rod('steel',(0,55,deckz(55)),(0,55,deckz(55)+5.4),.09,10)
rod('steel',(-1.05,55,deckz(55)+3.45),(1.05,55,deckz(55)+3.45),.07,8)
cube('white',0,55,deckz(55)+5.3,.35,.38,.34)
for s in (-1,1):
    for y in (-46,42):
        rod('steel',(s*10.1,y,deckz(y)),(s*10.1,y,deckz(y)+2.0),.09,8)
        cube('light',s*10.1,y,deckz(y)+2.1,.30,.28,.25)
# Ship name lettering on broad exterior hull and bridge front; no real vessel identity.
def text(n,body,loc,rotation,size):
    c=bpy.data.curves.new(body,'FONT');c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=.012
    ob=bpy.data.objects.new(body,c);bpy.context.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=rotation;ob.data.materials.append(M[n])
    bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.convert(target='MESH');ob.select_set(False)
# Vertical hull surfaces: text local X runs fore/aft, local Y points up.
for s in (-1,1):
    if s==1:rot=(math.pi/2,0,math.pi/2)
    else:rot=(math.pi/2,0,-math.pi/2)
    text('white','ATLAS HEAVY LIFT',(s*11.62,-1,2.3),rot,2.48)
    text('stripe','MULTIPURPOSE CARGO',(s*11.63,-1,1.35),rot,1.0)
text('hull','ATLAS', (0,-47.00,18.35),(math.pi/2,0,math.pi),1.18)
# Consolidate batches into one mesh per material.
for n,(vs,fs) in B.items():
    me=bpy.data.meshes.new('Atlas-'+n);me.from_pydata(vs,[],fs);me.update()
    ob=bpy.data.objects.new('Atlas-'+n,me);bpy.context.collection.objects.link(ob);me.materials.append(M[n])
# Recalculate normals where face orientation may vary; no hidden geometry or lights.
for ob in bpy.context.scene.objects:
    if ob.type=='MESH':
        bpy.context.view_layer.objects.active=ob;ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.context.scene.objects:
    if ob.type=='MESH':ob.select_set(True)
path=OUT/'atlas-heavy-lift.glb'
bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=False,export_apply=True,export_yup=True)
tri=0;vv=0;pts=[]
for ob in bpy.context.scene.objects:
    if ob.type=='MESH':
        ob.data.calc_loop_triangles();tri+=len(ob.data.loop_triangles);vv+=len(ob.data.vertices)
        pts.extend(tuple(ob.matrix_world@Vector(v)) for v in ob.bound_box)
lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)]
stats={'name':'Atlas Heavy Lift · Multipurpose Cargo Ship','slug':'atlas-heavy-lift','length_art_units':round(hi[1]-lo[1],3),'blender_bounds':[lo,hi],'gltf_bounds':[[lo[0],lo[2],-hi[1]],[hi[0],hi[2],-lo[1]]],'triangles':tri,'vertices':vv,'mesh_objects':len([o for o in bpy.context.scene.objects if o.type=='MESH']),'materials':len(M),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bow_axis':'Blender +Y / glTF -Z','notes':'Original fictional exterior, static decorative cargo booms and loads only.'}
(OUT/'stats.json').write_text(json.dumps(stats,indent=2));print('ATLAS_HEAVY_LIFT',json.dumps(stats))
