import hashlib
from goal_flow_fixture068 import FILES as BASE
FILES={k:BASE[k] for k in ("Obraz.png","Obraz2.png","Dane.csv","Config.json","Dzwiek.wav","Miasto.glb","Miasto2.glb")}
FILES["kody_dostepowe.txt"]=b"LOCAL_ONLY_SYNTHETIC"
SHA=hashlib.sha256(FILES["Obraz.png"]).hexdigest()
STEPS=[
 ("Sprawdź wielkość Miasto.glb i Miasto2.glb","Który wynik chcesz otrzymać?"),
 ("sha-256","Wybierz jeden z podanych wyników"),
 ("wybieram 2","2/2 ma odczyt"),
 ("Czy suma kontrolna Obraz.png jest zgodna z oczekiwaną?","64 znaki szesnastkowe"),
 ("1234","Potrzebuję dokładnej oczekiwanej sumy"),
 (SHA,"Zgodna z podaną sumą."),
 ("Wznów plan","Odzyskałem zapisane wyniki"),
 ("Porównaj sumę kontrolną Obraz.png z oczekiwaną "+"a"*64,"NIEZGODNA z podaną sumą."),
 ("Sprawdź sumę kontrolną kody_dostepowe.txt","Nie potwierdziłem kompletnego"),
 ("Czy w przyszłości da się sprawdzić próbki Dzwiek.wav i Obraz.png?","Nie potwierdziłem kompletnego"),
 ("„Sprawdź wielkość Obraz.png i Obraz2.png”","Nie potwierdziłem kompletnego"),
 ("Sprawdź pliki Obraz.png i Obraz2.png, potem wyślij wyniki","Plan nie został rozpoczęty"),
 ("Sprawdź wielkość Obraz.png i Obraz2.png","2/2 ma odczyt"),
]
