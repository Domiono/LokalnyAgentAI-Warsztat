from goal_conclusion_fixture068 import FILES as FIX
FILES={n:FIX[n] for n in ("Obraz.png","Dzwiek.wav","Dane.csv","Config.json")}
STEPS=[
 ("Sprawdź Obraz.png i Dzwiek.wav",["2/2 ma odczyt"]),
 ("Czy według tych wyników Obraz.png ma co najmniej 320 x 200 i Dzwiek.wav ma dokładnie 2 kanały?",["spełnione 1, niespełnione 1, niepotwierdzone 0","wymiary >= 320 × 200: SPEŁNIONE (odczyt: 320 × 200)","kanały = 2: NIESPEŁNIONE (odczyt: 1)"]),
 ("Czy na podstawie tych pomiarów Dzwiek.wav ma co najmniej 8000 Hz, a Obraz2.png ma 320 na 200?",["spełnione 1, niespełnione 0, niepotwierdzone 1","Hz >= 8000: SPEŁNIONE","Obraz2.png — wymiary = 320 × 200: NIEPOTWIERDZONE"]),
 ("Porównaj te wyniki z wymaganiami: Obraz.png ma maksymalnie 200 x 320, a Dzwiek.wav ma mniej niż 2 kanały",["spełnione 1, niespełnione 1, niepotwierdzone 0","wymiary <= 200 × 320: NIESPEŁNIONE","kanały < 2: SPEŁNIONE"]),
 ("Czy według tych wyników Obraz.png ma 320 x 200 i wyślij",["Nie potwierdziłem kryteriów"]),
 ("Czy według tych wyników Obraz.png ma 320 x 200 i jest ostry?",["Nie potwierdziłem kryteriów"]),
 ("Sprawdź Dane.csv i Config.json",["2/2 ma odczyt"]),
 ("Czy te wyniki spełniają warunki: Config.json nie ma powtórzonych kluczy, a Dane.csv ma co najmniej 2 kolumny?",["spełnione 1, niespełnione 1, niepotwierdzone 0","powtórzone klucze = 0: NIESPEŁNIONE (odczyt: 1)","kolumny >= 2: SPEŁNIONE"]),
 ("Oceń, czy na podstawie zapisanych odczytów Dane.csv ma więcej niż 1 rekord, a Obraz.png ma 320 x 200",["spełnione 1, niespełnione 0, niepotwierdzone 1","rekordy > 1: SPEŁNIONE (odczyt: 2)","Obraz.png — wymiary = 320 × 200: NIEPOTWIERDZONE"]),
]
# Deliberate source change AFTER actual first measurement proves historical scope.
MUTATIONS={1:{"Obraz.png":b"changed after original read"}}
