# Próba łączenia równoległych prac

Ta gałąź służy wyłącznie do testów wspólnej wersji w repozytorium. Zostawia bez zmian gałęzie bob/* i kod źródłowy w Bibliotece. Nie zawiera instalatora ani kluczy wydania.

## Punkt kontrolny 1

Połączono integrację 77985fe9 z liniami Android b80d7e28 i Windows 6d2ef201 do zmian PyPI i WAV włącznie. Git scalił obie wspólne ścieżki bez ręcznego rozwiązywania konfliktów. Lokalnie przeszło 503 testów Pythona, kompilacja źródeł i testów Java z API 35, rozmowy w Chromium i odczyty z kontrolowanych stron. Rzeczywiste środowiska Windows i Android weryfikują odrębne zadania w Actions.

Do dalszych prac użyj gałęzi work-bob/integracja jako źródła naszych zmian. W tej gałęzi sprawdzamy zgodność z bieżącym stanem prac równoległych. Porównaj nowsze wersje przed połączeniem, zachowując mechanizmy wydania i nazwy aplikacji z projektu bazowego.
