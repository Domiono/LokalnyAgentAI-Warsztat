# Programowanie, pamięć i integracja

## Co można sprawdzić w rozmowie

Wszystkie przykłady dotyczą wydzielonego projektu testowego. Zapis zmiany wymaga zatwierdzenia podglądu. Analizator arytmetyczny obsługuje jedną funkcję z jednym prostym wyrażeniem `return`, jednym lub dwoma argumentami liczbowymi w Pythonie albo ze wskazanymi typami w GDScript. Nie wykonuje obcego kodu.

| Przykładowe polecenie | Wynik |
| --- | --- |
| Znajdź konflikty Git w projekcie | Wykrywa pełne i uszkodzone znaczniki, także z wariantem bazowym diff3. |
| Porównaj strony konfliktu Git w Game.json | Sprawdza każdą stronę, w tym zduplikowane klucze i wartości liczbowe. |
| Rozwiąż konflikt Git w Game.json wybierz dolną | Przygotowuje podgląd wyłącznie poprawnego, jednoznacznego wariantu. Nie zmienia indeksu Git. |
| Przetestuj funkcję w pliku math.py dla 8 i 2 wynik 5 oraz 4 i 6 wynik 5 | Pokazuje wynik wyrażenia, oczekiwany wynik i liczbę zgodnych przykładów. |
| Popraw średnią z dwóch liczb w pliku math.py | Dołącza testy rzeczywistego wyrażenia przed i po zmianie. Podobnie działają poprawki rabatu, stanu magazynowego i przezroczystości. |
| Przetestuj poprawkę dla 8 i 2 wynik 5 | Sprawdza treść oczekującej propozycji po kontroli aktualności pliku. |
| Odtwórz błąd z raportu blad.txt | Łączy pełny raport dzielenia przez zero z funkcją i wierszem w wybranym projekcie. Sprawdza dzielenie przez zero i przykład kontrolny. |
| Napraw dzielenie przez zero z logu blad.txt, zwróć -1 | Proponuje wynik wskazany przez użytkownika. Sprawdza trzy przypadki z zerowym dzielnikiem i pięć wyników kontrolnych. |
| Zapamiętaj testy funkcji w math.py dla 8 i 2 wynik 5 oraz 4 i 6 wynik 5 | Zachowuje jawnie wskazane dane liczbowe i odróżnia przypadki zaliczone od niepotwierdzonych. |
| Powtórz testy poprawki | Testuje bieżący szkic bez zapisywania wyniku jako potwierdzonego dla pliku. |
| Powtórz testy w math.py | Porównuje wyniki z wcześniejszymi po ponownym odczycie pliku. Informuje o powrocie błędu także po cofnięciu zmiany. |
| Pokaż zapisane testy dla math.py | Pokazuje oczekiwane wyniki oraz informację, czy już się potwierdziły. |
| Usuń testy w math.py | Usuwa tylko zapisane przypadki dla tego pliku i projektu. |
| Mam 5 GB RAM, co się zmieści? | Wylicza scenariusz, rozróżnia GB i GiB oraz modele 4B do rozmowy i pisania kodu. |
| Porównaj modele | Pokazuje szacunki przy aktualnie dostępnej pamięci i stanie uruchomienia. |
| Zwolnij model z RAM | Zatrzymuje własny silnik przy zachowaniu pliku wag i lokalnych narzędzi. |

### Granice i zachowanie danych

Zestaw testowy zapisuje w prywatnej bazie skrót projektu i pliku, skrót sygnatury funkcji, argumenty, oczekiwane wyniki oraz informację, które przypadki przeszły na zapisanej wersji pliku. Nie przechowuje kodu. W historii rozmowy nadal jest widoczne polecenie użytkownika. Zmiana nazwy lub typów funkcji zatrzymuje automatyczne porównanie. Maksymalnie 12 przykładów na plik i 24 pliki, bez samoczynnego usuwania najstarszych wpisów. Jest to lokalna pamięć przypadków testowych. Wagi modelu pozostają niezmienione.

