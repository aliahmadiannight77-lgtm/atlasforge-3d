"""Atlas Terra – original fictional civilian luxury SUV exterior prop.
Front Blender +Y, glTF -Z. Artistic proportions. Static model, no operational systems.
Run: blender -b -t 3 --python build_terra.py
"""
from pathlib import Path
from collections import defaultdict
import bpy, math, json, hashlib
from mathutils import Vector, Matrix
OUT=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
def rgb(h):
    xs=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in xs)
defs={
 'pearl':('9FAFB8',.22,.60),'pearl_edge':('AAB9C2',.27,.59),'white':('E5EBED',.22,.46),
 'charcoal':('252C31',.51,.12),'graphite':('29343C',.31,.33),'rubber':('202225',.80,.01),
 'tread':('2C2D30',.76,.01),'silver':('BEC7CB',.23,.74),'alloy':('818B93',.27,.69),
 'black':('0B1218',.43,.11),'glass':('203D50',.17,.48),'glass_reflect':('517384',.23,.40),
 'led':('E3F5FF',.17,.26),'light_trim':('95BED3',.21,.53),'red':('B81F29',.23,.20),
 'redlight':('F04442',.19,.13),'amber':('F9B544',.25,.16),'cabin':('343B42',.65,.04),
 'seat':('6D675D',.68,.02),'darkmetal':('596064',.43,.45),'plate':('151F25',.46,.14),
 'badge':('C8DCE1',.20,.55),'grillemesh':('303A40',.50,.28),'grilleframe':('7D8892',.32,.62),'satin':('9AA4A8',.38,.50),
}
M={}
for n,(h,rough,metal) in defs.items():
    m=bpy.data.materials.new(n);m.diffuse_color=(*rgb(h),1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if n=='pearl':p.inputs['Coat Weight'].default_value=.67;p.inputs['Coat Roughness'].default_value=.16
    if n in ('led','redlight','amber'):p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=.25
    M[n]=m
B=defaultdict(lambda:[[],[]])
def add(n,vs,fs,smooth=False):
    p=B[(n,smooth)];i=len(p[0]);p[0].extend(tuple(v) for v in vs);p[1].extend(tuple(i+j for j in f) for f in fs)
def box(n,x,y,z,w,l,h):
    a,b,c=w/2,l/2,h/2
    add(n,[(x+dx*a,y+dy*b,z+dz*c) for dz in (-1,1) for dy in (-1,1) for dx in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
def rbox(n,center,dim,bevel=.035,segments=3,rot=None):
    # Beveled cuboid, then bake and batch to shared material.
    bpy.ops.mesh.primitive_cube_add(size=2,location=center);o=bpy.context.object
    o.scale=tuple(v/2 for v in dim)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if rot:o.rotation_euler=rot
    m=o.modifiers.new('soft edges','BEVEL');m.width=bevel;m.segments=segments
    m=o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    dep=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dep);me=e.to_mesh()
    vs=[o.matrix_world@v.co for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons]
    add(n,vs,fs,True);e.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True)
def rod(n,a,b,r=.01,N=12):
    a,b=Vector(a),Vector(b);d=b-a
    if d.length<1e-7:return
    d.normalize();u=d.cross(Vector((0,0,1)) if abs(d.z)<.93 else Vector((1,0,0))).normalized();v=d.cross(u).normalized()
    vs=[p+r*(math.cos(k*2*math.pi/N)*u+math.sin(k*2*math.pi/N)*v) for p in (a,b) for k in range(N)]
    fs=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)]
    add(n,vs,fs,True)
def line(n,pts,r=.008,N=8):
    for a,b in zip(pts,pts[1:]):rod(n,a,b,r,N)
def quad(n,a,b,c,d):add(n,[a,b,c,d],[(0,1,2,3)])
def profile(y,stations):
    if y<=stations[0][0]:return stations[0][1:]
    for a,b in zip(stations,stations[1:]):
        if a[0]<=y<=b[0]:
            t=(y-a[0])/(b[0]-a[0]);t=t*t*(3-2*t)
            return tuple(x+(v-x)*t for x,v in zip(a[1:],b[1:]))
    return stations[-1][1:]
