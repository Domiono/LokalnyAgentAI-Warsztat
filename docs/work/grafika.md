# Grafika i modele 3D w warsztacie 0.59

Wkład do wspólnego wydania Boba. Opisane polecenia lokalne korzystają z bibliotek Pythona i Androida oraz z zainstalowanego Blendera. Nie wymagają wysłania szkicu do GitHuba. Próby na obu systemach wykonano z danymi syntetycznymi. Nie przygotowano osobnego wydania APK.

## Od szkicu na telefonie do modelu na Windows

Do szkicu i tekstur wystarczy rozmowa. Nie trzeba instalować modelu AI. Ostatni krok wykonuje zainstalowany na komputerze Blender. Przykład wykorzystuje lokalne polecenia i ręczne przenoszenie dwóch plików.

1. Na telefonie wpisz „Wymodeluj lokalnie drewnianą ławkę 130×55×83 cm”. Kolejność wymiarów to szerokość, głębokość i wysokość całkowita.
2. Obejrzyj kształt poleceniem „Pokaż ostatni szkic 3D z lewej”. Wypróbuj „Zmień szerokość szkicu 3D na 135 cm”, „Porównaj szkic 3D z poprzednią wersją” i „Cofnij zmianę szkicu 3D”. Ławka wróci do 130 cm.
3. Wpisz „Przygotuj teksturę PBR dla szkicu 3D”. Bob tworzy zestaw PBR z czterech map. Opisują kolor, kierunek powierzchni, szorstkość i wysokość. Możesz napisać „Zmień szorstkość ostatniego materiału PBR na 38%” i „Pokaż ostatni materiał PBR na szkicu 3D”. Szkic służy do szybkiego porównania. Perspektywa, miękkie cienie i odbicia w Blenderze zmieniają wygląd.
4. Wpisz „Przygotuj render szkicu 3D z PBR”. W tej samej odpowiedzi użyj kolejno przycisków **Zapisz receptę 3D (JSON)** i **Zapisz mapy PBR (ZIP)**. Przenieś `recipe.json` i `Material-PBR.zip` do folderu wybranego projektu na komputerze. Zachowaj ZIP w całości. Jeśli system dopisał numer kopii do nazwy, użyj faktycznej nazwy w kolejnym poleceniu.
5. Na komputerze napisz „Wczytaj receptę 3D z pliku recipe.json”, a następnie „Przygotuj render szkicu 3D z PBR z pliku Material-PBR.zip”. Sprawdź podgląd i wpisz pełną ścieżkę do zainstalowanego `blender.exe`. Kliknij **Wyrenderuj lokalnie** i potwierdź.
6. Wybierz **Zapisz pliki (ZIP)**. W archiwum znajdziesz scenę `model.blend`, przenośny model `model.glb`, tekstury, podgląd `preview.png` oraz raport. Wpis „Pokaż ostatni model 3D” otwiera istniejący wynik bez powtórnego renderu.

Jeśli przygotowujesz szkic i mapy na tym samym komputerze, pomiń transfer i import. Po „Przygotuj render szkicu 3D z PBR” możesz od razu wskazać Blender.

| Sytuacja | Co zrobić |
| --- | --- |
| Masz tylko plik JSON | Możesz użyć zwykłego renderowania po imporcie. Własne mapy wymagają osobnego ZIP. |
| Bob odrzuca teksturę 1024 px | Wpisz „Zmień rozdzielczość ostatniego materiału PBR na 512” i ponownie przygotuj wariant z PBR. Do renderu obsługiwane są 256 i 512 px. |
| Bob nie potwierdził czterech map | Sprawdź nazwę i folder. Jeśli archiwum jest niepełne lub zmienione, zapisz je ponownie z tej samej odpowiedzi. |
| Blender nie dokończył renderu | Ponów próbę z tego samego szkicu. Jeśli pliki powstały, a zapis odpowiedzi został przerwany, po ponownym otwarciu rozmowy użyj **Odzyskaj zapisany model**. |
| Chcesz zachować wariant na później | Zapisz pliki od razu. Cofanie i porównanie wymagają poprzedniej wersji w dostępnej historii rozmowy. |

