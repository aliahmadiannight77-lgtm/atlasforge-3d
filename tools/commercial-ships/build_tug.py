"""Original fictional civilian harbor tug exterior for the AtlasForge art collection.
All proportions are arbitrary scenic art units, not ship design specifications.
Run: blender -b -t 4 --python build_tug.py
"""
import bpy, math, os, sys, json, hashlib
from mathutils import Vector
from math import sin, cos, pi
from pathlib import Path
out=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def mat(name, color, metallic=.05, rough=.55):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(*color,1);bs.inputs["Metallic"].default_value=metallic;bs.inputs["Roughness"].default_value=rough;return m
navy=mat("Deep harbor navy",(.035,.09,.145),.28,.40)
lower=mat("Brick antifouling paint",(.30,.10,.07),.08,.66)
waterline=mat("Dark painted band",(.035,.047,.052),.04,.63)
ivory=mat("Cream white cabin",(.89,.88,.78),.11,.42)
orange=mat("Signal orange",(.98,.30,.075),.10,.40)
orangeDark=mat("Sunset accent",(.65,.12,.035),.12,.49)
deck=mat("Weathered teal deck",(.13,.23,.24),.10,.62)
rubber=mat("Matte rubber fenders",(.022,.027,.030),0,.94)
rubberEdge=mat("Raised fender detail",(.07,.075,.076),0,.85)
gray=mat("Gray equipment",(.34,.40,.42),.28,.43)
steel=mat("Brushed deck rails",(.53,.61,.62),.55,.30)
glass=mat("Night teal glazing",(.035,.125,.16),.32,.19)
glassBlue=mat("Blue reflected glass",(.09,.23,.27),.35,.23)
glassFrame=mat("Graphite trim",(.025,.038,.042),.23,.35)
cream=mat("Painted lettering",(.93,.94,.86),.02,.50)
red=mat("Safety red accents",(.69,.055,.035),.10,.45)
green=mat("Marine green detail",(.08,.40,.21),.10,.40)
def assign(obj,m):obj.data.materials.append(m);return obj
def mesh(name,verts,faces,materials,indices=None,smooth=False):
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(name,d);scene.collection.objects.link(o)
 for m in materials:d.materials.append(m)
 for p in d.polygons:
  if indices is not None:p.material_index=indices[p.index]
  p.use_smooth=smooth
 return o
def bevel(o,width=.08,segments=1):
 if width>0:
  mod=o.modifiers.new("Painted edge highlights","BEVEL");mod.width=width;mod.segments=segments;mod.limit_method="ANGLE"
  mod=o.modifiers.new("Weighted surface normals","WEIGHTED_NORMAL");mod.keep_sharp=True;mod.weight=40
 return o
def box(name,loc,dims,m,b=.07,rot=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if rot:o.rotation_euler=rot
 assign(o,m);return bevel(o,b,1) if b else o
def cyl(name,a,b,r,m,n=12):
 a,b=Vector(a),Vector(b);v=b-a;L=v.length
 if L<.001:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=L,location=(a+b)*.5);o=bpy.context.object;o.name=name;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();assign(o,m)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return o
