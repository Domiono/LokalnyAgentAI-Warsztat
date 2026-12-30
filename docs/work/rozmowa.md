# Rozmowa i pamięć Boba 0.59

Zmiany z gałęzi `work-bob/rozmowa` są przeznaczone do wspólnego drzewa Androida i Windows. Główne punkty wejścia w `MainActivity.java` i `chat_agent.py` łączy koordynator. Próby pełnego czatu wymagają tych punktów wejścia.

## Co działa lokalnie

| Zakres | Przykład działania | Zabezpieczenie |
|---|---|---|
| Przeliczanie i daty | „Przelicz 180 litrów na godzinę na litry na minutę. Podaj tylko liczbę.” daje `3`. „A 240?” daje `4`. „A z jednostką?” powtarza pełny wynik. | Bob zachowuje ostatni prawidłowy wynik narzędzia. Niezgodne wielkości zgłasza użytkownikowi. Nie zgaduje jednostek na podstawie przypadkowych liczb z rozmowy. |
| Dopytywanie przy przeliczeniach | „Przelicz 180 litrów na godzinę. Podaj tylko liczbę.” wymaga wskazania celu. Odpowiedź „Na litry na minutę” kończy rachunek wynikiem `3`. „Nie rozumiem” podczas dopytania pokazuje przykład. | Wyrażenia „litry na godzinę” i „metry na sekundę” pozostają jedną jednostką. Niepasująca jednostka nie zastępuje poprawnych danych. Do kolejnej tury przechodzą tylko sprawdzone argumenty i wybór formatu. |
| Wyjaśnienie obliczeń | Po odpowiedzi „3” na pytanie o 180 l/h prośba „Jak to policzyłeś?” pokazuje przelicznik 60 l/h = 1 l/min i działanie 180 ÷ 60 = 3 l/min. Dla dat Bob wyjaśnia przesunięcie, różnicę dni lub dzień tygodnia. | Bob korzysta z ostatnich sprawdzonych parametrów lokalnego kalkulatora. Nie pobiera liczb z tekstu czatu. Po wyjaśnieniu można dalej zmieniać wartość lub docelową jednostkę. |
| Data względem zegara urządzenia | „Jaka będzie data za pięć dni?” podaje wynik, dzień tygodnia i datę na urządzeniu. „A jutro?” odnosi się do bieżącego dnia. „A dzień później?” przesuwa ostatni wynik. | Bob korzysta z daty kalendarzowej ustawionej na urządzeniu. Wyjaśnienie po północy zachowuje datę użytą w pierwotnym rachunku. |
| Doprecyzowanie roku | Przy „Ile dni do 29 lutego?” Bob prosi o rok. Po podaniu samego roku sprawdza poprawność daty i podaje różnicę. | Po „A do 20 maja?” zachowuje poprzednią datę jako początek obliczeń. Dwie cyfry roku wywołują prośbę o pełny zapis. Tylko odpowiedź na doprecyzowanie może być samym rokiem. Nie istnieje domyślna reguła wyboru roku. |
| Sprawdzone rozwiązania | „Pokaż sprawdzone rozwiązania dla PBR” wskazuje pochodzenie lokalnego wyniku. „Odrzuć rozwiązanie 1” usuwa wskazówkę z kolejnych podpowiedzi. „Pokaż odrzucone rozwiązania” i „Przywróć rozwiązanie 1” przywracają ją po potwierdzeniu numeru. | Ręczne notatki i wyniki bez potwierdzenia nie trafiają do zestawienia sprawdzonych rozwiązań. Odrzucenie nie kasuje dowodu. Nie zachodzi trening wag modelu. |
| Zakres potwierdzenia | Po wyświetleniu sprawdzonych lub odrzuconych rozwiązań użytkownik może zapytać „Skąd wiesz, że to działa?” lub „Pokaż potwierdzenie rozwiązania 2”. Bob wyjaśnia, co sprawdziło źródło, i podaje liczbę rozpoznanych wykonań w ostatnich 50 wpisach. | Powtarzające się identyfikatory z tego samego źródła liczą się raz. Bob nie pokazuje nazw repozytoriów, identyfikatorów ani prywatnych pól raportów. Przy kilku wpisach prosi o numer. Nie uruchamia testu ponownie. |
| Trwałość odrzuceń | „Pokaż odrzucone rozwiązania dla drewna” ułatwia przywrócenie właściwego wniosku. Przy 50 zapisanych odrzuceniach Bob zgłasza zapełnienie listy. | Żadna dawna decyzja nie znika automatycznie. Pełna lista pokazuje liczbę odrzuceń bez dostępnego opisu. Tylko bezpośrednio po tej liście polecenie „Przywróć starsze odrzucone rozwiązania” usuwa odpowiadające im blokady. Zmiana zestawu wymaga ponownego wyświetlenia listy. |
| Dane użytkownika | „Jak mam na imię?” korzysta z osobistej notatki. „Jak masz na imię?” pyta o asystenta. Przy dwóch różnych zapisanych imionach Bob prosi o wskazanie właściwego wpisu. | Korekta i usunięcie skutecznie zmienionego wpisu wyznaczają początek kontekstu dla modelu. Wcześniejsze wiadomości pozostają widoczne na ekranie. |
| Pytania o osobiste fakty | Po „Zapamiętaj, że piję kawę bez cukru” odpowiedź na „Jaką piję kawę?” brzmi „Pijesz kawę bez cukru.” Krótkie pytania mogą dotyczyć też imienia, koloru i ulubionej rzeczy. | Bob używa wyłącznie jawnych wpisów w pamięci. Przy braku jednoznacznego wpisu, sprzeczności albo błędzie odczytu informuje o tym bez uruchamiania modelu. Pozostałe pytania zachowują zwykłą obsługę czatu. |
| Ochrona zapisanych notatek | Odczyt i zmiana tematu nie przepisują wartości pamięci na dysku. Przy uszkodzonej liście Bob zgłasza problem. | Błędne dane nie stają się kontekstem modelu. Jawne „Usuń zapamiętane informacje” pozwala wyczyścić uszkodzony zapis. Poprawna lista może zawierać do 20 wpisów po 300 znaków. |
| Zmiana tematu | „Zacznijmy od nowa” odcina starsze wiadomości, przy zachowaniu osobistych notatek. Pomyłki kolejności liter w prostych pytaniach, np. „Jak się nazyawm?”, mają ograniczoną korektę. | Bob wymaga dokładnego polecenia przy zapisie i usuwaniu. „Zmieńmy temat, co to jest fotosynteza?” nadal trafia do obsługi nowego pytania. |
| Odczyt projektu | Po „Pokaż wiersze 1–2 w pliku mathdemo.py” można zapytać „Co robi ten fragment?”, „Jakiego narzędzia użyłeś?”, „A kolejne 3 wiersze?” i „Który to plik?”. | Bob sprawdza projekt i zgodność wersji pliku przed dalszym odczytem. Nie uruchamia kodu ani go nie zapisuje. Lokalnie rozpoznaje proste definicje i wyrażenia zwracane w plikach Python i GDScript. |
| Pisanie | „Napisz opis lasu w pięciu słowach” i „Napisz jedno krótkie zdanie o lesie” trafiają do tekstu twórczego. Kolejne „Jeszcze krócej” wymaga poprzedniej odpowiedzi tego typu. | „Napisz funkcję zwracającą tekst” i „Napisz do pliku” nie uruchamiają tego trybu. |