Dla zdjęcia zamiast modelu użyj np. „Zrób lokalnie zdjęcie parku, ziarno 17”. Bob przygotowuje `photo.json` z opisem i parametrami. To osobny plik do formularza obrazu na komputerze. Samo przygotowanie opisu nie generuje zdjęcia i nie pobiera silnika.

## Stan weryfikacji

Próby kodu łączonego i urządzeń opisano poniżej. Dokładne polecenia i wcześniejsze iteracje pozostawiono na końcu jako historię prac. Liczby z kolejnych przebiegów dotyczą częściowo tych samych przypadków i nie należy ich sumować.

| Obszar | Sprawdzone wyniki |
| --- | --- |
| Okno rozmowy | W [przebiegu 52772885489](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52772885489) odczytano po 100/100 potwierdzeń z emulatora Androida oraz [Chromium w Windows](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52772885489/job/163341899807). Sprawdzono po dziesięć wpisów z grup grafika, materiały, obrazy, szkice, silniki, edytor, powierzchnie, wersje, tekstury i render. Każdy wpis to pojedynczy krok rozmowy. |
| Komputer | Na wspólnym kodzie eda1a0d 92/92 prób modułów graficznych Pythona i ich zależności przeszło na Linuksie z Blenderem 4.3.2. W Windows [krok kontroli Blendera](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350390427) objął dziewięć podstawowych modeli i cztery dodatkowe powierzchnie. |
| Telefon | W [zadaniu Androida](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350390968) wykonano 16 klas testujących grafikę. W tym samym przebiegu ponowiono scenariusze grafika, powierzchnie, tekstury i render z wynikiem 40/40. Po zmianie kontroli powiązania map na JVM przeszło 17/17 klas, w tym TestTemplatePreset. |
| Mała sterta | W próbie na JVM z limitem 24 MiB i 120 szkicami, mapami do 1024 px, trzema przerwanymi zapisami i 16 podglądami kuli największa próbka zajętości sterty miała 22 017 544 bajty. Odrębna próba z mapami na szkicach miała maksimum 24 799 120 bajtów. We wszystkich ośmiu wariantach kolory RGB w podglądzie były identyczne z wynikiem Pythona. Próbki dotyczą wyłącznie sterty. Pozostaje pomiar pamięci całej aplikacji na fizycznym telefonie. |
| Materiały i oświetlenie | W Blenderze Cycles powstały rzeczywiste rendery przed i po zmianie skali. Dla każdej z ośmiu tekstur 256 × 256 dołączono i sprawdzono trzy obrazy powierzchni. GLB oraz wszystkie kanały RGB podglądu pozostały identyczne dla czterech niezmienionych materiałów. Szybki szkic CPU pokazywał ciemniejszą powierzchnię, szczególnie drewna, piasku i betonu. Do oceny końcowego oświetlenia służy render. |
| Opisy zdjęć | Polecenia sterujące wyborem i wykluczeniem profilu, prywatny opis, ziarno, odrzucenie danych testowych, eksport, import oraz zmiana formularza po przygotowaniu zadania są odrębne od generowania obrazu. Próba obrazy_ui.py sprawdza wręcz brak pliku image.png. Nie instalowano nowego modelu w aplikacji ani generatora zdjęć w telefonie. |

### Podgląd i pamięć na emulatorze Androida

W [próbie obciążenia na emulatorze](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350391128) uruchomiono GraphicsStress059 przez app_process. Powstało 120 szkiców oraz zestawy materiałów do 1024 px. Największa odnotowana próbka sterty procesu testowego miała 27 301 248 bajtów przy limicie 201 326 592 bajtów. W teście sprawdzono 96/96 surowych map z wynikiem odniesienia Pythona. W [osobnej próbie szkiców](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52772885489/job/163341899739) potwierdzono identyczne bufory RGB dla 90/90 widoków.

Bezpośrednie porównanie pól `mapped_sketch_rgb` z logów emulatora oraz [Windows](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350390427) wykazało zgodność wszystkich ośmiu podglądów z PBR. Mediany wyniosły 24,33 ms dla wywołania funkcji podglądu Androida i 531,11 ms dla obsługi pełnego polecenia przez kod rozmowy na Windows. Zakresy pomiaru i komputery testowe różnią się. Żaden wynik nie określa czasu wyświetlenia na ekranie fizycznego telefonu.

