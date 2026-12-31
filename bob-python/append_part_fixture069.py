"""Independent actual GLB evidence on successive original-model edits."""
import hashlib
from lift_support_fixture069 import contents,TABLE
ROW="Na blacie dodaj trzy czerwone metalowe walce o nazwie uchwyt, o średnicy 8 cm i wysokości 12 cm, w rzędzie wzdłuż szerokości co 25 cm"
OFFSET="Na blacie dodaj niebieską drewnianą płytę o nazwie deska, o wymiarach 12x15x2 cm, 20 cm do przodu od środka"
UP="Na środku deski postaw żółty metalowy walec o nazwie bolec, o średnicy 4 cm i wysokości 8 cm"
COLLISION=ROW.replace("uchwyt","nowy")
BADSPAN=ROW.replace("co 25 cm","co 70 cm")
BADMISSING=UP.replace("deski","nieznanej")
def verify(old,new,case):
 ar,a,ab=contents(old);br,b,bb=contents(new);assert ab!=bb and set(a)<set(b)
 assert all(b[n]==a[n] for n in a)
 assert br["parts"][:len(ar["parts"])]==ar["parts"] and br["materials"][:len(ar["materials"])]==ar["materials"]
 added=sorted(set(b)-set(a));parent="deska" if case=="up" else "blat"
 def eq(x,y):return abs(x-y)<1e-5
 if case=="row":
  assert added==["uchwyt_1","uchwyt_2","uchwyt_3"]
  for n,x in zip(added,(-.25,0,.25)):
   lo,hi,pbr,image=b[n];assert all(eq(x,y) for x,y in zip(lo,[x-.04,.75,-.04])) and all(eq(x,y) for x,y in zip(hi,[x+.04,.87,.04]));assert pbr["metallicFactor"]==.65 and image
 elif case=="offset":
  assert added==["deska"];lo,hi,pbr,image=b[added[0]];assert all(eq(x,y) for x,y in zip(lo,[-.06,.75,.125])) and all(eq(x,y) for x,y in zip(hi,[.06,.77,.275]));assert pbr["metallicFactor"]==0 and image
 else:
  assert added==["bolec"];lo,hi,pbr,image=b[added[0]];assert all(eq(x,y) for x,y in zip(lo,[-.02,.77,.18])) and all(eq(x,y) for x,y in zip(hi,[.02,.85,.22]));assert pbr["metallicFactor"]==.65 and image
 return {"support":parent,"added":added,"artifact_sha256":hashlib.sha256(new).hexdigest()}
