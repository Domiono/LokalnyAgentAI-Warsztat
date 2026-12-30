# Grafika i modele 3D w warsztacie 0.59

Wkład do wspólnego wydania. Nie zawiera osobnego APK, modelu AI, plików użytkownika ani kluczy. Do obliczeń służą istniejące narzędzia Boba, biblioteki standardowe Pythona i Androida oraz zainstalowany Blender. GitHub i zewnętrzne generatory nie uczestniczą w opisanych poniżej testach renderowania.

## Co można sprawdzić w rozmowie

| Polecenie | Oczekiwany efekt |
| --- | --- |
| Wymodeluj lokalnie drewnianą ławkę 130×55×83 cm | Obie aplikacje przygotowują receptę. Wymiary całego obiektu obejmują oparcie. Na Androidzie można zapisać JSON, na komputerze również wskazać Blender i zatwierdzić render. |
| Zrób model 3D stołu 120×70 cm | Bob prosi o trzeci wymiar. Nie odgaduje wysokości. |
| Pokaż ostatni model 3D | Bob ponownie sprawdza istniejące archiwum i podgląd w historii. Nie rozpoczyna nowego zadania. |
| Zrób teksturę PBR metalu 256 | Cztery powtarzalne mapy lokalne o rozmiarze 256 × 256. |
| Pokaż ostatni materiał PBR na kuli | Bob wczytuje poprzedni komplet map i pokazuje oświetloną kulę. |
| Pokaż ostatni materiał PBR na kuli ze światłem z prawej | Zmienia się kierunek oświetlenia. Kolor, normalne, wysokość i szorstkość pochodzą z tego samego zestawu. |

## Zmiany i punkty integracji

- Współrzędne i rozmiary dziewięciu rekwizytów odpowiadają pełnym wymiarom z polecenia. Naprawiono m.in. podparcie środka siedziska, przebijające się nogi i deski, wnękę donicy, opaski skrzyni i klosz latarni.
- Polecenia Blendera obsługują polski przecinek dziesiętny oraz mm, cm i m. Rozróżniane są prośby o szybki szkic, sam temat zdjęcia i jawny wybór obsługiwanego narzędzia.
- Lokalna recepta przechodzi walidację także przy wznowieniu. Android zapisuje JSON dopiero po wyborze pliku i porównuje ponownie odczytane bajty. Windows uruchamia dołączony skrypt po wskazaniu zaufanego programu i potwierdzeniu. Polecenia lokalne nie wymagają GitHuba.
- Do dystrybucji komputerowej przywrócono brakujący skrypt Blendera. Zapisuje model, scenę, podgląd i mapy przy użyciu przenośnych nazw. Tekstury są też osadzone w modelu. Blender nie dodaje ścieżki sceny do metadanych podglądu.
- Tekstury drewna, kamienia, metalu i tkaniny mają wspólne źródło detali dla map PBR i Blendera. Kolor, relief oraz szorstkość reagują na ten sam wzór. Naprawiono regularną siatkę widoczną na kamieniu i pasy na metalowych cylindrach. Układ UV uwzględnia długość deski, zaokrąglenie słupka i płaskie końcówki cylindra.
- Podgląd w Blenderze wykorzystuje perspektywę z ogniskową 80 mm, automatyczny kadr z narożników wszystkich części, miękkie światło główne, wypełnienie i chłodne odbicie na krawędzi. Oświetlenie i podłoga są w osobnej kolekcji poza wyeksportowanym modelem.
- Osiem presetów PBR korzysta ze wspólnej metody próbkowania. Wymiar, ziarno, kolor i szorstkość są uwzględniane na obu platformach. Nowe mapy różnią się od tych z poprzedniego generatora. Zapisane wcześniej pliki pozostają bez zmian. Python trzyma jedną tablicę zmiennoprzecinkową zamiast trzech, co przy 1024² oszczędza 8 MiB na tym etapie.
- Kula podglądowa 320 × 320 działa lokalnie i wykorzystuje odczytane, sprawdzone mapy. Przywracanie materiału na komputerze odczytuje tylko jedną paczkę z SQLite. Android nie łączy skompresowanych bloków w osobny bufor. Uszkodzony podgląd, błędna suma kontrolna, niepełny materiał albo reset kontekstu zatrzymują wznowienie.

## Lokalne dowody testów

Poniższe wyniki dotyczą Linuksa z Blenderem 4.3.2, Chromium i JVM z implementacją org.json z Androida. Kompilację aplikacji sprawdzono względem android.jar. To odrębne pomiary od natywnych prób Windows i emulatora Androida w raporcie zespołu.

| Zakres | Wynik |
| --- | --- |
| Geometria przed eksportem | Po 81 recept w Pythonie i Javie. Dla każdej nazwy przetestowano rozmiar domyślny oraz osiem kombinacji skrajnych parametrów. Sprawdzono kontakt powierzchni, spójność i pełne gabaryty. |
| Rzeczywiste rendery Blender | Dziewięć podstawowych modeli przeszło kontrolę po naprawie przenośności. W kolejnej serii obejrzano 16 kombinacji materiału, koloru i wielkości, dziewięć wariantów po zmianie detali i cztery ujęcia po zmianie perspektywy. Wszystkie 29 archiwów z tej serii odczytano również przez kod podglądu Androida na JVM z limitem sterty 40 MiB. |
| Powtarzalność map | Dla ośmiu presetów porównano po cztery surowe mapy przy rozdzielczościach 256, 512 i 1024. Przy 1024 poprawiono jedno zaokrąglenie składowej normalnej cegły. Powtórzenie wykazało zgodność wszystkich 32 buforów tej rozdzielczości. |
| Podgląd materiału | Sprawdzono 16 wizualizacji ośmiu materiałów pod dwoma kątami. Testy automatyczne mierzą m.in. przeniesienie odblasku, brak nowego katalogu materiału oraz odmowę po uszkodzeniu lub wyczyszczeniu kontekstu. |
| Integracja rozmowy | Chromium lokalnie wykonało 8/8 poleceń z pliku grafika.json na kopii zintegrowanego drzewa. Testy Python test_pbr*.py dały 8/8, test_surface_detail059.py 3/3. JVM ukończyła TestSurfaceDetail059 i TestPbrSphere059. |

