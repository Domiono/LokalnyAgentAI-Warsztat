# Próba łączenia równoległych prac

Ta gałąź służy wyłącznie do testów wspólnej wersji w repozytorium. Zostawia bez zmian gałęzie bob/* i kod źródłowy w Bibliotece. Nie zawiera instalatora ani kluczy wydania.

## Punkt kontrolny 1

Połączono integrację 77985fe9 z liniami Android b80d7e28 i Windows 6d2ef201 do zmian PyPI i WAV włącznie. Git scalił obie wspólne ścieżki bez ręcznego rozwiązywania konfliktów. Lokalnie przeszło 503 testów Pythona, kompilacja źródeł i testów Java z API 35, rozmowy w Chromium i odczyty z kontrolowanych stron. Rzeczywiste środowiska Windows i Android weryfikują odrębne zadania w Actions.

Do dalszych prac użyj gałęzi work-bob/integracja jako źródła naszych zmian. W tej gałęzi sprawdzamy zgodność z bieżącym stanem prac równoległych. Porównaj nowsze wersje przed połączeniem, zachowując mechanizmy wydania i nazwy aplikacji z projektu bazowego.

## Punkt kontrolny 2

Integracja 220f35e6 oraz równoległe zmiany do WebP włącznie (Android d312500a i Windows 1fb839ad) dały po scaleniu 557 zaliczonych testów Pythona. Zakończyły się również kompilacje źródeł Java oraz próby rozmowy w Chromium, w tym zapis i cofanie poprawek, testy funkcji i lokalne opisy zdjęć. Dodatkowe kontrole Windows i emulatora są rozliczane oddzielnie. Wcześniejsza próba online Androida odtworzyła niepełny odczyt dokumentacji. Trwa rozróżnianie przyczyn sieciowych i problemów z widocznością elementów.

## Punkt kontrolny 3

Połączono integrację 5b2979b5 z kandydatami Android ef7c6d54 i Windows bdc77157, bez zmian w ich gałęziach i bez budowania wydania. Współistnieją wyszukiwarka katalogu, wskazówki kontekstowe oraz podgląd szkicu z sześciu stron. Potwierdzone lokalnie wyniki obejmują 567 testów Pythona, kompilację Java pod API 35 i testy rozmowy w Chromium. Próbę Androida i Windows rozliczamy według wyników Actions. Własne skrypty testowe kandydatów nadal są przypisane do ich oryginalnych gałęzi.