Raport musi wskazywać aktualny wiersz i funkcję. W Pythonie analizator oczekuje ostatniej ramki ze źródłem. Dla Godota analizuje całkowitoliczbowe dzielenie w skrypcie `extends RefCounted`. Raport z kilkoma wyjątkami, niejednoznacznym adresem, niekompletnym spisem projektu lub niepasującym kodem nie wystarczy do przygotowania zmiany. Funkcja nie odtwarza całej awarii aplikacji.

### Odporność i ekran rozmowy

1. Oba interfejsy od razu pokazują maksymalnie cztery obrazy. Starsze podglądy można otworzyć na żądanie. Limit pamięci podręcznej podglądów wynosi 8 MiB. To część używanej pamięci, a nie pułap całego procesu.
2. Android ogranicza rozmiar dekodowanego podglądu i zwalnia pamięć po ostrzeżeniu systemu. Na Windows odczyt historii grupuje dane multimedialne i odniesienia do wiadomości.
3. Dłuższy opis i podpis nad podglądem pozostają na początku odpowiedzi. Interfejs zachowuje dostęp do akcji oczekującej na decyzję.
4. Własny serwer językowy mierzy dłuższe zapytania przy użyciu szablonu i tokenizatora lokalnego modelu. Bob zachowuje najnowsze polecenie, odrzuca pełne starsze wymiany, zostawia miejsce na odpowiedź i zgłasza zbyt długi tekst. Nie uznaje odpowiedzi przerwanej limitem za gotową.
5. Ograniczony zapis na podstawie gramatyki dotyczy tylko dodatkowej próby poprawy długości krótkiego tekstu w profilu Bielik 1,5B. Program sam tworzy regułę. Temperatura 0, do 84 tokenów. Trafność tematu trzeba oceniać osobno.

### Jak odtworzyć próby

- `python -m unittest discover -s tests -v` w katalogu `bob-python` uruchamia testy jednostkowe i integracyjne. Zmienna `BOB_QA_BLENDER` wskazuje sprawdzony plik wykonywalny Blendera przy próbach renderowania.
- `python qa-work/division_oracle059.py --godot <godot>` w katalogu głównym odtwarza wyjątki na stałych próbkach i porównuje po 703 wyniki z natywnymi środowiskami. Przed uruchomieniem porównuje poprawiony kod bajt po bajcie ze znaną próbką.
- `python qa-work/expression_oracle.py --godot <godot> --out <nowy_plik.tsv>` generuje niezależne wyniki z CPythona i Godota. Klasa `ProbeExpression059` odtwarza je w implementacji Java.
- `python qa-work/example_restart059.py` i `python qa-work/desktop_soak059.py` wymagają testowego Chromium z Playwright. Sprawdzają oddzielne projekty na jednej bazie i długą sesję po ponownym uruchomieniu.
- Scenariusze Androida są przeznaczone tylko do jednorazowego emulatora z katalogiem syntetycznych próbek. Automatyzacja odczytuje widoczny wynik oraz ostatnią parę wiadomości i kontroluje zapisane bajty. Nie uruchamiaj na urządzeniu z prywatną historią.

Kod serii `work-bob/proby-modeli` służy wyłącznie do odrębnych pomiarów. Nie należy dołączać go do wydania. Modele nie otrzymują prawa do samodzielnego wykonywania poleceń w ramach porównania.

### Dopasowanie wzoru na podstawie przykładów

1. W pliku `cost.py` z testów znajduje się `return x + y + 7`. Napisz „Zapamiętaj testy w cost.py dla 2 i 3 wynik 13 oraz 4 i 5 wynik 27 oraz 0 i 4 wynik 7”.
2. Napisz „Dopasuj wzór w cost.py do zapisanych testów”. Bob rozważy zmianę jednego działania lub pary nawiasów i zaproponuje `x * y + 7`, gdy to jedyny wariant spełniający zapisane przykłady.
3. Napisz „Powtórz testy poprawki”. Przejrzyj różnice. Dopiero po akceptacji Bob ponownie sprawdzi projekt, aktualność kodu i zgodność z bieżącymi przykładami.
4. Dla kilku możliwych rozwiązań, zbyt małej liczby różnych przypadków, zmienionej sygnatury albo niepoprawnego zapisu pamięci Bob nie przygotowuje zmiany. Ograniczony zbiór testów nie gwarantuje prawidłowych wyników dla pozostałych danych.