## Rzeczywista próba obrazu z opisu

W [próbie 52776920469](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52776920469) sprawdzono istniejący profil SD-Turbo Q4 na CPU w Windows. [Emulator Androida](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52776920469/job/163355672654) zapisał i ponownie odczytał 182 bajty `photo.json` z opisem czerwonego czajnika na drewnianym stole. [Test na komputerze](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52776920469/job/163358349564) sprawdził sumy opisu i profilu, wczytał plik do rozmowy, wypełnił formularz i wywołał lokalny generator. Przy ziarnie 17 i czterech krokach powstał w 71,032 s PNG 512 × 512 o rozmiarze 599 726 bajtów. W widocznym podglądzie Chromium odczytano te same bajty i 81 053 różne kolory RGB. Suma SHA-256 obrazu wyniosła `38fb2a8ef02bb6cc25069f8f12f0f16023524f29d60648a3ddfdbbc1b455178d`.

To jedna próba techniczna. Nie oceniano zgodności treści obrazu z opisem ani fotorealizmu. W testach Z-Image sprawdzano rozpoznawanie profilu i wykluczenia w poleceniach. Nie generowano tym modelem. Telefon przygotował opis. Profil fotograficzny i silnik pobrano tylko na czas osobnej próby w tymczasowym środowisku testowym Windows.

## Rzeczywisty transfer z emulatora do Windows i Blendera

Pierwsze próby z mapami PBR w Windows zakończyły się błędem Blendera. Zwykła recepta Pracusia nadal działała. W teście kontrolnym podmieniono wyłącznie katalog roboczy procesu Blendera. Dawny skrypt zgłosił brak pliku, nowy pobrał mapy z prywatnego katalogu zatwierdzonej recepty. Próba z polskimi znakami i odstępami w nazwie zakończyła się zapisem prawidłowego ZIP. Po rozpakowaniu nie znaleziono w wynikach identyfikatora zadania ani nazwy próbnego katalogu. Zmiana 301cad9 zachowuje względne nazwy już spakowanych tekstur i skraca rozpoznanie błędu w teście okna do chwili pojawienia się komunikatu. Diagnostyka wypisuje tylko ustalone nazwy kroków i klas wyjątków.

Po tej zmianie przeszedł [wspólny przebieg 52772885346](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52772885346). Po dopasowaniu wielkości powtórzeń map ponownie zaliczono [transfer 52775357016](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775357016).

- [Emulator Androida](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52772885346/job/163341898722) zachował receptę ławki 130 × 55 × 83 cm o długości 5385 bajtów. Wygenerował materiał drewna, pokazał go na szkicu i zapisał przez systemowe okno plik ZIP 267 344 bajty. Odczytany plik przeszedł porównanie. Suma SHA-256 tego konkretnego archiwum wyniosła `500e9f89cd27c9e2be22932d107d9a17f7ec1c6783b051fa98a7cd0aa6175e9d`.
- [Windows](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52772885346/job/163344567284) wczytał oba rzeczywiste pliki z emulatora. Próba obejmowała brak archiwum, usunięcie plików wejściowych po imporcie, odświeżenie okna, odmowę zgody, zatwierdzenie renderu i ponowne otwarcie wyniku. Kolor, normalne i szorstkość porównano z danymi z telefonu także w osadzonych obrazach GLB.
- W tym samym przebiegu niezależny test Pracusia bez dodatkowych map zachował poprzednie sumy recepty i GLB. Zmienne bajty metadanych ZIP i różna kompresja między systemami oznaczają, że do porównania kolejnych eksportów należy użyć zawartości map. Przy odczycie konkretnego pliku Bob sprawdza jego własną sumę.

Po dodaniu potwierdzenia zgodności map i recepty w historii Androida uruchomiono ponownie [próbę 52776920469](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52776920469). Przeszedł test klasy TestPbrTransfer059, eksport przez okno systemowe oraz [ponowne otwarcie wyniku po rzeczywistym renderze na Windows](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52776920469/job/163358349370). Długości dokumentów pozostały równe 5385 i 267 344 bajty. Osobna próba bez dodatkowych map zachowała dokładnie ten sam GLB Pracusia.

## Skala map na szkicu i w Blenderze

