from native_compose_intent069 import plan,fields_with_implicit
from native_composed_form069 import make_spec
ASK="Zrób mi formularz z obliczeniami na Androida"
FIELDS="Nazwa, Stawka, Dni"
FORMULA="Kwota = stawka razy dni"
DIRECT="Zbuduj APK formularza z obliczeniami: Nazwa, Liczba sztuk, Suma; Cena = suma przez liczba sztuk"
F1=[{"label":"Nazwa","type":"tekst"},{"label":"Stawka","type":"liczba"},{"label":"Dni","type":"liczba"}]
F2=[{"label":"Nazwa","type":"tekst"},{"label":"Liczba sztuk","type":"liczba"},{"label":"Suma","type":"liczba"}]
A=make_spec(F1,"Kwota","stawka razy dni")
B=make_spec(F2,"Cena","suma przez liczba_sztuk")
P=plan("create");fields,implicit=fields_with_implicit(FIELDS);F=plan("create",fields,implicit);READY=plan("create",fields,implicit,"Kwota","stawka razy dni",True)
ACTIVE={"kind":"native_composed_form069","source_sha":"a"*64,"archive_sha":"b"*64,"build_state":"source_ready"}
CASES=[
 (ASK,None,"ask_fields",None),
 (FIELDS,P,"ask_formula",None),
 (FORMULA,F,"create",A),
 ("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka, Dni; Kwota = stawka razy dni",None,"create",A),
 ("Zrób formularz na Androida: Nazwa, Stawka, Dni; oblicz Kwota = stawka razy dni",None,"create",A),
 ("Zrób formularz na Androida z polami Nazwa, Liczba sztuk, Suma i oblicz Cena = suma przez liczba sztuk",None,"create",B),
 (DIRECT,None,"create_build",B),
 ("Zrób aplikację na Androida z polami Nazwa, Stawka, Dni; oblicz Kwota = stawka razy dni",None,"create",A),
 ("Czy możesz zrobić formularz z obliczeniami na Androida: Nazwa, Stawka, Dni; Kwota = stawka razy dni?",None,"info",A),
 ("Czy możesz przygotować źródła?",READY,"info",A),
 ("Przygotuj źródła",READY,"create",A),
 ("Przygotuj APK",READY,"create_build",A),
 ("Przygotuj APK",F,"ask_formula",None),
 ("Przygotuj APK",P,"ask_fields",None),
 ("ale możesz przygotować apk?",ACTIVE,"build_info",None),
 ("Przygotuj APK",ACTIVE,"build",None),
 ("Przetestuj ten program",ACTIVE,"test",None),
 ("zainstaluj tę aplikację",ACTIVE,"install_info",None),
 ("Przygotuj apk i wyślij",ACTIVE,"hold",None),
 ("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka tekst, Dni; Kwota = stawka razy dni",None,"hold_bind",None),
 ("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka, Dni; Kwota = cena razy dni",None,"hold_bind",None),
 ("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka, Dni; Dni = stawka razy dni",None,"hold_bind",None),
 ("Zrób formularz z obliczeniami na Androida: Nazwa, PESEL; Kwota = stawka razy dni",ACTIVE,"hold",None),
 ("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka, Dni; Kwota = stawka razy dni i wyślij",ACTIVE,"hold",None),
 ("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka, Dni; Kwota = eval(stawka)",None,"hold",None),
 ("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka, Dni, A, B, C, D, E; Kwota = stawka razy dni",None,"hold",None),
 ("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka, Dni; Kwota = eval(stawka) + dni",None,"hold_bind",None),
 ("Zrób formularz na Androida: Nazwa, Kwota, Wynik (tekst)",ACTIVE,None,None),
 ("Zrób formularz na Androida: Nazwa, Wynik (tekst), Cena: liczba",None,None,None),
 ("Zrób kalkulator na Androida: cena razy dni",ACTIVE,None,None),
 ("Zrób minutnik na Androida: Praca 5 min",ACTIVE,None,None),
 ("a możesz mi zrobić program do odczytu plików docx na Androidzie?",ACTIVE,None,None),
 ("Zrób formularz HTML: Nazwa tekst; zapisz jako test.html",None,None,None),
 ("Zrób formularz do obliczania ceny wynajmu na Androida",None,"ask_fields",None),
 ("Zrób formularz do obliczania ceny wynajmu na Androida: Nazwa, Stawka, Dni; Kwota = stawka razy dni",None,"create",A),
 ("Zrób aplikację na Androida do obliczania kosztów",None,None,None),
]
