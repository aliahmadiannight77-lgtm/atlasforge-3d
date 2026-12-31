"""Additional generic aircraft-silhouette sculptures: display art only.
Not replicas or technical designs of any real attack aircraft.
"""
from pathlib import Path
p=Path(__file__).with_name('create_uncrewed_art.py')
source=p.read_text()
# Use already authored generic artwork helpers; no external real-vehicle dimensions.
source=source[:source.index('for f in FAMILIES:')]
exec(compile(source,str(p),'exec'),globals(),globals())
oldconstruct=construct
def exhibit_construct(kind,i):
 if kind=='long-display':
  # Broad exaggerated rounded sculpture, no working parts, no real vehicle specs.
  hull(0,0,.30,2.55,.50,.37,2)
  for side in [-1,1]:
   wing(-.24,side*.14,.32,1.85,.38,.11,side,kind)
   wing(.77,0,.42,.43,.25,.10,side,kind)
   fin(.82,side*.19,.43,.29,.24,.12)
   box((-.02,side*.75,.33),(.08,.23,.045),'accent')
  plate((-.15,0,.49),(.39,.19,.018),'exhibit')
  ellipsoid((-.52,0,.42),(.32,.21,.15),'panel',28,12)
  ellipsoid((1.24,0,.32),(.065,.13,.13),'metal',24,10)
  skid_pair(1.2,.52,.05)
 elif kind=='delta-display':
  # Rounded broad planform as an abstract decorative sculpture, not a replica.
  # Softly bevelled decorative triangular sculpture, deliberately stylized.
  xy=[(-1.12,0),(-.78,-.25),(-.36,-.58),(.40,-1.02),(.82,-.91),(.90,-.60),(.75,0),(.90,.60),(.82,.91),(.40,1.02),(-.36,.58),(-.78,.25)]
  N=len(xy);v=[];fs=[]
  for factor,z in [(.93,.22),(1.,.26),(.98,.31),(.86,.36)]:
   v.extend((x*factor,y*factor,z) for x,y in xy)
  fs.extend([tuple(reversed(range(N))),tuple(range(3*N,4*N))])
  for r in range(3):
   fs.extend((r*N+k,r*N+(k+1)%N,(r+1)*N+(k+1)%N,(r+1)*N+k) for k in range(N))
  add('paint',v,fs,True)
  ellipsoid((-.05,0,.36),(.66,.21,.15),'panel',32,16)
  for side in [-1,1]:
   fin(.54,side*.72,.34,.27,.18,.05)
   box((.47,side*.81,.345),(.15,.075,.015),'accent')
  plate((-.1,0,.52),(.35,.15,.018),'exhibit')
  skid_pair(.8,.52,.12)
 else:oldconstruct(kind,i)
construct=exhibit_construct
make(('longwing-display','Longwing Display','long-display','Generic unarmed long-wing silhouette exhibition sculpture'),6)
make(('delta-display','Delta Display','delta-display','Generic unarmed rounded-delta silhouette exhibition sculpture'),2)