## Długość krótkiego tekstu

Bob sprawdza jawne wymagania, np. „w pięciu słowach” i „do 5 słów”. Liczy wyrazy bez samotnych znaków interpunkcyjnych. Wyrazy z łącznikiem, apostrofem, liczby dziesiętne, godziny i ułamki zapisane cyframi liczy pojedynczo. Polecenia z przedziałami, niejednoznacznymi liczbami lub cytowaną instrukcją nie wymuszają długości. Jeśli krótka odpowiedź nie spełnia warunku, Bob prosi o najwyżej jedną korektę. W razie niepowodzenia pokazuje pełny tekst z informacją o wyniku albo zgłasza brak poprawnej wersji.

Prośby „A teraz w trzech słowach” i „Jeszcze krócej. Do 3 słów” mogą przejąć temat z trzech ostatnich par wpisów. Dotyczy to kolejnych korekt krótkiego, samodzielnego opisu. Zmiana tematu i niepowiązane pytanie kończą tę możliwość. Zmienione polecenie trafia tylko do modelu. Historia wyświetla to, co użytkownik faktycznie wpisał.

Gdy użytkownik prosi o jedno zdanie, Bob rozpoznaje proste wyliczenie pojedynczych słów i próbuje je poprawić. Sama lista słów pozostaje dopuszczalna w luźnym opisie. Testy rozruchu raportują, czy syntetyczna odpowiedź była wyliczeniem i czy powtarzała się w kolejnym cyklu. Nie zapisują treści próbek.

W zarządzanym profilu Bielika 1,5B druga próba krótkiego, samodzielnego opisu może użyć gramatyki tekstowej GBNF. Reguła ogranicza liczbę wyrazów od 3 do 12. Powstaje wyłącznie ze stałych elementów i zatwierdzonej liczby. Nie ma narzędzi wykonawczych. Bob odrzuca m.in. odpowiedzi z pętlą liter, urwanym spójnikiem, technicznym komentarzem i powtórzeniami. Kontrola długości nie rozstrzyga, czy tekst jest na temat i ma poprawny styl.