Próba `qa-work/repair_oracle059.py` używa 16 stałych funkcji i czterech znanych przykładów na funkcję. W osobnej puli porównuje 21 840 wyników spoza tych przykładów z CPythonem i Godotem. Java odczytuje te same dane w `ProbeRepair059`. Automatyzacja w oknie rozmowy sprawdza także zapis i cofanie obu typów plików z odmiennymi końcami wierszy.

### Pisanie wiadomości i zatrzymanie modelu

Zachowujemy kolejną wiadomość wpisywaną w trakcie odpowiedzi i pozwalamy na wysłanie skrótem Ctrl+Enter. Enter wstawia nowy wiersz. Limit uwzględnia znaki spoza podstawowej płaszczyzny Unicode. Na niskim ekranie Androida przycisk „⋯” otwiera ustawienia projektu i modelu.

Przycisk „Przerwij odpowiedź” działa w trakcie pisania przez silnik tekstowy uruchomiony przez Boba. Zatrzymuje konkretny proces, zachowuje pytanie i status przerwania w historii, pomija tę parę w kolejnej rozmowie z modelem i pozwala użyć narzędzi lokalnych bez ponownego ładowania wag. Osobny przycisk dotyczy pobierania stron. Zatrzymywanie nie obejmuje zadań zewnętrznych. Okno Windows można otworzyć ponownie z adresu uruchomienia. Zwykłe odświeżenie karty po usunięciu jednorazowego fragmentu adresu nie przywraca dostępu.

### Wyjaśnienie wyjątku w bieżącym kodzie

Polecenie „Wyjaśnij błąd z logu blad.txt” działa lokalnie. Sprawdza pojedynczy raport Pythona, ostatnią ramkę, dostępność wskazanego pliku i zgodność tekstu wiersza. Obsługuje wyjątki ze słownika w DocsLookup059. Gdy w projekcie jest kilka możliwych plików lub kod się zmienił, odpowiedź pozostaje wstrzymana.

„Sprawdź ten wyjątek w dokumentacji” odtwarza lokalne odwołanie, także po restarcie, sprawdza aktualny projekt i skróty obu plików. Następnie odczytuje publiczną stronę Pythona o wyjątkach. Do przeglądarki trafia stały adres dokumentacji. Do wyboru opisu służy wyłącznie nazwa ze słownika. Można też napisać „Znajdź w dokumentacji rozwiązanie błędu z logu blad.txt”. Bob nie uruchamia plików z projektu ani nie wysyła ich do wyszukiwarki.

Scenariusz trace_docs zawiera syntetyczny znacznik w kodzie i logu. Automatyzacja kontroluje brak znacznika w interfejsie, nienaruszone pliki i powtórny odczyt zachowanego źródła. Testy jednostkowe dodatkowo kontrolują dokładny URL i brak sieci po odmowie lub w trybie lokalnym.

### Ustawienia Godota i ograniczenia fizyki

„Sprawdź wydajność projektu Godot” odczytuje bez uruchamiania projektu plik project.godot w formacie 5. Obsługiwane są jawne deklaracje limitu FPS, kroków fizyki na sekundę, maksymalnej liczby kroków na klatkę i rozmiaru widoku. Każda liczba pochodzi z podanego wiersza pliku. Warianty mobile, android, desktop i windows są oddzielone od wartości bazowej. Aktywny wariant w grze może zależeć od warunków uruchomienia. Parser rezygnuje z wyniku między innymi przy powtórzonym kluczu albo niejednoznacznych liczbach.

Po odczycie można zapytać „A rozdzielczość?” lub „A przy 30 FPS?”. Bob porównuje zaokrąglony w górę iloraz kroków fizyki i FPS z limitem kroków na klatkę, przy równym czasie klatek i normalnym tempie gry. Gdy brakuje wartości lub są warianty fizyki, nie podaje pojedynczego wyniku. Nie wyznacza faktycznej szybkości renderowania. Zmiana projektu lub treści pliku wstrzymuje kontynuację. W czacie ani w odwołaniu nie zapisuje się pełna treść konfiguracji. W teście 24 wygenerowanych projektów porównano 168 deklaracji z natywnym odczytem Godota 4.8.