Nie włączono opcji OpenImageDenoise. Lokalna dystrybucja Blendera zwróciła błąd braku obsługi. Zostawiono adaptacyjne próbkowanie Cycles na CPU. Kula jest przybliżonym podglądem do oceny materiału. Wygląd w docelowym silniku zależy również od oświetlenia, mapowania UV i ustawień koloru.

## Odporność na przerwanie renderowania

Blender dostaje zatwierdzoną kopię recepty w katalogu roboczym. Przed przeniesieniem wyniku Bob sprawdza jego kompletność i zgodność z tą receptą. Po błędzie lub przekroczeniu czasu zachowuje szkic do ponownego potwierdzenia. Jeżeli pliki zostały już zapisane, ale zabrakło zatwierdzenia rozmowy w bazie, przy kolejnym wejściu można odzyskać gotowy wynik. Bob porównuje sumy zapisanych plików z potwierdzeniem i nie uruchamia wówczas Blendera.

- Cztery próby w test_render_retry059.py obejmują przerwanie procesu, niepełny zapis, zmianę danych, odmowę pakowania i błąd bazy. To kontrolowane próby z podstawionym wywołaniem procesu.
- Zainstalowany Blender wykonał render ławki w test_blender_local059.py. Oba testy przeszły, włącznie z kontrolą osadzenia tekstur i wyszukaniem śladu prywatnego katalogu.
- W grafika_blender_ui.py Chromium sprawdziło wejście do rozmowy, zapis JSON, brak ścieżki, odmowę zgody, zatwierdzenie, obraz i archiwum. Po przywróceniu samej bazy do stanu sprzed renderu odzyskano model z dysku. Plik raportu pozostał bez zmian i nie powstało drugie zadanie. Test wymusza przejście przez pustą stronę, aby za każdym razem wczytać dokument i historię od nowa.

Przy zapisie map PBR obie aplikacje najpierw porównują ponownie odczytane bajty w roboczym katalogu. Zestaw staje się dostępny dopiero po zakończeniu zapisu wszystkich map i raportu. TestMaterialRetry059 oraz dwa przypadki z test_material_retry059.py potwierdziły obsługę błędu podczas zapisu, ponowienie i ochronę istniejących plików. Powtórzono testy kuli i zgodności map.

## Dłuższa próba trwałości i czasu

Próby uruchamia się jawnie. W repozytorium po integracji służą do tego pliki `qa-work/graphics_stress059.py` i `qa-work/GraphicsStress059.java`. Wszystkie dane wejściowe są syntetyczne. Test usuwa swój katalog roboczy po zakończeniu.

- Dla zaufanego Blendera wskazanego przez `BOB_QA_BLENDER` użyto `python qa-work/graphics_stress059.py --drafts 120 --max-size 1024`. Bez tej zmiennej część z Blenderem jest jawnie pomijana.
- Klasę `pl.localagent.ai.GraphicsStress059` skompilowano z kodem aplikacji w trybie Java 8. Wywołano ją z argumentami `120 1024` i limitem JVM `-Xmx40m`. Do osobnej kompilacji testowej emulatora można dołączyć tę samą klasę. Domyślne argumenty to 96 szkiców i maksymalnie 512 px.

Obie próby ukończyły po 120 różnych szkiców, 18 ponownych odczytów i 16 podglądów ośmiu materiałów. Historia została ograniczona do 40 wiadomości. W Pythonie zamykano bazę i ponownie tworzono stan aplikacji. W Javie zapisywano i odczytywano JSON za pomocą mechanizmu sprawdzania bajtów. W grę nie wchodziła symulacja czasu.

| Operacja na współdzielonym komputerze Linux | Python | Android na JVM |
| --- | ---: | ---: |
| Mediana czasu szkicu | 2,92 ms | 3,25 ms |
| 95. percentyl czasu szkicu | 3,75 ms | 23,18 ms |
| Mediana podglądu kuli | 851,28 ms | 61,88 ms |
| Pojedynczy komplet map 1024 × 1024 | 18,92 s | 1,69 s |

Pomiary obejmują różne warstwy aplikacji. Próba Pythona korzysta z całej ścieżki rozmowy, a Java z klas aplikacji bez interfejsu Androida. Nie są to prognozy czasów na telefonie. Największa próbka zajętości sterty JVM po operacji wyniosła 34 467 424 bajty. Odczyt historii 25 razy w Pythonie dał szczyt 55 271 bajtów w samym pomiarze tracemalloc. Te liczby nie obejmują całego procesu ani osobnego Blendera.

Rzeczywisty proces Blendera przerwano w trzech osobnych próbach po zapisaniu pierwszej tekstury, modelu GLB i sceny BLEND. Po każdym przerwaniu zachowano ten sam szkic bez niepełnego wyniku. Ponowienie zakończyło się po 42,27 s. Po wymuszonym błędzie zapisu w bazie odzyskano wynik z dysku w 280 ms. Po 24 ponownych otwarciach w historii pozostało jedno archiwum o rozmiarze 2 367 366 bajtów. Próbę Androida uzupełniły trzy faktyczne przerwania wątku zapisu map, ponowienie i potwierdzony odczyt kompletu.

## Recepta z drugiego urządzenia