Porównano osiem materiałów na szafce 80 × 40 × 85 cm. W Blenderze na froncie mieściło się więcej rzędów cegieł niż na szybkim szkicu. Pomiar powtórzeń wzoru w zapisanej scenie wykazał rozbieżności dla czterech materiałów. Test test_map_periods_match_sketch zwrócił przed poprawką cztery błędy. Po ujednoliceniu przeszedł dla wszystkich ośmiu materiałów. W zmianie 5310cbc dopasowano w Blenderze wielkość jednego powtórzenia tekstury wyrażoną w metrach. Nie zmienia bajtów map ani formatu recepty.

| Materiał | Poprzedni okres w Blenderze | Okres zgodny ze szkicem |
| --- | --- | --- |
| Cegła | 0,85 m | 1,56 m |
| Asfalt | 1,00 m | 0,65 m |
| Beton | 1,00 m | 0,95 m |
| Piasek | 0,85 m | 0,52 m |

Użyj `python qa-work/graphics_studio059.py --surfaces asphalt brick concrete sand` po ustawieniu `BOB_QA_BLENDER` na zaufany Blender 4.3.2. Skrypt tworzy z wbudowanych przykładów cztery pełne rendery. Dla każdej szafki odczytuje z zapisanej sceny wymiary płaskich ścianek, porównuje składowe UV z okresem wzoru na szkicu i ponownie otwiera pliki. Każdy model BLEND i GLB trafia przy tym do oddzielnego katalogu bez sąsiednich tekstur PNG. Kontrola obejmuje przypisanie obu materiałów, sześć osadzonych obrazów, bajty plików, ścieżki względne sceny i użycie przestrzeni sRGB dla koloru oraz danych liniowych dla normalnych i szorstkości. Opcja `--size 512` pozwala powtórzyć test dla większych map. Cztery pozostałe materiały można sprawdzić przez `--surfaces wood stone metal fabric`.

[W Windows](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52775356977/job/163350390427) dla cegły potwierdzono 72 odstępy wzdłuż osi U i 64 wzdłuż V, dla każdego z pozostałych trzech zmienionych materiałów odpowiednio 112 i 24. Razem sprawdzono 544/544 odstępy. Render, odczyt i kontrola jednego wariantu przy 256 px zajęły od 14,55 do 17,01 s. Ten sam przebieg potwierdził test przerwanych renderów, kontrolę 32 map dla każdej z trzech rozdzielczości i widoczny podgląd po zatwierdzeniu wariantu z archiwum.

Na Linuksie sprawdzono także pełną serię ośmiu powierzchni 512 × 512, ziarno 17. Obejrzano osiem podglądów i otwarto modele samodzielnie w obu formatach. Wszystkie 1088 odstępów powierzchni odpowiadało rozmiarom w szkicu. Archiwa miały od 2 138 354 do 4 625 879 bajtów. Przy współdzielonym procesorze całkowity czas próby jednego wariantu z kontrolnym importem wahał się od 47 do 203 s.

## Zgodność i trwałość połączenia map ze szkicem

Polecenia z krótkiej instrukcji sprawdzono na kodzie Androida na JVM i w pełnej rozmowie kodu komputerowego na Linuksie. Po każdym poleceniu ponownie odczytano historię. Próba objęła zmianę szerokości, porównanie, cofnięcie, materiał pobrany ze szkicu, zmianę szorstkości, podgląd i transfer. Cztery mapy miały identyczne dane pikseli, recepty identyczne parametry, a podglądy po obu stronach identyczną SHA256 bufora RGB `abddd7956215c6bd7db59526f7b5acb09d6719bc127adc9f9761cf04cc26ad13`. Nazwy `recipe (1).json` i `Material-PBR (1).zip` także przeszły import. Usunięcie wejściowej pary po imporcie nie zmieniło widoku.

