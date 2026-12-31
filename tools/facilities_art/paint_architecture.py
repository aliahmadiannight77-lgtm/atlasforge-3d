from pathlib import Path
import ast, numpy as np
from PIL import Image,ImageDraw,ImageFilter
A=Path(__file__).parent;src=ast.parse((A/'create_facilities.py').read_text());pal=next(ast.literal_eval(n.value) for n in src.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PALETTES' for t in n.targets));T=A/'textures';T.mkdir(exist_ok=True)
N=384
for ix,(k,(wall,glass,g2,trim,accent)) in enumerate(pal.items()):
 for j,(name,col) in enumerate([('wall',wall),('glass',glass),('glass2',g2),('glass3',tuple(v*.73 for v in g2)),('roof',(.34,.38,.42)),('paving',(.68,.69,.66))]):
  rng=np.random.default_rng(ix*20+j+580);y,x=np.mgrid[0:N,0:N];base=np.array(col)**(1/2.2)*255
  low=Image.fromarray(np.uint8(rng.uniform(0,255,(12,12)))).resize((N,N),Image.Resampling.BICUBIC)
  n=(np.asarray(low,float)-128)/128*3+rng.normal(0,1.3,(N,N))
  if name.startswith('glass'):
   # Stylized reflected sky, not a photograph or actual environment map.
   n+=7*np.cos(2*np.pi*(y/N+.12))+4*np.sin(2*np.pi*(x/N+.35))*np.cos(2*np.pi*y/N)
  if name=='roof':n+=2*np.cos(2*np.pi*(x+y)/N)
  im=Image.fromarray(np.uint8(np.clip(base[None,None,:]+n[:,:,None],0,255)),'RGB')
  if name=='paving':
   d=ImageDraw.Draw(im,'RGBA')
   for i in [0,N//2]:d.line((i,0,i,N),fill=(34,38,38,29),width=2);d.line((0,i,N,i),fill=(34,38,38,29),width=2)
  im.save(T/f'{k}-{name}.jpg',quality=84,optimize=True)
print('Wrote',len(list(T.glob('*.jpg'))),'original texture tiles')