Po zapisaniu JSON na telefonie można umieścić go w wybranym projekcie na komputerze i napisać „Wczytaj receptę 3D z pliku recipe.json”. Tak samo działa import na telefonie. Bob tworzy lokalną kopię zweryfikowanych danych. Otwarcie nie uruchamia Blendera, modelu językowego ani zadań GitHuba. Osobne potwierdzenie renderu nadal obowiązuje.

Sprawdzane są UTF-8, limit 64 KiB, ścieżka w projekcie, unikalność pól i schemat części. Nazwy materiałów różniące się tylko wielkością liter są odrzucane, bo na Windows mogłyby prowadzić do tego samego pliku tekstury. Po obu stronach odrzucono dodatkowy kod i uszkodzone dane.

- W lokalnej wymianie Python i Java odczytały dziewięć recept 130 × 55 × 83 cm zapisanych przez drugi język. Po ponownym eksporcie parametry pozostały takie same.
- TestRecipeImport059 oraz trzy przypadki test_recipe_import059.py przeszły. Na kopii po integracji Chromium potwierdziło 10/10 scenariuszy grafika.json. Oddzielny przebieg z Blenderem przeprowadził pełny eksport i import JSON. Usunięcie pliku transferowego po zatwierdzeniu szkicu nie zablokowało późniejszego renderowania zapisanej kopii.

## Parametry tekstur w rozmowie

Wpis „Zrób teksturę PBR drewna 256, kolor #8C552D, szorstkość 0,65, skala 4, ziarno 1024” tworzy mapy 256 × 256. Liczba 1024 jest tutaj ziarnem wzoru. Bob przyjmuje również kolory nazwane, np. „zielony”, oraz procentowy zapis szorstkości. Powtórzone, niespójne lub zbyt duże wartości otrzymują wyjaśnienie przed rozpoczęciem generowania.

Po wyświetleniu kuli można wpisać „Zmień szorstkość ostatniego materiału PBR na 38%” albo „Zmień kolor ostatniej tekstury na brązowy”. Bob czyta i sprawdza poprzednie mapy, zachowuje pozostałe parametry i tworzy osobny wariant. Podanie samej nowej rozdzielczości bezpośrednio po wygenerowaniu materiału również zachowuje pozostałe ustawienia.

TestMaterialChat059 i trzy przypadki test_material_chat059.py przeszły. Na kopii zintegrowanej gałęzi wykonano z powodzeniem 10/10 scenariuszy materialy.json i 10/10 grafika.json w Chromium. Spośród 45 wybranych testów Pythona 44 przeszły, a test wymagający Blendera uruchamiano oddzielnie z ustawioną zmienną BOB_QA_BLENDER.

## Konstrukcja i detale rekwizytów

Dłuższe ławki i stoły mają więcej ram, głębokie siedziska dodatkowe nogi, a stołek podnóżek. Skrzynia ma osobne deski wieka i korpusu, zawiasy, zamek oraz dzielone obejmy. W szafce doszły cokół, płyciny i uchwyty z miejscem na palce. Donicę wykończono wystającym obrzeżem. Słupek ma górną nakładkę, a latarnia kołnierz i żebra oprawy. Długie ogrodzenie dzieli się na przęsła. Ten sam opis tworzy te same części w obu aplikacjach.

- Po 95 przypadków w TestPropGeometry059 i test_prop_geometry059.py sprawdziło m.in. obie strony progów dodatkowych podpór, zgodność wysokości styku wieka i korpusu oraz odstęp za uchwytem. Dodatkowa lokalna próba 4500 zestawów wymiarów ze stałym ziarnem 590223 w Pythonie nie wykryła przenikania ani oderwanych części. Największa recepta w tej próbie miała 37 części przy limicie 40.
- W Blenderze 4.3.2 wykonano i obejrzano dziewięć podstawowych modeli po zmianie oraz sześć wariantów. Były to ławka 2,8 m, ogrodzenie 12 m, stół 12 × 12 × 15 cm, drewniana donica, czerwona szafka i czarna latarnia. Python i kod podglądu Androida na JVM odczytały 15/15 archiwów. Sprawdzono kompletność, rozmiary z raportów i brak nazwy katalogu roboczego w wynikach.
- Na kopii zintegrowanej gałęzi wykonano 45 testów Pythona i 20 scenariuszy rozmowy w Chromium z wynikiem pozytywnym. Dołączenie rzeczywistego Blendera do jednostkowego testu renderu wymaga zmiennej środowiskowej, dlatego w tej konkretnej serii ten jeden test pominięto.

Powtarzalna próba całej ścieżki komputera znajduje się w `qa-work/graphics_studio059.py`. Po wskazaniu zaufanego Blendera w `BOB_QA_BLENDER` wystarczy uruchomić `python qa-work/graphics_studio059.py`. Opcja `--props bench cabinet` ogranicza serię. Opcja `--previews nazwa_nowego_folderu` zachowuje do oceny wyłącznie obrazy PNG.

Na tym samym komputerze wykonano pełną dziewięcioelementową serię testów tego skryptu. Każdy syntetyczny model przeszedł drogę od polskiego opisu przez Blender do odczytu archiwum. Czasy pojedynczych zadań wynosiły od 15,42 do 44,17 s. Obejrzano wszystkie dziewięć podglądów. W teście nie są uruchamiane żadne usługi sieciowe.

## Opis obrazu i prywatność

Przykładowe polecenie „Zrób lokalnie zdjęcie rynku, ziarno 17” zapisuje w rozmowie opis do `photo.json`. Jawny tryb lokalny omija planowanie zadania GitHub także przy aktywnym połączeniu. Na telefonie można zapisać ten plik i po przeniesieniu do wybranego projektu na komputerze wpisać „Wczytaj opis obrazu z pliku photo.json”. Import sprawdza typ i komplet pól, limit 8 KiB, kodowanie UTF-8 oraz dotychczasowy profil 512 × 512. Na komputerze przycisk „Wypełnij formularz SD-Turbo” przenosi opis i ziarno do istniejącego formularza. Zastąpienie innego opisu wymaga zgody.

