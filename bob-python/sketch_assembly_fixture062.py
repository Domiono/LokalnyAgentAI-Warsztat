GOOD="Zbuduj szkic 3D z bryl: box baza 30x20x2 cm; walec lewy 4x4x12 cm na czesci baza 8 cm w lewo; walec prawy 4x4x12 cm na czesci baza 8 cm w prawo"
BAD=GOOD.replace("8 cm w prawo","8 cm w lewo")
OVERHANG=GOOD.replace("8 cm w prawo","15 cm w prawo")
def verify(recipe):
 p=recipe["parts"];assert [x["name"] for x in p]==["baza","lewy","prawy"]
 assert abs(p[1]["position"][0]+.08)<1e-8 and abs(p[2]["position"][0]-.08)<1e-8
 assert all(abs(x["position"][2]-.08)<1e-8 for x in p[1:])
