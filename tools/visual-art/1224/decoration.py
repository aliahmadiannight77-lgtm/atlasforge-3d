"""Add fictitious decorative shapes to the existing static game-art exterior."""
import bpy, math
from mathutils import Vector
from pathlib import Path

bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(Path('zumwalt-visual-1224.glb').resolve()))
hull=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name=='Hull')
pts=[hull.matrix_world@Vector(v) for v in hull.bound_box]
lo=Vector([min(v[i] for v in pts) for i in range(3)]);hi=Vector([max(v[i] for v in pts) for i in range(3)])
long=max(range(2),key=lambda i:hi[i]-lo[i]);wide=1-long
scale=(hi[wide]-lo[wide]);rise=hi.z-lo.z
inv=hull.matrix_world.inverted()
art=[]
def xyz(l,w,z):
 a=lo.copy();a[long]+=l*(hi[long]-lo[long]);a[wide]+=w*scale;a.z+=z*rise;return a
def intersect(start,direction):
 ok,p,n,i=hull.ray_cast(inv@start, inv.to_3x3()@direction)
 return hull.matrix_world @ p if ok else None
def top(l,w):
 return intersect(xyz(l,w,2),Vector((0,0,-1)))
def side(l,z,sign):
 d=Vector((0,0,0));d[wide]=-sign
 return intersect(xyz(l,1.3 if sign>0 else -.3,z),d)
def material(name,color,rough=.55,metal=.12):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
paint=material('Art | satin silver rail',(.42,.49,.56),.5,.25)
trim=material('Art | dark frame',(.038,.065,.09),.65,.08)
glass=material('Art | painted window',(.018,.075,.105),.24,.05)
copper=material('Art | warm accent',(.54,.24,.08),.5,.15)
roof=material('Art | pale ornamental cover',(.42,.47,.52),.72,.03)
def add(obj,name,mat):
 obj.name='Decorative | '+name;obj.data.materials.append(mat);art.append(obj);return obj
def rod(a,b,r,mat=paint,name='safety railing'):
 direction=b-a
 if direction.length<.00001:return
 bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=direction.length,location=(a+b)*.5)
 o=bpy.context.object;o.rotation_euler=direction.to_track_quat('Z','Y').to_euler();add(o,name,mat)
def box(loc,dimensions,mat,name):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.dimensions=dimensions;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return add(o,name,mat)
# Abstract graphical window panels on the cabin, not a reconstruction of actual equipment.
for sign in (-1,1):
 for l in [.405,.417,.429,.441,.453,.465,.477,.489]:
  p=side(l,.765,sign)
  if p is None:continue
  p[wide]+=sign*scale*.006
  dim=[scale*.045,scale*.045,rise*.05];dim[long]=scale*.062;dim[wide]=scale*.012
  box(p,dim,trim,'window frame')
  q=p.copy();q[wide]+=sign*scale*.008
  dim[long]*=.83;dim[wide]*=.62;dim[2]*=.74
  box(q,dim,glass,'painted blue window')
 # A decorative ladder strip adjoining the visual cabin side.
 l=.515
 low=side(l,.625,sign);high=side(l,.80,sign)
 if low is not None and high is not None:
  low[wide]+=sign*scale*.024;high[wide]+=sign*scale*.024
  q=Vector((0,0,0));q[long]=scale*.035
  for s in [-1,1]:rod(low+s*q,high+s*q,scale*.0055,name='decorative ladder side')
  for f in [i/9 for i in range(1,9)]:
   mid=low.lerp(high,f);rod(mid-q,mid+q,scale*.004,name='decorative ladder rung')
# Short ornamental rail segments along open edges, not safety-engineered equipment.
for w in (.14,.86):
 bases=[]
 for l in [.10,.12,.14,.16,.18,.20,.22,.24]:
  p=top(l,w)
  if p is not None:bases.append(p)
 dz=Vector((0,0,rise*.055))
 for p in bases:rod(p,p+dz,scale*.0045)
 for a,b in zip(bases,bases[1:]):
  rod(a+dz,b+dz,scale*.004)
  rod(a+dz*.52,b+dz*.52,scale*.003)
# Small stylized communications ornament; smooth solid sculpture with no moving parts or electronics.
p=top(.45,.5)
if p is not None:
 d=[scale*.15,scale*.15,rise*.035];p.z+=rise*.024
 box(p,d,trim,'ornamental roof plinth')
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=p+Vector((0,0,rise*.065)))
 o=bpy.context.object;o.scale=(scale*.07,scale*.07,rise*.055);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);add(o,'abstract decorative dome',roof)
# Join by visual material for fewer draw calls; original asset is not exported here.
bpy.ops.object.select_all(action='DESELECT')
groups=[[o for o in art if o.data.materials and o.data.materials[0]==mat] for mat in [paint,trim,glass,copper,roof]]
for group in groups:
 if not group:continue
 for o in group:o.select_set(True)
 bpy.context.view_layer.objects.active=group[0];bpy.ops.object.join()
 bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:
 if o.name.startswith('Decorative | '):o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(Path('decoration-overlay.glb').resolve()),export_format='GLB',use_selection=True,export_animations=False)
print('Decorative overlay exported separately.')
