from pathlib import Path
import ast,numpy as np
from PIL import Image
A=Path(__file__).parent;src=ast.parse((A/'create_uncrewed_art.py').read_text())
pals=next(ast.literal_eval(n.value) for n in src.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PALETTES' for t in n.targets))
T=A/'textures';T.mkdir(exist_ok=True)
for i,(name,p,b,a) in enumerate(pals):
 rng=np.random.default_rng(61+i);N=256;y,x=np.mgrid[0:N,0:N]
 for kind,col in [('paint',p),('panel',tuple(v*.72 for v in p)),('shell',tuple(v*.62 for v in p))]:
  base=np.array(col)**(1/2.2)*255
  n=rng.normal(0,1.2,(N,N))+3.1*np.sin(2*pi*x/N)*np.cos(2*pi*y/N) if False else rng.normal(0,1.2,(N,N))+3.1*np.sin(2*np.pi*x/N)*np.cos(2*np.pi*y/N)
  im=Image.fromarray(np.uint8(np.clip(base[None,None,:]+n[:,:,None],0,255)),'RGB');im.save(T/f'{name}-{kind}.jpg',quality=88,optimize=True)
