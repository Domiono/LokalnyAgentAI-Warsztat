"""Installed-app smoke tests of actual deterministic implementations, using only
fixed synthetic input. No model, network, user project, or persisted facts."""
import json,re,time
from natural_chat import fold

def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?")
    return t in ("sprawdz czy twoje narzedzia dzialaja","sprawdz swoje narzedzia","uruchom autotest narzedzi",
                 "sprawdz dzialanie lokalnych narzedzi","sprawdz sprawnosc narzedzi")

def need(condition):
    if not condition:raise ValueError("synthetic smoke assertion")

def rejected(action):
    try:action()
    except (ValueError,TypeError,SyntaxError,ArithmeticError):return True
    return False

def calculations():
    import units058,calendar058
    need(units058.run("Przelicz 72 km/h na m/s")=="72 km/h = 20 m/s.")
    need("poniżej zera absolutnego" in units058.run("Przelicz -1 K na °C"))
    need("2 dni." in calendar058.run("Ile dni od 2024-02-28 do 2024-03-01"))
    need(calendar058.run("Jaki dzień tygodnia 2023-02-29")=="Nieprawidłowa data kalendarzowa.")

def code_probe():
    import function_probe059 as p
    src="def koszt(a,b):\n    return a*b+3\n"
    cases=[((2,4),11),((0,5),3),((3,4),15)]
    need(p.check("test.py",src,cases)[0]==3)
    need(p.check("test.py",src.replace("a*b","a+b"),cases)[0]==0)
    need(rejected(lambda:p.check("test.py","import os\n"+src,cases)))

def html_build():
    import calculator_app064 as c,form_app064 as f
    raw,names=c.build("cena razy ilość minus rabat")
    spec=json.loads(raw.split(b"const spec=",1)[1].split(b";",1)[0])
    need(names==["cena","ilosc","rabat"] and spec["names"]==names)
    need(spec["ops"]==[["v",0],["v",1],["o","*"],["v",2],["o","-"]])
    need(b"default-src 'none'" in raw and rejected(lambda:c.build("eval(x)")))
    raw,fields=f.build("Nazwa (tekst), Ilość (liczba), Data (data)")
    need(json.loads(raw.split(b"const spec=",1)[1].split(b";",1)[0])==fields)
    need([x["type"] for x in fields]==["tekst","liczba","data"] and b"default-src 'none'" in raw)
    need(rejected(lambda:f.build("<script> (tekst)")))

def geometry():
    import absolute_model064 as a
    from sketch_glb060 import build
    from glb_scene060 import inspect
    rows=[("box","base","50","40","5","0","0","0","808080"),
          ("box","top","20","20","30","0","0","5","285bb8")]
    r=a.recipe(rows);glb=build(r);metrics={}
    inspect(lambda offset,n:glb[offset:offset+n],len(glb),metrics=metrics)
    need(metrics["triangles"]==24 and all(abs(x-y)<1e-6 for x,y in zip(metrics["dims"],(.5,.35,.4))))
    overlap=[rows[0],("box","top","20","20","30","0","0","0","285bb8")]
    need(rejected(lambda:a.recipe(overlap)))

def evidence():
    import research_platform064 as r
    row={"kind":"web","excerpts":["Silnik Alfa supports Android.","Silnik Alfa does not support Windows.",
                                   "Silnik Alfa supports Linux."],"citation_indexes":[0,1]}
    need(r.claims(row,"Silnik Alfa","Android")==[("yes","Silnik Alfa supports Android.")])
    need(r.claims(row,"Silnik Alfa","Windows")==[("no","Silnik Alfa does not support Windows.")])
    # Unmarked body and mere mention must not become supporting evidence.
    need(not r.claims(row,"Silnik Alfa","Linux"))
    row["excerpts"][0]="Silnik Alfa mentions Android in its documentation."
    need(not r.claims(row,"Silnik Alfa","Android"))

def local_memory():
    import personal_memory as m
    saved,_,_=m.apply_stored("[]",*m.command("Zapamiętaj że mam na imię Ada"))
    need(saved==["mam na imię Ada"])
    fixed,_,reset=m.apply_stored(json.dumps(saved),*m.command("Zamiast mam na imię Ada, zapamiętaj że mam na imię Ewa"))
    need(fixed==["mam na imię Ewa"] and reset)
    need(m.apply_stored(json.dumps(fixed),*m.command("Zapamiętaj że hasło to przykładowy-ciąg"))[0] is None)
    need("Ada" not in m.context(fixed,query="jak mam na imię"))

CHECKS=(("Kalendarz i jednostki", calculations),
        ("Bezpieczne próby liczbowe kodu",code_probe),
        ("Generowanie HTML i walidacja pól (bez uruchamiania strony)",html_build),
        ("Tworzenie i odczyt geometrii GLB",geometry),
        ("Ocena zachowanych deklaracji źródłowych",evidence),
        ("Korekta pamięci i filtr poufnych wpisów",local_memory))

def run():
    start=time.monotonic();result=[]
    for label,check in CHECKS:
        try:check();ok=True
        except Exception:ok=False  # Fixed synthetic data only; don't expose internal exception text.
        result.append((label,ok))
    passed=sum(ok for _,ok in result)
    return (f"Autotest lokalnych narzędzi: {passed}/{len(result)} obszarów. Czas: {time.monotonic()-start:.1f} s."
            +"\n"+"\n".join(("OK: " if ok else "BŁĄD: ")+label for label,ok in result)
            +"\nTo mała próba funkcji na danych syntetycznych, nie test modelu, internetu ani całego projektu. Nie odczytałem prywatnych plików i nie zapisałem zmian.")
