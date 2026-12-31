"""Cross-platform actual GLB bounds and unchanged material checks."""
import hashlib
from lift_support_fixture069 import contents,TABLE,STAND
TABLE=TABLE.replace("do podłogi","do podłogi, odsuń 5 cm")
FRAME="Zbuduj model 3D według wymiarów: box lewy 4x50x60 cm na -38/0/0 cm kolor #784c29; box prawy 4x50x60 cm na 38/0/0 cm kolor #784c29; box polka 80x50x4 cm na 0/0/60 cm kolor #784c29; box dekor 10x10x8 cm na 0/0/64 cm kolor #333333"
WIDE="Zmień wymiary blatu na 160x82 cm i dopasuj wszystkie nogi, zachowaj odstępy nóg od krawędzi"
DEEP="Ustaw głębokość półki na 70 cm, zachowaj odległości podpór od krawędzi"
SHRINK="Zmień szerokość części blat na 14 cm, zachowaj odstępy nóg od krawędzi"
BADBASE="Ustaw głębokość półki na 70 cm, zachowaj odstępy podpór od krawędzi"
def verify(old,new,case):
 ar,a,ab=contents(old);br,b,bb=contents(new)
 assert ab!=bb and ar["materials"]==br["materials"] and set(a)==set(b)
 assert len(a)==(5 if case=="wide" else 4)
 def eq(x,y):return abs(x-y)<1e-5
 t="blat" if case=="wide" else "polka";parents=sorted(k for k in a if k.startswith("noga_")) if case=="wide" else ["lewy","prawy"]
 for n,x in a.items():
  y=b[n];assert x[2:]==y[2:] and all(eq(x[j][1],y[j][1]) for j in (0,1))
  if n not in parents and n!=t:assert x==y
  elif n in parents:
   assert eq(y[1][1],b[t][0][1])
   if case=="wide":
    for k in (0,2):
     assert eq(x[1][k]-x[0][k],y[1][k]-y[0][k])
     assert eq(min(x[0][k]-a[t][0][k],a[t][1][k]-x[1][k]),.05)
     assert eq(min(y[0][k]-b[t][0][k],b[t][1][k]-y[1][k]),.05)
   else:assert eq(y[1][2]-y[0][2],.70) and eq(y[0][2],b[t][0][2]) and eq(y[1][2],b[t][1][2]) and all(eq(x[j][0],y[j][0]) for j in (0,1))
 assert eq(b[t][1][0]-b[t][0][0],1.6 if case=="wide" else .8)
 assert eq(b[t][1][2]-b[t][0][2],.82 if case=="wide" else .7)
 return {"supports":parents,"artifact_sha256":hashlib.sha256(new).hexdigest()}
