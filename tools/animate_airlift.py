"""Add original cosmetic glTF node animations to fictional freight-aircraft artwork.
No drivetrain, flight physics, collision, targeting, or real mechanical systems.
"""
from pathlib import Path
import copy, json, struct, math
import numpy as np
A=Path(__file__).resolve().parent
# Running locally uses the draft. Reproduction from repo: run after create_airlift.py.
if not (A/'models').is_dir() and (A/'airlift_art'/'models').is_dir(): A=A/'airlift_art'
cfgs=json.loads((A/'models.json').read_text())
OUT=A/'animated';OUT.mkdir(exist_ok=True)
TYPES={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
DTYPES={5121:'<u1',5123:'<u2',5125:'<u4',5126:'<f4'}
def quat(axis,angle):
 a=angle/2
 return [axis[0]*math.sin(a),axis[1]*math.sin(a),axis[2]*math.sin(a),math.cos(a)]
def convert(p,dst,cfg):
 original=p.read_bytes()
 jsz=struct.unpack_from('<I',original,12)[0];j=json.loads(original[20:20+jsz]);blen=struct.unpack_from('<I',original,20+jsz)[0];binary=bytearray(original[28+jsz:28+jsz+blen])
 nodes=j['nodes'];root=j['scenes'][j['scene']]['nodes']
 assert 'animations' not in j
 def read(i):
  ac=j['accessors'][i];bv=j['bufferViews'][ac['bufferView']];return np.frombuffer(binary,dtype=DTYPES[ac['componentType']],offset=bv.get('byteOffset',0)+ac.get('byteOffset',0),count=ac['count']*TYPES[ac['type']]).copy().reshape(ac['count'],TYPES[ac['type']])
 def accessor(values,ty,component=5126,target=None,bounds=False):
  ar=np.asarray(values,dtype=DTYPES[component]).reshape(-1,TYPES[ty])
  while len(binary)%4:binary.append(0)
  view={'buffer':0,'byteOffset':len(binary),'byteLength':ar.nbytes}
  if target is not None:view['target']=target
  j['bufferViews'].append(view);binary.extend(ar.tobytes());ac={'bufferView':len(j['bufferViews'])-1,'componentType':component,'count':len(ar),'type':ty}
  if bounds:ac.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
  j['accessors'].append(ac);return len(j['accessors'])-1
 def add_node(n):
  nodes.append(n);root.append(len(nodes)-1);return len(nodes)-1
 def reparent(i,parent,pos):
  node=nodes[i];node['translation']=(np.asarray(node.get('translation',[0,0,0]),float)-pos).tolist()
  root.remove(i);nodes[parent].setdefault('children',[]).append(i)
 def pivot(name,pos,children):
  i=add_node({'name':name,'translation':np.asarray(pos,float).tolist()})
  for child in children:reparent(child,i,np.asarray(pos,float))
  return i
 def material(name,color,metal=0,rough=.75):
  j['materials'].append({'name':name,'doubleSided':True,'pbrMetallicRoughness':{'baseColorFactor':[*color,1],'metallicFactor':metal,'roughnessFactor':rough}})
  return len(j['materials'])-1
 shadow=material('Cosmetic dark cargo recess',(.024,.033,.039),.04,.87)
 bolt=material('Display wheel index dot',(.48,.57,.63),.45,.3)
 def simple_mesh(name,v,f,mat):
  v=np.asarray(v,dtype=np.float32);f=np.asarray(f,dtype=np.uint32).reshape(-1,3)
  norm=np.zeros_like(v)
  for tri in f:
   a,b,c=v[tri];normal=np.cross(b-a,c-a)
   if np.linalg.norm(normal)>1e-10:normal=normal/np.linalg.norm(normal)
   for idx in tri:norm[idx]+=normal
  norm=norm/np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10)
  primitive={'attributes':{'POSITION':accessor(v,'VEC3',target=34962,bounds=True),'NORMAL':accessor(norm,'VEC3',target=34962)},'indices':accessor(f.ravel(),'SCALAR',5125,34963,bounds=True),'material':mat}
  j['meshes'].append({'name':name,'primitives':[primitive]})
  return add_node({'name':name,'mesh':len(j['meshes'])-1})
 # Find original props and wheels. Exported Blender nodes have stable descriptive names.
 initial=list(enumerate(nodes));props=[];wheels=[]
 for i,n in initial:
  name=n.get('name','')
  if name.startswith('Polished decorative spinner'):
   group=[i];k=i+1
   while k<len(initial) and initial[k][1].get('name','').startswith('Static painted propeller art'):group.append(k);k+=1
   if len(group)>1:
    pos=np.array(n['translation'],float);props.append(pivot(f'Propeller_Pivot_{len(props)+1:02d}',pos,group))
  if name.startswith('Display wheel'):
   group=[i];k=i+1
   while k<len(initial) and initial[k][1].get('name','').startswith(('Rounded tire shoulder','Wheel hub')):group.append(k);k+=1
   pos=np.array(n['translation'],float);ma=np.asarray(j['accessors'][j['meshes'][n['mesh']]['primitives'][0]['attributes']['POSITION']]['max']);radius=float(max(ma[0],ma[2]));thick=float(ma[1])
   # Asymmetric painted hub marker makes rotation visibly inspectable.
   sign=-1 if pos[2]<0 else 1;z=pos[2]+sign*(thick+.13*radius);r=radius*.33;t=radius*.065
   marker=simple_mesh('Decorative hub index marker',[[pos[0]+r-t,pos[1]-t,z],[pos[0]+r+t,pos[1]-t,z],[pos[0]+r+t,pos[1]+t,z],[pos[0]+r-t,pos[1]+t,z]],[(0,1,2),(0,2,3)],bolt);group.append(marker)
   wheels.append(pivot(f'Wheel_Pivot_{len(wheels)+1:02d}',pos,group))
 # Split the existing painted hull into cosmetic moving side doors. The generic dark
 # inset is display art only; it is not an aircraft interior or real mechanical assembly.
 hullid=next(i for i,n in initial if n['name']=='Painted exterior hull with UV map')
 primitive=j['meshes'][nodes[hullid]['mesh']]['primitives'][0];attrs=primitive['attributes'];pos=read(attrs['POSITION']);nor=read(attrs['NORMAL']);uv=read(attrs['TEXCOORD_0']);inds=read(primitive['indices']).reshape(-1,3)
 uvcenter=uv[inds].mean(axis=1);u=uvcenter[:,0];ang=(1-uvcenter[:,1])*2*math.pi
 cargo=[];access=[];masks=[]
 for typ,umin,umax in [('Cargo',.40,.63),('Access',.16,.21)]:
  if typ=='Access' and cfg['id'] in ['cedar-08','harbor-12']:umin,umax=.24,.29
  for side in (-1,1):
   # surface coordinates, not real hinge dimensions; arbitrary decorative opening.
   center=0 if side==-1 else math.pi
   delta=(ang-center+math.pi)%(2*math.pi)-math.pi
   low,high=(-.48,.39) if side==-1 else (-.39,.48)
   if typ=='Access' and cfg['id'] in ['cedar-08','harbor-12']:low,high=(-.50,.10) if side==-1 else (-.10,.50)
   mask=(u>=umin)&(u<=umax)&(delta>=low)&(delta<=high)
   if masks:mask &= ~np.logical_or.reduce(masks)
   sub=inds[mask];assert len(sub)>20,(cfg['id'],typ,side,len(sub));masks.append(mask)
   uniq,inverse=np.unique(sub.ravel(),return_inverse=True)
   points=pos[uniq];mn=points.min(axis=0);mx=points.max(axis=0)
   if typ=='Cargo':
    lower=points[points[:,1]<=mn[1]+.17*(mx[1]-mn[1])]
    origin=np.array([(mn[0]+mx[0])/2,mn[1],float(np.median(lower[:,2]))])
   else:origin=np.array([mn[0],(mn[1]+mx[1])/2,side*max(abs(mn[2]),abs(mx[2]))*.96])
   pp={'attributes':{'POSITION':accessor(points-origin,'VEC3',target=34962,bounds=True),'NORMAL':accessor(nor[uniq],'VEC3',target=34962),'TEXCOORD_0':accessor(uv[uniq],'VEC2',target=34962)},'indices':accessor(inverse,'SCALAR',5125,34963,bounds=True),'material':primitive['material']}
   j['meshes'].append({'name':f'{typ} movable display panel','primitives':[pp]})
   door=add_node({'name':f'{typ}_Panel_{"Port" if side==1 else "Starboard"}','mesh':len(j['meshes'])-1,'translation':origin.tolist()})
   children=[door]
   # Move the existing matching decorative seam with the cut panel.
   prefix='Cargo hatch outline' if typ=='Cargo' else 'Cabin access outline'
   candidates=[i for i,n in initial if n['name'].startswith(prefix)]
   if len(candidates)==2 and not (typ=='Access' and cfg['id'] in ['cedar-08','harbor-12']):
    outline=candidates[0 if side==-1 else 1];children.append(outline)
   pivotid=pivot(f'{typ}_Door_Pivot_{"Port" if side==1 else "Starboard"}',origin,children)
   # Flat dark set-back decorative backing: a visual recess, with no working internal detail.
   z=side*min(abs(mn[2]),abs(mx[2]))*.74
   simple_mesh(f'{typ} cosmetic inset',[[mn[0],mn[1],z],[mx[0],mn[1],z],[mx[0],mx[1],z],[mn[0],mx[1],z]],[(0,1,2),(0,2,3)],shadow)
   (cargo if typ=='Cargo' else access).append((pivotid,side if typ=='Cargo' else -side,(1,0,0) if typ=='Cargo' else (0,1,0)))
 primitive['indices']=accessor(inds[~np.logical_or.reduce(masks)].ravel(),'SCALAR',5125,34963,bounds=True)
 # All separate clips use normal glTF animation channels; no physics or game scripts.
 animations=[]
 def clip(name,tracks):
  a={'name':name,'channels':[],'samplers':[]}
  for node,path,times,values in tracks:
   inp=accessor(times,'SCALAR',bounds=True);out=accessor(values,'VEC4' if path=='rotation' else 'VEC3')
   a['samplers'].append({'input':inp,'output':out,'interpolation':'LINEAR'});a['channels'].append({'sampler':len(a['samplers'])-1,'target':{'node':node,'path':path}})
  if tracks:animations.append(a)
 def spin_tracks(items,axis,duration,turns):
  ts=np.linspace(0,duration,turns*8+1).tolist();vv=[quat(axis,2*math.pi*turns*t/duration) for t in ts]
  return [(i,'rotation',ts,vv) for i in items]
 def door_tracks(items,ts,factors):
  return [(i,'rotation',ts,[quat(axis,d*math.radians(78)*f) for f in factors]) for i,d,axis in items]
 if props:clip('PropellerSpin',spin_tracks(props,(1,0,0),1.2,2))
 if wheels:clip('WheelRoll',spin_tracks(wheels,(0,0,1),2,1))
 for name,group in [('CargoDoor',cargo),('AccessDoor',access)]:
  clip(name+'Open',door_tracks(group,[0,.4,.9,1.5],[0,.12,.80,1]))
  clip(name+'Close',door_tracks(group,[0,.5,1.1,1.5],[1,.85,.18,0]))
  clip(name+'Cycle',door_tracks(group,[0,.6,1.5,2.4,3.2,4],[0,.15,1,1,.20,0]))
 lamps=[i for i,n in initial if n['name'].startswith(('Upper display lamp','Underbody display lamp'))]
 clip('BeaconPulse',[(i,'scale',[0,.4,.8,1.2],[ [.8]*3,[1.25]*3,[1]*3,[.8]*3]) for i in lamps])
 clip('Showcase',spin_tracks(props,(1,0,0),4,5)+spin_tracks(wheels,(0,0,1),4,2)+door_tracks(cargo+access,[0,1,2,3,4],[0,.2,1,.4,0]))
 j['animations']=animations
 # A named root helps game engines import as a single instance.
 members=list(root);rt=add_node({'name':'AtlasForge_Airlift_Root','children':members})
 root[:]=[rt]
 while len(binary)%4:binary.append(0)
 j['buffers'][0]['byteLength']=len(binary)
 js=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();js+=b' ' *((-len(js))%4)
 glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(binary))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(binary),0x004e4942)+binary
 dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(glb)
 return {'clips':[a['name'] for a in animations],'props':len(props),'wheels':len(wheels),'cargoDoors':len(cargo),'accessDoors':len(access),'bytes':len(glb),'nodes':len(nodes)}
results={}
for c in cfgs:
 p=next((A/'models'/c['id']).glob('*.glb'));dst=OUT/c['id']/p.name
 results[c['id']]=convert(p,dst,c)
 print(c['id'],results[c['id']],flush=True)
(OUT/'motion.json').write_text(json.dumps(results,indent=2))
