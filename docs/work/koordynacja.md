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

## Jak odtworzyć połączenie

1. Zacznij od [zmian zespołu](https://github.com/Domiono/LokalnyAgentAI-Warsztat/tree/work-bob/integracja). Współpracownicy mają oddzielne gałęzie. Wszystkie potrzebne wywołania w MainActivity.java, chat_agent.py i gui.py znajdują się już w integracji. Nie nakładaj osobno tych samych poprawek z gałęzi wykonawczych.
2. [Próba zgodności](https://github.com/Domiono/LokalnyAgentAI-Warsztat/tree/work-bob/zgodnosc) łączy kod z kolejnymi zmianami Pracusia. Obejmuje jego zmiany obsługi npm i PyPI, poprzedni test standardowego JSON oraz test dodatkowego archiwum czterech map. To punkt do sprawdzenia i przeniesienia do projektu wydania. Nie wysyła automatycznie żadnego instalatora.
3. Porównaj stan z najnowszym przekazaniem bob/pracus-handoff-0.59. Zachowaj konfigurację wydania, podpis, identyfikator aplikacji, oryginalną bazę pamięci, nazwy modeli i ewentualne nowsze mechanizmy instalacji. Wspólny warsztat testowy nie jest pełnym archiwum dystrybucyjnym. Nie przenoś do wydania ustawień emulatora, kontrolek wstrzykiwanych do testów, plików Test* ani tymczasowych certyfikatów.
4. Sprawdź wspólnie [rozmowę](rozmowa.md), [internet](internet.md), [grafikę](grafika.md) i [programowanie, modele oraz interfejs](koordynator.md). Numery robocze z dzienników modułów dotyczą historii lokalnej. Do pobrania kodu użyj pełnych gałęzi i identyfikatorów z GitHuba. Pomiary modeli znajdują się [oddzielnie](https://github.com/Domiono/LokalnyAgentAI-Warsztat/tree/work-bob/proby-modeli). Nie wymagają dodania wag do aplikacji.
5. Przy wprowadzaniu dalszych zmian w kodzie powtórz odpowiednie zestawy. Do końcowej oceny nadal potrzebne są właściwe urządzenie ARM64 i docelowa konfiguracja Windows. Sprawdź szczególnie wolny RAM po uruchomieniu, odtworzenie rozmowy po ubiciu procesu przez system, uprawnienie do folderu i działanie lokalnego Blendera.

## Odtwarzanie dowodów

Polecenie `python qa-work/validate_cases059.py` sprawdza pytania przed startem emulatorów. W próbach okna rozmowy test odróżnia pełną odpowiedź liczbową od fragmentu treści pytania. Po oznaczonych krokach proces jest uruchamiany ponownie z zachowaną bazą lub preferencjami. Sprawdzane są zarówno ekran, jak i zapisana odpowiedź. Próbki programistyczne sprawdzają plik przed operacją i po niej, łącznie z zakończeniami wierszy.

Aby porównać obie platformy, rozpakuj dzienniki z tego samego przebiegu Actions i wywołaj `python qa-work/compare_turns059.py katalog_dziennikow` w odpowiadającej wersji źródeł. Skrypt sprawdza numer i skrót pytania. Porównuje skróty pełnych odpowiedzi po ujednoliceniu CRLF i LF. Przy różnicach podaje numer przypadku i długości. Przykładowo dostępne przyciski, ścieżki projektu i czynności wykonywane przez komputer mogą się różnić. Identyczność tekstu nie potwierdza prawdziwości odpowiedzi. Przechwycone strony oraz pomiary obciążenia mają odrębne testy. Do testów stosuj puste środowiska z danymi syntetycznymi.
