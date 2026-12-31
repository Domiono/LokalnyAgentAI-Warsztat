from natural_read_plan_fixture066 import FILES
STEPS=[
 ("Podsumuj kolumne Cena w pliku Dane.csv","Suma: 30"),
 ("Jakie wymiary ma Obraz.png?","PNG: 320"),
 ("I jak idzie?","Ostatni wynik lokalnego narzędzia"),
 ("Oblicz 1+2","= 3"),
 ("Pokaz ostatnie lokalne odczyty","2. Odczyt pliku Dane.csv"),
 ("Wroc do odczytu 2","Przywrócony zapisany odczyt"),
 ("A w pliku Drugi.csv?","Suma: 16"),
 ("Najpierw podsumuj kolumne Cena w pliku Dane.csv, potem w pliku Drugi.csv","Wyniki kolejnych lokalnych odczytów"),
 ("I jak idzie?","wyniki 2 kroków"),
 ("Oblicz 1+2","= 3"),
 ("Wroc do ostatniego planu odczytow","Przywrócony zapisany odczyt"),
 ("Powtorz krok 2","Suma: 16"),
 ("Wroc do ostatniego pomiaru","Przywrócony zapisany odczyt"),
]
RESTORED="Przywrócony zapisany odczyt (bez ponownego otwierania pliku):\n"
EXACT={5:0,10:7,12:6}