# section width, shoulder height at each longitudinal station.
sections=[(-2.45,.76,1.092),(-2.37,.90,1.151),(-2.23,.961,1.183),(-1.86,.999,1.210),(-1.45,1.003,1.222),(-.85,.983,1.208),(-.28,.956,1.192),(.30,.963,1.182),(.86,.984,1.179),(1.24,.994,1.149),(1.51,.996,1.125),(1.93,.972,1.102),(2.22,.94,1.067),(2.38,.86,1.021),(2.46,.75,.995)]
wheel_y=(-1.48,1.48);R=.465
def arch(y):
    v=.335
    for wy in wheel_y:
        d=abs(y-wy)
        if d<R:v=max(v,.425+math.sqrt(max(0,R*R-d*d)))
    return v
def xside(y,z,t=0):
    w,b=profile(y,sections);u=(z-.34)/max(.01,b-.34)
    # Sculpted muscular fender shoulders, subtle curved door surfaces.
    u=max(0,min(1,u)); flare=sum(math.exp(-((y-wy)/.61)**2) for wy in wheel_y)
    crown=.045*flare*math.exp(-((z-.88)/.23)**2)
    # sculpted side relief: lower rocker undercut, door recess and sharp shoulder highlight
    shoulder=.028*math.exp(-((u-.83)/.105)**2)
    channel=-.021*math.exp(-((u-.49)/.14)**2)*(1-.43*min(1,flare))
    return w*(.885+.105*math.sin(math.pi*u*.91)+.027*u)+crown+shoulder+channel
# Dense sculpted lower body surfaces, shaped around wheel cut-outs.
ys=sorted(set([round(-2.45+i*4.91/120,6) for i in range(121)]+[round(w+R*math.sin(math.pi*i/40-math.pi/2),6) for w in wheel_y for i in range(41)]+[a[0] for a in sections]))
for side in (-1,1):
    lv=[0,.085,.18,.29,.44,.60,.72,.82,.91,1]
    verts=[]
    for y in ys:
        w,h=profile(y,sections);bottom=arch(y)
        for t in lv:
            z=bottom+(h-bottom)*t;x=xside(y,z)
            if t>.84:x-=.035*(t-.84)/.16
            verts.append((side*x,y,z))
    faces=[]
    for i in range(len(ys)-1):
        for j in range(len(lv)-1):
            a=i*len(lv)+j;b=a+len(lv);f=(a,b,b+1,a+1)
            faces.append(f if side==1 else tuple(reversed(f)))
    add('pearl',verts,faces,True)
    # Wheel arch dark plastic outer rim, width and curvature blend into lower sill.
    for wy in wheel_y:
        pts=[];a1=[]
        for i in range(65):
            a=math.pi*i/64
            y=wy+R*math.cos(a);z=.425+R*math.sin(a)
            x=xside(y,z)+.007;pts.append((side*x,y,z))
            ro=R+.042;yy=wy+ro*math.cos(a);zz=.425+ro*math.sin(a)
            a1.append((side*(xside(yy,zz)+.008),yy,zz))
        for i in range(64):quad('charcoal',pts[i],pts[i+1],a1[i+1],a1[i])
        # dark well side liner, visibly separated from sculpted opening
        v=[];f=[]
        for i in range(65):
            a=math.pi*i/64
            y=wy+(R-.02)*math.cos(a);z=.425+(R-.02)*math.sin(a)
            v.extend([(side*.70,y,z),(side*(xside(y,z)-.025),y,z)])
        for i in range(64):f.append((2*i,2*i+2,2*i+3,2*i+1))
        add('black',v,f,True)