- Zakres ziarna wynosi od 0 do 2147483647. Przy pominięciu ziarna rozmowa zachowuje dotychczasową wartość 42. Bob zgłasza zbyt długi opis i niejednoznaczne ziarno, zanim przygotuje zadanie. Informuje również o braku lokalnej ścieżki dla wymuszonego profilu Z-Image.
- Do istniejącego sprawdzania sekretów dodano rozpoznawanie typowych adresów e-mail i dziewięciocyfrowych numerów telefonów w poleceniach obrazu. To filtr pomocniczy, który nie rozpozna wszystkich danych osobistych. W teście przykładowy adres nie pojawił się w historii rozmowy.
- TestPhotoChat059 i pięć przypadków test_photo_chat059.py przeszły. Na kopii po integracji 51 testów Pythona zakończyło się pomyślnie, a jeden test wymagający Blendera pominięto. Kompilację aplikacji Java zakończono bez błędów. Chromium wykonało 30/30 poleceń z trzech plików grafika.json, materialy.json i obrazy.json.
- Dodatkowy test `qa-work/obrazy_ui.py` sprawdził ponowne otwarcie rozmowy, eksport, import, usunięcie pliku transferowego, odmowę i zgodę na zmianę zawartości formularza oraz zapis zadania z pełnym opisem i ziarnem. Dane były syntetyczne. Sprawdzono lokalny parser obu profili, bez pobierania modeli, generowania zdjęć, oceny ich jakości czy zlecenia usłudze zewnętrznej. Zgodność ziarna w pliku nie gwarantuje identycznych pikseli między silnikami.

### Zmiana formularza po przygotowaniu zadania

W obu interfejsach zmiana opisu albo ziarna unieważnia poprzedni formularz. Na komputerze przed uruchomieniem generatora Bob porównuje też bajty lokalnego pliku z zaakceptowanym opisem. Obsługuje zakończenia wierszy LF i CRLF. Telefon ponownie sprawdza treść przed ręcznym eksportem lub przygotowaniem planu GitHub, a po zapisie odczytuje plik kontrolnie. Zadanie napisane w rozmowie nie zastępuje wartości wpisanych w osobnym formularzu.

- Trzy przypadki test_photo_form059.py sprawdziły m.in. oba warianty końców wierszy, zmianę opisu, ziarna, szerokości, powtórzenie pola i nadmiar danych. Podstawione wywołania weryfikacji modelu oraz procesu nie zostały uruchomione. Rozszerzony TestPhotoChat059 odrzucił zmienione i niezgodne pola formularza. Zintegrowane źródła Androida przeszły kompilację.
- Chromium wykryło podmianę pliku na dysku, zablokowało stary przycisk po edycji i odrzuciło puste pole ziarna w obrazy_ui.py. Test świadomie wskazał nieistniejący silnik. Nie wygenerowano obrazu. Próba dotyczyła formularza lokalnego, bez uruchamiania GitHuba.

## Szkic 3D bez uruchamiania Blendera

Po poleceniu „Wymodeluj lokalnie drewnianą szafkę 80x40x85 cm” można wybrać przycisk „Pokaż szkic 3D” albo wpisać „Pokaż szkic 3D z tyłu”. Dostępne są ujęcia z ukosa, z przodu, z tyłu, z lewej, z prawej i z góry. Podgląd nie pobiera modeli i nie potrzebuje połączenia. Zachowuje zatwierdzaną receptę na potrzeby późniejszego renderu i eksportu.

Obie aplikacje tworzą mały obraz 320 × 320 z walidowanego opisu części. Wykorzystują dotychczasowe detale powierzchni i zapis PNG. Kształty mają prawidłowe przesłanianie, a bryły po obrocie korzystają z właściwego obrysu przy ustawianiu na podłożu. To przybliżony rzut równoległy z uproszczonym światłem, fakturą, krawędziami i cieniami. Docelowy podgląd Blendera korzysta z perspektywy, dokładniejszych detali i oświetlenia Cycles.

- TestSketch059 i cztery testy test_sketch059.py potwierdziły m.in. przesłanianie dwóch brył w obu kierunkach, zachowanie danych recepty, pojedynczy zapis przy ponowieniu tego samego podglądu i odcięcie historii po zmianie kontekstu. Test JVM sprawdził również przerwanie pracy.
- Porównano 84 pary obrazów z obu wersji. Dziewięć modeli i pięć obróconych pojedynczych brył w sześciu ujęciach dało po obu stronach takie same bufory RGB. Użyto JVM z limitem 40 MiB. Największa zaobserwowana próbka sterty po wygenerowaniu obrazu wyniosła 18 631 KiB. Pomiar nie obejmuje innych procesów ani całego interfejsu Androida.
- W Chromium przeszło 10/10 scenariuszy szkice.json. W osobnej próbie grafika_blender_ui.py przycisk zachował wpisywaną wiadomość. Po wybraniu kierunku z tyłu pojawił się podgląd. Ponowne otwarcie rozmowy zachowało ten sam JSON. W tej samej sesji przeprowadzono zatwierdzony render w Blenderze 4.3.2, ponownie otwarto wynik oraz odzyskano go po odtworzeniu wcześniejszej bazy. Kompilacja źródeł aplikacji Androida zakończyła się bez błędów.

### Rozszerzona próba szkiców i pamięci

Opcjonalna klasa `qa-work/SketchSweep059.java` uruchomiona z argumentem `stress` dodaje do 84 widoków sześć ujęć sceny z 40 nachodzącymi na siebie torusami. Zapis wyjścia klasy można porównać poleceniem `python qa-work/graphics_sketch059.py --android-log wynik.txt --stress`. Opcja `--previews nazwa_folderu` pozwala obejrzeć obrazy. Opcja `--memory-only` uruchamia osobny pomiar alokacji dwóch szkiców w Pythonie.

