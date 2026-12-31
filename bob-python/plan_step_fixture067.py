FILES={"First.csv":b"Name,Cena\na,1\nb,2\n","Second.csv":b"Name,Cena\na,10\nb,15\n"}
PLAN="Najpierw podsumuj kolumnę Cena w pliku First.csv, potem w pliku Second.csv"
NEW=b"Name,Cena\na,100\nb,15\n"
CASES=[
 ("Powtórz drugi krok","Powtarzam tylko krok 2.","Suma: 25","Wynik jest identyczny"),
 ("Sprawdź ponownie punkt 1","Powtarzam tylko krok 1.","Suma: 3","Wynik jest identyczny"),
 ("Porównaj ponownie krok 2","Powtarzam tylko krok 2.","Suma: 115","Wynik różni się"),
 ("Powtórz krok 6","Wskaż jeden krok planu"),
 ("Powtórz krok 1 i usuń First.csv","Wskaż jeden krok planu"),
]