# hood lid and lower-body caps including underfloor.
for a,b in zip(ys,ys[1:]):
    wa,ha=profile(a,sections);wb,hb=profile(b,sections)
    for i in range(12):
        t=-1+2*i/12;u=-1+2*(i+1)/12
        def top(y,w,h,x):
            # Curved hood crown, subtle ridges blending toward the front lamps.
            hood=max(0,min(1,(y-.73)/.34))*max(0,min(1,(2.46-y)/.35))
            shoulder=.040*math.exp(-((abs(x)-.64)/.14)**2)*hood
            crown=.083*(1-x*x)*hood+.028*(1-x*x)
            return (x*(w-.036),y,h+crown+shoulder)
        quad('pearl',top(a,wa,ha,t),top(a,wa,ha,u),top(b,wb,hb,u),top(b,wb,hb,t))
    # Floor is concealed beneath the passenger volume; no chassis detail.
    quad('charcoal',(-wa*.78,a,.34),(wa*.78,a,.34),(wb*.78,b,.34),(-wb*.78,b,.34))
for y in (-2.45,):
    w,h=profile(y,sections)
    quad('pearl',(-w*.93,y,.40),(w*.93,y,.40),(w*.95,y,h),( -w*.95,y,h))
# Lower valances and rocker trims integrated into body profile.
# Front lower trim is formed directly into the sculpted bumper face below.
# No separate protruding block. 
rbox('charcoal',(0,-2.295,.485),(1.83,.27,.27),.095,6)
rbox('silver',(0,-2.46,.37),(1.26,.09,.085),.023,3)
for s in (-1,1):
    rbox('charcoal',(s*.940,0,.379),(.11,1.82,.118),.039,5)
    rbox('satin',(s*.985,0,.388),(.037,1.59,.034),.012,4)
# Unified premium tall cabin with raked windshield, curved roof and framed glazing.
cab=[(-2.02,.841,1.177,.716,1.702),(-1.70,.873,1.205,.765,1.789),(-1.25,.882,1.217,.785,1.838),(-.75,.883,1.204,.798,1.855),(-.15,.875,1.188,.790,1.847),(.40,.864,1.182,.770,1.817),(.95,.839,1.176,.724,1.776)]
def topy(y):
    return y+.265*max(0,min(1,(-1.20-y)/.82))-.505*max(0,min(1,(y+.05)/1.0))
def cabpt(y,t,s,offset=0):
    w,b,wr,h=profile(y,cab)
    x=w+(wr-w)*t+.035*math.sin(math.pi*t)-.018*(t**4)
    return (s*(x+offset),y+(topy(y)-y)*t,b+(h-b)*t)
def cabpatch(n,y0,y1,t0,t1,s,offset=0,ny=10,nz=5):
    v=[cabpt(y0+(y1-y0)*i/ny,t0+(t1-t0)*j/nz,s,offset) for i in range(ny+1) for j in range(nz+1)]
    f=[]
    for i in range(ny):
        for j in range(nz):
            a=i*(nz+1)+j;face=(a,a+nz+1,a+nz+2,a+1)
            f.append(face if s==1 else tuple(reversed(face)))
    add(n,v,f,True)
for side in (-1,1):
    # Paint the cabin side first, then the continuous dark glass band.
    cabpatch('pearl',-2.02,.95,0,1,side,0,74,11)
    for y0,y1 in [(-1.930,-1.27),(-1.165,-.20),(-.105,.865)]:
        cabpatch('charcoal',y0,y1,.095,.920,side,.008,22,9)
        cabpatch('glass',y0+.030,y1-.030,.143,.868,side,.015,22,10)
        # Narrow satin lower window frame, no artificial stripes on the glass.
        line('satin',[cabpt(y0+(y1-y0)*i/15,.106,side,.021) for i in range(16)],.0045,8)
    # Black B-pillar and C-pillar accent strip, with wider pearl rear pillar.
    for y0,y1 in [(-1.27,-1.165),(-.20,-.105)]:
        cabpatch('charcoal',y0,y1,.078,.93,side,.009,5,8)
    line('charcoal',[cabpt(-2.02+i*2.97/64,.065,side,.010) for i in range(65)],.009,8)
    cabpatch('graphite',-2.02,.95,.943,1.0,side,.003,65,3)