Anulowanie ma pierwszeństwo przed pokazaniem szkicu. Próby na JVM objęły zatrzymanie przed pierwszym wywołaniem, w trakcie generowania i przy korekcie. Sprawdzono zarówno przerwanie wątku, jak i przerwanie połączone z błędem odczytu. W Pythonie kontrolowany wyjątek anulowania przeszedł przez obie próby. To testy modułów. Obsługę przycisku i zamykanie procesu weryfikuje zestaw integracyjny.

### Próby z rzeczywistym Bielikiem

Lokalne testy eksperymentalne działały w Linuksie na istniejących wagach Bielika 1,5B Q8 i serwerze llama.cpp b13368, z dwoma wątkami, oknem 2048 tokenów i partią 64. Były to próby na syntetycznych poleceniach. Szybkość współdzielonego procesora nie jest miarą szybkości telefonu.

| Badanie | Zaobserwowany wynik |
|---|---|
| 16 prób dla każdego z czterech wariantów pierwszej instrukcji, z tymi samymi ziarnami dla porównywanych wariantów | Dokładnie 5 słów uzyskały odpowiednio 5, 6, 2 i 5 odpowiedzi. Samo przestawienie instrukcji nie rozwiązało problemu. |
| Dziesięć błędnych szkiców i trzy sposoby poproszenia o poprawkę | Zwykła prośba dała jeden pozorny sukces po doliczeniu komentarza o dodanych słowach. Numerowanie dało 8 zgodnych długości, ale często z powtórzeniami i złą składnią. Trzy warianty w jednym wywołaniu nie dały użytecznej przewagi. Numerowanie i trzy warianty odrzucono. |
| Oddzielna próba parametrów GBNF z 12 krótkimi opisami na wariant | Temperatura 0,0 przeszła wstępne kontrole w 11 z 12 prób. Dla 0,2 i 0,4 było to po 10 z 12. Wybrano 0,0 wyłącznie dla korekty z gramatyką. |
| Pierwsza próba pełnej ścieżki `State.chat.send` przed obniżeniem temperatury | 10 z 12 odpowiedzi spełniło warunek liczbowy. Dwie sztuczne poprawki zostały odrzucone. Jedno skrócenie zmieniło temat mimo właściwej liczby wyrazów. |
| Trzy cykle z lokalną kopią testu rozruchu, poprzednia rozmowa do 6602 tokenów | Trzy razy ten sam zestaw pięciu rzeczowników. Brak znaczników. Drugie polecenie wymagało zdania. Wprowadzono osobną kontrolę wyliczeń. |
| Porównanie sześciu tematów, czterech długości i zapisu liczebników cyframi lub słownie | We wszystkich 48 próbach gramatyka wymusiła długość. Dodatkowe kontrole przeszło 17 z 24 odpowiedzi w każdej grupie. Część odpowiedzi zawierała nieprzydatne wyliczenia lub powtórzenia. Eksperyment z zakazem przecinków wywołał sztuczne wyrazy i pętle, więc ten wariant odrzucono. |
| Powtórzenie trzech rozruchów z długą poprzednią rozmową po zmianach | Trzy odpowiedzi po pięć słów. Opisy z pierwszej i trzeciej próby miały tę samą treść po deterministycznej poprawce. Odpowiedź na środkowe polecenie była inna. Każda zawierała odniesienie do drzew. |
| Powtórzenie 12 prób pełnego czatu po zmianach | 12 odpowiedzi miało zadaną długość. Siedem wymagało jednej korekty. Po prośbie o skrócenie model nadal potrafił odpowiedzieć ogólnikowo. Zgodność długości nie oznacza potwierdzonej jakości językowej. |

W testach innych instrukcji modelu pojawiły się fragmenty takie jak „óó” i „ócie”. Weryfikacja przed uproszczeniem polskich znaków wykryła 15 takich odpowiedzi w 126 próbach z odrzuconych wariantów. Nie odrzuciła dodatkowo żadnej z 65 wstępnie przyjętych odpowiedzi z poprzednich 84 prób. Działa tylko w krótkiej korekcie z gramatyką. Nie jest pełnym słownikiem i nie wykrywa wszystkich błędów językowych.

### Zapamiętane informacje w pełnym czacie

