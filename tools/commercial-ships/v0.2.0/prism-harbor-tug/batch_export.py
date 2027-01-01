"""Batch the static scenic exterior by material, preserving editable .blend."""
import bpy,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
source=out/'prism-harbor-tug.blend';glb=out/'prism-harbor-tug.glb'
bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.context.scene
bpy.ops.object.select_all(action='DESELECT')
all_art=[ob for ob in scene.objects if ob.type in ('MESH','CURVE','FONT')]
for ob in all_art:ob.select_set(True)
bpy.context.view_layer.objects.active=all_art[0]
# Blender applies visual bevels and converts lettering/rail curves to meshes.
bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
groups={}
for ob in list(scene.objects):
 if ob.type=='MESH':
  k=tuple(mat.name if mat else 'none' for mat in ob.data.materials)
  groups.setdefault(k,[]).append(ob)
for k,objects in groups.items():
 for ob in objects:ob.select_set(True)
 bpy.context.view_layer.objects.active=objects[0]
 if len(objects)>1:bpy.ops.object.join()
 joined=bpy.context.view_layer.objects.active;joined.name='Static art | '+' / '.join(k);joined.select_set(False)
# The open file remains the editable source; only the exported GLB is batched.
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_extras=False)
b=glb.read_bytes();length,m=struct.unpack_from('<I4s',b,12);j=json.loads(b[20:20+length]);assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b)
tris=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'] if p.get('mode',4)==4)
bounds=[]
for ob in scene.objects:
 if ob.type=='MESH':bounds.extend([ob.matrix_world@v.co for v in ob.data.vertices])
mins=[min(v[i]for v in bounds)for i in range(3)];maxs=[max(v[i]for v in bounds)for i in range(3)]
assert 40000<=tris<=65000 and len(j['meshes'])<50
assert not j.get('animations') and not j.get('skins')
stats={'version':'0.2.0','name':'Prism Harbor · Port Tugboat','asset':glb.name,'source':source.name,'generator':'build_tug.py + batch_export.py','triangles':tris,'meshes':len(j['meshes']),'blender_bounds':[mins,maxs],'gltf_bounds':[ [mins[0],mins[2],-maxs[1]],[maxs[0],maxs[2],-mins[1]] ],'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'static_art':True,'bow':'Blender +Y / glTF -Z'}
(out/'stats.json').write_text(json.dumps(stats,indent=2)+'\n');print('FINAL_TUG_STATS',json.dumps(stats),flush=True)
