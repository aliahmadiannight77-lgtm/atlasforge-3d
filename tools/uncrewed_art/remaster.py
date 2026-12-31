"""Material-only visual remaster of fictional static gallery artwork; geometry untouched."""
from pathlib import Path
import json,struct,io,hashlib,shutil
from PIL import Image, ImageFilter
import numpy as np
import sys
R=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).parent/'release'
cat=json.loads((R/'sdk/catalog.json').read_text()); cache={}; var_cache={}
for m in cat['models']:
 if not m.get('staticExhibit') or m['category']!='uncrewed-aircraft':continue
 p=R/'dist'/m['file']; b=p.read_bytes(); n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); bin=bytearray(b[28+n:])
 def append(data):
  bin.extend(b'\0'*(-len(bin)%4)); off=len(bin);bin.extend(data);j['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(data)});return len(j['bufferViews'])-1
 def jpg(arr,quality=92):
  f=io.BytesIO();Image.fromarray(np.uint8(np.clip(arr,0,255))).save(f,format='JPEG',quality=quality,subsampling=0);return f.getvalue()
 def png(arr):
  f=io.BytesIO();Image.fromarray(np.uint8(np.clip(arr,0,255))).save(f,format='PNG',optimize=True);return f.getvalue()
 seed=int(hashlib.sha256(m.get('livery','stone').encode()).hexdigest()[:8],16);rng=np.random.default_rng(seed);N=512
 y,x=np.mgrid[:N,:N]; grain=rng.normal(0,1.4,(N,N)); haze=np.asarray(Image.fromarray(np.uint8(rng.uniform(0,255,(16,16)))).resize((N,N),Image.Resampling.BICUBIC),dtype=float)/255-.5
 # Irregular ceramic pigment and subtle artistic varnish, not engineered surface details.
 pat=grain+9*haze+1.4*np.sin(2*np.pi*(x+y)/72)
 for im in j['images']:
  v=j['bufferViews'][im['bufferView']];off=v.get('byteOffset',0);raw=b[28+n+off:28+n+off+v['byteLength']]
  key=hashlib.sha256(raw).hexdigest()
  if key not in cache:
   source=Image.open(io.BytesIO(raw)).convert('RGB').resize((N,N),Image.Resampling.BICUBIC);base=np.asarray(source,dtype=float);cache[key]=jpg(base+pat[:,:,None])
  im['bufferView']=append(cache[key]);im['mimeType']='image/jpeg'
 # Independent non-technical roughness texture for exhibition finish.
 rough=125+12*haze+grain*2
 roughmap=np.stack([np.full((N,N),255),rough,np.full((N,N),255)],axis=2)
 if seed not in var_cache: var_cache[seed]=jpg(roughmap,88)
 j['images'].append({'bufferView':append(var_cache[seed]),'mimeType':'image/jpeg','name':'Decorative ceramic varnish'})
 j['textures'].append({'source':len(j['images'])-1,'sampler':0}); t=len(j['textures'])-1
 for mat in j['materials']:
  name=mat['name'].split()[0]; pbr=mat['pbrMetallicRoughness']
  # Metallic accents and matte colored sculpture contrast.
  v={'paint':(.14,.80),'panel':(.15,.67),'shell':(.28,.94),'metal':(.50,.78),'accent':(.10,.72),'blade':(.06,1.),'belly':(.06,1.)}.get(name,(.05,.85))
  pbr['metallicFactor'],pbr['roughnessFactor']=v;pbr['metallicRoughnessTexture']={'index':t}
 j['buffers'][0]['byteLength']=len(bin);bin.extend(b'\0'*(-len(bin)%4));j['asset']['generator']='AtlasForge visual-art material remaster'
 s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
 result=struct.pack('<4sII',b'glTF',2,12+8+len(s)+8+len(bin))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(bin),b'BIN\0')+bin
 p.write_bytes(result);old=m['sha256'];m['sizeBytes']=len(result);m['sha256']=hashlib.sha256(result).hexdigest();m['textureCount']=len(j['textures']);m['version']='0.1.1'
 read=p.parent/'README.txt';read.write_text(read.read_text().replace(old,m['sha256']).replace('v0.1.0','v0.1.1')+'\nVisual remaster: 512 px ceramic pigment and decorative varnish textures. Geometry unchanged.\n')
 print(m['id'],len(result),flush=True)
for p in [R/'dist/catalog.json',R/'sdk/catalog.json']:p.write_text(json.dumps(cat,indent=2,ensure_ascii=False)+'\n')
p=R/'sdk/index.js';p.write_text('const catalog = '+json.dumps(cat,separators=(',',':'),ensure_ascii=False)+';\n'+p.read_text().split('\n',1)[1])
shutil.copy2(__file__,R/'tools/uncrewed_art/remaster.py')