W 20 turach na syntetycznych wpisach przez `State.chat.send` Bielik przed zmianą wygenerował 10 odpowiedzi. Przy pytaniu o kolor samochodu odpowiedział w pierwszej osobie. Przy pytaniu o kawę nie odnalazł wpisu. Wersja pośrednia z bezpośrednim odczytem uruchomiła model cztery razy. Wersja końcowa uruchomiła go raz dla pytania o kolor nazwanego projektu. Wszystkie dziewięć pytań osobistych z tej grupy obsłużył lokalny odczyt, także po korekcie i zapomnieniu. W tej próbie trwały po 19–111 ms wobec 5–68 s z generowaniem. Pomiary w Linuksie obejmują obsługę czatu z działającym procesem modelu i nie przewidują opóźnienia na telefonie.

## Zapisane próby modułów

| Próba | Wynik lokalny |
|---|---|
| `python qa-work/check_dialogue059.py` | 15 484 przypadki w Pythonie i JVM. Zgodne wartości, objaśnienia i kontekst dat oraz jednostek po poprawce rozróżnienia wata i przyimka „w”. Dla każdej badanej pary porównano też wyniki po uzupełnieniu brakujących argumentów. Ustalony zegar w próbach objął m.in. lata 1900, 2000, 2100, granice roku, 29 lutego, dni zmiany czasu oraz daty spoza przedziału 1–9999. |
| `python qa-work/check_conversation059.py --jar <ścieżka-do-org.json>` | 9078 przypadków zgodnych w obu implementacjach. Zawierają polskie znaki, rozdzielone znaki diakrytyczne, odstępy, odmowy, literówki, przesuwne okna historii, długości i polecenia skrócenia tekstu. Dla 24 pytań osobistych w 48 wariantach pisowni porównano odpowiedź z właściwym wpisem i odmowę przy jego braku. Pierwsze porównanie rozszerzonego zestawu wykryło 140 rozbieżności lub złych interpretacji. Naprawiono rozpoznawanie kropki w poleceniu skrócenia, ułamków i twardych spacji. |
| `python qa-work/desktop_resume059.py` | Playwright z Chromium w Linuksie potwierdził 67 najnowszych odpowiedzi w 16 kolejnych uruchomieniach procesu. Kontrole SQLite potwierdziły limit 40 wiadomości, zachowane notatki po wyczyszczeniu rozmowy i ich usunięcie po wyraźnym poleceniu. Uszkodzona próbka SQLite pozostała niezmieniona po pytaniu, próbie dopisania i restarcie. Jawne wyczyszczenie usunęło ją dopiero w następnym procesie. Dopytanie o jednostkę docelową zachowało znaczenie po zamknięciu i ponownym uruchomieniu aplikacji. |
| Polecenia w oknie rozmowy | Chromium w Linuksie potwierdził 35 z 35 odpowiedzi z zestawu kontekst. Próby objęły odczyt 6 wierszy pliku, wskazanie użytego narzędzia, wyjaśnienie przeliczenia, korektę niepasującej jednostki, różnicę dat w roku przestępnym, zegar urządzenia, podanie brakującego roku, weryfikację źródła wyniku dla tekstury drewna oraz zmianę i zapomnienie koloru roweru. |
| Pełna lista odrzuceń | Próby Python i JVM potwierdziły 50 kolejnych odrzuceń bez automatycznej utraty starszych decyzji. Przy zmianie zestawu odrzuceń o tej samej liczebności Bob zablokował nieaktualne polecenie. |
| Pliki o tej samej nazwie w dwóch projektach | Po ponownym otwarciu kontynuacja przeszła w pierwszym projekcie. Po zmianie projektu i zmianie treści tego samego pliku Bob zażądał ponownego wskazania pliku. |

Próby działają na syntetycznych notatkach, osobnych bazach i plikach testowych. Lokalny test JVM używa implementacji `org.json` z Androida. Wyniki Windows oraz emulatora Androida należy odczytać z testów wspólnego drzewa. Praca na osobistym urządzeniu użytkownika nie była częścią tych prób.

## Odtworzenie po integracji

1. W `bob-python` uruchomić `python -B -m unittest discover -s tests`. Test porównujący identyfikatory Androida wymaga źródeł w `bob-python/android`.
2. W katalogu głównym uruchomić `python qa-work/desktop_ui.py rozmowa kontekst`, a następnie `python qa-work/desktop_resume059.py`. Oba polecenia wymagają Playwright i Chromium.
3. Na jednorazowym emulatorze z kodem testowym uruchomić `python3 qa-work/android_ui.py kontekst` i następnie `python3 qa-work/android_resume059.py --with-project`. Druga próba korzysta z już nadanego dostępu do testowego katalogu BobQA.
4. W środowisku testowym przygotowanym przez workflow Androida można wykonać `python3 qa-work/check_conversation059.py --android`. Używa tej samej listy pytań co próba z JVM.