- Na współdzielonym komputerze z Linuksem porównano 90/90 buforów RGB. W jednej serii mediana wyniosła 1192,11 ms na obraz w Pythonie i 59,16 ms dla klas Androida na JVM z limitem sterty 40 MiB.
- Przy ograniczeniu JVM do 24 MiB również uzyskano wszystkie 90 obrazów o identycznych sumach kontrolnych. Największa próbka zajętej sterty po odczytaniu PNG wyniosła 21 679 360 bajtów.
- Śledzenie alokacji Pythona podczas renderowania ławki i donicy dało maksima 6 270 812 oraz 6 268 453 bajtów. W obu przypadkach zachowano próg testowy 16 MiB. `tracemalloc` nie mierzy pełnej pamięci procesu, a czasy na serwerze nie przewidują szybkości konkretnego telefonu.

## Mniej pamięci przy generowaniu tekstur PBR

Podczas obliczania normalnych generator przechowuje pięć wierszy wysokości w liczbach zmiennoprzecinkowych. Dla rozmiaru 1024 × 1024 same próbki robocze wymagają 20 500 bajtów zamiast 4 194 304. Cztery wynikowe mapy nadal zajmują łącznie 8 MiB przed kompresją. Kod zapisujący PNG kompresuje wiersze na bieżąco. Python oblicza też raz indeksy sąsiednich próbek i sprawdza sęki tylko w odpowiednich wierszach.

- W teście `GraphicsStress059 120 1024` z JVM `-Xmx24m` przed zmianą zabrakło pamięci przy zapisie PNG. Po zmianie powiodło się utworzenie 120 szkiców, 18 ponownych odczytów, 3 przerwań zapisu z ponowieniem, 8 materiałów i 16 podglądów. Największa zanotowana próbka sterty wyniosła 22 807 944 z 25 165 824 bajtów. Samo przygotowanie i zapis materiału 1024 zajęły 1,48 s w tej próbie.
- Dodatkowy test `qa-work/MapSweep059.java` uruchomiony z parametrem `1024` również przeszedł na JVM z limitem 24 MiB. Jego wyjście porównano poleceniem `python qa-work/graphics_maps059.py --android-log wynik.txt --max-size 1024`. Wszystkie 96 buforów pikseli, po cztery mapy dla ośmiu materiałów w rozmiarach 256, 512 i 1024, było identycznych w obu implementacjach. Sprawdzono też odczyt PNG oraz ciągłość krawędzi.
- Na Linuksie porównano starszą i nową wersję w tym samym procesie Pythona. Zmieniano kolejność wersji po każdym materiale. Suma czasu CPU dla ośmiu zestawów 256 wyniosła 6,49 s i 4,60 s. Dla 512 uzyskano 25,62 s i 17,65 s, a dla 1024 odpowiednio 105,84 s i 72,79 s. Każdy z 96 buforów był identyczny przed i po zmianie. Największa zarejestrowana alokacja szczytowa w trakcie kompresji pojedynczej mapy 1024 spadła z 10 968 099 do 4 642 424 bajtów. To pomiar jednego przebiegu na współdzielonym komputerze, poszczególne materiały miały różne czasy.
- Na kopii po integracji przeszły 62 testy Pythona z włączonym Blenderem, 30/30 poleceń w Chromium i pięć klas JVM obejmujących mapy, zmianę parametrów, ponowienie zapisu oraz oba typy podglądu. Pomiary JVM obejmują wydzielone klasy, pełny proces aplikacji Androida wymaga większej sterty.

## Wybór silnika i polecenia po polsku

„Zrób lokalnie realistyczny render szafki w Blenderze 84x40x90 cm” otwiera ścieżkę modelu 3D. „Zrób zdjęcie modelu 3D w Blenderze” pozostaje prośbą o obraz. Opisy zdjęć przyjmują też „z ziarnem 17”, „bez Z-Image”, „użyj SD Turbo zamiast Z Image”, „nie używaj GitHuba” i „wyłącznie na telefonie”. Instrukcje dotyczące profilu i połączenia nie trafiają do opisu dla generatora. Przy wykluczeniu obu dostępnych silników lub sprzecznych wyborach Bob prosi o jeden profil. Typowe adresy e-mail są sprawdzane przed usunięciem nazw narzędzi.

- W testach szyku zdania odtworzono przypadek wyczerpania stosu JVM przy kilku tysiącach powtórzeń „no ”. Usunięto przyczynę w dopasowywaniu powitania. Dodano regresje dla długich powitań i 7500 przecinków. Po zmianie 42 wejścia blisko limitu długości przeszły przez ścieżki rozpoznawania przy `-Xss512k` bez błędu stosu.
- Na kopii łączącej `a78112c` z optymalizacją PBR i powyższymi zmianami przeszła kompilacja pełnych źródeł Java, 11 klas testowych, próba `GraphicsStress059 120 1024` przy 24 MiB oraz 62 testy Pythona z włączonym Blenderem. Chromium na Linuksie wykonało 50/50 poleceń z plików grafika, materialy, obrazy, szkice i silniki. Zestaw silniki.json wykorzystuje wyłącznie opisy testowe i nie uruchamia żadnego modelu obrazu.

### Zgodność potwierdzenia utworzenia map

Poprzednie testy pulpitu oczekiwały frazy „Wygenerowałem cztery mapy materiału”. Bob znów używa jej po zapisie na obu platformach. W odpowiedzi zachowuje polską nazwę materiału, rozdzielczość, kolor, szorstkość, skalę i ziarno. Dodano do testów obu implementacji sprawdzenie pełnego pierwszego zdania, nie usuwając starszych asercji.

