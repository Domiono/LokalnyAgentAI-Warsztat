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

## Zrealizowane testy lokalne

Stan po dodaniu kontroli cytatów. Testy w środowisku Linux obejmowały kod wersji Windows i kod Androida. Wyniki na docelowych systemach należy rozliczyć oddzielnie z logów integracji.

- Python uruchomiony poleceniem **python3 -m unittest discover -s tests** z bob-python. Przeszło 379 testów z 380, jeden pominięty.
- Kompilacja źródeł z Android SDK, jsoup 1.24.1 i poziomem języka Java 8. Na JVM przeszło 14 klas. TestResearchAudit059, TestFormatSupport059, TestResearchMatch059, TestResearchTrace059, TestDocsLookup059, TestResearchRead059, TestBrowserPolicy, TestFormatExtraction, TestGroundedSource, TestResearchChecks059, TestOfficialDocs, TestResearchPolicy, TestResearchPreviewTrace oraz TestNaturalResearch053.
- Chromium z Playwright uruchomił prawdziwe okno lokalnego czatu i podstawione odpowiedzi HTTP w browser_work_internet.py. Test obejmował liczby 4 i 8 GB, niewidoczny tekst 99 GB, numerację [S#], odpowiedzi, możliwość powrotu do pierwszego podglądu oraz brak dodatkowego odczytu podczas sprawdzania S2.
- Dodatkowy przebieg **python3 browser_work_internet.py --zrodla** objął 7 kolejnych poleceń z qa-work/zrodla.json i dokładnie dwa odczyty. Sprawdza wskazanie błędnego numeru, poprawny cytat, próbę potwierdzenia niewidocznego tekstu, zachowanie cytatu po podsumowaniu i pominięcie wpisanego tekstu w historii. Próby na JVM i w Pythonie obejmują też odmienne kwoty, części słowa, wielkość liter, brak sygnatury cytatu i zamienione adresy.\n- Oddzielna seria testów Chromium przed poprawką rekomendacji objęła też podgląd, postęp, porównanie, wskazanie pary adresów, liczbę prób, odczyt zapisanych źródeł, ograniczenie do witryny, podsumowanie wszystkich rund, kolejną rundę i wznowienie.
- W tym środowisku bezpośrednie rozwiązywanie nazwy docs.python.org przez klienta Boba zakończyło się błędem DNS. Polityka połączeń pozostała włączona. Przez dostępny kanał HTTPS pobrano 13 publicznych stron oraz indeksy dokumentacji. Odłączone od sieci testy obu czytników wykryły 45 z 45 poszukiwanych definicji wyjątków (15 w każdej z 3 wersji Pythona). Próba z rzeczywistymi indeksami Blendera i Godota znalazła dwie właściwe strony. Oba czytniki potwierdziły komplet trzech wymaganych zdań. Strona z uwagą o braku obsługi tekstur w starszej wersji nie potwierdziła zalecenia. Te testy weryfikują odczyt danych i budowę odpowiedzi, pełna łączność aplikacji wymaga osobnego sprawdzenia.

## Wskazówki dla integratora

- Połączyć wywołania DocsLookup059 i docs_lookup059 z obsługą czatu przed DirectCompare055 oraz direct_compare055. Podgląd postępu wymaga wywołania ResearchPreviewTrace.caption i odpowiedniej etykiety w interfejsie Windows.
- Dodać obsługę ResearchAudit059 i research_audit059 przed ogólnymi narzędziami. Użyć właściwości history() prośby zamiast treści wklejonego cytatu.\n- Androidowy test interfejsu używa **qa-research059-inject.py** tylko w jednorazowej kopii kodu testowego, z ustawionym BOB_TEST_ONLY=1 i argumentem --test-only. Skrypt zna trzy adresy w example.org. Nie uruchamiać go w drzewie wydania.
- W gałęzi nie ma pobranych dokumentów, danych prywatnych, kluczy, binariów ani nowego APK.