# Curved front and rear glazing with actual connecting frame; no intersecting interior.
def screenpt(y,t,u,offset=0):
    l=cabpt(y,t,-1);r=cabpt(y,t,1)
    x=l[0]+(r[0]-l[0])*(u+1)/2
    yy=l[1];zz=l[2]
    # Slight windshield transverse curvature, true front/back layer separation.
    s=1 if y>0 else -1
    return (x,yy+s*(.043*(1-u*u)+offset),zz)
def screenpatch(n,y,t0,t1,u0,u1,off=0,nt=10,nu=16):
    vs=[screenpt(y,t0+(t1-t0)*i/nt,u0+(u1-u0)*j/nu,off) for i in range(nt+1) for j in range(nu+1)]
    fs=[]
    for i in range(nt):
        for j in range(nu):
            a=i*(nu+1)+j;fs.append((a,a+1,a+nu+2,a+nu+1))
    add(n,vs,fs,True)
for y in (-2.02,.95):
    screenpatch('charcoal',y,0,1,-1,1,0)
    screenpatch('glass',y,.090,.926,-.932,.932,.013,nt=14,nu=24)
    # regular dark window edge, thin body frame and windshield wiper silhouettes.
    for u in (-1,1):line('charcoal',[screenpt(y,i/18,u,.006) for i in range(19)],.008,8)
    if y>0:
        for x in (-.42,.12):
            a=screenpt(y,.082,x,.016);b=screenpt(y,.12,x+.32,.018);rod('charcoal',a,b,.006,8)
    # Continuous solid black header closes the curved roof-to-glazing transition.
    # Roof edge curves upward transversely; the glass top has a different crown.
    def roof_header(u):
        l=cabpt(y,1,-1);r=cabpt(y,1,1)
        return (l[0]+(r[0]-l[0])*(u+1)/2,l[1],l[2]+.060*(1-u*u)+.002)
    for i in range(40):
        a=-1+2*i/40;b=-1+2*(i+1)/40
        quad('charcoal',screenpt(y,.925,a,.015),screenpt(y,.925,b,.015),roof_header(b),roof_header(a))
# Smooth slightly arched roof panel sampled from cabin perimeter.
vr=[];fr=[];NY=56;NX=18
for i in range(NY+1):
    y=-2.02+2.97*i/NY;a=cabpt(y,1,-1);b=cabpt(y,1,1)
    for j in range(NX+1):
        u=-1+2*j/NX;x=a[0]+(b[0]-a[0])*(u+1)/2
        vr.append((x,a[1],a[2]+.060*(1-u*u)))
for i in range(NY):
    for j in range(NX):
        a=i*(NX+1)+j;fr.append((a,a+1,a+NX+2,a+NX+1))
add('graphite',vr,fr,True)
# Flush roof glazing plane and subtle shark-fin antenna; low-profile roof rails.
rbox('glass',(0,-.65,1.914),(1.05,1.36,.018),.055,5)
for side in (-1,1):
    # integrated slim rails supported by tapered feet.
    line('satin',[(side*.635,-1.56,1.832),(side*.645,-1.24,1.888),(side*.658,-.75,1.924),(side*.651,-.21,1.919),(side*.627,.20,1.878)],.024,14)
    for y,z in [(-1.39,1.855),(-.74,1.897),(.08,1.866)]:rbox('charcoal',(side*.64,y,z),(.091,.155,.044),.021,5)
rbox('charcoal',(0,-1.49,1.846),(.087,.21,.062),.031,5)
# Interior silhouettes tucked beneath opaque glazing.
rbox('cabin',(0,-.20,1.14),(1.44,2.36,.12),.06,4)
for x in (-.37,.37):
    for y in (-.87,.16):
        rbox('seat',(x,y,1.21),(.46,.54,.17),.065,4)
        rbox('seat',(x,y-.19,1.43),(.44,.14,.44),.06,4)
        rbox('seat',(x,y-.19,1.65),(.25,.12,.16),.04,3)
