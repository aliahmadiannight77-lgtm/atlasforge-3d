"""Nonfunctional game-art finish: paint textures only; no geometry or motion edits."""
import copy, io, json, struct, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

source=Path('original.glb')
raw=source.read_bytes()
length,kind=struct.unpack_from('<II',raw,12)
assert kind==0x4e4f534a
original=json.loads(raw[20:20+length])
g=copy.deepcopy(original)
bin_len,bin_kind=struct.unpack_from('<II',raw,20+length)
assert bin_kind==0x004e4942
bin_data=bytearray(raw[28+length:28+length+bin_len])
original_bin=bytes(bin_data)
rng=np.random.default_rng(1224)
size=1024
def gray_noise(std, scale):
 a=rng.normal(127,std,(scale,scale)).clip(0,255).astype('uint8')
 return np.asarray(Image.fromarray(a).resize((size,size),Image.Resampling.BICUBIC),dtype=np.float32)-127
def source_image(tex):
 im=g['images'][g['textures'][tex]['source']]
 view=g['bufferViews'][im['bufferView']]
 start=view.get('byteOffset',0)
 return Image.open(io.BytesIO(bin_data[start:start+view['byteLength']])).convert('L')
def add_tex(image,label):
 f=io.BytesIO();image.convert('RGB').save(f,format='JPEG',quality=90,subsampling=0,optimize=True)
 data=f.getvalue()
 while len(bin_data)%4: bin_data.append(0)
 offset=len(bin_data);bin_data.extend(data)
 vi=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(data)})
 ii=len(g['images']);g['images'].append({'name':label,'bufferView':vi,'mimeType':'image/jpeg'})
 ti=len(g['textures']);g['textures'].append({'source':ii,'sampler':g['textures'][0].get('sampler',0)} if g.get('samplers') else {'source':ii})
 return ti
palette={
 'rust':([.30,.068,.046,1],.12,.78),
 'slate':([.07,.105,.15,1],.12,.64),
 'steel':([.19,.25,.31,1],.20,.61),
 'deck':([.038,.052,.072,1],.06,.81),
 'fog':([.29,.35,.40,1],.12,.70),
}
changed=[]
for m in g['materials']:
 if m.get('name') not in palette: continue
 p=m['pbrMetallicRoughness']; color,metal,rough=palette[m['name']]
 if 'baseColorTexture' not in p: continue
 base=np.asarray(source_image(p['baseColorTexture']['index']).resize((size,size),Image.Resampling.BICUBIC),dtype=np.float32)
 # Refinish the existing painted surface, preserving existing texture structure.
 # Fine and coarse grain are purely artistic, without physical dimensions.
 fine=gray_noise(9,1024); coarse=gray_noise(15,35); streak=gray_noise(9,256)
 painted=np.clip(base*.82+20+fine*.85+coarse*1.35+streak*.7,0,255).astype('uint8')
 rgb=np.stack([painted,painted,painted],axis=-1)
 p['baseColorTexture']={'index':add_tex(Image.fromarray(rgb),'Painted surface '+m['name'])}
 p['baseColorFactor']=color;p['metallicFactor']=metal;p['roughnessFactor']=1
 roughness=np.clip(rough*255+coarse*.9+fine*.28,0,255).astype('uint8')
 mr=np.stack([np.full_like(roughness,255),roughness,np.full_like(roughness,round(metal*255))],axis=-1)
 p['metallicRoughnessTexture']={'index':add_tex(Image.fromarray(mr),'Surface roughness '+m['name'])}
 p['metallicFactor']=1
 changed.append(m['name'])
# Only general-purpose paint materials and appended texture bookkeeping may differ.
assert changed
for k in original:
 if k not in ('materials','buffers','bufferViews','images','textures'):
  assert g[k]==original[k],k
assert bin_data[:len(original_bin)]==original_bin
assert g['bufferViews'][:len(original['bufferViews'])]==original['bufferViews']
assert g['images'][:len(original['images'])]==original['images']
assert all(a==b for a,b in zip(original['materials'],g['materials']) if a.get('name') not in palette)
while len(bin_data)%4: bin_data.append(0)
g['buffers'][0]['byteLength']=len(bin_data)
header=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
header+=b' '*((-len(header))%4)
out=struct.pack('<4sII',b'glTF',2,12+8+len(header)+8+len(bin_data))+struct.pack('<II',len(header),0x4e4f534a)+header+struct.pack('<II',len(bin_data),0x004e4942)+bin_data
Path('zumwalt-visual-1224.glb').write_bytes(out)
print('cosmetic materials:',', '.join(changed))
print('unchanged mesh / nodes / animation and original binary verified')
print('bytes',len(out),'sha256',hashlib.sha256(out).hexdigest())
