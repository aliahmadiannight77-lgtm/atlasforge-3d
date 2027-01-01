"""Append a decorative game-art mesh without changing any existing nodes or animations."""
from pathlib import Path
import copy,json,struct
def read(p):
 b=Path(p).read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);size=struct.unpack_from('<I',b,20+n)[0]
 return g,b[28+n:28+n+size]
old,base=read('zumwalt-visual-1224.glb')
overlay,extra=read('decoration-overlay.glb')
g=copy.deepcopy(old)
assert not overlay.get('animations') and not overlay.get('textures') and not overlay.get('skins')
offsets={k:len(g.get(k,[])) for k in ['bufferViews','accessors','materials','meshes','nodes']}
data=bytearray(base)
while len(data)%4:data.append(0)
start=len(data);data.extend(extra)
for v in overlay['bufferViews']:
 v['byteOffset']=v.get('byteOffset',0)+start;v['buffer']=0
for a in overlay['accessors']:
 a['bufferView']+=offsets['bufferViews']
 assert 'sparse' not in a
for mesh in overlay['meshes']:
 for p in mesh['primitives']:
  p['attributes']={k:v+offsets['accessors'] for k,v in p['attributes'].items()}
  if 'indices' in p:p['indices']+=offsets['accessors']
  if 'material' in p:p['material']+=offsets['materials']
for node in overlay['nodes']:
 if 'mesh' in node:node['mesh']+=offsets['meshes']
 if 'children' in node:node['children']=[x+offsets['nodes'] for x in node['children']]
for k in offsets:g.setdefault(k,[]).extend(overlay[k])
g['scenes'][g.get('scene',0)]['nodes']+= [i+offsets['nodes'] for i in overlay['scenes'][overlay.get('scene',0)]['nodes']]
while len(data)%4:data.append(0)
g['buffers'][0]['byteLength']=len(data)
for k in offsets:assert g[k][:offsets[k]]==old[k]
assert g.get('animations')==old.get('animations')
assert data[:len(base)]==base
header=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();header+=b' '*((-len(header))%4)
out=struct.pack('<4sII',b'glTF',2,12+8+len(header)+8+len(data))+struct.pack('<II',len(header),0x4e4f534a)+header+struct.pack('<II',len(data),0x004e4942)+data
Path('zumwalt-visual-decorated-1224.glb').write_bytes(out)
print('Verified: original content retained byte-for-byte; only decorative overlay appended.')