rbox('cabin',(0,.72,1.19),(1.38,.28,.13),.05,4)
rbox('charcoal',(0,.20,1.28),(.19,.68,.20),.04,3)
# Sculpted continuous front fascia, using a true curved surface and flush dark recesses.
def facept(x,z,offset=0):
    u=min(1,abs(x)/.96)
    y=2.464-.160*(u**2.50)-.105*(max(0,.57-z)/.24)**1.6-.014*(max(0,z-1.03)/.08)
    return (x,y+offset,z)
# Trim the existing front shoulder and hood geometry to the curved fascia envelope.
# The previous loft had a flat end station that intersected the corner lenses.
# Clamp only already-created body vertices, preserving newly added fascia/inlays.
for (mat,smooth),batch in B.items():
    if mat in ('pearl','pearl_edge','charcoal','graphite','white'):
        corrected=[]
        for x,y,z in batch[0]:
            if y>2.16 and .30<=z<=1.16:
                limit=facept(x,z,-.014)[1]
                if y>limit:y=limit
            corrected.append((x,y,z))
        batch[0]=corrected
def face_patch(n,x0,x1,z0,z1,off=0,nx=18,nz=9):
    vs=[facept(x0+(x1-x0)*i/nx,z0+(z1-z0)*j/nz,off) for i in range(nx+1) for j in range(nz+1)]
    fs=[]
    for i in range(nx):
        for j in range(nz):
            a=i*(nz+1)+j;fs.append((a,a+nz+1,a+nz+2,a+1))
    add(n,vs,fs,True)
# Body-colour panel with varying width by z. Wrap toward shoulders and lower matte valance.
front_rows=[(.329,.74),(.355,.86),(.408,.92),(.475,.957),(.54,.975),(.61,.982),(.72,.982),(.83,.977),(.94,.961),(1.035,.922),(1.083,.846)]
for (z0,w0),(z1,w1) in zip(front_rows,front_rows[1:]):
    n='charcoal' if z1<=.54 else 'pearl'
    for j in range(48):
        t=-1+2*j/48;u=-1+2*(j+1)/48
        quad(n,facept(t*w0,z0),facept(u*w0,z0),facept(u*w1,z1),facept(t*w1,z1))
# Recessed grille broad dark trapezoid follows curved front rather than standing on it.
def panel(n,outline,offset=0,center=None):
    if center is None:center=(sum(x for x,z in outline)/len(outline),sum(z for x,z in outline)/len(outline))
    # Subdivide each fan sector onto the actual curved fascia, preventing clipping.
    N=9;vs=[];fs=[]
    for q,p in enumerate(outline):
        r=outline[(q+1)%len(outline)];ids={}
        for i in range(N+1):
            for j in range(N-i+1):
                x=center[0]+(p[0]-center[0])*i/N+(r[0]-center[0])*j/N
                z=center[1]+(p[1]-center[1])*i/N+(r[1]-center[1])*j/N
                ids[i,j]=len(vs);vs.append(facept(x,z,offset))
        for i in range(N):
            for j in range(N-i):
                fs.append((ids[i,j],ids[i+1,j],ids[i,j+1]))
                if j<N-i-1:fs.append((ids[i+1,j],ids[i+1,j+1],ids[i,j+1]))
    add(n,vs,fs,True)
gr=[(-.675,1.004),(-.625,1.039),(.625,1.039),(.675,1.004),(.635,.685),(.559,.622),(-.559,.622),(-.635,.685)]
panel('graphite',gr,.015)
gr2=[(-.636,.996),(-.600,1.015),(.600,1.015),(.636,.996),(.597,.705),(.54,.650),(-.54,.650),(-.597,.705)]
panel('black',gr2,.024)
# Fine diamond pattern inside grille, matte depth between silver horizontal blades.
for row in range(9):
    z=.674+row*.039;w=.544+(.055*(z-.67)/.33)
    for col in range(-14,15):
        x=col*.042+(.021 if row%2 else 0)
        if abs(x)+.023>w:continue
        pts=[facept(x,z+.020,.026),facept(x+.021,z,.026),facept(x,z-.020,.026),facept(x-.021,z,.026),facept(x,z+.020,.026)]
        line('grillemesh',pts,.0026,5)