- Zmiana szerokości, wysokości, koloru, materiału lub wszystkich trzech wymiarów usuwa bieżące powiązanie ze starym ZIP. Cofnięcie i ponowienie każdej z pięciu edycji zachowuje właściwą geometrię. Nie przenoszą one dawnego zatwierdzenia renderu. W próbie komputerowej sprawdzono też odrzucenie żądania ze starym identyfikatorem i podmiany pliku na inną poprawną receptę. Blender nie został uruchomiony. Dawna niezmieniona para w historii pozostaje dostępna jako oryginał. Ten sam materiał można dobrać ponownie celowym poleceniem.
- Na Androidzie zwykła edycja tworzy nową wersję. Osobny test ręcznie zastąpił w dawnej wiadomości receptę ławki poprawną receptą szafki, zachowując poprzedni wpis map. Wcześniej eksport sprawdzał poprawność JSON i zgodność map, lecz nie wykrywał tej podmiany. Od zmiany 6b05d59 wewnętrzny wpis zawiera również sumę recepty. Próba zapisu ZIP po takiej podmianie jest odrzucana. Porównanie wykrywa niespójność danych w historii.
- **Starsze dane** pozostają na miejscu. Samodzielne JSON i ZIP są nadal odczytywane. Gdy wcześniejsza robocza wiadomość 0.59 nie ma w historii sumy recepty, zapis JSON pozostaje możliwy. Ponowny eksport powiązanego ZIP wymaga sprawdzenia bieżącego szkicu i materiału oraz ponowienia „Przygotuj render szkicu 3D z PBR”. W teście powstał nowy działający wpis. Stary wpis nie został przepisany. Wcześniejsze wersje bez funkcji parowania nie wymagają migracji.
- Przed i po zmianie dla map 256 i 512 na JVM porównano po 5385 bajtów pliku JSON, cztery pliki PNG oraz raport w ZIP. Wszystkie wpisy miały dokładnie tę samą zawartość. Nowe pole jest częścią prywatnej historii. Formaty obu dokumentów użytkownika pozostały bez zmian. Rozmiar 1024 nadal został odrzucony dla renderu z przeniesionym zestawem.

### Zmiana pomiędzy renderowaniem a zatwierdzeniem wyniku

Na kopii c0cb5d8 zaimportowano parę z kodu Androida po 6b05d59. W teście pełny proces Blendera przygotował ławkę 130 cm. Tuż przed sprawdzeniem wyniku test wprowadził w rozmowie zmianę na 135 cm. Aplikacja odrzuciła ukończony, już nieaktualny model. Po ponownym uruchomieniu nie było ani archiwum, ani częściowych wyników. Oryginalny plik materiału pozostał nienaruszony. Ponowna próba użycia poprzedniej zgody nie uruchomiła programu. Dopiero po ponownym wskazaniu pary i zatwierdzeniu powstało pojedyncze archiwum z właściwą ławką 135 × 55 × 83 cm. Sprawdzono zgodność map oraz ponowne otwarcie modeli BLEND i GLB. Zmianę zasymulowano bezpośrednio w kodzie rozmowy na potrzeby sprawdzenia kolejności zdarzeń.

### Przerwanie i odzyskanie renderu z własną teksturą

Dodatkową próbę uruchamia `python qa-work/graphics_stress059.py --drafts 120 --max-size 512 --paired --interruptions 3` z ustawionym `BOB_QA_BLENDER`. Test korzysta wyłącznie z przykładów tymczasowych i kończy tylko własne procesy potomne.

Na kopii 519b692 z dodatkowym skryptem testowym utworzono 120 szkiców i utrzymano limit 40 wiadomości. W oddzielnej rozmowie badano ławkę z mapami drewna 512 × 512. Ucięte archiwum odrzucono przed uruchomieniem programu. Trzy procesy Blendera 4.3.2 przerwano odpowiednio po zapisie pierwszej mapy, pliku GLB i pliku BLEND. Po każdym przerwaniu usunięto niepełne wyniki i odczytano dane na nowo. Pełny render po ponowieniu przy innym katalogu roboczym trwał 39,79 s. Następnie wymuszono błąd zapisu odpowiedzi w bazie. Odzyskanie zweryfikowanego wyniku zajęło 374 ms. Po 24 ponownych otwarciach pozostał jeden ZIP modelu o rozmiarze 4 072 678 bajtów, mediana ponownego otwarcia wyniosła 66 ms. Oba pliki modelu ponownie otwarto w osobnych katalogach bez dodatkowych PNG. Potwierdzono sumy sześciu tekstur oraz 112 odstępów UV na deskach. Czasy zmierzono na współdzielonym komputerze z Linuksem.

## Format plików z wcześniejszej wersji 0.58

