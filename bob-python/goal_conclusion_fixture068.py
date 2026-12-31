from measurement_follow_fixture067 import FILES as FIX
FILES={n:FIX[n] for n in ("Dane.csv","Config.json","Obraz.png","Dzwiek.wav","Pack.zip","Miasto.glb")}
STEPS=[
 ("Sprawdź Dane.csv i Config.json","2/2 ma odczyt"),
 ("Co z tego wynika?","powtórzone klucze JSON: 1"),
 ("Od czego zacząć?","Odczytnik może nadpisać wcześniejszą wartość"),
 ("Sprawdź Obraz.png i Dzwiek.wav","2/2 ma odczyt"),
 ("Jak to rozumieć?","nie dowód słyszalnego trzasku"),
 ("Sprawdź Pack.zip i Miasto.glb","2/3 ma odczyt"),
 ("Czy widzisz jakiś problem?","Niepotwierdzone kroki: Miasto.glb (glb)"),
]
MUTATIONS={}
