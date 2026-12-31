import json
from calculator_app064 import HEAD as CH,TAIL as CT
from form_app064 import HEAD as FH,TAIL as FT
Q="Zrob formularz HTML: nazwa (tekst). Zapisz jako fakt.html"
EDIT="Dodaj pole ilosc (liczba)"
CALC="Zrob kalkulator HTML: cena razy liczba. Zapisz jako koszt.html"
CE="Zmien wzor na cena razy liczba minus rabat"
BAD="Dodaj pole nazwa (tekst)"
def check(form1,form2,calc1,calc2):
 def spec(raw,h,t):
  a=raw.decode();assert a.startswith(h+"const spec=") and a.endswith(";"+t)
  return json.loads(a[len(h+"const spec="):-len(";"+t)])
 f1=spec(form1,FH,FT);f2=spec(form2,FH,FT);assert f1==[{"label":"nazwa","type":"tekst"}];assert f2==f1+[{"label":"ilosc","type":"liczba"}]
 c1=spec(calc1,CH,CT);c2=spec(calc2,CH,CT)
 assert c1["names"]==["cena","liczba"] and c2["names"]==["cena","liczba","rabat"]
 assert c2["ops"]==c1["ops"]+[["v",2],["o","-"]]
