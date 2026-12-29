# Bob AI — Android 0.30

Osobna aplikacja Android, `pl.localagent.ai.bob`, kompatybilny ARM64, minimum Android 9. Kod użytkownika udostępniony na osobnej gałęzi warsztatu. Nie ma tutaj modeli GGUF, prywatnych danych, kluczy, tokenów, rozmów, APK ani binariów. Port 17 jest odrębnym projektem. Nie zmieniaj identyfikatora pakietu starego programu, aby nie utracić danych.

## Internet Boba

Przycisk **WWW** otwiera wbudowany czytnik publicznego internetu. Wpisz HTTPS lub domenę, wybierz wyszukiwanie w Wikipedii/GitHubie/ogólnym źródle (eksperymentalne Tavily keyless), kliknij znaleziony link. Nie ma własnego indeksu całej sieci. Gdy strona wymaga JavaScriptu, logowania lub wyszukiwarka odmawia dostępu, przycisk pełnej przeglądarki otwiera jawnie wybrane zadanie w zewnętrznej aplikacji. Nie wykonuje obcego kodu w czacie. **Do rozmowy** zapisuje potwierdzony odczyt i linki; następnie można np. napisać „znajdź na tej stronie cennik”. Pytania o treść dotyczą wyłącznie odczytanych fragmentów. Wyszukiwanie i odczyty nie wymagają lokalnego modelu tekstowego.

Przeglądanie prywatnych stron, logowanie, wprowadzanie haseł i operacje w serwisach nie są częścią tego czytnika. Model oraz dostęp do warsztatu trzeba raz skonfigurować w nowej aplikacji osobno; jej dane są oddzielone od poprzedniego pakietu.

## Budowa bez podpisu

`ANDROID_HOME` z Android SDK Platform 35 i Build Tools 36.0.0, JDK 17+; Python 3. Uruchom `bash build-unsigned.sh [katalog natywnych bibliotek arm64-v8a]`. Bez opcjonalnych bibliotek powstaje wyłącznie APK kontrolne do testu kompilacji, nie pełna aplikacja z modelem. Przy prawidłowych zgodnych bibliotekach llama.cpp b13368, w tym `libagent_server.so` (program `llama-server`), skrypt umieszcza je w pakiecie. Użyj wyłącznie własnych autoryzowanych binariów lub odpowiedniego oficjalnego wydania. Nie publikuj podpisu ani klucza. Podpisuj pełne wydanie prywatnie tym samym własnym certyfikatem.

Kod llama.cpp objęty dołączoną licencją MIT; repozytorium nie nadaje dodatkowej licencji do pozostałego kodu.
