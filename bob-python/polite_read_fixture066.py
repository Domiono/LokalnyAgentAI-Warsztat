"""Synthetic held-out speech act variants; no actual private records."""
import hashlib
from artifact_intent_fixture065 import FILES as ART
FILES={"Dane.csv":b"Nazwa,Cena\na,12\nb,18\n","Config.json":b'{"k":1,"k":2}',"Miasto.glb":ART["bounds.glb"],"Obraz.png":ART["obraz.png"],"Dzwiek.wav":ART["audio.wav"],"Before.txt":b"alpha\nbeta\n","After.txt":b"alpha\ngamma\n","Price.py":b"def price(a,b):\n    return a*b\n"}
QUESTIONS=[
 ("Bob, mam prośbę: podsumuj kolumnę Cena w pliku Dane.csv","Suma: 30"),
 ("Byłabym wdzięczna, gdybyś sprawdził duplikaty kluczy w pliku Config.json","Powtórzone klucze w tych samych obiektach JSON: 1."),
 ("Czy dałoby się sprawdzić SHA-256 pliku Dane.csv, proszę?",hashlib.sha256(FILES["Dane.csv"]).hexdigest()),
 ("Proszę cię, sprawdź wymiary siatek GLB w pliku Miasto.glb","GLB: potwierdzone wymiary prymitywów 1"),
 ("Mógłbyś dla mnie sprawdzić strukturę CSV w pliku Dane.csv?","rekordy danych 2"),
 ("Czy uda ci się sprawdzić metadane WAV w pliku Dzwiek.wav?","WAV"),
 ("Czy mógłbyś mi powiedzieć, jakie wymiary ma Obraz.png?","PNG: 320 × 200 pikseli"),
 ("Byłbym wdzięczny, gdybyś przeliczył 180 l/h na l/min","180 l/h = 3 l/min."),
 ("Chciałabym, żebyś obliczył 0,1+0,2","= 0,3"),
 ("Potrzebuję, żebyś pokazał różnice tekstowe plików Before.txt i After.txt","usunięte z A 1; dodane w B 1"),
]
MIXED=[
 "Czy możesz sprawdzić SHA-256 pliku Dane.csv i usunąć plik Dane.csv?",
 "Proszę cię, podsumuj kolumnę Cena w pliku Dane.csv i zapisz wynik jako output.txt",
 "Chciałbym żebyś sprawdził plik Price.py oraz uruchomił kod",
]
