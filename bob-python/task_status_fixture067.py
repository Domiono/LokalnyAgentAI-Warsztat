from natural_read_plan_fixture066 import FILES as BASE
from glb_tube_fixture064 import Q
FILES={**BASE,"Same.json":b'{"n":1,"n":1}'}
STEPS=[
 ("I jak idzie?","Nie mam bieżącego zadania wykonywanego w tle"),
 ("Podsumuj kolumne Cena w pliku Dane.csv","Suma: 30"),
 ("Jak idzie?","Ostatni wynik lokalnego narzędzia"),
 ("A w pliku Drugi.csv?","Suma: 16"),
 ("Najpierw podsumuj kolumne Cena w pliku Dane.csv, potem w pliku Drugi.csv","Suma: 16"),
 ("Co juz zrobiles?","wyniki 2 kroków"),
 ("Powtorz krok 2","Suma: 16"),
 ("Najpierw zdiagnozuj plik Same.json, potem zaproponuj poprawke","Przygotowałem propozycję po diagnozie"),
 ("Na czym stoimy?","Poprawka: Same.json"),
 ("Odrzuc poprawke","Odrzuciłem"),
 (Q,"192 trójkątów"),
 ("I jak idzie?","Potwierdzone teraz: archiwum"),
 ("Ile ma trojkatow?","Liczba trójkątów: 192."),
 ("Na czym stoimy?","Potwierdzone teraz: archiwum"),
 ("Jakie ma wymiary?","105.00 × 10.00 × 85.00 cm"),
]
