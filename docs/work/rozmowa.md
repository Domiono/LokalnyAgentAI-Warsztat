# Rozmowa i pamięć Boba 0.59

Zmiany z gałęzi `work-bob/rozmowa` są przeznaczone do wspólnego drzewa Androida i Windows. Główne punkty wejścia w `MainActivity.java` i `chat_agent.py` łączy koordynator. Próby pełnego czatu wymagają tych punktów wejścia.

## Co działa lokalnie

| Zakres | Przykład działania | Zabezpieczenie |
|---|---|---|
| Przeliczanie i daty | „Przelicz 180 litrów na godzinę na litry na minutę. Podaj tylko liczbę.” daje `3`. „A 240?” daje `4`. „A z jednostką?” powtarza pełny wynik. | Bob zachowuje ostatni prawidłowy wynik narzędzia. Niezgodne wielkości zgłasza użytkownikowi. Nie zgaduje jednostek na podstawie przypadkowych liczb z rozmowy. |
| Sprawdzone rozwiązania | „Pokaż sprawdzone rozwiązania dla PBR” wskazuje pochodzenie lokalnego wyniku. „Odrzuć rozwiązanie 1” usuwa wskazówkę z kolejnych podpowiedzi. „Pokaż odrzucone rozwiązania” i „Przywróć rozwiązanie 1” przywracają ją po potwierdzeniu numeru. | Ręczne notatki i wyniki bez potwierdzenia nie trafiają do zestawienia sprawdzonych rozwiązań. Odrzucenie nie kasuje dowodu. Nie zachodzi trening wag modelu. |
| Dane użytkownika | „Jak mam na imię?” korzysta z osobistej notatki. „Jak masz na imię?” pyta o asystenta. Przy dwóch różnych zapisanych imionach Bob prosi o wskazanie właściwego wpisu. | Korekta i usunięcie skutecznie zmienionego wpisu wyznaczają początek kontekstu dla modelu. Wcześniejsze wiadomości pozostają widoczne na ekranie. |
| Zmiana tematu | „Zacznijmy od nowa” odcina starsze wiadomości, przy zachowaniu osobistych notatek. Pomyłki kolejności liter w prostych pytaniach, np. „Jak się nazyawm?”, mają ograniczoną korektę. | Bob wymaga dokładnego polecenia przy zapisie i usuwaniu. „Zmieńmy temat, co to jest fotosynteza?” nadal trafia do obsługi nowego pytania. |
| Odczyt projektu | Po „Pokaż wiersze 1–2 w pliku mathdemo.py” można zapytać „Co robi ten fragment?”, „Jakiego narzędzia użyłeś?”, „A kolejne 3 wiersze?” i „Który to plik?”. | Bob sprawdza projekt i zgodność wersji pliku przed dalszym odczytem. Nie uruchamia kodu ani go nie zapisuje. Lokalnie rozpoznaje proste definicje i wyrażenia zwracane w plikach Python i GDScript. |
| Pisanie | „Napisz opis lasu w pięciu słowach” i „Napisz jedno krótkie zdanie o lesie” trafiają do tekstu twórczego. Kolejne „Jeszcze krócej” wymaga poprzedniej odpowiedzi tego typu. | „Napisz funkcję zwracającą tekst” i „Napisz do pliku” nie uruchamiają tego trybu. |

## Długość krótkiego tekstu

Bob sprawdza jawne wymagania, np. „w pięciu słowach” i „do 5 słów”. Liczy wyrazy bez samotnych znaków interpunkcyjnych. Wyrazy z łącznikiem, apostrofem i liczby dziesiętne liczy pojedynczo. Polecenia z przedziałami, niejednoznacznymi liczbami lub cytowaną instrukcją nie wymuszają długości. Jeśli krótka odpowiedź nie spełnia warunku, Bob prosi o najwyżej jedną korektę. W razie niepowodzenia pokazuje pełny tekst z informacją o wyniku albo zgłasza brak poprawnej wersji.

W zarządzanym profilu Bielika 1,5B druga próba krótkiego, samodzielnego opisu może użyć gramatyki tekstowej GBNF. Reguła ogranicza liczbę wyrazów od 3 do 12. Powstaje wyłącznie ze stałych elementów i zatwierdzonej liczby. Nie ma narzędzi wykonawczych. Bob odrzuca m.in. odpowiedzi z pętlą liter, urwanym spójnikiem, technicznym komentarzem i powtórzeniami. Kontrola długości nie rozstrzyga, czy tekst jest na temat i ma poprawny styl.

