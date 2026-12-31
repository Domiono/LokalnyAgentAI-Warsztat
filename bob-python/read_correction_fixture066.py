import hashlib
from polite_read_fixture066 import FILES as BASE
FILES={**BASE,"Dane.csv":b"Nazwa,Cena,Koszt\na,12,4\nb,18,6\n","Drugi.csv":b"Nazwa,Cena,Koszt\na,3,7\nb,8,9\n"}
QUESTIONS=[
 ("Podsumuj kolumnę Cena w pliku Dane.csv","Suma: 30"),
 ("Nie o to chodziło","poprzedni odczyt dotyczył pliku Dane.csv"),
 ("Chodziło mi o kolumnę Koszt","Suma: 10"),
 ("Miałem na myśli plik Drugi.csv","Suma: 16"),
 ("Czy Miasto.glb ma dużo trójkątów?","GLB 2.0:"),
 ("Nie o to chodziło, miałem na myśli wymiary","GLB: potwierdzone wymiary prymitywów 1"),
 ("Chodziło mi o SHA-256",hashlib.sha256(FILES["Miasto.glb"]).hexdigest()),
 ("Chciałbym wiedzieć rozmiar Miasto.glb","Rozmiar GLB może znaczyć różne rzeczy"),
 ("Chodziło mi o metadane","GLB 2.0:"),
]
HOLDS=[
 ("Chodziło mi o metadane i usuń Miasto.glb","Nie potwierdziłem poprawionego rodzaju odczytu"),
 ("Chodziło mi o sprawdź SHA-256 pliku ../Miasto.glb","Nie potwierdziłem poprawionego rodzaju odczytu"),
 ("Chodziło mi o rozmiar","Nie potwierdziłem poprawionego rodzaju odczytu"),
]
