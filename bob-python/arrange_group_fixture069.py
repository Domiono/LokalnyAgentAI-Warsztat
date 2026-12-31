"""Actual layout revision: row-to-ring and attached descendants on translated platform."""
import hashlib,math
from lift_support_fixture069 import contents,TABLE
from append_part_fixture069 import ROW as CREATE_ROW
RING="Rozmieść części grupy uchwyt na blacie w okręgu o promieniu 18 cm"
ROW="Rozmieść elementy grupy uchwyt na blacie w rzędzie wzdłuż głębokości co 20 cm"
FRAME="Zbuduj model 3D według wymiarów: box podstawa 80x70x4 cm na 20/10/0 cm kolor #784c29; box slupek_1 10x12x20 cm na 0/10/4 cm kolor #333333; box slupek_2 10x12x20 cm na 40/10/4 cm kolor #333333; box czubek 6x8x4 cm na 0/10/24 cm kolor #785522"
MOVE="Rozmieść części grupy slupek na podstawie w rzędzie wzdłuż głębokości co 40 cm"
OVER=RING.replace("18 cm","60 cm")
TOOCLOSE=ROW.replace("20 cm","4 cm")
UNKNOWN=RING.replace("uchwyt","nieznana")
SHARED="Zbuduj model 3D według wymiarów: box podstawa 80x70x4 cm na 20/10/0 cm kolor #784c29; box slupek_1 10x12x20 cm na 0/10/4 cm kolor #333333; box slupek_2 10x12x20 cm na 40/10/4 cm kolor #333333; box most 50x12x4 cm na 20/10/24 cm kolor #785522"
def verify(old,new,case):
 ar,a,ab=contents(old);br,b,bb=contents(new);assert ab!=bb and a.keys()==b.keys() and ar["materials"]==br["materials"]
 if case=="ring":targets={f"uchwyt_{i+1}":(.18*math.cos(2*math.pi*i/3),-.18*math.sin(2*math.pi*i/3)) for i in range(3)};reference="blat"
 elif case=="row":targets={f"uchwyt_{i+1}":(0,.20-i*.20) for i in range(3)};reference="blat"
 else:targets={"slupek_1":(.20,.10),"slupek_2":(.20,-.30),"czubek":(.20,.10)};reference="podstawa"
 def eq(x,y):return abs(x-y)<1e-5
 for n,x in a.items():
  y=b[n];assert x[2:]==y[2:] and all(eq(x[1][k]-x[0][k],y[1][k]-y[0][k]) for k in range(3)) and all(eq(x[j][1],y[j][1]) for j in (0,1))
  if n in targets:
   xx,zz=targets[n];assert eq((y[0][0]+y[1][0])/2,xx) and eq((y[0][2]+y[1][2])/2,zz)
   parent="slupek_1" if n=="czubek" else reference;assert eq(y[0][1],b[parent][1][1])
  else:assert x==y
 return {"reference":reference,"moved":sorted(targets),"artifact_sha256":hashlib.sha256(new).hexdigest()}