- Na kopii wspólnego kodu przeszły oryginalne skrypty `browser_pbrverify054.py`, `browser_learning056.py` i `browser_modelreopen054.py`. Chromium działało na Linuksie. Potwierdzono ponowną kontrolę map bez dodatkowego zadania, odrzucenie uszkodzonego archiwum, zachowanie doświadczenia PBR po restarcie i ponowne otwarcie modelu. Po zmianie przeszło też sześć testów Pythona i dwie klasy JVM dotyczące map i ich podglądu.

## Zmiana szkicu w rozmowie

„Zmień szerokość ostatniego szkicu 3D na 925 mm”, „Ustaw wymiary szkicu 3D na 120x45x88 cm”, „Zmień materiał szkicu 3D na metal” i „Zmień kolor szkicu 3D na #7E4B26” tworzą kolejne lokalne wersje. Bob pokazuje podgląd, aktualne wymiary i kolor głównej powierzchni. Przy zmianie materiału dobiera odpowiednią szorstkość i metaliczność. Polecenie „Użyj koloru ostatniego materiału PBR do szkicu 3D” przenosi tylko kolor bazowy z recepty, po weryfikacji czterech map i ich brzegów. Kolor sRGB zostaje przeliczony na liniowe RGB modelu.

Odtworzenie szablonu obejmuje wszystkie części i materiały. Gdy importowany model zawiera indywidualne zmiany, Bob zachowuje go bez przekształcenia. Odmawia też po uszkodzeniu pliku, zmianie kontekstu lub wybraniu nieprawidłowej wartości. Identyczne ustawienia nie tworzą kolejnego zadania. Na tym etapie Blender i GitHub nie są uruchamiane.

- Na kopii wspólnego kodu `5e5cd91` z poprawkami graficznymi przeszło 10/10 poleceń `edytor.json` w Chromium, testy 12 klas JVM po kompilacji pełnych źródeł oraz `GraphicsStress059 120 1024` przy limicie sterty 24 MiB. TestSketchEdit059 i pięć testów test_sketch_edit059.py sprawdziły m.in. dziewięć szablonów w standardowych i granicznych wymiarach, zachowanie źródła, sRGB i brak przeniesienia koloru po uszkodzeniu map.
- Oddzielna próba 4500 zestawów parametrów, po 500 na szablon, odtworzyła wszystkie parametry i zmieniła wyłącznie żądaną szerokość. Próbę można powtórzyć przez `python qa-work/graphics_sketch059.py --revisions 500`.
- W rozszerzonym teście grafika_blender_ui.py Chromium zmieniło szerokość ławki na 137 cm, przywróciło 130 cm i nadało kolor #7E4B26. Po ponownym otwarciu rozmowy zachowane były oryginalny plik i kolejne recepty. Po zgodzie wyrenderowano zmienioną wersję w Blenderze 4.3.2. Sprawdzono ponowne otwarcie wyniku i odzyskanie plików po przywróceniu bazy sprzed renderu. W katalogu projektu nie pozostały żadne pliki testowe.
- Dodatkowo po przywróceniu komunikatu o materiałach PBR na poprzedniej kopii wspólnej przeszły oryginalne skrypty browser_photoreopen054.py, browser_texturebudget054.py i browser_glbtexture058.py. Były to kontrole zgodności istniejących funkcji.

## Zapisane tekstury na szkicu

Po przygotowaniu rekwizytu i materiału można wpisać „Pokaż ostatni materiał PBR na szkicu 3D z prawej”. Pod najnowszym materiałem jest też przycisk „Pokaż na kuli”, a w rozmowie z lokalnym szkicem również „Pokaż na szkicu 3D”. Po obejrzeniu wyniku „Wróć do szkicu” ponownie pokazuje pierwotną powierzchnię. Przyciski nie zastępują wpisywanej wiadomości.

Cztery sprawdzone mapy wpływają na barwę, kierunek odbić, szorstkość i zacienienie. Niewielka tablica 128 × 128 przechowuje uśrednione próbki oświetlenia. Rzędy cegieł na sąsiadujących pionowych płytach szablonów są ciągłe. Metal odbija umowne miękkie panele studia. Podgląd dotyczy pierwszego materiału recepty. Nie zapisuje tekstur w modelu, nie zmienia JSON i nie wysyła map na zewnątrz.

- Po sprawdzeniu obrazów czterech rekwizytów z ośmioma materiałami poprawiono wyrównanie cegieł i odbicia metalu. Przed i po poprawce każde z 32 porównań obu implementacji dało identyczną sumę kontrolną RGB. Oględziny dotyczyły podglądów szkicowych.
- Zestaw `powierzchnie.json` przeszedł 10/10 poleceń w Chromium, w tym widoczność podpisu nad obrazem. `grafika_pbr_ui.py` sprawdził oba przyciski pod materiałem, powrót do szkicu, zachowanie wpisywanego tekstu, ponowne otwarcie rozmowy i brak dodatkowej recepty lub zadania. Na kopii wspólnego kodu `e7c7e45` z edytorem i podglądem przeszła pełna kompilacja źródeł Java oraz 13 klas JVM. Trzy testy test_sketch_map059.py i TestSketchMap059 sprawdziły też wpływ każdej z map i odmowę przy brakach danych. Oryginalne browser_pbrverify054.py i browser_learning056.py ponownie przeszły na tej kopii.
- Dłuższy test `GraphicsStress059 120 1024 mapped` na JVM z limitem 24 MiB i `python qa-work/graphics_stress059.py --drafts 120 --max-size 1024 --mapped --android-log wynik.txt` porównał osiem podglądów na podstawie faktycznie zapisanych map o rozmiarach 256–1024. Wszystkie osiem obrazów miało identyczne bufory RGB. Mediana czasu podglądu wyniosła 159,76 ms na JVM i 1288,85 ms w Pythonie. Największa zanotowana próbka sterty JVM podczas całej próby wyniosła 22 844 200 bajtów. W tej serii pominięto oddzielne testy przerwań Blendera. Pomiary wykonano na współdzielonym komputerze z Linuksem.