### Próby z rzeczywistym Bielikiem

Lokalne testy eksperymentalne działały w Linuksie na istniejących wagach Bielika 1,5B Q8 i serwerze llama.cpp b13368, z dwoma wątkami, oknem 2048 tokenów i partią 64. Były to próby na syntetycznych poleceniach. Szybkość współdzielonego procesora nie jest miarą szybkości telefonu.

| Badanie | Zaobserwowany wynik |
|---|---|
| 16 prób dla każdego z czterech wariantów pierwszej instrukcji, z tymi samymi ziarnami dla porównywanych wariantów | Dokładnie 5 słów uzyskały odpowiednio 5, 6, 2 i 5 odpowiedzi. Samo przestawienie instrukcji nie rozwiązało problemu. |
| Dziesięć błędnych szkiców i trzy sposoby poproszenia o poprawkę | Zwykła prośba dała jeden pozorny sukces po doliczeniu komentarza o dodanych słowach. Numerowanie dało 8 zgodnych długości, ale często z powtórzeniami i złą składnią. Trzy warianty w jednym wywołaniu nie dały użytecznej przewagi. Numerowanie i trzy warianty odrzucono. |
| Oddzielna próba parametrów GBNF z 12 krótkimi opisami na wariant | Temperatura 0,0 przeszła wstępne kontrole w 11 z 12 prób. Dla 0,2 i 0,4 było to po 10 z 12. Wybrano 0,0 wyłącznie dla korekty z gramatyką. |
| Pierwsza próba pełnej ścieżki `State.chat.send` przed obniżeniem temperatury | 10 z 12 odpowiedzi spełniło warunek liczbowy. Dwie sztuczne poprawki zostały odrzucone. Jedno skrócenie zmieniło temat mimo właściwej liczby wyrazów. |

## Zapisane próby modułów

| Próba | Wynik lokalny |
|---|---|
| `python qa-work/check_dialogue059.py` | 10 388 przykładów w Pythonie i JVM. Zgodne wartości i kontekst dat oraz jednostek po poprawce rozróżnienia wata i przyimka „w”. |
| `python qa-work/check_conversation059.py --jar <ścieżka-do-org.json>` | 5262 przypadki zgodne w obu implementacjach. Zawierają polskie znaki, rozdzielone znaki diakrytyczne, odstępy, odmowy, literówki i przesuwne okna historii. |
| `python qa-work/desktop_resume059.py` | Playwright z Chromium w Linuksie potwierdził 46 najnowszych odpowiedzi w 11 kolejnych uruchomieniach procesu. Kontrole SQLite potwierdziły limit 40 wiadomości, zachowane notatki po wyczyszczeniu rozmowy i ich usunięcie po wyraźnym poleceniu. |
| Pliki o tej samej nazwie w dwóch projektach | Po ponownym otwarciu kontynuacja przeszła w pierwszym projekcie. Po zmianie projektu i zmianie treści tego samego pliku Bob zażądał ponownego wskazania pliku. |

Próby działają na syntetycznych notatkach, osobnych bazach i plikach testowych. Lokalny test JVM używa implementacji `org.json` z Androida. Wyniki Windows oraz emulatora Androida należy odczytać z testów wspólnego drzewa. Praca na osobistym urządzeniu użytkownika nie była częścią tych prób.

## Odtworzenie po integracji

1. W `bob-python` uruchomić `python -B -m unittest discover -s tests`. Test porównujący identyfikatory Androida wymaga źródeł w `bob-python/android`.
2. W katalogu głównym uruchomić `python qa-work/desktop_ui.py rozmowa kontekst`, a następnie `python qa-work/desktop_resume059.py`. Oba polecenia wymagają Playwright i Chromium.
3. Na jednorazowym emulatorze z kodem testowym uruchomić `python3 qa-work/android_ui.py kontekst` i następnie `python3 qa-work/android_resume059.py --with-project`. Druga próba korzysta z już nadanego dostępu do testowego katalogu BobQA.
4. W środowisku testowym przygotowanym przez workflow Androida można wykonać `python3 qa-work/check_conversation059.py --android`. Używa tej samej listy pytań co próba z JVM.
