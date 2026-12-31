"""Synthetic project only: exact known mutations by fixture, never app writes."""
from measurement_follow_fixture067 import FILES as BASE
FILES={"folder/Real.csv":BASE["Dane.csv"],"Config.json":BASE["Config.json"],"Grafika.png":BASE["Obraz.png"],"token.csv":b"synthetic excluded", "kody_dostepowe.json":b"synthetic excluded"}
STEPS=[
 ("Sprawdz, czy w wybranym projekcie pliki CSV i JSON sa poprawne","2/2 ma odczyt"),
 ("Jakie wymiary maja pliki PNG z tego folderu?","1/1 ma odczyt"),
 ("Chcialbym poznac poprawnosc plikow CSV i JSON w biezacym projekcie","Nie znalazłem jednoznacznego"),
 ("folder/Real.csv i Config.json","2/2 ma odczyt"),
 ("Sprawdz poprawnosc plikow CSV i JSON w tym projekcie","1/2 ma odczyt"),
 ("Wznow plan","Nie mam potwierdzonego przerwanego planu"),
 ("Wznow plan","2/2 ma odczyt"),
 ("Sprawdz dwa pliki CSV w tym projekcie","Podaj nazwy"),
]
# explicit synthetic test-fixture file changes (None => remove)
MUTATIONS={2:{"Inny.csv":FILES["folder/Real.csv"]},4:{"Inny.csv":None,"Config.json":b'{"missing":'},5:{"Drift.json":FILES["Config.json"],"Config.json":FILES["Config.json"]},6:{"Drift.json":None}}