## Porównanie i przywracanie wersji szkicu

Po zmianie parametru polecenie „Co się zmieniło w szkicu 3D?” podaje poprzednią i bieżącą wartość. „Cofnij ostatnią zmianę szkicu 3D” i „Ponów zmianę szkicu 3D” pokazują przywrócony wariant. Można cofnąć więcej niż jedną zmianę, dopóki wcześniejsze wersje są dostępne w bieżącej rozmowie. Nowa edycja po cofnięciu otwiera odrębny wariant. Samodzielne utworzenie lub wczytanie szkicu zaczyna nową historię.

- Każde powiązanie obejmuje treść recepty i poprzednią wersję. Wracając ręcznie do tej samej barwy, można nadal cofnąć ostatnią zmianę. Powiązania pozostają w rozmowie, bez dodatkowych pól w eksporcie JSON. Bob ponownie sprawdza poprawność obu recept i zgodność geometrii z szablonem. Przywrócenie korzysta z istniejącego szkicu. Jeżeli zakończono już jego renderowanie, komputer tworzy roboczą kopię do ponownej edycji i nie powiela archiwum.
- Na kopii a9d6e9e ze zmianami przeszło 78 testów Pythona z rzeczywistym Blenderem 4.3.2, pełna kompilacja źródeł Java, 14 klas JVM i próba 120 szkiców oraz 8 materiałów do 1024 px przy limicie sterty 24 MiB. TestSketchHistory059 i pięć prób test_sketch_history059.py obejmują opisy zmian, nieczytelne dane, brak poprzednika, odcięcie kontekstu i cofanie po podglądzie.
- Chromium wykonało 40/40 poleceń z wersje.json, edytor.json, powierzchnie.json i szkice.json. W grafika_blender_ui.py po odzyskaniu wyniku z dysku zmieniono szerokość z 130 na 145 cm, porównano wersje i cofnięto zmianę. Po ponownym otwarciu ponowiono zmianę i przywrócono 130 cm. Zachowano oryginalne wartości JSON, jeden plik raportu bez zmiany daty i dokładnie jedno archiwum. Aplikacja nie zleciła drugiego renderu.

## Mapy PBR z materiału szkicu

„Przygotuj teksturę PBR dla szkicu 3D” korzysta z pierwszego materiału zweryfikowanej recepty. Można wskazać inny, np. „Wygeneruj mapy PBR z drugiego materiału szkicu 3D” albo „Zrób materiał PBR z materiału nr 2 szkicu 3D”. Bob przelicza kolor z liniowego RGB na sRGB i przyjmuje szorstkość recepty. Domyślne 256 pikseli, skala 3 i ziarno 1234 wynikają z ustawień skryptu Blendera. Rozkład próbek i sposób cieniowania w Blenderze mogą się różnić. W poleceniu można zastąpić parametry, np. „kolor zielony, szorstkość 35%, skala 4, ziarno 17, 512 px”.

Brak wskazanego materiału, jednolita powierzchnia bez wzoru, uszkodzenie szkicu albo szorstkość poniżej 10% bez wskazanej nowej wartości zatrzymują tworzenie. Cztery mapy trafiają do oddzielnego zestawu. Ich przygotowanie nie zmienia geometrii ani nie uruchamia Blendera.

Na kopii df1b8a2 ze zmianami przeszło 30/30 poleceń Chromium z tekstury.json, materialy.json i powierzchnie.json. Pełne źródła Androida skompilowano wraz z 15 klasami testowymi, które przeszły na JVM. TestSketchMaterial059 i trzy próby test_sketch_material059.py potwierdziły wybór indeksu, zakresy, przeliczenie koloru, integralność czterech map i zachowanie pierwotnej recepty.

## Render szkicu z przeniesionym materiałem PBR

Na Androidzie po przygotowaniu szkicu i tekstury polecenie „Przygotuj render szkicu 3D z PBR” pokazuje podgląd i udostępnia dwa osobne zapisy. Zapisz pliki recipe.json oraz Material-PBR.zip w jednym wybranym projekcie na komputerze. Zachowano dotychczasowe formaty obu plików. Przy zapisie Bob ponownie sprawdza identyczność bajtów. Własne pliki można przenieść ręcznie, bez GitHuba.

Na komputerze wpisz „Wczytaj receptę 3D z pliku recipe.json”, a następnie „Przygotuj render szkicu 3D z PBR z pliku Material-PBR.zip”. Można też przygotować oba elementy na tym samym komputerze i napisać „Przygotuj render szkicu 3D z PBR”. Wtedy Bob korzysta z ostatnich sprawdzonych map bieżącej rozmowy. Model powstaje po wskazaniu zaufanego programu Blender i potwierdzeniu operacji.

