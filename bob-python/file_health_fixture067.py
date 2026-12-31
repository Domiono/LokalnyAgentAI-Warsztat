from measurement_follow_fixture067 import FILES as BASE
FILES={**BASE,"a/duplicate.png":BASE["Obraz.png"],"b/duplicate.png":BASE["Obraz.png"],"sub/unique.png":BASE["Obraz.png"],"Broken.png":b"bad"}
STEPS=[
 ("Sprawdz plik Obraz.png","PNG: 320"),
 ("Czy plik Dzwiek.wav jest poprawny?","WAV PCM"),
 ("Co mozesz mi powiedziec o pliku Pack.zip?","ścieżki ryzykowne 1"),
 ("Czy z plikiem Miasto.glb wszystko w porzadku?","GLB 2.0"),
 ("Sprawdz plik unique.png","Podstawowe sprawdzenie pliku sub/unique.png"),
 ("Sprawdz plik duplicate.png","Znalazłem kilka plików"),
 ("Wybierz drugi plik","Podstawowe sprawdzenie pliku b/duplicate.png"),
 ("A w pliku Obraz2.png?","PNG: 320"),
 ("Sprawdz plik duplicate.png","Znalazłem kilka plików"),
 ("Wybierz drugi plik","Lista plików zmieniła się"),
 ("Sprawdz plik Obraz.png i usun Config.json","Nie potwierdziłem jednego wskazanego pliku"),
 ("Sprawdz plik Broken.png","Nie potwierdziłem odczytu"),
 ("Najpierw sprawdz plik Obraz.png, potem sprawdz plik Dzwiek.wav","Wyniki kolejnych lokalnych odczytów"),
]
