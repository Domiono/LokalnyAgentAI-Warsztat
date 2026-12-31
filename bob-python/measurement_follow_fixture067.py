from polite_read_fixture066 import FILES as BASE
from artifact_intent_fixture065 import FILES as ART
FILES={**BASE,"Obraz2.png":BASE["Obraz.png"],"Miasto2.glb":BASE["Miasto.glb"],"Dzwiek2.wav":BASE["Dzwiek.wav"],"Pack.zip":ART["result.zip"],"Pack2.zip":ART["result.zip"]}
STEPS=[
 ("Jakie wymiary oraz sume kontrolna ma Obraz.png?","PNG: 320"),
 ("A w pliku Obraz2.png?","Kontynuuję ten sam rodzaj pomiaru dla pliku Obraz2.png"),
 ("Sprawdz tak samo plik Obraz.png","PNG: 320"),
 ("Sprawdz tak samo plik Obraz.png i usun Config.json","Nie potwierdziłem nowego pliku"),
 ("Czy Dzwiek.wav ma przesterowania?","próbki na granicy zakresu 2"),
 ("A w przypadku pliku Dzwiek2.wav?","próbki na granicy zakresu 2"),
 ("Czy Pack.zip ma ryzykowne sciezki?","ścieżki ryzykowne 1"),
 ("A plik Pack2.zip?","ścieżki ryzykowne 1"),
 ("Jaki rozmiar ma Miasto.glb?","Rozmiar GLB"),
 ("2","metadane GLB"),
 ("A w przypadku pliku Miasto2.glb?","Kontynuuję ten sam rodzaj pomiaru dla pliku Miasto2.glb"),
 ("A w pliku Obraz.png?","Nie potwierdziłem nowego pliku"),
 ("Sprawdz tak samo plik Obraz.png","Nie potwierdziłem, jaki pomiar"),
]
