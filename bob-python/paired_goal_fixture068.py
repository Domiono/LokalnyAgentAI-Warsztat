from goal_flow_fixture068 import FILES as OLD
from glb_preview_fixture060 import FILES as GOOD
FILES={"Okno.png":OLD["Obraz.png"],"Dzwiek2.wav":OLD["Dzwiek.wav"],"Faktura.csv":OLD["Dane.csv"],"Parametry.json":OLD["Config.json"],"Budka.glb":GOOD["model.glb"],"Baner.png":OLD["Obraz.png"],"Nagranie.wav":OLD["Dzwiek.wav"]}
STEPS=[
 ("Sprawdz, czy Baner.png ma przyjemne kolory i czy Nagranie.wav brzmi jak morska fala.","Nie potwierdziłem każdego żądanego wyniku"),
 ("Poprosze o separator Faktura.csv, z kolei dla Budka.glb szacowana liczbe trojkatow i dla Dzwiek2.wav liczbe kanalow.","3/3 ma odczyt"),
 ("Podaj kolory i wymiary Okno.png, a dla Parametry.json liczbe duplikatow kluczy.","Nie potwierdziłem każdego żądanego wyniku"),
 ("Podaj wymiary w pikselach Okno.png, a dla Brak.wav liczbe kanalow.","Nie znalazłem dostępnego pliku Brak.wav"),
 ("Brak.wav","1/2 ma odczyt"),
 ("Wznow plan","2/2 ma odczyt"),
 ("Wznow plan","z czasu wcześniejszego odczytu"),
 ("Odrzuc lokalny plan","Odrzuciłem tylko lokalny zapis planu"),
 ("Sprawdz pliki Okno.png i Dzwiek2.wav","2/2 ma odczyt"),
]
STEPS += [
 ("Podaj skrot kryptograficzny Okno.png, a Budka.glb wygeneruj od nowa.","Nie potwierdziłem każdego żądanego wyniku"),
 ("Podaj szerokosc Okno.png i roznice miedzy Okno.png i Baner.png.","Nie potwierdziłem każdego żądanego wyniku"),
]
