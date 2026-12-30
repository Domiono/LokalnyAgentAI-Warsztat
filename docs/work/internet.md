# Bob 0.59 • Internet, odczyt dokumentacji i źródła

Zmiany z gałęzi **work-bob/internet** służą do integracji z pracą Pracusia. Numer wersji i pakiet aplikacji pozostają bez zmian. Kod nie zmienia wyboru wyników wyszukiwania, metadanych języków GitHub, pomiaru GLB, wyszukiwania obrazów Commons ani konwersji audio.

## Zmiany do połączenia

| Commit roboczy | Efekt w rozmowie | Dowód i ograniczenie |
|---|---|---|
| d1bc8ad | Ostrzeżenie o identycznym cytacie lub innej wartości z oznaczeniem [S#] | Porównanie pojedynczej liczby przy identycznym otoczeniu i jednostce. Pomija zakresy i drugą liczbę. |
| 425518e | Wysłanie strony bez tytułu nie gubi pierwszego akapitu | Przed naprawą błąd w JVM i 6 nieudanych prób w Pythonie. Pomijane są m.in. skrypty, ukryte akapity i ukryte linki. Czytnik nie uruchamia skryptów ani silnika CSS. |
| 9a46850 | Powtarzalny test okna rozmowy | Trzy polecenia z qa-work/internet.json. Dwie pary adresów testowych, podgląd, linki [S#], powrót do zapisanego odczytu. |
| 6c0b0de | Podpowiedź do 15 wyjątków Pythona i odczyt definicji z podręcznika dla określonej wersji | Stały adres dokumentacji. Wysyłka tekstu błędu i ścieżek z urządzenia nie jest potrzebna. Brak definicji pozostawia oznaczoną lokalną podpowiedź. |
| 00dc14c | Podgląd pokazuje numer próby, źródło użyte w odpowiedzi lub przyczynę pominięcia | Uwzględnia adres docelowy po przekierowaniu. Zachowuje różne ścieżki na tej samej stronie. |
| a0f33c4 | Podgląd pokazuje stopień dopasowania wyrazów | Dawniej 19 z 20 mylących przykładów trafiało do odpowiedzi. Po zmianie 0 z 20. Zachowano wszystkie 16 trafnych przykładów. Wynik dopasowania nie mierzy prawdziwości. |
| b17d4db | Ostrożniejsza odpowiedź na pytanie o przeniesienie tekstur z Blender do Godot | Potrzebne są trzy zdania z dwóch dokumentacji. Pytanie, przeczenie, konflikt, obca domena i brak części argumentacji blokują rekomendację. Zachowane zdania można odszukać lokalnie. |

## Kontrola cytatu i wiarygodności

Po porównaniu stron wpisz **Czy te źródła są niezależne?**. Bob zestawi nazwy domen, czas odczytu i wykryte powtórzenia lub różnice ilościowe. Różne domeny mogą należeć do jednego wydawcy. Czas odczytu na urządzeniu nie określa daty publikacji.

Polecenie **Sprawdź cytat S2: Program wymaga co najmniej 4 GB** szuka dosłownego tekstu w zapisanych fragmentach stanowiących podstawę odpowiedzi. Porównanie pomija różnice w odstępach i technicznym zapisie Unicode. Zachowuje wielkość liter, polskie znaki i interpunkcję. Jeżeli cytat pasuje tylko do innego odczytu, odpowiedź wskaże jego numer. Brak zgodności w dostępnym fragmencie nie rozstrzyga o całej stronie.

- Do kontroli nadają się wyłącznie akapity z oznaczeniem **citation_indexes**. Dotychczasowe zapisy bez tych oznaczeń można przeglądać, lecz nie służą do potwierdzania cytatów. Oznaczenia przetrwają lokalne podsumowanie i wznowienie do 9 źródeł.
- Wklejona treść zostaje pominięta w historii czatu. Nie przekazujemy jej modelowi ani do wyszukiwarki. Numer źródła i oryginalny odczyt pozostają dostępne. Wymagane są powiązane dane źródeł, poprawne adresy publiczne i zgodna numeracja.

## Przerwanie odczytu

Przycisk **Przerwij odczyt** jest dostępny podczas wyszukiwania połączonego z czytaniem stron, porównania adresów i odczytu dokumentacji Pythona. Zatrzymanie działa przy następnym sprawdzeniu stanu zadania. Bieżące oczekiwanie sieciowe może dobiec do limitu czasu. Samo **Wstrzymaj podgląd** nadal pozwala zatrzymać wyłącznie przewijanie widoku.

Anulowanie usuwa podgląd niedokończonej operacji. W historii pozostaje informacja o przerwaniu. Polecenie **Wróć do ostatniego wyszukiwania** odtwarza poprzedni kompletny zestaw ze wskazaniem, że korzysta z zapisu. Ponowienie przerwanego pytania rozpoczyna nowy odczyt.

## Zrealizowane testy lokalne

Stan po dodaniu przerwania odczytu. Testy w środowisku Linux obejmowały kod wersji Windows i kod Androida. Wyniki na docelowych systemach należy rozliczyć oddzielnie z logów integracji.

- Python uruchomiony poleceniem **python3 -m unittest discover -s tests** z bob-python. Przeszło 388 testów z 389, jeden pominięty.
- Kompilacja źródeł z Android SDK, jsoup 1.24.1 i poziomem języka Java 8. Na JVM przeszło 15 klas. TestResearchStop059, TestResearchAudit059, TestFormatSupport059, TestResearchMatch059, TestResearchTrace059, TestDocsLookup059, TestResearchRead059, TestBrowserPolicy, TestFormatExtraction, TestGroundedSource, TestResearchChecks059, TestOfficialDocs, TestResearchPolicy, TestResearchPreviewTrace oraz TestNaturalResearch053.
- Chromium z Playwright uruchomił prawdziwe okno lokalnego czatu i podstawione odpowiedzi HTTP w browser_work_internet.py. Test obejmował liczby 4 i 8 GB, niewidoczny tekst 99 GB, numerację [S#], odpowiedzi, możliwość powrotu do pierwszego podglądu oraz brak dodatkowego odczytu podczas sprawdzania S2.
- Dodatkowy przebieg **python3 browser_work_internet.py --zrodla** objął 7 kolejnych poleceń z qa-work/zrodla.json i dokładnie dwa odczyty. Sprawdza wskazanie błędnego numeru, poprawny cytat, próbę potwierdzenia niewidocznego tekstu, zachowanie cytatu po podsumowaniu i pominięcie wpisanego tekstu w historii. Próby na JVM i w Pythonie obejmują też odmienne kwoty, części słowa, wielkość liter, brak sygnatury cytatu i zamienione adresy.
- **python3 browser_work_stop.py** przeszedł pięć kolejnych pełnych powtórzeń. W każdym serwer zaobserwował zamknięcie trzech strumieni HTTP po dwukrotnym kliknięciu, po pierwszym podglądzie i po zamknięciu karty. Po wznowieniu widoczne były poprzednie potwierdzone odczyty. Udało się powtórzyć przerwane pytanie i przeliczyć jednostki w czacie. Strony testowe były syntetyczne. TestResearchStop059 sprawdził też konkurencyjne wątki robocze, odrzucanie spóźnionego podglądu i granicę wyczyszczenia historii. Próba JVM z testowym czytnikiem potwierdziła sekwencję przerwania, ponowienia i odczytania prawidłowej wartości.
- Oddzielna seria testów Chromium objęła też podgląd, postęp, porównanie, wskazanie pary adresów, liczbę prób, odczyt zapisanych źródeł, ograniczenie do witryny, podsumowanie wszystkich rund, kolejną rundę i wznowienie.
- W tym środowisku bezpośrednie rozwiązywanie nazwy docs.python.org przez klienta Boba zakończyło się błędem DNS. Polityka połączeń pozostała włączona. Przez dostępny kanał HTTPS pobrano 13 publicznych stron oraz indeksy dokumentacji. Odłączone od sieci testy obu czytników wykryły 45 z 45 poszukiwanych definicji wyjątków (15 w każdej z 3 wersji Pythona). Próba z rzeczywistymi indeksami Blendera i Godota znalazła dwie właściwe strony. Oba czytniki potwierdziły komplet trzech wymaganych zdań. Strona z uwagą o braku obsługi tekstur w starszej wersji nie potwierdziła zalecenia. Te testy weryfikują odczyt danych i budowę odpowiedzi, pełna łączność aplikacji wymaga osobnego sprawdzenia.

## Wskazówki dla integratora

- Połączyć wywołania DocsLookup059 i docs_lookup059 z obsługą czatu przed DirectCompare055 oraz direct_compare055. Podgląd postępu wymaga wywołania ResearchPreviewTrace.caption i odpowiedniej etykiety w interfejsie Windows.
- Dodać obsługę ResearchAudit059 i research_audit059 przed ogólnymi narzędziami. Użyć właściwości history() prośby zamiast treści wklejonego cytatu.
- Androidowy test interfejsu używa **qa-research059-inject.py** tylko w jednorazowej kopii kodu testowego, z ustawionym BOB_TEST_ONLY=1 i argumentem --test-only. Skrypt zna siedem adresów w example.org. Test android_stop059.py sprawdza przerwanie przy bob-stop i bob-retry oraz nieudaną próbę odczytu dwóch adresów offline. Nie uruchamiać go w drzewie wydania.
- Integracja zatrzymania obejmuje import research_stop059 po stronie serwera, sprawdzenie przed zapisem i przycisk w interfejsie. W Androidzie ResearchStop059 obejmuje dziewięć ścieżek czytania, w tym ponowienie odczytu wskazanego źródła. Oba interfejsy przekazują do funkcji wznowienia informację, czy użytkownik jawnie prosi o wcześniejsze potwierdzone odczyty.
- W gałęzi nie ma pobranych dokumentów, danych prywatnych, kluczy, binariów ani nowego APK.

## Oddzielny test z publicznymi dokumentami

Uruchom w katalogu repozytorium polecenie **python qa-work/desktop_online059.py** w środowisku z Chromium i Playwright oraz **python3 qa-work/android_online059.py** na osobnym świeżym emulatorze z uruchomionym ADB i zainstalowaną aplikacją testową bez podstawionych stron. Testy są niezależne od głównej regresji.

- Obie ścieżki korzystają z jawnych adresów dokumentacji Pythona 3.12, Blendera i Godota. Weryfikują cytat w odpowiedzi, powiązanie z linkiem i podgląd odczytanej strony. Test odróżnia lokalną podpowiedź od poprawnego odczytu.
- Po potwierdzeniu dokumentacji Pythona skrypt blokuje nowe połączenia TLS wyłącznie w procesie testowym Windows. Na emulatorze Androida włącza tryb samolotowy i przywraca łączność w bloku finally. Kontrola obejmuje nieudane odświeżenie, dostępność poprzedniego cytatu offline i jawne ponowienie po odzyskaniu sieci.
- Po uzyskaniu obu dokumentów o eksporcie tekstur następuje próba przerwania odczytu pary o odwróconej kolejności. Skrypt wymaga odpowiedzi o przerwaniu i potwierdzenia, że wznowione źródła mają poprzednią kolejność. Zbyt szybkie zakończenie operacji nie stanowi zaliczenia przerwania.
- Raporty result/research-online-desktop.json i result/research-online-android.json zawierają wyłącznie statusy oraz kody przyczyn. Brak potwierdzenia, niedostępna domena, niesprawdzony etap lub błąd oznaczają niezerowy kod wyjścia.
- W lokalnym środowisku Linux rzeczywista próba przez interfejs desktopowy zakończyła się prawidłowym niezaliczeniem trzech niedostępnych domen. Osobno potwierdzono poprawność warunków dodatnich w Chromium na uprzednio pobranych dokumentach. Dziesięć lokalnych sprawdzeń **python3 qa-work/check_online059.py** obejmuje też negatywne przykłady i symulację przywrócenia łączności. Żadna z tych prób nie zastępuje testów na docelowych systemach z aktywnym internetem.

## Czytnik dużych stron

Jedna analiza HTML wystarcza do wyznaczenia treści, tytułu, odsyłaczy i prostych tabel. Android dzieli dokument jsoup między czytnik tabel i czytnik artykułu. Windows przekazuje te same zdarzenia jednego HTMLParsera do trzech zbierających je części. Bufory akapitów i komórek są ograniczone. Zbyt szeroki wiersz nie pozostawia całej listy zbędnych komórek. Krótsze wiersze po pierwszej ósemce nadal powodują odrzucenie nieregularnej tabeli. Android przycina tekst z uwzględnieniem znaków spoza podstawowej płaszczyzny Unicode.

Ta sama seria 13 stron w środowisku Linux. Tabela podaje medianę czasu CPU wątku dla pięciu przebiegów całej serii, bez pobierania danych. To pomiar lokalny i nie jest prognozą czasu na urządzeniu.

| Czytnik | Przed optymalizacją | Po optymalizacji | Niezmienione wyniki zapisów |
|---|---:|---:|---:|
| Python 3.12.16 | 4 037,9 ms | 2 703,4 ms | 13 z 13 |
| Android na OpenJDK 21, sterta maks. 64 MiB | 803 ms | 529 ms | 13 z 13 |

- Zachowano wszystkie 45 trafień definicji, poprawną parę zdań z dokumentacji Blendera i pojedyncze zdanie z dokumentacji Godota. Pozostałe dokumenty nie dały fałszywego potwierdzenia.
- Odczyty 1 200 dodatkowych kombinacji fragmentów HTML w Pythonie miały te same skróty danych wynikowych przed i po optymalizacji. W osobnej próbie z 12 000 krótkich elementów span czas wątku spadł z 2 270,5 do 203,9 ms.
- W kopii integracyjnej przeszło 395 z 396 testów Pythona, jeden był pominięty. Na JVM przeszło 16 klas, w tym TestVisibleBudget059 i powtórki przerwania. Chromium przeszedł porównanie stron, ocenę źródeł i przerwanie. Oddzielny test JVM z włączonymi tylko w kopii danymi testowymi potwierdził kolejne odczyty po przerwaniu.

### Powtórzenie pomiarów

Skrypt **qa-work/replay_docs059.py** weryfikuje zestaw 13 plików opisany przez **qa-work/recorded_docs059.json**. W repozytorium pozostają publiczne adresy, rozmiary i skróty. Nie kopiujemy do niego samej zawartości stron.

- Z posiadaną kopią oryginalnego zestawu użyj polecenia **python qa-work/replay_docs059.py --folder KATALOG**. Skróty muszą się zgadzać.
- Do nowego pobrania służy **python qa-work/replay_docs059.py --download --allow-changed**. Korzysta z curl i katalogu tymczasowego. Wypisze nazwy i skróty zmienionych stron. Bez --allow-changed zmiana bajtów dokumentu przerywa sprawdzanie.
- Opcja **--java-classpath** z lokalnymi klasami aplikacji, jsoup i org.json uruchamia również ReplayDocs059 na komputerowej JVM. W obu przypadkach domyślnie wykonywanych jest pięć przebiegów, z weryfikacją powtarzalności i liczby znalezionych odpowiedzi.

W drugim pobraniu cztery strony Godota zmieniły skróty surowych danych. W sprawdzonej parze plików różnił się jeden wiersz skryptu, pomijany przy odczycie artykułu. Dla całego zestawu ponowna analiza dała takie same skróty danych wynikowych jak w poprzedniej próbie w obu implementacjach. Jest to test parserów z użyciem prawdziwych dokumentów pobranych zewnętrznym narzędziem. Łączność samej aplikacji jest sprawdzana osobno w interfejsie.

### Przerwanie analizy długiej strony

Czytniki sprawdzają przerwanie podczas analizy HTML, także gdy pobieranie przez sieć już się zakończyło. Czytnik Pythona kontroluje to co 128 znaczników otwierających. W Androidzie jsoup otrzymuje tekst przez kontrolowany czytnik, a odczyt elementów dokumentu i wierszy tabel zawiera dodatkowe sprawdzenia.

W lokalnej próbie najpierw dwukrotnie potwierdzono parę stron, następnie wykonano sześć przerwań na przemian przy pierwszej i drugiej stronie i ponowiono cały odczyt. Każda strona miała 1 776 572 bajty treści syntetycznej. Po przerwaniu pozostawała dostępna poprzednia para. Do zapisu trafiało 1 980 bajtów w Pythonie i 1 745 w Javie. W trakcie przerwanego odczytu nie pojawił się podgląd niedokończonej strony.

| Mediana od sygnału do końca pracy wątku | Przed | Po |
|---|---:|---:|
| Python na Linuxie | 326,7 ms | 0,8 ms |
| Java na Linuxie, sterta maks. 64 MiB | 156 ms | poniżej 1 ms |

Próba zaczynała się już na danych w pamięci. Wynik nie obejmuje reakcji interfejsu ani oczekiwania na pobranie danych. Zestaw 13 rzeczywistych dokumentów zachował identyczne wyniki w obu czytnikach. W kopii integracyjnej przeszło 397 z 398 testów Pythona, jeden był pominięty. Na JVM przeszło 16 klas i pięć powtórek TestResearchStop059. Testy Chromium potwierdziły porównanie stron, ocenę źródeł i przerwanie.

### Próby z aktywnym internetem

W przebiegu GitHub Actions 52752200605 dla rewizji 77985fe9 na Windows przeszło 12 z 12 warunków, w tym odczyt trzech publicznych domen, utrata sieci, ponowienie, przerwanie i zachowanie kolejności źródeł. Na emulatorze Androida przeszło sześć pierwszych warunków, w tym odczyt dokumentacji Pythona i ponowienie po wyłączeniu trybu samolotowego. Odpowiedź dotycząca Blendera i Godota nie dała potwierdzenia pary źródeł. Ten przebieg Androida nie jest zaliczony.

## Niekompletna odpowiedź podczas pobierania

Test **test_read_body059.py** używa standardowego parsera HTTP Pythona z odpowiedziami w pamięci. Przed poprawką osiem prób z niepełną lub niejednoznaczną odpowiedzią zwróciło nieuprawnione źródło. Dodatkowo odświeżenie zastąpiło poprawny zapis fragmentem urwanym po 59 z zapowiedzianych 500 bajtów. Po zmianie żadna z tych prób nie zwróciła źródła ani nowego cytatu. Wcześniejszy odczyt pozostał dostępny. Dopiero jawne ponowienie z pełnymi danymi pozwoliło otrzymać nowy fragment.

Oba czytniki sprawdzają limit wielkości, deklarowaną długość i sposób przesłania danych. Kontrolują też czas pomiędzy kolejnymi porcjami pobieranej strony. Android już wcześniej odrzucał zbyt krótkie odpowiedzi o określonej długości. TestReadBody059 obejmuje również skończony i przerwany transfer w częściach, zduplikowane nagłówki, przekroczenie czasu i graniczny rozmiar danych. Bez zapowiedzi długości i bez podziału na części koniec połączenia może prawidłowo oznaczać koniec dokumentu. W takim przypadku nie da się ustalić kompletności samego tekstu na podstawie długości.

W kopii integracyjnej przeszły 402 z 403 testów Pythona, jeden był pominięty. Przeszło 18 klas JVM wraz z wcześniejszym TestPublicHttpHeaders i pięć dodatkowych powtórek TestResearchStop059. Trzy zestawy Chromium zakończyły się powodzeniem. Próby awarii były lokalne i nie wymagały kontaktu z żadną domeną.

## Przyczyna nieudanego odczytu

W zadaniu 163278779480 na emulatorze Androida z pary dokumentów udało się potwierdzić jedynie odczyt Godota. Lokalna kontrola S1 odnalazła drugi oczekiwany adres. S2 nie miał zapisu. Brak podglądu i przycisków w widocznym obszarze długiej odpowiedzi dodatkowo utrudniał ocenę. Wynik pozostał niezaliczony.

- Po zmianie Bob informuje o problemie osobno przy każdej nieodczytanej domenie. Rozróżnia m.in. odpowiedzi HTTP, brak adresu serwera, przekroczenie czasu, niespójne nagłówki i niepełne dane. Komunikaty korzystają z zamkniętej listy. Wyjątki, treści błędów serwera i niepotwierdzone adresy stron nie są wklejane do czatu.
- Kontrola Androida szuka panelu pod długą odpowiedzią i zachowuje na czas testu wcześniej widoczną treść. Warunek zaliczenia nadal wymaga właściwego cytatu z każdej strony, dokładnego URL w podglądzie i przycisków obu źródeł. Testy rozróżniają problem konkretnej domeny i problem widoczności interfejsu.
- Przeszło 12 lokalnych sprawdzeń kryteriów w **qa-work/check_online059.py**, 403 z 404 testów Pythona z jednym pominięciem i TestReadBody059 na JVM. Dodatkowo w Chromium odtworzono zestaw 12 warunków na lokalnych kopiach stron. Taki przebieg nie weryfikuje połączenia internetowego.

## Odzyskanie źródeł i przerwanie ponownego odczytu

Gdy nowe pytanie nie dało żadnego odczytu, zwykłe „Wróć do ostatniego wyszukiwania” nadal nie podstawia starszej odpowiedzi. Polecenia „Wróć do ostatnich potwierdzonych źródeł” i „Pokaż ostatnie potwierdzone źródła” pozwalają jawnie odtworzyć wcześniejsze odczyty. Bob przypomina, że mogą dotyczyć innego pytania. Nie wysyła zapytania do sieci. Nadal obowiązują granice 40 wiadomości i wyczyszczenia kontekstu. Brakujących lub uszkodzonych danych źródłowych nie interpretuje jako poprawnej pustej próby.

Podczas „Odśwież źródło S2” można teraz przerwać trwający odczyt. Zmiana adresu, brak treści poza samym tytułem, niepełna odpowiedź i przerwanie nie zastępują wcześniejszego źródła. Ponowienie wymaga jawnego polecenia. W oknie rozmowy można najpierw przywrócić starszy zestaw źródeł, a potem ponownie odświeżyć wybrane źródło.

- Zestaw 16 kolejnych tur Chromium obejmuje przerwanie także w trakcie odświeżania, niedostępną parę kolejnych stron, odtworzenie wcześniejszych źródeł, ponowienie i sprawdzenie odrębnej nowej wartości. Serwer testowy wymaga właściwej kolejności i liczby odczytów. W oddzielnym teście wznowienia sprawdzono zachowanie źródła S4 po przeładowaniu i blokadę po wyczyszczeniu pamięci.
- Lokalna JVM z jednorazową kopią zawierającą siedem syntetycznych stron wykazała dokładnie sekwencję odtworzenia źródła o wartości 10 GB, niekompletnego transferu, przerwanego odświeżenia i prawidłowej próby z nową wartością 14 GB.
- W lokalnej kopii integracyjnej z aktualnym wspólnym interfejsem przeszło 530 z 532 testów Pythona, dwa pominięto. Przeszło 18 klas JVM. W dodatkowym wariancie Chromium zachowało dwuwierszowy szkic przy trzech przerwaniach. Wysyłanie przez Ctrl+Enter w czasie aktywnego zadania nie uruchomiło dodatkowego pobrania. To próby lokalne na Linuxie.

## Kolejna próba odczytu na emulatorze

Zadanie 163284855629 przeszło dziewięć pierwszych warunków z rzeczywistym połączeniem internetowym. W tym przebiegu emulator potwierdził odczyt dokumentacji Pythona, Blendera i Godota. Przewinięcie pozwoliło odsłonić panel pod odpowiedzią. Oba cytaty z porównania, liczące 122 i 337 znaków, znalazły się też we właściwych podglądach. Nie potwierdzono przerwania kolejnego pobrania. Próba odtworzenia starej kolejności po tym przerwaniu pozostała niewykonana.

W następnej wersji testu chwilowe ograniczenie łącza korzysta ze sterowania emulatorem, bez zmian danych HTTP. Skrypt sprawdza widoczność przycisku, czas do kliknięcia i zawartość odpowiedzi po przerwaniu. Przywraca wyjściowe ustawienia sieci. W 14 lokalnych testach kryteriów sprawdzono też odtworzenie ustawień po przekroczeniu czasu i zachowanie istniejących niestandardowych parametrów.

## Jednoznaczne adresy do porównania

Dwie pisownie tego samego adresu publicznego nie wystarczają do porównania. Wielkość liter domeny, jawny domyślny port i pusta ścieżka główna nie tworzą nowego źródła. Wielkość liter w samej ścieżce pozostaje istotna. Gdy oba adresy oznaczają ten sam zasób, Bob prosi o dwa różne adresy przed połączeniem z siecią.

Czytniki odrzucają niejednoznaczne adresy zawierające m.in. niepotrzebne pola logowania, niepełne kodowanie znaków, znaki sterujące, znaki zmieniające kierunek pisma i podwójne kodowanie. Testy obejmują 22 odrzucane adresy i 8 prawidłowych, w tym polską literę w postaci zakodowanej. W Pythonie dodatkowa kontrola poprzedza łączenie odsyłaczy i przekierowań z adresem głównym.

W trzech rzeczywistych indeksach dokumentacji sprawdzono łącznie 41 220 wpisów. Liczby i skróty wpisów pozostały takie same po zmianie w obu implementacjach. Zestaw 13 dokumentów HTML także dał takie same skróty odpowiedzi. W kopii integracyjnej przeszły 534 z 536 testów Pythona, dwa pominięto. Przeszło 18 klas JVM. Dodatkowa czwarta tura w **qa-work/internet.json** przeszła w Chromium bez nowego pobrania ani pokazania poprzedniego podglądu jako aktualnego.

## Indeksy dokumentacji Pythona, Blendera i Godota

Przy odczycie objects.inv Bob rozpakowuje kolejne bloki i zachowuje potrzebne pola bieżącego wpisu oraz poprawne odsyłacze. Limit rozmiaru po dekompresji nadal obejmuje cały indeks, także część po setnym tysiącu wierszy. Sprawdza niekompletne zakończenie, uszkodzony strumień i nadmiarowe dane. Umożliwia przerwanie podczas analizy. Jeśli różne rozdziały odnoszą się do tej samej strony, powtórne obliczenie jej adresu nie jest potrzebne. Nie zmieniono sposobu oceny ani wyboru wyników.

Pierwszy odczyt indeksu, który wydawca pozwala krótko przechować, był w Pythonie analizowany dwukrotnie. Teraz przechodzi analizę jednokrotnie. W dotychczasowej pamięci podręcznej pozostają tylko dopuszczone, sprawdzone dane w postaci skompresowanej.

| Indeks | Poprawne wpisy | Szczyt alokacji śledzonych przez tracemalloc przed | Po |
|---|---:|---:|---:|
| Blender | 8 095 | 7 586 KiB | 4 834 KiB |
| Godot | 30 289 | 27 565 KiB | 14 272 KiB |
| Python | 2 836 | 6 674 KiB | 1 599 KiB |

Próba lokalna bez pobierania danych. Dla każdej strony porównano adres, wewnętrzną nazwę, etykietę i rodzaj wpisu. Pięć kolejnych pełnych przebiegów przed i po zmianie dało identyczne skróty w obu czytnikach. Przy ograniczeniu sterty JVM do 32 MiB i w kolejnej próbie do 24 MiB starsza implementacja kończyła się brakiem pamięci podczas odczytu indeksu Godota. Po zmianie wszystkie trzy rzeczywiste indeksy przeszły obie próby na OpenJDK 21 z Serial GC. Jest to test pojedynczego parsera w izolacji. Nie określa ilości pamięci potrzebnej całej aplikacji na telefonie.

TestInventory059 i test_inventory059 obejmują polskie znaki rozdzielone granicą bloku, duży wiersz, powtórzenia, niewłaściwy zakres wersji, rozmiar, uszkodzony koniec pliku i przerwanie. W kopii integracyjnej przeszły 553 z 555 testów Pythona, dwa pominięto, a także 19 klas JVM i trzy zestawy Chromium.

## Zgodność z równoległymi zmianami 0.59

Sprawdzono osobną, niezmienioną kopię gałęzi zgodności z rewizji 258c185. Lokalnie przeszło 565 z 567 testów Pythona, dwa pominięto, a także 20 klas JVM i trzy zestawy Chromium, w tym 16 tur związanych z przerwaniem i wznowieniem.

W przebiegu GitHub Actions 52758217017 na Windows przeszło 12 z 12 warunków z aktywnym internetem. Na Androidzie zaliczono dziesięć klas odczytu i źródeł w środowisku aplikacji. W próbie z internetem potwierdzono dokumentację Pythona i Godota. Serwer dokumentacji Blendera odpowiedział HTTP 403. Bob nie zapisał tej strony jako źródła. Nie zaliczono porównania obu dokumentacji ani dalszych kroków zależnych od tej pary.

Następna wersja kryteriów wymaga po przerwaniu zarówno zachowania kolejności adresów, jak i obu pierwotnych cytatów pod właściwymi numerami. Gdy Blender zwróci 403, a odczyty Pythona i Godota są potwierdzone, skrypt może dodatkowo wykonać osobną próbę na dwóch publicznych dokumentach o ścieżkach plików. Nie ponawia odrzuconego adresu. Niezależnie od wyniku tej dodatkowej próby podstawowe porównanie i całe wykonanie nadal pozostają niezaliczone. Zachowanie to sprawdzono na lokalnych kopiach stron z symulowaną odmową w Chromium oraz w zestawie 16 testów kryteriów.

W przebiegu 52758907786 zadanie 163294327845 na emulatorze Androida przeszło wszystkie 11 warunków z aktywnym internetem. Kontrolki udostępniły oba odczyty, cytaty miały 122 i 337 znaków. Profil sieci komórkowej włączono na czas zatrzymywania odczytu i przywrócono. Zaliczone zostały zatrzymanie i powrót do poprzedniego porządku źródeł. Wynik dotyczy tej konkretnej rewizji, warunków sieciowych i emulatora.

## Powtarzanie pomiaru indeksów

Plik `qa-work/recorded_indexes059.json` zawiera wyłącznie adresy publicznych indeksów, ich wymiary, liczebności oraz skróty. Przykład na lokalnych kopiach w katalogu zawierającym pliki `Blender.inv`, `Godot.inv` i `Python.inv`

```sh
python3 qa-work/replay_docs059.py --indexes --folder "$KATALOG" --trace-memory --rounds 3 --java-classpath "$KLASY"
```

Wartość `KLASY` wskazuje klasy aplikacji oraz biblioteki org.json i jsoup na classpath JVM. Opcja `--download` w miejsce `--folder "$KATALOG"` pobiera aktualne pliki do katalogu tymczasowego. Zmiana zawartości zatrzymuje test. Świadome użycie `--allow-changed` raportuje różnice i porównuje platformy na nowych danych bez uznawania tego za powtórzenie oryginału.

Trzy powtórzenia z lokalnych kopii i jedno ze świeżo pobranych danych potwierdziły zgodność 41 220 wpisów w obu parserach. Pomiar sterty Pythona w oddzielnej próbie powtórzył wartości 4 834, 14 272 i 1 599 KiB. Java działała przy limicie 24 MiB. Kontrole ujemne odrzuciły zmieniony skrót surowego pliku i zmieniony skrót wyniku, także po wpisaniu nieprawidłowej flagi zmiany w lokalnej kopii spisu. Tryb 13 stron HTML nadal zwrócił wcześniejsze skróty odpowiedzi obu implementacji.

## Kolejne rundy i numery źródeł

Na kopii wspólnej gałęzi zgodności 258c185 uruchomiono dodatkowe testy `test_research_rounds059` oraz `TestResearchRounds059` na Pythonie i JVM. Użyto gotowej obsługi wyboru wyników Pracusia. Po wybraniu pozycji 3, 1, 2 i dwóch kolejnych rundach powstało dokładnie dziewięć odczytów, bez powtórnego pobierania tego samego adresu. W każdej rundzie sprawdzono numery lokalne, adresy i dosłowne cytaty. Po połączeniu i wznowieniu sprawdzono komplet S1–S9, czasy, kolejność i spis źródeł do eksportu. Nagłówek z inną wartością i cytat przypisany obcej stronie zostały odrzucone. Kolejna strona kodu z oznaczeniem [S2] w treści nie odziedziczyła odsyłaczy z researchu. Jawny powrót przywrócił komplet.

Próbę wykonano bez sieci na kontrolowanych odczytach z prawdziwymi parserami. Test Pythona korzystał z obsługi wiadomości aplikacji, a test Javy z klas wykorzystywanych przez Androida i zapisu JSON. Test nie zmienia mechanizmu wyboru wyników.

## Wyszukiwanie w zapisanych fragmentach

Porównanie zachowanych źródeł, odszukiwanie treści w jednej stronie i wyszukiwanie w historii korzystają z tych samych ograniczonych reguł odmiany słów co bieżący research. Wspólny początek nazwy nie wystarcza do powiązania dwóch różnych błędów Pythona. W pytaniach o ilość rozpoznawana liczba i jednostka muszą wystąpić obok siebie. Zdanie o czterech aplikacjach zajmujących 8 GB nie jest trafieniem dla 4 GB. Wersje 4.2 oraz 4.2.1 pozostają odrębnymi hasłami. To pomoc w odnalezieniu tekstu. Nie przelicza jednostek ani nie ustala prawdziwości wypowiedzi.

Przy zbyt wielu hasłach Bob prosi o zawężenie zapytania. W obrębie strony oznacza dopasowanie częściowe. Przy porównaniu źródeł wymaga wszystkich haseł w tym samym fragmencie. Jeśli hasła w historii występują w kilku akapitach, wybiera dwa pokazujące możliwie największą część zapytania. Wyraźnie wskazuje, gdy oba razem nie pokazują całości.

| Próba na kontrolowanych fragmentach | Przed | Po |
|---|---:|---:|
| Błędne trafienia dla 20 mylących nazw na pojedynczej stronie | 19 | 0 |
| Błędne trafienia dla tych samych nazw w historii | 16 | 0 |
| Błędne trafienia dla tych samych nazw w porównaniach | 16 | 0 |
| Zachowane prawidłowe odmiany na każdej z trzech ścieżek | 14/14 | 14/14 |
| Błędne trafienia w sześciu próbach z liczbami i wersjami na każdej ścieżce | 6 | 0 |

Porównanie przed i po przeprowadzono w Pythonie. Odpowiedniki JVM przeszły te same przypadki po zmianie oraz dodatkowe próby znaku, prędkości, ilości z inną jednostką i zakresu pokazywanego podglądu. Na kopii integracyjnej przeszło 581 z 583 testów Pythona, dwa pominięto, a także 21 klas JVM i trzy zestawy Chromium. Zestaw `zrodla.json` ma teraz dziesięć tur, w tym wyszukiwanie 4 i 8 GB w zapisanych źródłach po podsumowaniu. Liczba wywołań czytnika pozostała równa dwóm.

## Kolejne akapity i tytuły w zachowanych odczytach

W kontrolowanym dokumencie pierwsza odpowiedź odwoływała się do 4 GB pamięci, drugi akapit podawał 7 GB przestrzeni na dysku, a nagłówek i tytuł zawierały inne liczby. Dawniej porównanie pokazywało również tytuł i nagłówek. Polecenie sprawdzenia cytatu nie rozpoznawało drugiego akapitu. W skróconym zapisie pozostawał tytuł w miejsce drugiego akapitu.

Nowy zapis rozróżnia pozycje zacytowane w pierwszej odpowiedzi oraz pozostałe odczytane akapity. Zapamiętuje indeksy istniejących fragmentów, bez drugiej kopii strony. Przy porównywaniu, wyszukiwaniu w źródle S1–S9 i sprawdzaniu cytatu nie uznaje samego tytułu, nagłówka, opisu wyszukiwarki ani tekstu ukrytego za potwierdzenie. Polecenie pokazania pełnego zapisu bez hasła nadal pozwala zajrzeć do wcześniejszych pozycji pomocniczych. Starsze odczyty bez oznaczeń są opisane przy porównaniu. Wadliwe dodatkowe indeksy nie zastępują pierwotnego poprawnego cytatu.

Po połączeniu rund zachowany jest dotychczasowy limit dwóch fragmentów na źródło. Pierwszeństwo mają cytaty z pierwszej odpowiedzi, następnie pozostałe akapity. Zapisanie podsumowania nie oznacza zarchiwizowania całej strony.

W kopii integracyjnej przeszły 592 z 594 testów Pythona, dwa pominięto, a także 21 klas JVM i trzy zestawy Chromium. Zestaw `zrodla.json` ma obecnie 13 tur przy dwóch odczytach. W odrębnym lokalnym przebiegu klas Androida z czytnikiem testowym odtworzono te 13 tur z zapisem i ponownym wczytaniem JSON po każdym kroku. Po podsumowaniu znaleziono i sprawdzono drugi akapit o 24 GB, a liczba 91 GB występująca wyłącznie w tytule nie trafiła do wyników. Odtworzenie 13 zarchiwizowanych dokumentów zachowało wcześniejsze skróty w obu parserach. Chromium zaliczył również 12 warunków odczytu, utraty łączności, powrotu, przerwania i zachowania cytatów na lokalnych kopiach stron. Te odtworzenia nie są próbami z aktywnym internetem.

## Zgodność z poprawionymi poleceniami rejestrów Pracusia

W oryginalnym przebiegu Pracusia 52758557271 (zadanie 163293141870) wystąpił taki sam konflikt starszego i nowszego polecenia npm jak w zadaniu wspólnej gałęzi 163299856927. Sprawdzono późniejsze poprawki Pracusia z f04bcf3 oraz cb06835. Zarówno w kopii jego drzew, jak i po zastosowaniu tych samych różnic w tymczasowej kopii 5e5cd91 przeszła kompilacja Javy, dziewięć prób rozdzielenia poleceń, cztery testy Pythona i trzy scenariusze Chromium z kontrolowanymi odpowiedziami transportu. Oryginalny `browser_registry056.py` działa bez zmieniania jego poleceń ani oczekiwań. Nie wprowadzano równoległej implementacji npm lub PyPI.

## Znak, pełna liczba i jednostka w cytacie

Bob odrzuca m.in. próbę potwierdzenia pojemności 4 GB na podstawie szybkości 4 GB/s, dodatniego wyniku po pominięciu słowa „minus” i ceny 1 po odcięciu dalszej części kwoty 1 024 PLN. Jeśli to samo zdanie występuje dalej w prawidłowej postaci, nadal można je potwierdzić. Automatyczne ostrzeżenie o odmiennych wartościach pomija niejednoznaczne znaki i ilorazy jednostek.

Przed poprawką 13 z 13 kontrolowanych prób z uciętym fragmentem zostało błędnie zaakceptowanych w Pythonie. Po poprawce Python i JVM odrzuciły wszystkie 21 rozszerzonych przypadków, odszukały drugie prawidłowe wystąpienie każdego cytatu i potwierdziły 11 dodatkowych pełnych wartości. Sprawdzono także wąską spację w liczbach oraz 11 przypadków, w których wyświetlenie uproszczonego ostrzeżenia byłoby mylące. Na aktualnej kopii integracyjnej przeszło 606 z 608 testów Pythona, dwa pominięto, a także 21 klas JVM i trzy zestawy Chromium.

## Wierność cytatu po usunięciu znaczników HTML

Oba czytniki przestały wstawiać spację na każdej granicy węzła tekstowego. Pogrubienie fragmentu nazwy błędu, liczby, znaku minus lub wywołania funkcji nie rozdziela wyrazu. Jednocześnie zachowane są odstępy wstawione przez autora oraz granice oddzielnych bloków tekstu.

Niezależnym punktem odniesienia był tekst węzłów z lxml 6.1.1 z ujednoliconymi białymi znakami. Próba objęła 385 krótkich akapitów z formatowaniem w 13 archiwalnych dokumentacjach. Przed poprawką oba czytniki zwróciły dokładny tekst w 165 przypadkach, po zmianie w 385 na 385. Wybrano do 36 przykładów na dokument. Nie jest to pomiar widoczności zależnej od CSS lub JavaScript. W repozytorium pozostaje sposób odtworzenia próby, bez kopii stron. lxml jest potrzebny tylko do tej opcjonalnej próby.

```sh
python3 qa-work/replay_docs059.py --inline --folder "$KATALOG" --rounds 1 --java-classpath "$KLASY"
```

Skrypt usuwa tymczasowy zestaw próbek po zakończeniu. Skrót SHA-256 zestawu w tej próbie wyniósł `5d578a8b64a21b0365ee358d56808ca89ee163b2ae2212cb09d272a631a04e3c`. Pełne odpowiedzi z 13 stron zmieniły się zgodnie ze zmianą odstępów. Nowe skróty odpowiedzi wynoszą `dbbf8753b6cca4df20590b7f8ec71bc9e317e262cfaddb0c7d1a2d4d857a6add` dla Pythona i `ae0f820ab9f5ad7358dacebe71d1dda5c9db67db4d0ba85ed0815ce1699e72b3` dla JVM.

Zaliczone zostały kontrole obecności definicji, poparcia dla formatów, kompletności trzech indeksów i 12 warunków odtwarzanych na kopiach stron w Chromium. Na kopii integracyjnej przeszło 615 z 617 testów Pythona, dwa pominięto, a także 21 klas JVM i trzy zestawy Chromium.

## Diagnostyka przebiegu na emulatorze

W przebiegu 52765103184 zadanie 163315429646 na emulatorze zakończyło się po przekroczeniu czasu przed pierwszym potwierdzonym krokiem interfejsu. Poprzedni raport nie rozstrzygał, czy brakowało pola rozmowy, fokusu, przycisku czy poprawnego odczytu UIAutomatora. W tym samym przebiegu przeszły próby internetowe Windows, kontrolowane próby Androida z zestawami internet i zrodla oraz testy lokalne Windows.

Osobna próba internetowa Androida zapisuje teraz etap, rodzaj oczekiwanej kontrolki i klasyfikację ostatniego widoku lub błędu odczytu. Nie zapisuje tekstu rozmowy, XML ani obrazu. Po testach JVM skrypt wybudza ekran i czeka na dostępne pole i przycisk wysłania. Wyłącznie podczas startu na jednorazowym emulatorze może zamknąć raz ściśle rozpoznany systemowy komunikat o braku odpowiedzi Pixel Launchera. Błąd Boba, niepełny tekst albo zablokowany przycisk nadal kończą próbę niepowodzeniem. Weryfikacja dokumentów i ich źródeł pozostała bez zmian.

Lokalne uruchomienie `python3 qa-work/check_online059.py` zaliczyło 21 testów, w tym pięć nowych prób diagnozy etapu, warunków wysyłania, błędów odczytu widoku, rozróżnienia stanu sieci i braku treści w raportach. To kontrole skryptu na symulowanych widokach. Przyczyna poprzedniego przekroczenia czasu pozostaje niepotwierdzona.

W osobnym przebiegu 52766446455 test na emulatorze Androida (163319935991) zaliczył wszystkie 11 etapów z rzeczywistymi stronami, w tym odczyt dwóch fragmentów i ich przywrócenie po przerwaniu. Zaliczone zostały też próby internetowe Windows (163319935491) i zestaw zrodla na Androidzie (163319935716). Ten przebieg nie zawierał jeszcze nowych wpisów diagnostycznych etapów.

## Polskie znaki i dokumenty tekstowe

Dotychczas czytnik zastępował nieprawidłowe bajty znakiem zastępczym. Kontrolowane odpowiedzi HTTP w Pythonie potwierdziły utratę liter w trzech próbach z polskim tekstem w Windows-1250 i ISO-8859-2. Nieznane kodowanie i uszkodzone UTF-8 trafiały do odczytu. W przykładzie tekstowym dla programisty zwykły zapis znacznika odsyłacza stawał się klikalnym linkiem.

Oba czytniki sprawdzają teraz kodowanie z nagłówka HTTP, sygnaturę UTF-8 i deklaracje na początku nagłówka HTML w pierwszych 1024 bajtach. Bez deklaracji wymagają poprawnego UTF-8. Oprócz niego obsługują ASCII, Windows-1250 i 1252 oraz ISO-8859-1 i 2. Brak spójnej deklaracji, błędne bajty lub niedozwolone znaki sterujące uniemożliwiają zapis cytatu. Odświeżenie zachowuje wtedy poprzednie źródło. Obecność dosłownego kodu HTML w dokumencie text/plain nie tworzy linków, tytułów ani tabel. Deklaracji serwera, która jest spójna z dokumentem i pozwala poprawnie zdekodować wszystkie bajty, nie da się zweryfikować jako zamierzonego przez autora alfabetu.

Zestawy testowe Pythona i Javy sprawdziły po dziesięć poprawnych polskich odpowiedzi, sześć pomijanych pozornych deklaracji i czternaście prób odrzucenia. W obu potwierdzono też odczyt przykładów text/plain, brak cytatu po błędzie, zachowanie starego fragmentu i poprawne ponowienie. W kopii integracyjnej przeszły 633 z 635 testów Pythona, dwa pominięto, a także 22 klasy JVM oraz trzy zestawy Chromium. Kontrola skryptu prób internetowych zaliczyła 21 testów.

Odtwarzanie 13 zarchiwizowanych plików HTML przechodzi teraz także w JVM przez dekoder surowych bajtów. W obu czytnikach pozostały dotychczasowe skróty odpowiedzi i dokładne brzmienie 385 z 385 akapitów. Próba trzech indeksów dała ponownie zgodne skróty 41 220 rekordów.

## Porównanie dwóch wskazanych źródeł

Po odczytaniu stron można zapytać „Czy źródła S2 i S1 się zgadzają?” albo „Porównaj wiarygodność S1 i S2”. Pytanie dotyczy już zachowanych cytatów. Nie uruchamia wyszukiwania ani otwierania wyników. Po zebraniu trzech rund numeracja może obejmować S1–S9. Bob zachowuje kolejność pytania, pokazuje źródłowe adresy i czas obu odczytów, odróżnia jedną witrynę od różnych domen i przypomina o możliwym wspólnym wydawcy.

Porównanie uwzględnia do dwóch cytatów z każdej odpowiedzi. Odróżnia powtórzenie tekstu od rozbieżnych wartości z tą samą jednostką i identycznym opisem. Rozpoznaje też ten sam wynik zapisany np. jako 4 GB i 4,00 GB. Kilka wartości we wspólnym opisie nie wystarcza do ustalenia rozbieżności. Przy braku oznaczonych cytatów Bob nie wnioskuje z metadanych. Brak automatycznie rozpoznanej różnicy nie rozstrzyga o zgodności witryn.

W obu językach sprawdzono 72 uporządkowane pary różnych numerów oraz dziewięć powtórzeń numeru. Kontrole obejmują zmianę adresu, brak cytatu, różne opisy liczb, wieloznaczne wartości i odróżnienie pytań o wiarygodność od poleceń dotyczących wyników wyszukiwarki. Test zrodla ma 16 tur przy dwóch odczytach. Zaliczyły go Chromium oraz lokalna próba JVM z ponownym wczytaniem danych po każdej turze. W kopii integracyjnej przeszło 647 z 649 testów Pythona, dwa pominięto, a także 22 klasy JVM.

Ponownie zaliczone zostały też próby Chromium z czterema odczytami i przerwaniem w trakcie pracy, utratą połączenia, odświeżeniem oraz ponowieniem. Próby na kontrolowanych danych nie zastępują odczytu rzeczywistych stron.

## Liczby przy granicy długiego akapitu

Czytnik zapisuje fragmenty po najwyżej 340 znaków. Wcześniej spacja w liczbie 1 024, pomiędzy znakiem minus a wartością albo przed drugim członem zakresu mogła wypaść na granicy dwóch wierszy. Sprawdzenie cytatu widziało wtedy samą końcówkę. Oba czytniki przenoszą wspólnie grupy cyfr, znak, rozpoznaną jednostkę i typowe zakresy. Jeśli sama liczba nie mieści się w limicie fragmentu, pomijają ją. Podczas sprawdzania cytatu uwzględniają również odstęp przed procentem i symbolem stopnia. Nie jest to analiza wszystkich istniejących zapisów wielkości fizycznych.

Próba obejmowała 10 przykładów z formatowaniem HTML i wąskimi spacjami, każdy w 31 miejscach przy końcu wiersza. Porównanie tych samych wejść z kodem f884c09 wykazało następujące wyniki.

| Czytnik | Rozdzielone wartości przed zmianą | Mylnie potwierdzone skróty przed zmianą | Oba typy błędów po zmianie |
|---|---:|---:|---:|
| Python | 77/310 | 91/310 | 0/310 |
| JVM | 68/310 | 88/310 | 0/310 |

Wszystkie 310 przypadków w obu czytnikach zachowało kompletny tekst po złączeniu wierszy. W 13 archiwalnych dokumentacjach w JVM skrót odpowiedzi nie zmienił się. W Pythonie zmiana objęła jeden podział wiersza w dokumencie python-json.html. Tekst po złączeniu jest identyczny. Nowy skrót wynosi `1d273c90ff62c4dc097a865da544ba5139a7df0980c07a844ba173c84596f8a0`. Ponownie zaliczono 385/385 kontroli akapitów w obu językach, 22 klasy JVM oraz 659 z 661 testów Pythona, z dwoma pominięciami. W Chromium przeszły próby internet oraz zrodla z 16 turami.

## Wcześniejsze źródła po wyczerpaniu rund

Odtworzono błąd w sekwencji z poleceniem Pracusia „Przeczytaj wyniki 3, 1 i 2”. Po wyczerpaniu trzech rund i ponownej prośbie o szukanie pytanie o wiarygodność usuwało z bieżącego kontekstu odnośnik do dziewięciu wcześniejszych źródeł. Bob nie umiał ich potem podsumować bez dodatkowej prośby o powrót do researchu.

Oba programy zachowują poprzednie rundy, gdy ostatni krok nie ma bieżących odczytów, a adresy wcześniejszych źródeł i ich oznaczenia cytatów są spójne. Bob mówi o braku nowego odczytu i proponuje jawne podsumowanie. Nie pokazuje starych linków ani cytatów jako bieżących. Dla uszkodzonej listy, niedozwolonego zapytania lub nieoznaczonych fragmentów nadal odmawia.

W obu wersjach zaliczono test przejścia przez trzy rundy ze zmieniającą się kolejnością i mieszanymi kodowaniami UTF-8, Windows-1250 i ISO-8859-2. Test sprawdza oznaczenia każdej rundy, stan bez wyników, podsumowanie, porównanie S9 z S1 i powrót po otwarciu innego pliku. Zaliczone zostały 22 klasy JVM, 668 z 670 testów Pythona z dwoma pominięciami i trzy zestawy Chromium. Dodatkowa lokalna próba Chromium na kontrolowanych odpowiedziach HTTP przeszła 15 tur, sprawdzając kolejność i docelowe adresy przycisków oraz odsyłaczy po każdej z nich. Pierwsze oczekiwanie tej próby skorygowano, gdyż interfejs pokazuje adresy wyników w odsyłaczach i tytułach przycisków. W kolejnej próbie sprawdzano dokładne wartości obu tych pól oraz właściwy cytat w wiadomości.

Wcześniejszy stan integracyjny 85d033fb (52769496808) potwierdził odczyt rzeczywistych dokumentacji na Windows (163330341739) i Androidzie (163330341976). Widoczne były nazwy etapów od przygotowania emulatora do przywrócenia starszego zestawu. Obie wersje potwierdziły cytaty długości 122 i 335 znaków. Zadania Androida z zestawami internet (163330341844) i zrodla (163330342016, wtedy 13 tur) również przeszły, podobnie jak TestPageCharset059. W tym przebiegu nie powiodło się odrębne zadanie kontekst. To nie jest wynik wydania ani późniejszych zmian porównania par i granic liczbowych.

## Sprawdzenie końca pobierania w wersji Windows

W odczycie `Transfer-Encoding: chunked` standardowy czytnik Pythona pomijał dwa bajty separatora i dopuszczał koniec połączenia w sekcji pól końcowych. Bob mógł pokazać cytat, chociaż serwer nie dokończył odpowiedzi. Odtworzono cztery przypadki z takim skutkiem. Poprawka `21dcf1d` wymaga pełnej treści każdego fragmentu, separatora CRLF i pustego wiersza na końcu. Ten sam warunek obowiązuje przy odświeżaniu strony i pobieraniu indeksu dokumentacji. Niepełny odczyt nie zastępuje wcześniejszego. Android odrzucał wszystkie cztery przypadki już przed tą poprawką.

Sprawdzono 58 miejsc podziału jednego akapitu, w tym podział znaku UTF-8. Oba czytniki zachowały treść z rozszerzeniami rozmiaru fragmentu i dodatkowymi polami po ostatnim fragmencie. Zaliczyły też próbę pustej odpowiedzi i odrzucenie sześciu uszkodzonych transmisji. Pusta odpowiedź nie staje się źródłem cytatu. Obowiązuje limit 2 MiB treści, do 80 bajtów wiersza z rozmiarem i rozszerzeniami oraz do 64 KiB sekcji końcowej. Dłuższy wiersz może spowodować odmowę również dla poprawnej strony. Gdy serwer nie podaje długości i kończy odpowiedź zamknięciem połączenia, sam koniec strumienia nie pozwala rozpoznać każdego przerwania.

Dokładniejsze sprawdzenie transmisji ma koszt. Dla całych 2 MiB przesłanych jako jeden fragment szczyt tymczasowych przydziałów pamięci wzrósł z około 4,1 do 6 MiB. Dla tej samej treści przesyłanej po 8 KiB przed zmianą i po niej było to około 4,2 MiB. Pomiar `tracemalloc` w CPythonie 3.12.16 oraz 3.13.5 obejmował tylko odbieranie treści z aktywnym sprawdzaniem przerwania. Nie obejmował przygotowania danych, analizy HTML, przeglądarki ani modelu. Kod Androida nie uległ tu zmianie.

### Tysiąc kombinacji trzech stron

Testy `432b4ab` i `71e587f` podają obu czytnikom te same bajty. Każdy z trzech adresów ma dziesięć wariantów. Trzy mają widoczną, pasującą treść, cztery niekompletną transmisję, jeden błędne kodowanie, jeden przekracza czas oczekiwania, a w ostatnim pasuje jedynie tytuł i nagłówek. Zestaw celowo zawiera dużo usterek. Nie mierzy odsetka awarii publicznych stron.

| Liczba źródeł z potwierdzonym cytatem | Oczekiwane trójki | Python po poprawce | JVM |
|---|---:|---:|---:|
| 0 | 343 | 343 | 343 |
| 1 | 441 | 441 | 441 |
| 2 | 189 | 189 | 189 |
| 3 | 27 | 27 | 27 |

Przed poprawką, na lokalnym stanie `4f8ab9b8`, Python uwzględnił 600 niepełnych stron w 488 trójkach. Po poprawce nie uwzględnił żadnej. Zgodne były kolejność prób, pozycje i treść podglądów, cytaty i numery przycisków przed podsumowaniem oraz po nim. Skrót porównanych pól wynosi `516963c69f595303ca2b3fa6ecedb4127a262580677c34bfb7d1f0b600da1d76`. Osobne kontrole obejmują przyczynę pominięcia, odwrotną kolejność porównania, odnośniki i lokalny raport bez treści stron.

W katalogu głównym połączonego projektu można uruchomić następujące polecenia.

```text
python qa-work/research_matrix059.py
python qa-work/rounds_ui059.py
```

Pierwsze wymaga Pythona 3.10 lub nowszego. Opcja `--java-classpath` przyjmuje ścieżkę klas skompilowanej aplikacji, org.json i jsoup dla lokalnego JDK. Opcja `--android` korzysta wyłącznie z jednego lokalnego emulatora potwierdzonego przez `ro.kernel.qemu`. Zadanie `internet` w CI dołącza klasę `ResearchMatrix059` do tymczasowych testów. Skrypt przesyła wygenerowane odpowiedzi, odbiera wyniki i usuwa oba pliki. Drugi test wymaga Playwright i Chromium.

### Kolejne odczyty, przerwanie i restart

Test `5eb701c` przeszedł lokalnie 44 tury rzeczywistego interfejsu Chromium z odpowiedziami HTTP z pamięci. Pierwsze 18 tur obejmuje kolejność 3, 1, 2 wybraną funkcją Pracusia, trzy rundy, kontrolę cytatów i pobranie pliku TXT z dziewięcioma adresami oraz czasami. Dwie kolejne tury sprawdzają wznowienie po ponownym uruchomieniu programu. Dwa zestawy po 12 tur sprawdzają nieudaną drugą rundę i skuteczne ponowienie. Po awarii podgląd nadal pokazuje jej przyczynę. Licznik potwierdza brak odczytanej strony, a pola adresu, tytułu i treści są puste.

W dodatkowej próbie lokalnej okno rozmowy przerwało odczyt pomiędzy fragmentami, w środku treści, przy końcu odpowiedzi oraz w trakcie odświeżenia. We wszystkich czterech przypadkach drugi koniec pary gniazd potwierdził rozłączenie. Na JVM sprawdzono 40 przerwań na opóźnionych strumieniach i 40 ponowień, z zachowaniem starszej odpowiedzi i odrzuceniem spóźnionych podglądów. Zatrzymanie działa przy kolejnym sprawdzeniu stanu operacji. Czas oczekiwania na odpowiedź prawdziwego serwera może być dłuższy niż w tych próbach.

### Odmiana słów i jednostki po wznowieniu

Zapytanie „program tekstura pamięć” dopasowało trzy odmienione wyrazy w zdaniu „Do uruchomienia programu z teksturami potrzeba 1 024 MB wolnej pamięci”. Druga strona podawała 1 GB. Pierwsza para kontrolna zawierała 8 GB i 16 GB. W następnej próbie podgląd pokazał 999 MB. Przerwano ją podczas czytania drugiej strony, dwukrotnie naciskając przycisk. Bob przywrócił wtedy parę 8 GB i 16 GB. Dopiero po ponowieniu przyjął 1 024 MB i 1 GB. Wartość 999 MB nie wróciła w żadnej odpowiedzi.

Na komputerze sprawdzono 24 tury w Chromium, trzy ponowne starty procesu, tę samą tymczasową bazę SQLite i sześć prób pobrania. Po restartach nie było dodatkowych pobrań. Pierwsza wersja testu błędnie oczekiwała 42 widocznych wiadomości po 21 turach. Po sprawdzeniu limitu 40 wiadomości w `chat_agent.py` powtórzono próbę, sprawdzając treść najnowszej odpowiedzi, kolejność i adresy obu przycisków również po przekroczeniu tego limitu. Dla kodu Androida użyto trzech osobnych procesów JVM z przekazywaniem zapisanego stanu JSON. To próba modułu źródeł, bez uruchomienia ekranu Androida.

Drugą serię 24 tur przeprowadzono na tych samych dwóch adresach z treścią zmieniającą się przy kolejnych próbach. We wszystkich czterech sesjach sprawdzono bezpośrednio bazę SQLite. W wiadomościach i danych źródeł nie zapisano ani 999 MB z podglądu, ani 777 GB z niedokończonej strony. Po udanym ponowieniu zawsze dostępne były 1 024 MB oraz 1 GB. Dla tej samej kolejności odpowiedzi również przeszły próby trzech procesów JVM.

**Granica historii.** Kolejna próba Chromium objęła 47 tur. Po 19 niezależnych przeliczeniach jednostek i ponownym starcie nadal można było odtworzyć cytaty. Po kolejnych 20 przeliczeniach od ostatniego przywrócenia żaden z dwóch wariantów polecenia powrotu nie odtworzył źródeł spoza okna 40 wiadomości. W 126 kontrolach JVM sprawdzono od 0 do 41 nowszych wiadomości oraz reset kontekstu. Oba warianty powrotu przestały działać dla wpisu starszego niż 40 ostatnich wiadomości. Reset zawsze odcinał wcześniejsze zapisy.

| Pytanie lub warunek | Wynik w obu implementacjach |
|---|---|
| Czy źródła S2 i S1 się zgadzają? | Zachowane oba cytaty w podanej kolejności, bez orzekania równości 1 024 MB i 1 GB. |
| Sprawdzenie cytatu „1 024 MB wolnej pamięci” w S1 | Trafienie. Wąską spację w liczbie zastępuje zwykły odstęp. |
| Sprawdzenie w S1 fragmentu „024 MB wolnej pamięci” | Odmowa potwierdzenia samej końcówki liczby. |
| Sprawdzenie w S1 cytatu „1 GB wolnej pamięci” | Brak w S1 i trafienie w S2. |
| Porównanie pod kątem „programie tekstury pamięci” | Oba zachowane zdania. |
| Porównanie pod kątem „1024 MB” albo „1 GiB” | Brak pełnego dopasowania w obydwu zachowanych fragmentach. |

**Ograniczenia.** Dopasowanie odmian opiera się na krótkiej liście końcówek. Nie obejmuje wszystkich form języka polskiego. Porównanie liczb wymaga tej samej jednostki i identycznego opisu. Bob nie przelicza automatycznie MB na GB ani MiB na GiB. Wieloczłonowe liczby rozdzielone odstępami zachowuje w cytatach i pomija przy automatycznym porównaniu. W zwykłym wyszukiwaniu w zapisanych fragmentach pomija wielkość liter, więc „1 024 Mb” może odnaleźć tekst „1 024 MB”. Dosłowne sprawdzenie cytatu odróżnia te zapisy i nie potwierdzi takiego zamiennika.

Na 20 parach zapisów wielkości, czterech wariantach odmiany i obu kolejnościach sprawdzono 160 porównań po odtworzeniu zapisu. Python i JVM dały zgodne podglądy, cytaty oraz wyniki. W 24 przypadkach wykryto różnicę, w 24 równą wartość zapisaną inaczej, w 16 ten sam tekst. W pozostałych 96 przypadkach brakowało podstaw do automatycznego rozstrzygnięcia.

### Dodatkowe kontrole lokalne po połączeniu kodu

W kopii `519b6927f5` przeszło 707 z 709 testów Pythona. Pominięto opcjonalny test Blendera oraz test profilu zdjęć poza wyodrębnionymi katalogami. Przeszły też 22 klasy JVM oraz lokalne scenariusze Chromium dla internetu, cytatów, przerywania i rejestrów npm oraz PyPI. Dla Pythona 3.12.16 oraz 3.13.5 powtórzono po 131 testów czytnika i dokumentacji, po 21 testów warunków zaliczenia próby online oraz 1000 trójek. Wszystkie przeszły. Są to wyniki lokalne na Linuksie.

Poniższe próby korzystały z wcześniej zapisanych publicznych dokumentów o sprawdzonych skrótach. Ich celem było wykrycie zmian w odczycie i cytowaniu przy jednakowych danych. Nie mierzą dostępności witryn. W repozytorium jest skrypt `qa-work/replay_docs059.py` i wykaz plików z sumami kontrolnymi. Próby przerwanych transmisji dokumentacji, cykl odmiany wyrazów i pomiary pamięci wykonano dodatkowymi skryptami roboczymi poza repozytorium. Pliki stron i indeksów nie są dołączone.

- Trzy powtórzenia odczytu 13 stron, po 385 zgodnych akapitów w każdym powtórzeniu i po 41 220 zgodnych rekordów z trzech indeksów dokumentacji. Sprawdzono adresy, nazwy, opisy i rodzaje wpisów.
- Na tych samych 16 plikach każdy czytnik przyjął 192 z 192 kompletnych transmisji. Odebrano 108 173 760 bajtów dokładnie zgodnych z wejściem. Każdy odrzucił wszystkie 96 urwanych lub źle zakończonych odpowiedzi.
- Na dwóch dokumentacjach Blender i Godot sprawdzono 72 kombinacje kolejności, sposobu przesłania i awarii. Zalecenie formatu wystąpiło tylko w ośmiu próbach z obiema kompletnymi dokumentacjami. W pozostałych 64 przypadkach Bob go nie przedstawił. Numery i cytaty obu czytników pokrywały się również po podsumowaniu.
- Dla 15 wyjątków Pythona, trzech wersji podręcznika, trzech pytań, dwóch stanów lokalnej weryfikacji wiersza oraz czterech rodzajów transmisji uzyskano po 1080 odpowiedzi. W 540 był potwierdzony cytat. W 540 po urwaniu transmisji pozostała lokalna podpowiedź bez podglądu i odsyłacza. W obu implementacjach były zgodne odpowiedzi, adresy żądane i wskazane w cytatach, podglądy oraz cytaty po podsumowaniu.

### Wyniki z Windows i emulatora Androida

W [przebiegu 52772885489](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52772885489) na stanie `a4bf7bfd` sprzed końcowej poprawki odbioru fragmentów przeszły próby internetowe Windows (163341899272) oraz Androida (163341900938). Zaliczone były także scenariusze Chromium (163341899807) oraz zestawy Androida `internet` (163341899613), `zrodla` (163341899705) i `trace_docs` (163341899869).

W [przebiegu 52775356977](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977) po poprawce, stan `31ba62df`, sprawdzono czytniki na obu platformach.

| Zadanie | Potwierdzony wynik |
|---|---|
| [Windows z siecią](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350390907) | 12 z 12 etapów, w tym brak błędów skryptu przeglądarki. |
| [Android z siecią](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350391094) | 11 z 11 etapów. Potwierdzono ponowne włączenie sieci po próbie. |
| [Windows i Chromium](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350390427) | 709 testów Pythona zakończonych wynikiem OK, 1000 trójek o oczekiwanym skrócie, 4 tury zestawu internet, 16 tur zestawu zrodla, scenariusz przerwania i 44 tury z kontynuacją oraz restartem. |
| [Android i kompletność stron](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350390817) | 1000 trójek z identycznym skrótem jak na Windows. Dodatkowo 4 tury interfejsu internet, przywrócenie po utracie łączności, przerwanie, odświeżenie i jawne ponowienie. |
| [Android i porównania źródeł](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350390848) | 16 z 16 tur, łącznie z odwrotną kolejnością S2 i S1, odmową porównania S2 z S2 oraz kontrolą dosłownego cytatu po podsumowaniu. |
| [Android i dokumentacja wyjątków](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350390831) | 8 z 8 tur, również odmowa bez potwierdzonego wiersza, wznowienie po restarcie i ponowne użycie cytatu lokalnie. |

Próby z siecią obejmowały rzeczywiste strony Pythona, Blendera i Godota. Oba interfejsy pokazały dwa podglądy i cytaty o długości 122 oraz 335 znaków. Zaliczono odmowę po utracie łączności, sprawdzenie wcześniejszego cytatu bez sieci, ponowienie po przywróceniu dostępu, zatrzymanie aktywnego odczytu i powrót do poprzedniej kolejności źródeł. Na Androidzie przeszły też testy uruchomione przez `app_process`, w tym `TestReadBody059`, `TestPageCharset059`, `TestResearchRounds059` oraz `TestResearchStop059`.

Wyniki dotyczą wskazanych prób, bez wnioskowania o całej wersji. Odrębny test Pracusia `browser_commons059.py` w [zadaniu Windows 163350390051](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356859/job/163350390051) nie potwierdził oczekiwanego komunikatu Wikimedia Commons. W tej gałęzi nie zmieniano obsługi Commons. Testy Androida korzystały z emulatora. Nie sprawdzono zachowania na fizycznym telefonie z limitem 5 GB dostępnej pamięci.

W [osobnej próbie porównawczej 163361482043](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52778627356/job/163361482043) przekazano tę samą odpowiedź Commons do wersji Pracusia i wersji po połączeniu kodu. Serwer zwrócił HTTP 200 z poprawnym JSON zawierającym błąd API i zero stron z metadanymi. Oba czytniki odrzuciły odpowiedź z tej samej przyczyny. To zadanie pozostało niezaliczone. Sam wynik nie wskazuje szczegółowej przyczyny błędu API ani przyczyny innych nieudanych prób.

### Dłuższy cykl pracy ze źródłami po integracji

Na lokalnym stanie `2f93d7d` przeprowadzono dodatkowe próby robocze, odrębne od testu 100 mieszanych poleceń całego zespołu. Kod rozpoznawania pytań, argumenty poleceń i opisy kontroli cytatów w historii porównano na 7150 wariantach wcześniej obsługiwanych pytań oraz przypadków odmowy. Wyniki Pythona i Javy były zgodne. Po wspólnej optymalizacji końcówek poleceń w Javie nie zmienił się wynik żadnego z tych przykładów. Ta próba nie określa pokrycia wszystkich możliwych sformułowań.

W Chromium wykonano 100 tur związanych z odczytem źródeł, w tym 12 cykli z przerwaniem i ponowieniem. Łącznie były 72 próby pobrania sztucznych odpowiedzi z 1600 dodatkowymi akapitami i trzy ponowne starty procesu. Okno miało od 360 do 1280 pikseli szerokości. Przy kontroli co osiem tur i na końcu widoczne były pole wpisywania oraz przycisk wysłania. Nie stwierdzono poziomego przewijania. Baza SQLite przeszła kontrole spójności, bez powiązań do usuniętych wiadomości i bez niedokończonych cytatów. Od 24. do 96. tury każda próbka miała po 40 wiadomości i 18 zapisów kontekstu zajmujących łącznie 122 555 bajtów.

Dla kodu Androida na JVM powtórzono 100 tur i trzy ponowne starty procesów z zapisem i odczytem JSON oraz rzeczywistą metodą `ChatProtocol.append`. Zestaw przeszedł z limitem sterty 32 MiB. Historia liczyła najwyżej 40 wiadomości, jej maksymalny rozmiar po zapisaniu w UTF-8 wynosił 135 704 bajty. Ten pomiar obejmuje moduł źródeł i historię bez ekranu Androida oraz bez uruchomienia modelu.
