# Bob AI • równoległa integracja po 0.58

Punktem odniesienia są publiczne rewizje 6a1b484 (Android) i 8a39258 (Windows) z linii 0.59. Zachowujemy osobno zmiany obu platform. Do porównań z naszą pracą służy wspólna baza 1d64d02. Gałąź główna repozytorium pozostaje bez zmian.

| Gałąź | Zakres |
| --- | --- |
| work-bob/rozmowa | polska rozmowa, kontekst i odwoływanie błędnych wniosków |
| work-bob/internet | porównanie źródeł, przebieg odczytu i dokumentacja |
| work-bob/grafika | parametry modeli, Blender i materiały |
| work-bob/integracja | diagnostyka projektu, poprawki, pamięć RAM, testy, podłączenie do czatu |

Gałęzie zespołu nie zmieniają wersji, podpisu ani kanału wydania. Próby na emulatorze używają wyłącznie tymczasowej wersji testowej bez kluczy produkcyjnych. Żaden instalator nie jest udostępniany.

Dalsze prace równoległe nad wyborem wyników, językami GitHub, GLB, Commons i WAV pozostają po stronie dotychczasowych gałęzi bob/*. Zmiany wspólne w MainActivity.java i chat_agent.py integrujemy centralnie. Przy łączeniu należy zachować obsługę nowszych komend w obu plikach. Wyniki i instrukcje dla kolejnego integratora znajdą się w tym katalogu.
