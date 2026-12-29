# Bob AI — Android 0.31

Oddzielny pakiet `pl.localagent.ai.bob`, wersja 31. Kontynuacja Boba 0.30 z tym samym prywatnym podpisem; nie usuwać poprzedniego Lokalnego Agenta AI 0.15. Kod bez modeli, binariów, kluczy i danych użytkownika.

## Własna przeglądarka

W panelu **WWW** wybierz **Otwórz wizualną przeglądarkę Boba** albo napisz do Boba „otwórz przeglądarkę”. Własny widok przeglądarki działa w odrębnym procesie aplikacji. Wyświetla publiczne HTML, CSS i zwykłe obrazy, pozwala wpisać adres lub hasło, przechodzić po linkach, cofać i odświeżać. Wyszukiwanie ogólne odbywa się w publicznej wyszukiwarce, nie we własnym indeksie całej sieci. **Do Boba** przenosi adres do ograniczonego, tekstowego czytnika, aby użyć odczytu w rozmowie. Przycisk **Zewnętrzna** jest dobrowolnym wyjściem do przeglądarki systemowej.

To izolowany podgląd publicznych treści, nie Chrome: JavaScript, formularze/logowanie, ciasteczka, prywatne IP, nietypowe porty, niebezpieczne adresy i pobieranie plików są wyłączone. Każde połączenie do zasobów publicznych jest ograniczone, używa sprawdzonego publicznego IPv4 i TLS. Część nowoczesnych stron może przez to nie wyglądać identycznie lub wymagać zewnętrznej przeglądarki. Bob nie otrzymuje automatycznie niezweryfikowanej treści ani nie klika w imieniu użytkownika. Nie wysyła kluczy i nie omija ograniczeń stron.

## Budowa bez podpisu

`ANDROID_HOME` z Platform 35 i Build Tools 36.0.0, JDK 17+, Python 3. `bash build-unsigned.sh [katalog natywnych bibliotek arm64-v8a]`. Bez opcjonalnych bibliotek powstaje APK kontrolne kompilacji, nie pełna aplikacja z modelem. Zgodne biblioteki llama.cpp b13368 muszą pochodzić z autoryzowanych źródeł. Pełne wydanie podpisuje właściciel prywatnie właściwym osobnym certyfikatem Bob AI. Nie publikować klucza ani hasła. Testy Java w `TestBrowserPolicy.java` i `TestVisualBrowser.java`.
Kod llama.cpp objęty dołączoną licencją MIT; repozytorium nie nadaje dodatkowej licencji do pozostałego kodu.
