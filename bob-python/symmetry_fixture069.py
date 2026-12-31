"""Actual symmetry geometry, non-zero reference origin, immutable old materials."""
import hashlib
from lift_support_fixture069 import contents,TABLE,STAND
from append_part_fixture069 import OFFSET,UP
COPY="Skopiuj część deska wraz z elementami na niej symetrycznie względem środka blatu, wzdłuż głębokości"
SINGLE="Powiel element lewy symetrycznie względem środka podstawy wzdłuż szerokości"
FRAME="Zbuduj model 3D według wymiarów: box podstawa 80x50x4 cm na 20/10/0 cm kolor #784c29; box lewy 10x12x8 cm na 4/10/4 cm kolor #333333"
CENTER="Zbuduj model 3D według wymiarów: box podstawa 80x50x4 cm na 20/10/0 cm kolor #784c29; box lewy 10x12x8 cm na 20/10/4 cm kolor #333333"
SHARED="Skopiuj część boki_1 wraz z elementami na niej symetrycznie względem środka podstawy wzdłuż szerokości"
EXCLUDE=COPY.replace(" wraz z elementami na niej","")
def verify(old,new,case):
 ar,a,ab=contents(old);br,b,bb=contents(new);assert ab!=bb and all(a[n]==b[n] for n in a)
 assert br["parts"][:len(ar["parts"])]==ar["parts"] and br["materials"]==ar["materials"]
 pairs=[["deska","deska_lustro"],["bolec","bolec_lustro"]] if case=="deep" else [["lewy","lewy_lustro"]]
 assert set(b)-set(a)=={q for p,q in pairs}
 k=2 if case=="deep" else 0;center=0 if case=="deep" else .20
 def eq(x,y):return abs(x-y)<1e-5
 for p,q in pairs:
  x,y=a[p],b[q]
  assert x[2:]==y[2:]
  for j in (0,1):
   for l in (0,1,2):assert eq(y[j][l],2*center-x[1-j][l] if l==k else x[j][l])
 if case=="deep":
  assert eq(b["deska_lustro"][0][1],b["blat"][1][1]) and eq(b["bolec_lustro"][0][1],b["deska_lustro"][1][1])
 else:assert eq(b["lewy_lustro"][0][1],b["podstawa"][1][1]) and eq((b["lewy_lustro"][0][0]+b["lewy_lustro"][1][0])/2,.36)
 return {"pairs":pairs,"reference":"blat" if case=="deep" else "podstawa","artifact_sha256":hashlib.sha256(new).hexdigest()}