### Diagnostyka silnika

Aplikacje czytają najwyżej ostatnie 16 KiB dziennika przy awarii startu procesu. Wyświetlają gotową sugestię dotyczącą pamięci, formatu GGUF, zajętego portu lub ogólnej zgodności. Surowe komunikaty procesu nie trafiają z tego miejsca do rozmowy. Android dodatkowo usuwa odwołanie do lokalnego klucza przy zatrzymaniu, sprawdza zamknięcie aktywności zarówno przed, jak i po utworzeniu procesu. Próba cyklu na obu platformach mierzy szczyt pamięci procesu serwera do chwili odpowiedzi. Wynik nie obejmuje pozostałych procesów, pamięci systemu ani całej sesji telefonu.

### Powtarzanie testów w całym projekcie

„Powtórz wszystkie zapisane testy projektu” odnajduje w bieżącym projekcie funkcje z zapisanymi przykładami, podaje wyniki dla plików i sumę przypadków. Komenda dotyczy lokalnej pamięci przykładów liczbowych. Nie uruchamia skryptów testowych znalezionych w katalogu. Zaliczenia prób bieżących plików można zapamiętać dopiero wtedy, gdy zgadzają się odczytane wersje. Pamięć jest rozdzielona według projektu i ścieżki. Aktywna propozycja nie zastępuje źródła. Po przywróceniu starszej wersji raport pokazuje, które potwierdzone wcześniej wyniki zostały utracone.

### Kiedy więcej niż jedna poprawka pasuje do przykładów

W próbnym pliku price.py wyrażenie początkowe to `x + x + y`. Przypadki (1, 0) → 1, (1, 1) → 2 oraz (3, 3) → 12 mają kilka zgodnych rozwiązań. Bob wybiera z małego zbioru wejść parę, która pozwala je rozróżnić. Zadaje pytanie „Jaki powinien być wynik dla 2 i 3?”. Po poleceniu „Zapisz wynik 7 i dopasuj wzór” ponownie sprawdza projekt, plik, zestaw testów i treść pytania. Zapisuje podany przykład i przygotowuje podgląd wzoru `x * x + y`. Zmiana pliku wymaga odrębnego potwierdzenia. Jeżeli nie ma wystarczających danych, Bob pozostawia sprawę otwartą.

### Porównywanie skutków poprawki i sprostowanie wyniku

Polecenie „Powtórz testy poprawki” zestawia każdą próbę z bieżącym plikiem. W próbie korekta obie wersje zaliczają 2 z 3 przykładów. Raport wskazuje jedną naprawioną i jedną zepsutą próbę, z numerem nowego błędu. Polecenie nie zmienia historii zaliczeń.

Aby poprawić błędny oczekiwany wynik bez usuwania innych przykładów, można napisać „Popraw wynik testu w math.py dla 8 i 2 z 9 na 5”. Bob wymaga zgodności sygnatury, argumentów i starej wartości. Usuwa oznaczenie poprzedniego zaliczenia wyłącznie dla tej pary i ponownie testuje wynik na dysku. Nie oznacza go jako potwierdzonego jedynie na podstawie podglądu. Testy obejmują zmianę jednego z 12 przykładów, brak zgody przy zmianie źródła lub bazy i odtworzenie po restarcie.

### Ponowne użycie pytania i powrót do sesji

W panelu „Co możesz teraz zrobić?” wybierz „Edytuj kopię ostatniej wiadomości”. Wstawi się kopia ostatniej wiadomości użytkownika z zakończonej wymiany. Pole musi być puste. Wysłanie wymaga następnego działania. Opcja pomija reset rozmowy i treści rozpoznane przez istniejący filtr danych poufnych. Filtr ma ograniczony słownik.

Na Windows po odświeżeniu lub po wejściu przez nieaktualny link widać instrukcję powrotu do lokalnej sesji. Zamiast zapisywać dane dostępowe w pamięci przeglądarki, Bob usuwa fragment adresu po otwarciu strony. Próba w Chromium sprawdza zachowanie dobrej karty oraz dwie osobne karty bez działającej sesji.
