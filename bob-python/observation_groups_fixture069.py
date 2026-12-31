from goal_flow_fixture068 import FILES as OLD
from glb_preview_fixture060 import FILES as GOOD
FILES={"Baner.png":OLD["Obraz.png"],"Nagranie.wav":OLD["Dzwiek.wav"],"Dane.csv":OLD["Dane.csv"],"Config.json":OLD["Config.json"],"Model.glb":GOOD["model.glb"]}
GOAL="Podaj wymiary Baner.png i jego sumę SHA-256, a z Nagranie.wav liczbę kanałów."
STEPS=(("png","Baner.png"),("hash","Baner.png"),("wav","Nagranie.wav"))
PREFIX="Podaj wymiary i SHA-256 Baner.png oraz liczbę kanałów Nagranie.wav."
SINGLE="Sprawdź wymiary Baner.png i jego SHA-256."
AMBIG="Podaj wymiary Baner.png i SHA-256 i liczbę kanałów Nagranie.wav."
UNSUPPORTED="Podaj wymiary Baner.png i jego ostrość."
MISSING="Podaj wymiary Baner.png i jego SHA-256, a dla Brak.wav liczbę kanałów."
CASES=[
 (GOAL,STEPS),(PREFIX,STEPS),(SINGLE,STEPS[:2]),
 ("Podaj SHA-256 Baner.png i rozdzielczość tego pliku.",(("hash","Baner.png"),("png","Baner.png"))),
 ("Podaj wymiary Baner.png i SHA-256 Baner.png.",STEPS[:2]),
 ("Dla Model.glb podaj wymiary siatki, potem jego szacowaną liczbę trójkątów i jego SHA-256.",(("glb","Model.glb"),("glbmeta","Model.glb"),("hash","Model.glb"))),
 ("Chciałbym poznać liczbę kolumn Dane.csv i jego SHA-256, a w Config.json liczbę powtórzonych kluczy.",(("csvstructure","Dane.csv"),("hash","Dane.csv"),("json","Config.json"))),
 ("Podaj czas trwania Nagranie.wav i jego SHA-256.",(("wav","Nagranie.wav"),("hash","Nagranie.wav"))),
 ("Podaj wymiary Baner.png, potem sumę SHA-256 tego obrazu.",STEPS[:2]),
 ("Podaj wymiary Baner.png i jego SHA-256, a dla Model.glb szerokość i wysokość siatki.",(("png","Baner.png"),("hash","Baner.png"),("glb","Model.glb"))),
 ("Najpierw jakie wymiary ma Baner.png i jego SHA-256, potem ile kanałów ma Nagranie.wav",STEPS),
 (AMBIG,None),(UNSUPPORTED,None),
 ("Najpierw jakie wymiary ma Baner.png i jego ostrość, potem ile kanałów ma Nagranie.wav",None),
 ("Podaj wymiary Baner.png i jego SHA-256 oraz wyślij.",None),
 ("Podaj wymiary Baner.png i jego SHA-256, potem nadpisz Baner.png.",None),
 ("Podaj wymiary Baner.png i jego SHA-256, ale nie odczytuj.",None),
 ("Podaj wymiary Baner.png i jego SHA-256 oraz jego kolor.",None),
 ("Podaj wymiary i SHA-256 Baner.png i Nagranie.wav.",None),
 ("Podaj SHA-256 Baner.png i jego SHA-256.",None), # existing same-metric path is not a new group
]
UI_STEPS=[
 (AMBIG,"Nie potwierdziłem każdego żądanego wyniku"),
 (GOAL,"3/3 ma odczyt"),
 (PREFIX,"3/3 ma odczyt"),
 (UNSUPPORTED,"Nie potwierdziłem każdego żądanego wyniku"),
 (MISSING,"Nie znalazłem dostępnego pliku Brak.wav"),
 ("Brak.wav","2/3 ma odczyt"),
 ("Wznów plan","3/3 ma odczyt"),
 ("Wznów plan","z czasu wcześniejszego odczytu"),
 ("Co z tego wynika?","Z wcześniejszych zapisanych pomiarów wynika"),
 (SINGLE,"2/2 ma odczyt"),
 ("Najpierw jakie wymiary ma Baner.png i jego ostrość, potem ile kanałów ma Nagranie.wav","Nie potwierdziłem każdego żądanego wyniku"),
]
