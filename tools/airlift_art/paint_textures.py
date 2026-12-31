from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np, json, math
A=Path(__file__).parent;T=A/'textures';T.mkdir(exist_ok=True)
cfgs=json.loads((A/'models.json').read_text())
colors={'arctic':(184,197,200),'silver':(165,178,188),'ivory':(222,212,182),'white':(228,231,231),'sand':(126,138,117),'slate':(101,125,146)}
accents={'orange':(216,85,35),'blue':(41,104,161),'teal':(30,130,131),'charcoal':(69,78,73),'green':(39,112,77),'red':(174,49,59)}
W,H=2048,1024
for i,c in enumerate(cfgs):
 rng=np.random.default_rng(4130+i)
 x=np.linspace(0,1,W)[None,:];y=np.linspace(0,1,H)[:,None];ang=2*np.pi*(1-y)
 col=np.array(colors[c['palette']],dtype=float);accent=np.array(accents[c['stripe']],dtype=float)
 # Smooth, very subtle surface wear, tile-scale dust and irregular paint variation, without baked lighting.
 low=Image.fromarray(np.uint8(rng.uniform(0,255,(24,48)))).resize((W,H),Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(radius=9))
 v=(np.asarray(low,dtype=np.float32)-127)*.035+rng.normal(0,1.35,(H,W))
 q=np.ones((H,W,3),float)*col
 # Artistic livery with distinct model-specific color separation along the side and belly.
 # The pattern is merely a painted graphic on a decorative mesh.
 belly=np.sin(ang)<(-.50 if i%2 else -.60)
 factor=.73 if c['palette'] in ['arctic','silver','white'] else .87
 q=np.where(belly[:,:,None],q*factor,q)
 h={'arctic':-.33,'silver':-.22,'ivory':.12,'white':-.30,'sand':-.48,'slate':.16}[c['palette']]
 stripe=(abs(np.sin(ang)-h)<(.105 if i in [1,3,7] else .073))
 q=np.where(stripe[:,:,None],accent[None,None,:],q)
 pin=abs(np.sin(ang)-(h+.12))<.021
 q=np.where(pin[:,:,None],np.array([225,225,222])[None,None,:] if i in [1,5,7] else accent[None,None,:]*.80,q)
 # Distinct graphic tail blocks, utility belly paint and faded service labels as original surface art.
 tail=(x > (.80 + .05*np.cos(ang))) & (np.sin(ang)>.1)
 q=np.where(tail[:,:,None],q*.85+accent[None,None,:]*.15,q)
 # Individual exterior panel color variation (arbitrary art, not replicated structural layout).
 xx=np.arange(W)[None,:];yy=np.arange(H)[:,None]
 for k,ub in enumerate([.17,.29,.43,.58,.72,.84,.92]):
  shift=(rng.random()-.5)*8
  band=(xx>int(ub*W)) & (xx<int((ub+.06)*W)) & (np.sin(ang)>.32)
  q=np.where(band[:,:,None],q+shift,q)
 q=q+v[:,:,None]
 im=Image.fromarray(np.uint8(np.clip(q,0,255)),'RGB')
 draw=ImageDraw.Draw(im,'RGBA')
 for ub in [.165,.295,.445,.565,.72,.835,.92]:
  X=int(ub*W)
  draw.line([(X,0),(X,H)],fill=(35,46,48,30),width=2)
  draw.line([(X+2,0),(X+2,H)],fill=(255,255,255,25),width=1)
 for vb in [.13,.26,.38,.50,.63,.75,.88]:
  Y=int(vb*H)
  draw.line([(int(.16*W),Y),(int(.87*W),Y)],fill=(20,28,30,22),width=1)
  for X in range(int(.175*W),int(.86*W),31):
   draw.ellipse((X-1,Y-1,X+1,Y+1),fill=(43,53,55,45))
 # Small weathering streaks in paint, original abstract decorative wear.
 for j in range(90):
  X=int(rng.uniform(.15,.88)*W);Y=int(rng.uniform(0,H))
  wid=int(rng.integers(1,3));length=int(rng.integers(4,20))
  draw.line((X,Y,X+length,Y+wid),fill=(49,51,48,int(rng.integers(5,19))),width=1)
 im.save(T/f"{c['id']}-paint.jpg",quality=88,subsampling=0,optimize=True)
 # Single channel roughness as surface art. JPG is compact and valid glTF.
 rr=np.uint8(np.clip(140+v*3,75,210));Image.fromarray(rr,'L').convert('RGB').resize((512,256),Image.Resampling.LANCZOS).save(T/f"{c['id']}-roughness.jpg",quality=80,optimize=True)
print('Paint maps ready',len(cfgs))