for z in (.718,.782,.846,.910,.980):
    w=.566+(.040*(z-.718)/.262)
    pts=[facept(-w+i*2*w/24,z,.036) for i in range(25)]
    line('graphite',pts,.010,10)
    line('grilleframe',[facept(-w+i*2*w/24,z+.005,.043) for i in range(25)],.0045,8)
# Separate angular LED headlamp panels: thin DRL and dark inset projectors.
for side in (-1,1):
    points=[(.680,1.024),(.898,1.030),(.944,.995),(.932,.884),(.687,.874),(.657,.913)]
    pts=[(side*x,z) for x,z in points]
    panel('charcoal',pts,.018)
    panel('glass',[(side*x,z) for x,z in [( .689,1.008),(.883,1.010),(.925,.985),(.912,.900),(.699,.892),(.674,.921)]],.030)
    # upper DRL gently follows curved body and a short downturned outer signature.
    line('led',[facept(side*x,z,.041) for x,z in [( .684,1.001),(.745,1.005),(.815,1.008),(.883,1.008),(.910,.988),(.910,.968)]],.012,10)
    for j,x in enumerate((.711,.786,.861)):
        face_patch('light_trim',side*x-.026,side*x+.026,.912,.957,.037,5,4)
        face_patch('led',side*x-.017,side*x+.017,.923,.945,.043,4,3)
    face_patch('amber',side*.917-.011,side*.917+.011,.923,.958,.037,4,4)
    # sculpted lower side air recesses and integrated light strip.
    lp=[(side*x,z) for x,z in [(.60,.540),(.87,.535),(.912,.480),(.847,.409),(.657,.421),(.582,.477)]]
    panel('black',lp,.020)
    line('satin',[facept(side*x,.490,.024) for x in (.657,.70,.75,.80,.848)],.009,8)
    line('led',[facept(side*x,.491,.029) for x in (.70,.74,.79)],.008,8)
# Lower central recessed intake, smooth satin lower lip, and plate set tightly to fascia.
panel('black',[(-.53,.530),(.53,.530),(.570,.474),(.49,.407),(-.49,.407),(-.570,.474)],.018)
for z in (.450,.486):line('graphite',[facept(-.47+i*.94/22,z,.025) for i in range(23)],.008,8)
line('satin',[facept(-.64+i*1.28/30,.357+.026*(1-((-1+2*i/30)**2)),.028) for i in range(31)],.019,12)
rbox('plate',(0,2.489,.589),(.43,.021,.112),.018,4)
rbox('white',(0,2.503,.589),(.39,.007,.086),.012,4)
# Bonnet contours are sculpted into its surface rather than floating seams.
# Modern tailgate, tail lamps and trim.
rbox('pearl',(0,-2.411,.95),(1.66,.095,.38),.06,5)
rbox('charcoal',(0,-2.471,1.024),(1.23,.032,.11),.024,3)
rbox('red',(0,-2.489,1.03),(1.04,.025,.034),.010,3)
for s in (-1,1):
    rbox('graphite',(s*.802,-2.342,1.022),(.31,.157,.298),.058,5)
    rbox('red',(s*.802,-2.427,1.031),(.250,.036,.228),.042,5)
    rbox('redlight',(s*.802,-2.450,1.103),(.223,.025,.044),.012,3)
    rbox('redlight',(s*.801,-2.448,1.033),(.235,.025,.037),.010,3)
    rbox('white',(s*.802,-2.446,.947),(.193,.025,.040),.012,3)
    rbox('red',(s*.938,-2.365,.97),(.041,.156,.14),.018,3)