def tube(name,points,r,m,res=5):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=1;d.bevel_depth=r;d.bevel_resolution=res
 spl=d.splines.new('POLY');spl.points.add(len(points)-1)
 for v,p in zip(spl.points,points):v.co=(*p,1.0)
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);assign(o,m);return o
def torus(name,loc,major,minor,m,normal=(0,0,1),seg=24,tube_seg=10):
 bpy.ops.mesh.primitive_torus_add(major_segments=seg,minor_segments=tube_seg,location=loc,major_radius=major,minor_radius=minor)
 o=bpy.context.object;o.name=name;o.rotation_euler=Vector(normal).to_track_quat('Z','Y').to_euler();assign(o,m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def text_obj(name,label,loc,size,m,rot,extrude=.012):
 d=bpy.data.curves.new(name,'FONT');d.body=label;d.size=size;d.align_x='CENTER';d.align_y='CENTER';d.extrude=0;d.bevel_depth=0;d.resolution_u=2
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;assign(o,m);return o
# Artistic hull sections: broad midsection, rounded stern, elevated curved bow.
# For consistent Three.js preview, bow is Blender +Y (glTF -Z).
stations=[(-16,.35,2.78,-1.2),(-15.7,2.5,2.72,-1.8),(-15,3.9,2.65,-2.05),(-13.8,4.6,2.62,-2.22),(-11.5,5.05,2.65,-2.38),(-8.0,5.3,2.68,-2.53),(-3.4,5.45,2.73,-2.62),(2.0,5.45,2.78,-2.60),(6.5,5.36,2.91,-2.44),(10.3,4.95,3.05,-2.21),(13.0,4.1,3.25,-1.75),(14.9,2.65,3.49,-1.02),(15.65,1.3,3.62,-.25),(16.0,.15,3.72,.65)]
# The stacked hull color bands are purely visual paint breaks.
profile=[(.0,.00),(.35,.025),(.65,.09),(.84,.18),(.94,.31),(.99,.46),(1,.52),(1,.60),(1,.68),(1,.83),(.985,.955),(.965,1)]
verts=[];faces=[];ids=[]
for y,w,zdeck,zbottom in stations:
 for sign in [1,-1]:
  # each side is a separate contour, from bottom to deck
  seq=profile if sign==1 else list(reversed(profile))
  for wx,h in seq:verts.append((sign*w*wx,y,zbottom+(zdeck-zbottom)*h))
n=len(profile)*2
for i in range(len(stations)-1):
 for j in range(n):
  faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
  # material by vertical band from the pair of contour vertices
  k=j if j<len(profile) else 2*len(profile)-1-j
  u=profile[min(k,len(profile)-1)][1]
  ids.append(0 if u<.49 else 1 if u<.61 else 2 if u<.92 else 3)
faces.extend([tuple(reversed(range(n))),tuple((len(stations)-1)*n+j for j in range(n))]);ids.extend([2,2])
hull=mesh("Rounded tug hull • painted exterior",verts,faces,[lower,waterline,navy,ivory],ids,True)
# recalculate visible normals on hull mesh
bpy.context.view_layer.objects.active=hull;hull.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');hull.select_set(False)
def section(y):
 for a,b in zip(stations,stations[1:]):
  if a[0]<=y<=b[0]:
   t=(y-a[0])/(b[0]-a[0]);return tuple(a[i]+(b[i]-a[i])*t for i in range(1,4))
 return stations[0][1:] if y<stations[0][0] else stations[-1][1:]
# Top deck follows the exact visible sheer line, no exposed gaps.
dv=[]
for y,w,z,_ in stations:dv.append((w*.94,y,z+.03))
for y,w,z,_ in reversed(stations):dv.append((-w*.94,y,z+.03))
mesh("Deck top",dv,[tuple(range(len(dv)))],[deck])
# continuous rounded rub rail around the hull edge
for side in [-1,1]:
 line=[(side*w*.98,y,z-.12)for y,w,z,_ in stations]
 tube("Rubber hull edge",line,.22,rubber,3)
 tube("Upper paint accent",[(side*w*.99,y,z-.48)for y,w,z,_ in stations],.035,orange,2)
# Tire-like static rubber artwork and painted restraint accents along both sides.
for s in [-1,1]:
 for y in [-12.8,-10.7,-8.6,-6.5,-4.3,-2.1,0.2,2.4,4.6,6.8,9.0,11.2,13.1]:
  w,z,b=section(y);px=s*(w*.985+.20);normal=(s,.0,.0)
  torus("Side rubber fender",(px,y,z-.75),.57,.19,rubber,normal,18,8)
  torus("Fender molded edge",(px+s*.115,y,z-.75),.64,.055,rubberEdge,normal,16,5)
  cyl("Fender hanger",(px,y,z-.10),(px,y,z-.41),.055,steel,8)
# dense curved bow fenders visually distinct from the side units
for yy in [14.0,14.9,15.5]:
 w,z,_=section(yy)
 for s in [-1,1]:
  torus("Bow rubber bumper",(s*(w*.97+.18),yy,z-.48),.47,.23,rubber,(s*.85,.53,0),18,8)
# rounded stern bumper loops and black contact strip
for x in [-1.7,-.55,.55,1.7]:
 torus("Stern rubber bumper",(x,-15.43,2.28),.49,.18,rubber,(0,-1,0),18,8)
# Deck edges: slender cream rails; lower gap is open, not a solid wall.
for s in [-1,1]:
 for lo,hi in [(-14.6,-7.5),(-6.7,12.5),(12.5,15.15)]:
  seg=max(3,math.ceil((hi-lo)/1.55));points=[]
  for k in range(seg+1):
   y=lo+(hi-lo)*k/seg;w,z,_=section(y);x=s*(w*.87);points.append((x,y,z+.77))
   cyl("Painted railing post",(x,y,z+.02),(x,y,z+.80),.055,ivory,8)
  tube("Top handrail",points,.052,ivory,3)
  tube("Middle handrail",[(x,y,z-.37) for x,y,z in points],.038,ivory,2)
# Rounded stepped cabin silhouette, fore-oriented pilothouse. No operational systems.
box("Deckhouse foundation",(0,2.0,3.17),(7.9,9.4,.77),orangeDark,.20)
box("Lower orange bridge house",(0,2.5,4.48),(7.1,8.3,2.4),orange,.30)
box("Cream horizontal belt",(0,2.5,5.63),(7.45,8.7,.31),ivory,.16)
box("Upper pilothouse",(0,3.3,6.88),(6.65,6.75,2.14),ivory,.28)
box("Dark wraparound glazing foundation",(0,3.38,7.05),(6.73,6.81,1.23),glassFrame,.25)
box("Pilothouse roof",(0,3.33,8.13),(7.25,7.25,.50),ivory,.24)
box("Orange roof edge",(0,3.33,8.38),(6.78,6.78,.16),orange,.12)
# Individually framed windows emphasize curved bridge cabin appearance
for s in [-1,1]:
 x=s*3.39
 for j,y in enumerate([.75,2.15,3.55,4.95,6.12]):
  box("Side glazing mullion",(x,y,7.08),(.105,1.14,1.01),glassFrame,.035)
  box("Side blue glazing",(x+s*.056,y,7.08),(.035,1.00,.86),glassBlue if j%3==0 else glass,.025)
  box("Side window sill",(x+s*.07,y,6.60),(.097,1.11,.079),ivory,.022)
 for j,y in enumerate([-.3,1.4,3.2,5.0]):
  box("Lower side window frame",(s*3.56,y,4.75),(.115,.79,.72),glassFrame,.065)
  box("Lower side window pane",(s*3.625,y,4.75),(.04,.67,.60),glassBlue,.04)
for front in [-1,1]:
 y=3.38+front*3.43
 for j,x in enumerate([-2.4,-.8,.8,2.4]):
  box("Bridge wrap glass frame",(x,y,7.08),(1.44,.10,1.03),glassFrame,.045)
  box("Bridge wrap glass",(x,y+front*.055,7.08),(1.30,.045,.88),glassBlue if front==1 and j in [0,3] else glass,.028)
  box("Bridge sash trim",(x,y+front*.07,6.59),(1.33,.10,.07),ivory,.022)
# Walkaround cabin catwalk with tiny railings.
for s in [-1,1]:
 x=s*3.88
 for y in [-.9,1.0,2.9,4.8,6.7]:cyl("Upper gallery rail support",(x,y,5.79),(x,y,6.58),.052,ivory,8)
 cyl("Upper gallery top rail",(x,-.9,6.58),(x,6.7,6.58),.053,ivory,10)
 cyl("Upper gallery middle rail",(x,-.9,6.25),(x,6.7,6.25),.040,ivory,8)
# Aft deckhouse contrast, grilles, vents and decorative exterior doors.
box("Aft lowered equipment housing",(0,-4.03,3.72),(4.8,4.0,1.58),ivory,.19)
box("Aft housing orange cap",(0,-4.03,4.56),(5.05,4.25,.23),orange,.10)
for s in [-1,1]:
 box("Aft cabin panel",(s*2.42,-4.25,3.84),(.09,2.9,1.05),gray,.055)
 for j in range(8):box("Painted grille strip",(s*2.49,-5.45+j*.32,3.87),(.055,.055,.76),glassFrame,.01)
 for y in [-.9,5.55]:
  box("Side exterior access panel",(s*3.59,y,4.11),(.104,.68,1.5),ivory,.05)
  box("Dark door pane",(s*3.65,y,4.51),(.037,.46,.43),glass,.035)
  cyl("Door grip",(s*3.67,y+.18,3.97),(s*3.67,y+.18,4.20),.033,steel,8)
# Upper deck safety rings, decorative box equipment and antenna silhouette.
for s in [-1,1]:
 for y in [.30,5.88]:
  torus("Orange life-ring artwork",(s*3.65,y,5.21),.32,.105,red,(s,0,0),18,8)
  for k in [0,pi/2,pi,1.5*pi]:
   box("Life-ring paint patch",(s*3.72,y+.32*cos(k),5.21+.32*sin(k)),(.13,.115,.115),cream,.025)
# A mast made of slender visual rods with small navigation-style light art.
cyl("Pilothouse mast",(0,.8,8.42),(0,.8,12.25),.125,gray,12)
for z,w in [(9.6,3.4),(10.55,4.2),(11.42,2.4)]:
 cyl("Mast crossbar",(-w/2,.8,z),(w/2,.8,z),.069,ivory,10)
 box("Mast light cap",(0,.8,z+.19),(.41,.32,.23),cream,.035)
for s in [-1,1]:
 cyl("Mast decorative spreader",(s*1.45,.8,9.6),(0,.8,11.65),.045,steel,8)
 cyl("Short roof antenna",(s*1.9,5.15,8.42),(s*1.9,5.15,10.15),.045,gray,8)
 box("Rounded exterior light",(s*2.97,3.35,8.50),(.45,.42,.22),red if s==-1 else green,.06)
box("Top horizontal antenna artwork",(0,.8,12.20),(2.8,.25,.16),ivory,.06)
cyl("Mast tip",(0,.8,12.22),(0,.8,12.82),.036,gray,8)
for s in [-1,1]:
 cyl("Short exterior vent",(s*1.40,-2.0,4.60),(s*1.40,-2.0,6.15),.28,gray,14)
 cyl("Vent rim",(s*1.40,-2.0,6.13),(s*1.40,-2.0,6.27),.34,rubber,14)
# Fore and aft deck decorative fittings: no user-operable components.
for y in [-13.8,-11.0,10.2,12.65]:
 w,z,_=section(y)
 for s in [-1,1]:
  x=s*w*.59
  box("Painted deck fitting base",(x,y,z+.14),(.88,.67,.23),gray,.075)
  cyl("Rounded deck fitting",(x,y,z+.20),(x,y,z+.68),.19,steel,12)
  cyl("Deck fitting cap",(x,y,z+.67),(x,y,z+.80),.28,gray,12)
# Decorative static deck machinery silhouette, smooth painted shapes only.
for y,z in [(-10.4,2.75),(11.1,3.14)]:
 box("Deck art equipment plinth",(0,y,z+.16),(3.4,1.7,.33),orangeDark,.12)
 box("Sealed painted cover",(0,y,z+.62),(2.70,1.30,.72),gray,.16)
 for s in [-1,1]:
  cyl("Decorative cover end cap",(s*1.45,y,z+.59),(s*1.67,y,z+.59),.44,orange,16)
 for j in range(5):box("Painted surface ribs",(-1+j*.5,y-.67,z+.65),(.065,.065,.48),rubberEdge,.016)
# A tiny decorative rope coil, little cap, and visually repeated deck stripes.
for yy in [-8.7,-12.6,12.15]:
 for s in [-1,1]:
  w,z,_=section(yy);x=s*w*.35
  points=[(x+(0.14+.027*k)*cos(k*.37),yy+(0.14+.027*k)*sin(k*.37),z+.09)for k in range(31)]
  tube("Decorative deck rope curve",points,.047,cream,1)
for y in [-14.2,-8.1,9.5,13.6]:
 w,z,_=section(y)
 box("Deck painted accent",(0,y,z+.04),(w*1.04,.10,.026),cream,.006)
# Distinctive name labels visible on both sides, as modeled painted text.
for s in [-1,1]:
 # Text plane normal points toward exterior side.
 text_obj("Hull lettering","PRISM HARBOR",(s*5.46,0.15,1.86),.70,cream,(pi/2,0,s*pi/2),.008)
 text_obj("Cabin designation","TUG 07",(s*3.66,2.4,3.4),.46,cream,(pi/2,0,s*pi/2),.007)
text_obj("Bow cabin lettering","PRISM",(0,6.62,5.12),.61,cream,(pi/2,0,pi),.009)
# Keep an editable standalone .blend. Export only the static exterior meshes.
bpy.context.view_layer.update()
blend=out/'prism-harbor-tug.blend';glb=out/'prism-harbor-tug.glb'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_extras=False)
dg=bpy.context.evaluated_depsgraph_get();bounds=[];triangles=0;meshcount=0
for ob in scene.objects:
 if ob.type not in ('MESH','CURVE','FONT'):continue
 ev=ob.evaluated_get(dg);me=ev.to_mesh()
 if me is None:continue
 me.calc_loop_triangles();triangles+=len(me.loop_triangles);meshcount+=1
 for v in me.vertices:bounds.append(ob.matrix_world @ v.co)
 ev.to_mesh_clear()
mins=[min(v[i]for v in bounds)for i in range(3)];maxs=[max(v[i]for v in bounds)for i in range(3)]
stats={'name':'Prism Harbor · Port Tugboat','asset':glb.name,'source':blend.name,'generator':Path(__file__).name,'triangles':triangles,'meshes':meshcount,'blender_bounds':[mins,maxs],'sha256':hashlib.sha256(glb.read_bytes()).hexdigest(),'bytes':glb.stat().st_size,'source_sha256':hashlib.sha256(blend.read_bytes()).hexdigest(),'static_art':True,'bow':'Blender +Y / glTF -Z'}
(out/'stats.json').write_text(json.dumps(stats,indent=2)+'\n');print('TUG_STATS',json.dumps(stats),flush=True)
