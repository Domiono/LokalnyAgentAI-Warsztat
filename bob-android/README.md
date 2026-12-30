# Bob AI — Android 0.33

Oddzielny pakiet `pl.localagent.ai.bob`, wersja 33. Kontynuacja Boba 0.30 z tym samym prywatnym podpisem; nie usuwać poprzedniego Lokalnego Agenta AI 0.15. Kod bez modeli, binariów, kluczy i danych użytkownika.

## Własna przeglądarka

W panelu **WWW** wybierz **Otwórz wizualną przeglądarkę Boba** albo napisz do Boba „otwórz przeglądarkę”. Własny widok przeglądarki działa w odrębnym procesie aplikacji. Wyświetla publiczne HTML, CSS i zwykłe obrazy, pozwala wpisać adres lub hasło, przechodzić po linkach, cofać i odświeżać. Wyszukiwanie ogólne odbywa się w publicznej wyszukiwarce, nie we własnym indeksie całej sieci. **Do Boba** przenosi adres do ograniczonego, tekstowego czytnika, aby użyć odczytu w rozmowie. Przycisk **Zewnętrzna** jest dobrowolnym wyjściem do przeglądarki systemowej.

To izolowany podgląd publicznych treści, nie Chrome: JavaScript, formularze/logowanie, ciasteczka, prywatne IP, nietypowe porty, niebezpieczne adresy i pobieranie plików są wyłączone. Każde połączenie do zasobów publicznych jest ograniczone, używa sprawdzonego publicznego IPv4 i TLS. Część nowoczesnych stron może przez to nie wyglądać identycznie lub wymagać zewnętrznej przeglądarki. Bob nie otrzymuje automatycznie niezweryfikowanej treści ani nie klika w imieniu użytkownika. Nie wysyła kluczy i nie omija ograniczeń stron.

## Budowa bez podpisu

`ANDROID_HOME` z Platform 35 i Build Tools 36.0.0, JDK 17+, Python 3. `bash build-unsigned.sh [katalog natywnych bibliotek arm64-v8a]`. Bez opcjonalnych bibliotek powstaje APK kontrolne kompilacji, nie pełna aplikacja z modelem. Zgodne biblioteki llama.cpp b13368 muszą pochodzić z autoryzowanych źródeł. Pełne wydanie podpisuje właściciel prywatnie właściwym osobnym certyfikatem Bob AI. Nie publikować klucza ani hasła. Testy Java w `TestBrowserPolicy.java` i `TestVisualBrowser.java`.
Kod llama.cpp objęty dołączoną licencją MIT; repozytorium nie nadaje dodatkowej licencji do pozostałego kodu.

## Dodatkowe polskie modele

Bob 0.32 — dodatkowe polskie modele Bielik, bez automatycznego przełączania.
W Androidzie wybierz „Włącz polski model” w rozmowie lub „Wybierz polski model Bielik” w menu; Windows: wybór 6 lub 7. Oficjalny Bielik 1,5B v3.0 Q8 (1,70 GB) i Bielik 4,5B v3.0 Q8 (5,06 GB) są opcjonalnymi profilami rozmowy, licencja Apache 2.0. Pliki pobierają się tylko po Twoim zatwierdzeniu i są sprawdzane co do rozmiaru/SHA-256. Większy może nie wystartować, jeżeli zabraknie wolnego RAM; telefon fizycznie nie został sprofilowany. Istniejące modele nie są usuwane ani automatycznie wymieniane.
W rzeczywistych testach na GitHub CPU (16 odpowiedzi) Bielik 4,5B pisał płynniej po polsku niż Qwen3 4B, 1,5B był szybszy lecz częściej zmieniał postacie i powtarzał tekst. Oba nadal popełniają błędy i nie są gotowe do autonomicznych narzędzi. Wybierz 1,5B dla lekkiej rozmowy albo 4,5B dla lepszej polszczyzny po sprawdzeniu RAM. Programowanie i recepty modeli 3D nadal wymagają osobnego dotychczasowego profilu. Jawne bezpieczne odczyty publicznych stron, tekstury i zlecenia zdjęć działają niezależnie od modelu rozmowy.
163 testy Python; Java test dokładnych profili, zachowania wyboru i rozdzielenia trybu Qwen/Bielik. Kompilacja Android Java/DEX i zasobów, ten sam podpis i pakiet pl.localagent.ai.bob. Przeglądarka wizualna z 0.31 pozostaje w Androidzie. Wersja Windows przenośna zachowuje wcześniejszy czytnik publicznego internetu. Brak fizycznego testu telefonu lub Windows.

## Poprawka 0.33

Główna strona wizualna pochodzi wyłącznie z lokalnej pamięci jednego wcześniej zweryfikowanego publicznego dokumentu HTTPS. Usunięto nawigację data: blokowaną przez bezpieczny filtr zasobów. Status podglądu jest aktualizowany po zakończeniu renderowania, nie po samym pobraniu HTML.

### Bob 0.34
Własna przeglądarka: naturalne polecenie „otwórz stronę example.org w przeglądarce”, wstecz/dalej, klawiatura chowana po przejściu, wyszukiwanie hasła po przycisku Otwórz. Tryb publiczny bez JavaScript, logowania i danych prywatnych.

### Bob 0.35
Publiczne wyszukiwanie przez HTML DuckDuckGo, bez klucza. Gdy wyszukiwarka nie zwróci wyników, wyraźnie ograniczony odczyt tylko Wikipedii lub publicznych repozytoriów GitHub. Brak obejścia blokad, logowania, CAPTCHA i operacji za pośrednictwem wyników.

### Bob 0.36
Szerszy odczyt widocznej treści stron (2 MB, do 128 fragmentów), parser HTML jsoup 1.24.1 przypięty SHA i MIT. Odpowiedzi oparte na ostatnich odczytanych źródłach w ograniczonym zakresie: jawne ceny, kaucja, jeden dodatek i wariant bez dodatku, obliczenie skalowania rozdzielczości z warunkiem GPU/CPU. Gdy brak jednoznacznych faktów, pokazuje źródło zamiast zgadywać. Nie jest to ogólny model rozumowania; obliczenia są deterministyczne.

Bob 0.37: explicit bounded day and portion counts, contextual no-add-on followup, comparing scales; ambiguous counts refuse. No physical phone test.

Bob 0.38: „przeszukaj zapisane strony ...” uses locally retained public page excerpts, no network/LLM/storage expansion; respects context reset and clear history. Compact verified source buttons explicitly reread inside chat.

Bob 0.39: selected plain Polish public information questions automatically run one search and up to three real page reads. Quotes explicitly scoped, no fabricated synthesis, no model/tool execution from external data; no claim complete web index.