rbox('charcoal',(0,-2.474,.76),(.52,.032,.173),.025,4)
rbox('white',(0,-2.493,.76),(.42,.008,.108),.014,3)
# Side exterior mirrors, doors, body seams, handles.
for s in (-1,1):
    # mirror on short dark pedestal, pearl cap and black reflector
    rod('charcoal',(s*.858,.78,1.238),(s*1.020,.80,1.332),.037,12)
    rbox('charcoal',(s*1.045,.799,1.345),(.244,.229,.139),.062,6,rot=(0,0,-s*.12))
    rbox('pearl',(s*1.047,.827,1.363),(.227,.177,.106),.051,6,rot=(0,0,-s*.12))
    rbox('glass_reflect',(s*1.045,.679,1.344),(.195,.017,.097),.040,5,rot=(0,0,-s*.12))
    rbox('led',(s*1.044,.889,1.346),(.165,.012,.014),.006,4,rot=(0,0,-s*.12))
    # Painted side panel seams are thin recessed-looking lines, not protruding trim.
    def seampt(y,z,clearance=.0105):
        h=profile(y,sections)[1];bot=arch(y);t=max(0,min(1,(z-bot)/max(.01,h-bot)))
        # Exactly match upper edge taper in the original loft.
        x=xside(y,z)-.035*max(0,(t-.84)/.16)
        return (s*(x+clearance),y,z)
    for y in (-1.10,-.11,.91):
        z0=max(.46,arch(y)+.065);z1=profile(y,sections)[1]-.042
        if z1>z0:
            pts=[seampt(y,z0+(z1-z0)*i/24) for i in range(25)]
            line('graphite',pts,.0035,7)
    for y in (-.76,.16):
        z=1.077;x=s*(xside(y,z)+.009)
        rbox('charcoal',(x,y,z),(.021,.233,.046),.015,4)
        rbox('satin',(x+s*.013,y,z+.003),(.025,.197,.032),.014,5)
    # shoulder belt contour and satin sill accent
    # Shoulder highlights come from the actual sculpted door geometry.
    # No floating decorative line that may intersect the curved body.
    for y in (-2.15,2.14):
        rbox('amber' if y>0 else 'red',(s*(profile(y,sections)[0]+.005),y,.68),(.025,.20,.065),.012,3)
# Wheel profiles, deep rubber tire surface and six ornate alloy spokes.
def revolution(n,xc,yc,zc,profile,N=64):
    v=[];f=[]
    for ax,r in profile:
        for i in range(N):
            a=i*2*math.pi/N;v.append((xc+ax,yc+r*math.cos(a),zc+r*math.sin(a)))
    for j in range(len(profile)-1):
        for i in range(N):
            k=(i+1)%N;a=j*N+i;b=j*N+k;f.append((a,b,b+N,a+N))
    add(n,v,f,True)
