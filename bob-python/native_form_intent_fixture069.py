"""Fresh natural Polish form goals, exact typed expectations, no arbitrary code."""
import native_form_intent069 as f
A=[{"label":"Nazwa","type":"tekst"},{"label":"Kwota","type":"liczba"},{"label":"Data zakupu","type":"data"}]
B=[{"label":"Kategoria","type":"tekst"},{"label":"Koszt","type":"liczba"},{"label":"Termin","type":"data"}]
C=[{"label":"Imię i nazwisko","type":"tekst"},{"label":"Liczba dni","type":"liczba"},{"label":"Termin zwrotu","type":"data"},{"label":"Uwagi","type":"tekst"}]
ASK="Zrób mi aplikację na Androida do zapisywania zamówień"
FIELDS="Nazwa, Kwota i Data zakupu"
DIRECT="Zbuduj APK formularza do wydatków: Kategoria (tekst), Koszt (liczba), Termin (data)"
P={"kind":f.KIND,"source_sha":"a"*64,"archive_sha":"b"*64,"build_state":"source_ready"}
PLAN=f.plan("create")
READY=f.plan("create",A)
CASES=[
 (ASK,None,("ask","create",None)),
 (FIELDS,PLAN,("create","create",A)),
 ("Stwórz formularz na Androida: Nazwa (tekst), Kwota (liczba), Data zakupu (data)",None,("create","create",A)),
 ("a możesz mi zrobić aplikację na Androida do zapisywania wydatków z polami Nazwa, Kwota, Data zakupu?",None,("create","create",A)),
 ("Zrób formularz wydatków na Androidzie z polami Nazwa, Kwota, Data zakupu i eksport CSV",None,("create","create",A)),
 ("Zrób formularz z polami Imię i nazwisko, Liczba dni, Termin zwrotu, Uwagi na Androida",None,("create","create",C)),
 (DIRECT,None,("create_build","create_build",B)),
 ("Czy możesz zrobić formularz wydatków na Androida: Nazwa, Kwota, Data zakupu?",None,("info","create",A)),
 ("Przygotuj APK",READY,("create_build","create_build",A)),
 ("Przygotuj źródła",READY,("create","create",A)),
 ("ale możesz przygotować apk?",P,("build_info","create",None)),
 ("Przygotuj APK",P,("build","create",None)),
 ("Przetestuj ten program",P,("test","create",None)),
 ("zainstaluj tę aplikację",P,("install_info","create",None)),
 ("Przygotuj apk i wyślij",P,("hold","create",None)),
 ("Przygotuj APK",PLAN,("ask","create",None)),
 ("Pole tekstowe Nazwa, pole liczbowe Kwota, Data zakupu",PLAN,("create","create",A)),
 ("Pola: Nazwa, Kwota, Data zakupu",PLAN,("create","create",A)),
 ("Zrób formularz na Androida z polami Nazwa, Kwota i wyślij na GitHuba",None,("hold","create",None)),
 ("Zrób formularz na Androida z polami Nazwa, PESEL",None,("hold","create",None)),
 ("Zrób formularz na Androida: Nazwa, nazwa",None,("hold","create",None)),
 ("Zrób formularz na Androida: Nazwa (obraz)",None,("hold","create",None)),
 ("Zrób formularz na Androida do obliczania podatku: Kwota, Podatek",None,("hold","create",None)),
 ("Zrób formularz na Androida z bazą danych: Nazwa, Kwota",None,("hold","create",None)),
 ("Zrób formularz na Androida i wyślij na GitHuba",None,("hold","create",None)),
 ("Pola: Nazwa, Kwota i zapisz do pliku",PLAN,("hold","create",None)),
 ("Zrób formularz HTML: Nazwa tekst; zapisz jako test.html",None,None),
 ("a możesz mi zrobić program do odczytu plików docx na Androidzie?",P,None),
 ("Nie rób formularza na Androida: Nazwa, Kwota",None,None),
 ("Napisz bajkę o formularzu na Androida",None,None),
 ("Opowiedz mi bajkę, proszę",PLAN,None),
 ("Zrób aplikację do pogody na Androida z polami temperatura, data",None,None),
 ("Zrób formularz do zapisywania pogody na Androida: Temperatura (liczba), Data",None,("create","create",[{"label":"Temperatura","type":"liczba"},{"label":"Data","type":"data"}])),
]
