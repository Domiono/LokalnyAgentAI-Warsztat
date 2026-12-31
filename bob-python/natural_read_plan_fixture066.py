from polite_read_fixture066 import FILES as BASE
FILES={**BASE,"Drugi.csv":b"Nazwa,Cena\na,7\nb,9\n"}
QUESTIONS=[
 ("Najpierw podsumuj kolumnę Cena w pliku Dane.csv, potem w pliku Drugi.csv, następnie jakie wymiary ma Obraz.png?",["Suma: 30","Suma: 16","PNG: 320 × 200 pikseli"]),
 ("Sprawdź duplikaty kluczy w pliku Config.json, a potem czy Miasto.glb ma dużo trójkątów?",["Powtórzone klucze w tych samych obiektach JSON: 1.","GLB"]),
 ("Najpierw przelicz 180 l/h na l/min, potem dla 300, następnie oblicz 1/3",["180 l/h = 3 l/min.","300 l/h = 5 l/min."]),
 ("Sprawdź kolejno: Przelicz 180 l/h na l/min; Przelicz 120 l/h na l/min",["Wyniki planu lokalnych odczytów","120 l/h = 2 l/min."]),
]
MIXED=[
 ("Najpierw sprawdź duplikaty kluczy w pliku Config.json, potem usuń Config.json","krok 2 nie jest potwierdzonym"),
 ("Najpierw sprawdź duplikaty kluczy w pliku Config.json, potem jaki rozmiar ma Miasto.glb","krok 2 ma niejasny rodzaj pomiaru GLB"),
 ("Najpierw sprawdź duplikaty kluczy w pliku Config.json, następnie jakie wymiary ma ../Obraz.png?","Plan nie został rozpoczęty"),
]
