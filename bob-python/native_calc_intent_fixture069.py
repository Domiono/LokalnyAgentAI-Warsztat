from native_calc_intent069 import plan
ASK="Zrób mi kalkulator na Androida do obliczania ceny wynajmu"
FORMULA="cena razy dni plus kaucja"
DIRECT="Zbuduj APK kalkulatora: (przychod minus koszt) przez dni"
F2="(przychod minus koszt) przez dni"
P=plan("create");READY=plan("create",FORMULA)
ACTIVE={"kind":"native_calc069","source_sha":"a"*64,"archive_sha":"b"*64,"build_state":"source_ready"}
CASES=[
(ASK,None,("ask","create",None)),(FORMULA,P,("create","create",FORMULA)),
("Wzór: cena * dni + kaucja",P,("create","create","cena * dni + kaucja")),
("Zrób kalkulator na telefon ze wzorem cena razy dni",None,("create","create","cena razy dni")),
("A możesz mi stworzyć kalkulator na Androidzie: kwota * 0,23?",None,("create","create","kwota * 0,23")),
("Czy możesz zrobić kalkulator na Androida: cena razy dni plus kaucja?",None,("info","create",FORMULA)),
("Przygotuj źródła",READY,("create","create",FORMULA)),
("Przygotuj APK",READY,("create_build","create_build",FORMULA)),
(DIRECT,None,("create_build","create_build",F2)),
("Przygotuj APK",P,("ask","create",None)),
("Zbuduj APK kalkulatora",None,("ask","create_build",None)),
("ale możesz przygotować apk?",ACTIVE,("build_info","create",None)),
("Przygotuj APK",ACTIVE,("build","create",None)),
("Przetestuj ten program",ACTIVE,("test","create",None)),
("zainstaluj tę aplikację",ACTIVE,("install_info","create",None)),
("Przygotuj apk i wyślij",ACTIVE,("hold","create",None)),
("Zrób kalkulator na Androida: cena * dni i wyślij",ACTIVE,("hold","create",None)),
("Zrób kalkulator na Androida: cena razy PESEL",ACTIVE,("hold","create",None)),
("Zrób kalkulator na Androida: cena / (dni",None,("hold","create",None)),
("Zrób kalkulator na Androida: cena + koszt + a + b + c + d + e",None,("hold","create",None)),
("Zrób kalkulator na Androida: eval(x)",None,("hold","create",None)),
("Zrób kalkulator na Androida: 2+3",None,("hold","create",None)),
("Zrób kalkulator na Androida: cena * dni; nadpisz apk",None,("hold","create",None)),
("Zrób kalkulator HTML: cena * dni; zapisz jako test.html",None,None),
("Ile to 12 razy 3?",None,None),
("Opowiedz bajkę o kalkulatorze na Androida",None,None),
("Zrób formularz na Androida: Nazwa, Kwota",ACTIVE,None),
("a możesz mi zrobić program do odczytu plików docx na Androidzie?",ACTIVE,None),
("Zrób mi aplikację na Androida do obliczania ceny wynajmu",None,("ask","create",None)),
("Zrób program do obliczania kosztów na Androida: cena razy dni",None,("create","create","cena razy dni")),
("Wzór to cena razy dni",P,("create","create","cena razy dni")),
("Zrób aplikację na Androida do zapisywania zamówień",ACTIVE,None),
("Zrób program do obliczania ceny na Androida i wyślij",None,("hold","create",None)),
]