W dodatkowej próbie lokalnej użyto wcześniejszych źródeł testów końcowych 0.58 dla Androida e2d8146 i Windows d925926. Dane utworzono od nowa przy pomocy tych generatorów. Nie używano prywatnych plików ani instalacji produkcyjnej.

| Przykłady z 0.58 | Odczyt w 0.59 na JVM i w Pythonie |
| --- | --- |
| Po dziewięć recept modeli z każdej wersji | 18/18 recept przyjęto i zachowano parametry po ponownym eksporcie. Szkice wszystkich 18 obiektów miały identyczne dane RGB w obu implementacjach. |
| Po jednym opisie obrazu z każdej wersji | 2/2 odczytano z niezmienionym tekstem, rozmiarem, liczbą kroków i ziarnem. |
| Po osiem zestawów materiałów z każdej wersji | 16/16 zestawów odczytano i pokazano na starszym szkicu ławki. Dla drewna użyto 512 px, dla pozostałych 256 px. Po ponownym zapisie wszystkie 80 wpisów ZIP zachowało identyczne bajty. Otrzymano 16/16 zgodnych buforów RGB podglądu powierzchni. |
| Sprawdzenie w drugą stronę | Walidatory kodu 0.58 dla Javy i Pythona przyjęły trzy nowe recepty 3D i rozpoznały pełne cztery mapy oraz ciągłość krawędzi w każdym zestawie. Nie sprawdzano wyświetlania nowych poleceń w starszej aplikacji. |

**Ważne przy edycji starszej pracy.** Wszystkie 18 starych modeli ma inną konstrukcję niż aktualne szablony. Oba programy zachowały ich części. Automatyczna zmiana wymiarów i materiału przez przebudowanie szablonu jest dostępna dla nowych szkiców Boba. Aby skorzystać z niej przy starszym obiekcie, przygotuj z opisu nowy szkic obok oryginału. Nie trzeba zmieniać oryginalnego pliku.

W osobnej próbie na c0cb5d8 zaimportowano starą receptę ławki utworzoną przez kod Androida i drewniane mapy 512 px ze starszego generatora komputerowego. Po dwóch ponownych odczytach rozmowy Blender 4.3.2 przygotował archiwum 2 857 618 bajtów. Zachowano wszystkie 11 części i dawne rzeczywiste wymiary 1,5 × 0,5113 × 0,895 m, w tym różnicę względem nominalnego rozmiaru starszego szablonu. Oba pliki modelu ponownie otwarto, potwierdzając zgodność map. Źródłowe pliki pozostały nienaruszone.

## Dodatkowe polecenia i wcześniejsze próby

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
- Osiem presetów PBR korzysta ze wspólnej metody próbkowania. Wymiar, ziarno, kolor i szorstkość są uwzględniane na obu platformach. Nowe mapy różnią się od tych z poprzedniego generatora. Zapisane wcześniej pliki pozostają bez zmian. W pierwszym kroku liczba pełnych tablic zmiennoprzecinkowych w Pythonie spadła z trzech do jednej. W kolejnej zmianie zastąpiono także tę ostatnią buforem pięciu wierszy.
- Kula podglądowa 320 × 320 działa lokalnie i wykorzystuje odczytane, sprawdzone mapy. Przywracanie materiału na komputerze odczytuje tylko jedną paczkę z SQLite. Android nie łączy skompresowanych bloków w osobny bufor. Uszkodzony podgląd, błędna suma kontrolna, niepełny materiał albo reset kontekstu zatrzymują wznowienie.

## Lokalne dowody testów

Poniższe wyniki dotyczą Linuksa z Blenderem 4.3.2, Chromium i JVM z implementacją org.json z Androida. Kompilację aplikacji sprawdzono względem android.jar. To odrębne pomiary od natywnych prób Windows i emulatora Androida w raporcie zespołu.

| Zakres | Wynik |
| --- | --- |
| Geometria przed eksportem | Po 81 recept w Pythonie i Javie. Dla każdego szablonu przetestowano rozmiar domyślny oraz osiem kombinacji skrajnych parametrów. Sprawdzono kontakt powierzchni, spójność i pełne gabaryty. |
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

## Długie ciągi znaków interpunkcyjnych w wiadomości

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