- Archiwum wymaga czterech map i raportu. Bob ogranicza rozmiar i układ ZIP, nie rozpakowuje ścieżek z archiwum, sprawdza integralność PNG i przeciwległe brzegi. Wewnętrzna kopia zestawu ma sumę SHA256 powiązaną z wynikiem. Brak lub zmiana danych blokuje renderowanie i ponowne dołączenie wyniku.
- Obsługiwane są rozdzielczości 256 i 512 px. Przy 1024 px Bob proponuje nowy mniejszy wariant. Zwykła recepta zachowuje geometrię i kolory, osobne mapy zastępują pierwszy teksturowany materiał na pozycji nr 1. Nałożenie nie dotyczy jednolitego koloru bez wzoru. Mapa wysokości służy do podglądu szkicu. Model korzysta z koloru, normalnych i szorstkości. W teksturze ORM ustawiono neutralny kanał AO i stały współczynnik metaliczności 224/255 dla metalu, zero dla pozostałych materiałów.
- Na JVM z limitem 24 MiB TestPbrTransfer059 zapisał dwa zestawy przykładu Pracusia. W obu recepta miała 5385 bajtów i identyczną SHA256 `12525b71c1e69560393e4f13f93544ff72db38f94b7217518497e86a78711709`. ZIP z mapami drewna miał 275972 bajty dla 256 i 1042028 bajtów dla 512. Sprawdzono odmowę po zmianie lub usunięciu mapy i przy żądaniu 1024. Test nie zastępuje użycia systemowego okna zapisu na telefonie.
- Rzeczywiste rendery szafki z materiałami cegły i metalu 256 oraz drewna i tkaniny 512 w Blenderze 4.3.2 przeszły walidację, a ich podglądy obejrzano. W każdym GLB trzy obrazy powierzchni miały identyczne kanały pikseli jak przygotowane wejście. Wygenerowane paczki miały od 1 786 065 do 4 521 380 bajtów.
- Kopia 56e9c0a ze zmianami przeszła kompilację źródeł Androida, 16 klas testowych JVM, próbę 120/1024 przy 24 MiB oraz 20/20 poleceń Chromium z render.json i tekstury.json. Test grafika_transfer_ui.py wczytał pliki kodu Androida 512, objął brakujące źródło, usunięcie plików wejściowych po imporcie, restart widoku, anulowanie, rzeczywiste uruchomienie Blendera i ponowne otwarcie wyniku. Porównano osadzone piksele GLB z mapami z Androida, sprawdzono wymiary 130 × 55 × 83 cm oraz brak lokalnej ścieżki w ZIP. Cztery testy test_surface_transfer059.py objęły także przerwany zapis rozmowy i odzyskanie wyniku bez drugiego uruchomienia.

## Długie znaki interpunkcyjne w wiadomości

W sześciu parserach graficznych Androida sprawdzenie końcówki zaczyna się teraz od pierwszego znaku w grupie. Poprzedni wzorzec próbował wielu nakładających się dopasowań, gdy po 7900 znakach zapytania wystąpiła litera. W teście TestGraphicInput059 na kodzie 1d4d996 z i bez tej poprawki czasy trzech powtórzeń zestawu wyniosły odpowiednio 71, 47, 91 ms oraz 1505, 1997, 1486 ms. Pomiar dotyczy rozpoznawania długich poleceń na JVM ze stosem 256 KiB i stertą 24 MiB. Test potwierdza także składnię z ułamkami, końcową interpunkcją i kropkami w nazwie pliku. Odpowiednik test_graphic_input059.py przeszedł na kodzie komputerowym. Po zmianie powtórzono osiem klas JVM obejmujących edycję, cofanie, PBR, zdjęcia oraz import i eksport.

## Szybkie edycje i trwałość historii na kodzie łączonym

Na wspólnym kodzie 1d4d996 powtórzono serię 30 kolejnych poleceń dla każdego z dziewięciu szablonów. Poza wymiarami, materiałem i kolorem sprawdzono trzykrotne cofnięcie i ponowienie, nową zmianę po cofnięciu, powrót do tej samej recepty inną drogą oraz granicę 40 wiadomości w historii. Nie uruchamiano modelu ani renderu Blendera.

| Pomiar | Java na JVM | Python na Linuksie |
| --- | --- | --- |
| Polecenia i wiadomości | 270 i 540 | 270 i 540 |
| Podglądy | 225 | 225 |
| Ponowny odczyt danych | 54 zapisy i odczyty JSON | 54 ponowne otwarcia bazy SQLite |
| Mediana czasu jednego polecenia | 30,16 ms | 660,23 ms |
| 95. percentyl | 131,73 ms | 1772,45 ms |
| Maksimum | 490,25 ms | 3522,24 ms |

Wszystkie 270 stanów miało zgodne podsumowanie i, gdy był obraz, jego identyczne bajty RGB. Największy zapis JSON w próbie Java miał 81 803 bajty. Największa próbka użycia sterty wyniosła 23 197 088 bajtów przy limicie 24 MiB. SQLite przechowywał jednocześnie maksymalnie dziewięć podglądów PNG. Pomiar czasu Java obejmuje rozpoznanie poleceń graficznych, wygenerowanie odpowiedzi i zapis stanu. W Pythonie objął pełne przejście przez obsługę wiadomości. W obu wypadkach pominięto rysowanie okna i osobne dekodowanie obrazu do porównania. Są to pomiary na współdzielonym komputerze, a nie na telefonie Dominika.

Powtórzenie wymaga skompilowania qa-work/SketchHistorySweep059.java ze źródłami aplikacji i uruchomienia klasy pl.localagent.ai.SketchHistorySweep059 z argumentem 9. Po zapisaniu wyniku w history-java.log na wspólnym kodzie uruchom `python qa-work/graphics_history059.py --templates 9 --android-log history-java.log`. Bez parametrów oba testy wykonują krótszą próbę jednej ławki.

Dodatkowo na tej samej kopii uruchomiono bez zmian skrypty Pracusia windows_transfer059.py i verify.py, korzystając z Linuksa, Chromium, Blendera 4.3.2 i syntetycznego JSON z JVM. Wynik GLB bez dodatkowego materiału zachował dokładnie SHA256 `fd0f41ab9fa7798999431cd4aa17ece6347eb6c9e6f1033fba4d5c532356ed06` z niezależnej próby Pracusia. Odczyt wykazał 15 siatek, 3240 wierzchołków, sześć osadzonych obrazów i sześć odniesień do tekstur.
