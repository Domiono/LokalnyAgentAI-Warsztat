# Próba łączenia równoległych prac

Ta gałąź służy wyłącznie do testów wspólnej wersji w repozytorium. Zostawia bez zmian gałęzie bob/* i kod źródłowy w Bibliotece. Nie zawiera instalatora ani kluczy wydania.

## Punkt kontrolny 1

Połączono integrację 77985fe9 z liniami Android b80d7e28 i Windows 6d2ef201 do zmian PyPI i WAV włącznie. Git scalił obie wspólne ścieżki bez ręcznego rozwiązywania konfliktów. Lokalnie przeszło 503 testów Pythona, kompilacja źródeł i testów Java z API 35, rozmowy w Chromium i odczyty z kontrolowanych stron. Rzeczywiste środowiska Windows i Android weryfikują odrębne zadania w Actions.

Do dalszych prac użyj gałęzi work-bob/integracja jako źródła naszych zmian. W tej gałęzi sprawdzamy zgodność z bieżącym stanem prac równoległych. Porównaj nowsze wersje przed połączeniem, zachowując mechanizmy wydania i nazwy aplikacji z projektu bazowego.

## Punkt kontrolny 2

Integracja 220f35e6 oraz równoległe zmiany do WebP włącznie (Android d312500a i Windows 1fb839ad) dały po scaleniu 557 zaliczonych testów Pythona. Zakończyły się również kompilacje źródeł Java oraz próby rozmowy w Chromium, w tym zapis i cofanie poprawek, testy funkcji i lokalne opisy zdjęć. Dodatkowe kontrole Windows i emulatora są rozliczane oddzielnie. Wcześniejsza próba online Androida odtworzyła niepełny odczyt dokumentacji. Trwa rozróżnianie przyczyn sieciowych i problemów z widocznością elementów.

## Punkt kontrolny 3

Połączono integrację 5b2979b5 z kandydatami Android ef7c6d54 i Windows bdc77157, bez zmian w ich gałęziach i bez budowania wydania. Współistnieją wyszukiwarka katalogu, wskazówki kontekstowe oraz podgląd szkicu z sześciu stron. Potwierdzone lokalnie wyniki obejmują 567 testów Pythona, kompilację Java pod API 35 i testy rozmowy w Chromium. Próbę Androida i Windows rozliczamy według wyników Actions. Własne skrypty testowe kandydatów nadal są przypisane do ich oryginalnych gałęzi.

## Weryfikacja wspólnego kandydata

Włączono dokładne funkcjonalne wersje z notatki Pracusia. W drzewie 965ba19f są już ee0da40c i 50f5149e oraz oba zestawy skryptów bdc77157 i ef7c6d54. W przebiegu 52758907786 działania na żywych stronach przeszły na Windows i na emulatorze Androida, w tym odczyt dokumentacji Blendera i Godota, zatrzymanie i przywrócenie wcześniejszej kolejności. Testy zewnętrzne zależą od dostępności serwisów.

Uruchomiono dodatkową kontrolę 151 scenariuszy Windows oraz czterech grup Androida i aktualizacji z 0.58. Procedura używa osobnego pliku work-bob-candidates.yml, przypadkowego podpisu wyłącznie w maszynie testowej i nie zapisuje instalatora. Scenariusze pochodzą z przekazanych skryptów. Na Windowsie po błędzie wywoływane są też pozostałe scenariusze, a grupa ze zgłoszonym błędem nie może przejść. Pierwszy przebieg służy wykryciu niezgodności. Wynik należy odczytać z odpowiedniego zadania Actions.

W przebiegu 52760537040 skrypt aktualizacji próbował skopiować nieistniejący dziennik kompilacji 57. Pętla buduje wyłącznie wersje 58 i 59. W naszej gałęzi poprawiono odniesienie do tych dwóch dzienników i dodano niezależne ponowne uruchamianie wybranych grup. Testy aplikacji w pozostałych grupach trwają niezależnie od tego błędu skryptu.

## Punkt kontrolny 4

Przebieg 52761029758 potwierdził aktualizację Androida z 0.58 z zachowaniem historii, dostępu do folderu, lokalnych notatek i pliku częściowego pobierania. Wersja kontrolna Windows zachowała dane w próbie browser_upgrade059. W 52760537040 przeszło 147 ze 151 prób Windows. Dwie starsze próby PBR oczekiwały wcześniejszego potwierdzenia, jedna trafiła do nowszej obsługi npm, a próba Commons nie potwierdziła danych z serwisu. Test grupy 4 na Androidzie omyłkowo kasował tylko część wielowierszowego szkicu. Obecny test zaznacza całość i usuwa ją przed następnym poleceniem.

Połączono integrację 264c7703 z poprawionymi liniami Pracusia f04bcf32 i cb068350 oraz notatką e5220523. Lokalne sprawdzenie objęło 612 zaliczonych testów Pythona, kompilację wersji Android i 13 grup rozmowy w Chromium z syntetycznymi projektami. Zmiany Pracusia dotyczą rozdzielenia poprzednich i nowych form pytań o pakiety. Zespołowa poprawka PBR zachowuje wcześniejszy komunikat. Uruchomione ponownie grupy kandydatów nie pomijają kolejnych przypadków po zgłoszeniu błędu grupy. Wyniki należy zestawić z osobnymi zadaniami testów produktów.

W przebiegu 52764174939 przeszło 150 ze 151 dotychczasowych scenariuszy Windows. Zgodność potwierdzono ponownie dla wcześniejszych trybów PBR i npm, nowych npm i PyPI, testów aktualizacji z 0.58 i poprzednich prób interfejsu. Na Androidzie zaliczono 17 z 20 scenariuszy i odrębną aktualizację. Problemy dotyczyły Commons na obu platformach, odczytu npm na Androidzie i obsługi pola wielowierszowego w skrypcie katalogu Androida. Ostatni zrzut pokazał systemową podpowiedź dodania słowa do słownika po dotknięciu tekstu. Nowy test sprawdza istniejący fokus, zaznacza całość bez dodatkowego stuknięcia i weryfikuje opróżnienie pola.

Jedno dodatkowe wywołanie niezmienionego kodu kandydata na Windows w 52765909682 potwierdziło odpowiedź HTTP 200 w formacie JSON i odmowę na etapie parsowania. Kolejna próba 52766149737 na innym wykonawcy dała pięć pozycji z metadanymi. Nie odtworzono stałej przyczyny odmowy. W próbie diagnostycznej nie zmieniono adresu, nagłówków ani mechanizmu zapytań i nie zapisano treści odpowiedzi.

## Punkt kontrolny 5

W powtórzeniu 52766628139 na tej samej wersji aplikacji przeszło 21/21 nowych scenariuszy Windows i 5/5 scenariuszy czwartej grupy Androida, w tym katalog. W grupie pierwszej Androida zaliczono 4/5. Nie udało się potwierdzić metadanych Commons. Kolejne scenariusze wykonują się mimo pojedynczego błędu i zachowują status niepowodzenia grupy.

Gałąź korzysta z przekazania 1c33df1 oraz pięciu plików próby Pracusia 4ada727, której bazą było eeae2028. Zachowano próbę standardowej recepty JSON wraz z rzeczywistym zapisem w Androidzie, odczytem na Windows i weryfikacją wymiarów modelu z Blendera. Po niej dodano oddzielny test materiału PBR do tego samego szkicu. Oba pliki powstają w systemowym oknie zapisu. Sprawdzane są bajty, struktura map, działanie odmowy przed renderem i zawartość gotowego modelu.

Próba łączenia 473ea10a z ostatnim kodem Pracusia przeszła lokalnie 665 testów Pythona, kompilację i próbę rozmowy w 19 grupach. Dodatkowo połączono 85d033fb i 73e76660. Włączają opis źródła odpowiedzi z pamięci, kodowanie tekstów, edycję i powrót do poprzedniego szkicu, mapy PBR, korektę pojedynczego oczekiwanego wyniku i porównanie zaliczeń dla projektu. Poprawiono też sprawdzanie odpowiedzi „6” na „A 360?” w automatyzacji. Stan wydania pozostaje bez zmian.

## Wspólny przebieg testów

Do gałęzi kontrolnej dołączono integrację 2852727c. Na tej samej wersji źródeł uruchamiane są cztery odrębne zadania Actions z podziałem na wykonawców.

| Zestaw | Zakres |
| --- | --- |
| work-bob-ci | 25 zestawów rozmowy Androida, praca z publiczną siecią oraz 100 kolejnych wiadomości. Windows uruchamia testy języka, Chromium, Blendera i Godota. |
| work-bob-candidates | Testy zachowania starszych i nowszych poleceń Pracusia oraz aktualizacji z 0.58. |
| work-bob-lifecycle | Start i zatrzymanie lokalnego procesu, odwołanie generowania w trakcie, użycie narzędzi przy załadowanym modelu. |
| bob-joint-transfer-059 | Plik ze szkicem, osobny ZIP z mapami PBR i sprawdzenie grafiki w Blenderze. |

Zespoły odtwarzają wstępnie te same dane w zwykłej JVM i na Linuksie. Wyjątkiem jest test zarządzania obrazami TestPreviewBudget059. Używa prawdziwych klas BitmapFactory oraz LruCache i wymaga Androida. O wynikach prób docelowych decydują dzienniki poszczególnych zadań, w tym ponowienia po błędach. Nie należy dodawać do siebie powtórzeń tych samych testów jako nowych usprawnień.
