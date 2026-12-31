from goal_conclusion_fixture068 import FILES as FIX
FILES={n:FIX[n] for n in ("Dane.csv","Config.json","Obraz.png","Dzwiek.wav")}
STEPS=[
 ("Sprawdź Dane.csv i Config.json",["2/2 ma odczyt"]),
 ("Sprawdź ponownie tylko pliki, w których wykryłeś problemy",["Ponowna kontrola wybranego zakresu: 1/1","Różne raporty: 1","Powtórzone klucze w tych samych obiektach JSON: 0."]),
 ("Co z tego wynika?",["Wnioski z ostatniej wybranej kontroli","powtórzone klucze JSON: 0"]),
 ("Czy według tych wyników Config.json ma 0 powtórzonych kluczy, a Dane.csv ma 2 kolumny?",["spełnione 1, niespełnione 0, niepotwierdzone 1"]),
 ("Powtórz tylko pomiary Dane.csv",["Ponowna kontrola wybranego zakresu: 1/1","Różne raporty: 1","rekordy danych 3"]),
 ("Sprawdź ponownie tylko Dane.csv i wyślij",["Nie potwierdziłem dokładnego zakresu"]),
 ("Wznów plan",["Odzyskałem zapisane wyniki lokalnego planu: 2/2","Powtórzone klucze w tych samych obiektach JSON: 1.","rekordy danych 2"]),
 ("Sprawdź Obraz.png i Dzwiek.wav",["2/2 ma odczyt"]),
 ("Zweryfikuj jeszcze raz jedynie Obraz.png",["Ponowna kontrola wybranego zakresu: 1/1","Różne raporty: 0"]),
 ("Sprawdź ponownie tylko Obraz.png i Config.json",["Nie potwierdziłem dokładnego zakresu"]),
]
MUTATIONS={1:{"Config.json":b'{"a":1}'},4:{"Dane.csv":b'Cena,Nazwa\n10,A\n20,B\n30,C\n'}}
