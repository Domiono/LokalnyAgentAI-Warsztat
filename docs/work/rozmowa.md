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