def tire(side,y):
    x=side*.842;z=.420
    # profile includes inside sidewall, rounded shoulders, broad tread, visible sidewall.
    prof=[(-.128,.249),(-.143,.306),(-.141,.360),(-.105,.401),(-.059,.418),(.059,.418),(.105,.401),(.141,.360),(.143,.306),(.128,.249),(-.128,.249)]
    revolution('rubber',x,y,z,prof,80)
    # Fine tread grooves as subtle raised narrow rounded blocks around circumference.
    for i in range(60):
        a=i*2*math.pi/60
        for j in (-1,0,1):
            u=.075*j
            aa=a+j*.016;r=.418
            yy=y+(r+.002)*math.cos(aa);zz=z+(r+.002)*math.sin(aa)
            # simple cuboid patches aligned to radial normal, no functional tire engineering.
            t=Vector((0,-math.sin(aa),math.cos(aa)));n=Vector((0,math.cos(aa),math.sin(aa)));c=Vector((x+u,yy,zz));X=Vector((1,0,0))
            vs=[c+X*dx*.033+t*dy*.012+n*dz*.0018 for dz in (-1,1) for dy in (-1,1) for dx in (-1,1)]
            add('tread',vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
    # Outer and inner satin wheel rim ring.
    outx=x+side*.146
    revolution('rubber',x,y,z,[(side*.141,.310),(side*.145,.313),(side*.143,.316)],80)
    revolution('rubber',x,y,z,[(side*.135,.350),(side*.141,.352),(side*.138,.356)],80)
    revolution('alloy',x,y,z,[(-.122,.246),(-.124,.221),(.124,.221),(.139,.246),(-.122,.246)],72)
    revolution('silver',x,y,z,[(side*.145,.246),(side*.158,.244),(side*.160,.221),(side*.143,.214)],80)
    revolution('graphite',x,y,z,[(side*.115,.209),(side*.121,.206),(side*.122,.085),(side*.115,.082)],64)
    # six split sculptural spokes, visibly inset central hub.
    for i in range(6):
        a=i*2*math.pi/6
        for d in (-.15,.15):
            theta=a+d
            p=(outx,y+.065*math.cos(theta),z+.065*math.sin(theta))
            q=(outx-side*.012,y+.221*math.cos(theta+.07*d),z+.221*math.sin(theta+.07*d))
            # Faceted tapered alloy blades rather than simple round rods.
            A=Vector(p);Bv=Vector(q);D=(Bv-A).normalized();T=Vector((0,-D.z,D.y)).normalized();X=Vector((side,0,0))
            vs=[A+T*u*.014+X*v*.009 for v in (-1,1) for u in (-1,1)]+[Bv+T*u*.019+X*v*.009 for v in (-1,1) for u in (-1,1)]
            add('alloy',vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    rod('silver',(outx-side*.024,y,z),(outx+side*.013,y,z),.068,36)
    rod('graphite',(outx+side*.010,y,z),(outx+side*.026,y,z),.035,30)
    for a in [i*2*math.pi/6 for i in range(6)]:
        yy=y+.048*math.cos(a);zz=z+.048*math.sin(a);rod('darkmetal',(outx+side*.010,yy,zz),(outx+side*.025,yy,zz),.009,10)
for side in (-1,1):
    for wy in wheel_y:tire(side,wy)
# Original brand lettering, neutral model name; no Toyota logo reproduction.
def text(n,body,loc,rot,size):
    c=bpy.data.curves.new(body,'FONT');c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=.0007
    o=bpy.data.objects.new(body,c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.data.materials.append(M[n])
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
text('black','TERRA',(0,2.508,.589),(math.pi/2,0,math.pi),.057)
text('black','TERRA',(0,-2.501,.760),(math.pi/2,0,0),.066)
# Create consolidated surface batches with smoothed rounded materials.
for (n,smooth),(verts,faces) in B.items():
    me=bpy.data.meshes.new('Terra-'+n+('-smooth' if smooth else ''));me.from_pydata(verts,[],faces);me.update()
    if smooth:
        for p in me.polygons:p.use_smooth=True
    ob=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(ob);me.materials.append(M[n])
# recalculate normals to render as intended
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:
    if o.type=='MESH':o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
path=OUT/'atlas-terra.glb'
bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=False,export_apply=True,export_yup=True)
tri=0;verts=0;pts=[]
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles);verts+=len(o.data.vertices);pts.extend(tuple(o.matrix_world@Vector(p)) for p in o.bound_box)
lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)]
st={'name':'Atlas Terra · Toyota-inspired SUV','slug':'atlas-terra','triangles':tri,'vertices':verts,'mesh_objects':len([o for o in bpy.context.scene.objects if o.type=='MESH']),'blender_bounds':[lo,hi],'gltf_bounds':[[lo[0],lo[2],-hi[1]],[hi[0],hi[2],-lo[1]]],'dimensions':[hi[i]-lo[i] for i in range(3)],'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'front':'Blender +Y/glTF -Z','note':'Fictional civilian SUV exterior only; no functional vehicle systems.'}
(OUT/'stats.json').write_text(json.dumps(st,indent=2));print('ATLAS_TERRA',json.dumps(st))
