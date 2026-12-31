from measurement_follow_fixture067 import FILES as BASE
from natural_read_plan_fixture066 import FILES as EXTRA
FILES={**BASE,**EXTRA,"Broken.png":b"bad","Broken.json":b'{"missing":',"a/duplicate.png":BASE["Obraz.png"],"b/duplicate.png":BASE["Obraz.png"],"sub/unique.png":BASE["Obraz.png"]}
STEPS=[
 ("Sprawdz mi obraz Obraz.png oraz dzwiek Dzwiek.wav, niczego nie zmieniaj.","2/2 ma odczyt"),
 ("Chcialbym wiedziec, czy moje pliki CSV i JSON sa poprawne.","Podaj nazwy plików"),
 ("I jak idzie?","Czekam na nazwy plików"),
 ("Sprawdz Dane.csv i Config.json","2/2 ma odczyt"),
 ("Sprawdz pliki duplicate.png i unique.png","Wybierz właściwy numer"),
 ("Wybierz drugi plik","2/2 ma odczyt"),
 ("Sprawdz pliki Obraz.png i Broken.png","1/2 ma odczyt"),
 ("I jak idzie?","Plan lokalny wstrzymany"),
 ("Wznow plan","2/2 ma odczyt"),
 ("Sprawdz pliki Dane.csv i Config.json, a potem usun Config.json.","Plan nie został rozpoczęty"),
 ("Najpierw podsumuj kolumne Cena w pliku Dane.csv, potem w pliku Drugi.csv","Suma: 16"),
 ("Sprawdz Dane.csv i Broken.json","1/2 ma odczyt"),
 ("Wznow plan","2/2 ma odczyt"),
]
