from native_timer_intent069 import plan
ASK="Zrób mi minutnik na Androida"
PRESETS="Praca: 25 minut, Przerwa: 5 minut"
A=[{"label":"Praca","seconds":1500},{"label":"Przerwa","seconds":300}]
DIRECT="Zbuduj APK minutnika: Trening 1 godzina 30 minut, Przerwa 45 sekund"
B=[{"label":"Trening","seconds":5400},{"label":"Przerwa","seconds":45}]
P=plan("create");READY=plan("create",A)
ACTIVE={"kind":"native_timer069","source_sha":"a"*64,"archive_sha":"b"*64,"build_state":"source_ready"}
CASES=[
(ASK,None,("ask","create",None)),(PRESETS,P,("create","create",A)),
("Zrób stoper na Androida",None,("create","create",[])),
("sam stoper",P,("create","create",[])),
("Czy możesz zrobić stoper na Androida?",None,("info","create",[])),
("Stwórz minutnik na telefon z czasami Praca 25 min i Przerwa 5 min",None,("create","create",A)),
("Zrób minutnik i stoper na Androida: Praca 25min, Przerwa 5min",None,("create","create",A)),
("Zrób minutnik na Androida bez alarmu w tle: Praca 25 min, Przerwa 5 min",None,("create","create",A)),
("A możesz mi zrobić minutnik na Androidzie: Praca 25 min, Przerwa 5 min?",None,("create","create",A)),
("Czy możesz zrobić minutnik na Androida: "+PRESETS+"?",None,("info","create",A)),
("Zrób mi minutnik na telefon na 5 minut",None,("create","create",[{"label":"5 minut","seconds":300}])),
("Zrób aplikację na Androida do odmierzania czasu",None,("ask","create",None)),
("Zrób program do odliczania czasu na Androida: Seria 1: 30s",None,("create","create",[{"label":"Seria 1","seconds":30}])),
("czasy: Trening 1h30min, Przerwa 45s",P,("create","create",B)),
("Przygotuj źródła",READY,("create","create",A)),
("Przygotuj APK",READY,("create_build","create_build",A)),
(DIRECT,None,("create_build","create_build",B)),
("Przygotuj APK",P,("ask","create",None)),
("Zbuduj APK minutnika",None,("ask","create_build",None)),
("ale możesz przygotować apk?",ACTIVE,("build_info","create",None)),
("Przygotuj APK",ACTIVE,("build","create",None)),
("Przetestuj ten program",ACTIVE,("test","create",None)),
("zainstaluj tę aplikację",ACTIVE,("install_info","create",None)),
("Przygotuj apk i wyślij",ACTIVE,("hold","create",None)),
("Zrób minutnik na Androida: Praca 10 min i wyślij",ACTIVE,("hold","create",None)),
("Zrób minutnik na Androida: PESEL 3 min",ACTIVE,("hold","create",None)),
("Zrób minutnik na Androida: Praca 24h 1s",None,("hold","create",None)),
("Zrób minutnik na Androida: Praca 1h 90min",None,("hold","create",None)),
("Zrób minutnik na Androida: Praca 25 min, praca 5 min",None,("hold","create",None)),
("Zrób minutnik na Androida: Stoper 5 min",None,("hold","create",None)),
("Zrób minutnik na Androida: Praca 0s",None,("hold","create",None)),
("Zrób stoper na Androida z alarmem w tle",None,("hold","create",None)),
("Zrób minutnik na Androida: Praca 1,5 godziny",None,("hold","create",None)),
("ustaw minutnik na 5 minut",None,None),
("Ile sekund ma 5 minut?",None,None),
("Opowiedz bajkę o stoperze na Androida",None,None),
("Zrób formularz na Androida: Nazwa, Kwota",ACTIVE,None),
("Zrób kalkulator na Androida: cena razy dni",ACTIVE,None),
("a możesz mi zrobić program do odczytu plików docx na Androidzie?",ACTIVE,None),
("Zrób minutnik na Androida: Trening 1 godzina i 30 minut, Przerwa 45 sekund",None,("create","create",B)),
("Zbuduj APK minutnika i stopera: Praca 25 minut, Przerwa 5 minut",None,("create_build","create_build",A)),
("Zrób minutnik na Androida: Praca 5 minut i 10 minut",None,("hold","create",None)),
]
