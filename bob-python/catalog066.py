"""Version 0.66: searchable, inert examples, never executes a task."""
import re
GROUPS=[
 ("rozmowa","Rozmowa, tekst i zadania","rozmowa","Po pytaniu o funkcje możesz zakwestionować odpowiedź. Redakcja wskazanego akapitu wymaga bieżącego tekstu i podanego nowego brzmienia; swobodna redakcja takiego fragmentu przez model nie została potwierdzona. Odrzucenie dotyczy oczekującej lokalnej propozycji, nie cofa zapisu ani uruchomionego zadania.",[
  ("Zapytaj o rzeczywiste funkcje internetu","Możesz przeszukiwać internet"),
  ("Zakwestionuj poprzednią odpowiedź o internecie","Jesteś w błędzie"),
  ("Wstaw nową treść zakończenia","Zmień zakończenie na: Lena i kot wrócili do domu."),
  ("Wskaż, na co Bob czeka","Co czeka na zatwierdzenie?"),
  ("Wstrzymaj zapis, zachowaj propozycję","Nie rób tego"),
  ("Odrzuć oczekującą poprawkę","Odrzuć poprawkę"),
  ("Sprawdź RAM (dotychczasowe polecenie)","Ile RAM zużywa Bob?"),
 ]),
 ("internet","Internet: naturalny research","internet","Zmień temat według potrzeb. Możliwość wyszukiwania nie oznacza dostępności każdej witryny. Przy porównaniach Bob wskazuje ograniczenia i odczytane źródła; nie zgaduje aktualnego stanu.",[
  ("Zapytaj o obecną sytuację","Co się teraz dzieje w porcie Gdynia?"),
  ("Porównaj publiczne narzędzia pod dwoma względami","Czym różnią się Inkscape i Krita pod względem licencji i eksportu SVG?"),
  ("Zadaj szczegółowe pytanie techniczne","Jak działa filtracja dynamiczna membranowa?"),
  ("Zapytaj o cennik wskazanej publicznej witryny","Jaki jest cennik wynajmu na example.com?"),
 ]),
 ("zrodla","Internet: dowody i dokumenty","zrodla","Polecenia odnoszą się do rzeczywiście zachowanych wyników researchu. Dostosuj S1/S2 i nazwę dokumentu do odczytu. Bob obsługuje wskazany dokument tekstowy, nie obiecuje odczytu PDF.",[
  ("Sprawdź zgodność deklaracji źródeł","Czy te źródła potwierdzają, że Godot obsługuje format glTF?"),
  ("Pokaż rzeczywisty odczyt źródła","Pokaż odczyt źródła S2"),
  ("Przeczytaj wskazany dokument tekstowy","Przeczytaj dokument Instrukcja TXT ze źródła S1"),
  ("Przeszukaj odczytany dokument","Znajdź w dokumencie napięcie"),
 ]),
 ("dane","Dane i naturalne lokalne odczyty","dane","Wybierz folder projektu i dostosuj nazwy plików. Korektę wprowadź po rzeczywistym odczycie, nie po otwarciu katalogu. Plan kolejnych odczytów nie zapisuje plików.",[
  ("Uprzejme pytanie o kolumnę CSV","Bob, mam prośbę: podsumuj kolumnę Cena w pliku Dane.csv"),
  ("Wykonaj kolejne odczyty i kontynuację","Najpierw podsumuj kolumnę Cena w pliku Dane.csv, potem w pliku Drugi.csv, następnie jakie wymiary ma Obraz.png?"),
  ("Skoryguj poprzednią kolumnę","Chodziło mi o kolumnę Koszt"),
  ("Skoryguj rozmiar GLB na wymiary","Nie o to chodziło, miałem na myśli wymiary"),
  ("Przelicz kolejne wartości w jednej prośbie","Najpierw przelicz 180 l/h na l/min, potem dla 300, następnie oblicz 1/3"),
  ("Sprawdź plik i zaproponuj bezpieczną poprawkę","Najpierw sprawdź plik Broken.json, potem zaproponuj poprawkę"),
 ]),
 ("programowanie","Programowanie: diagnoza i poprawki","programowanie","Wybierz swój folder źródeł. Przykłady z testami dostosuj do rzeczywistych wyników oczekiwanych funkcji. Bob przygotowuje rozpoznane, ograniczone propozycje, nie zapisuje ich sam i nie gwarantuje naprawy każdej usterki.",[
  ("Zapisz przykłady testowe lokalnej funkcji","Zapisz testy w Price.py dla 50 wynik 50 oraz 100 wynik 90 oraz 200 wynik 180"),
  ("Opisz błąd rabatu po zapisaniu testów","Rabat od 100 nie działa, popraw to"),
  ("Opisz błąd koszyka po zapisaniu testów","Koszyk zaniża mi cenę, ogarnij to"),
  ("Zdiagnozuj brak reakcji przycisku w Godot","Przycisk nie reaguje, popraw"),
  ("Zdiagnozuj błąd lokalnego importu Python","Aplikacja nie uruchamia się, błąd importu, popraw"),
  ("Zapisz testy wywołań funkcji z pomocniczym modułem","Zapisz testy wywołań w Invoice.py dla 10 i 2 wynik 27 oraz 20 i 3 wynik 67 oraz 0 i 5 wynik 7 oraz 7 i 4 wynik 35"),
 ]),
 ("nauka","Nauka intencji i lokalne doświadczenia","nauka","Wybierz folder i ucz wyłącznie jawnych, lokalnych odczytów. Własne poprawki są sprawdzane przed użyciem; nie trenują wag modelu. Test doboru narzędzi wymaga uruchomionego modelu i nie daje prawa do automatycznego wykonania.",[
  ("Zapisz własne sformułowanie odczytu","Naucz się poprawki intencji: Sprawdz obroty kwartalu => Podsumuj kolumne Cena w pliku Dane.csv"),
  ("Pokaż zapamiętane poprawki intencji","Pokaż poprawki intencji"),
  ("Wyeksportuj lokalne odczyty projektu","Wyeksportuj odczyty projektu do pliku BobOdczyty.json"),
  ("Zaimportuj jawne odczyty projektu","Zaimportuj odczyty projektu z pliku BobOdczyty.json"),
  ("Oceń typ opisanego zadania","Oceń typ zadania: Pokaż wiersze 4-8 w pliku Physics.gd"),
  ("Przetestuj dobór narzędzi modelu","Przetestuj dobór narzędzi modelu"),
  ("Porównaj zapisane testy doboru narzędzi","Porównaj testy doboru narzędzi"),
 ]),
 ("modelowanie","Modele 3D z opisu i pomiary","modelowanie","Lokalne modele mają ograniczone kształty, nie są dowolną fotorealistyczną generacją. Polecenia o wymiarach lub trójkątach wpisz po utworzeniu modelu GLB. Szkic i recepta nie potwierdzają renderu.",[
  ("Utwórz lokalny prosty model krzesła","Zrób model 3D krzesła"),
  ("Wybierz obraz albo lokalny model jednego obiektu","Chciałbym obraz albo model 3D krzesła lokalnie"),
  ("Zbuduj układ blatu i czterech nóg","Zbuduj model 3D z ukladu: brazowa bryla blat 80x50x4 cm na wysokosci 70 cm; czarna bryla noga 5x5x70 cm pod czterema naroznikami blat odsun 3 cm; czerwony walec kubek 10x10x15 cm na srodku blat"),
  ("Zbuduj prostą ozdobę z opisu","Zrob model 3D ozdoby. Podstawa to szara kamienna plyta o szerokosci 60 cm, glebokosci 40 cm i grubosci 5 cm, na ziemi. Na podstawie poloz szara drewniana plyte o nazwie platforma, 40 na 30 na 4 cm. Na niej postaw cztery zolte kule o nazwie ozdoba, o srednicy 6 cm, w okregu o promieniu 10 cm."),
  ("Zbuduj bryłę po krzywej","Zbuduj bryłę po krzywej: 0/0/0; 50/0/20; 50/100/0; 100/100/50 cm promień 5 cm"),
  ("Zmierz poprzedni rzeczywisty model","Pokaż parametry tego modelu"),
  ("Spytaj o trójkąty poprzedniego GLB","Ile ma trójkątów?"),
  ("Zmień wysokość części wraz z podpartymi częściami","Zmień wysokość części kolumna szkicu 3D na 55 cm wraz z podpartymi częściami"),
 ]),
 ("grafika","Grafika, materiały i render","grafika","Wybierz folder projektu i dostosuj nazwy modeli, obiektów i map. Modyfikacje zasobów przygotowują kopie lub wynik do przeglądu. Pobranie materiału wymaga publicznego źródła. Zadanie renderu wymaga właściwego środowiska Blendera.",[
  ("Ustaw obiekt nad innym obiektem GLB","Ustaw obiekt cargo_group nad obiektem base w GLB layout.glb, odstęp 5 cm"),
  ("Zmień chropowatość i metaliczność materiału GLB","Ustaw materiał paint w GLB prop.glb: chropowatość 25% i metaliczność 80%"),
  ("Utwórz płaskie UV modelu GLB","Utwórz płaskie UV dla GLB panel.glb na płaszczyźnie XZ"),
  ("Zwiększ teksturę z próbki PNG","Utwórz większą teksturę z próbki PNG sample.png rozmiar 128 px"),
  ("Przygotuj zadanie renderu sceny GLB","Przygotuj render sceny GLB prop.glb z ukosa światło studyjne"),
  ("Odczytaj zapisaną paczkę zadania renderu","Wczytaj zadanie renderu sceny z pliku render.zip"),
  ("Spróbuj pobrać publiczny materiał AmbientCG","Pobierz materiał ambientCG Concrete034"),
 ]),
]
NOTE="Wybierz temat nowych poleceń Boba 0.66. Kliknięcie tylko wstawia przykład do pola rozmowy. Ulepszenia automatyczne nie wymagają poleceń: ochrona RAM-u podczas ładowania i pracy modelu, sprawniejsze odczyty, podgląd i pamięć zasobów, bezpieczniejsze zarządzanie lokalnymi zadaniami oraz dokładniejsze wyszukiwanie i ocena źródeł. Nie oznacza to dowolnego modelowania ani samoczynnego treningu AI. Katalog nie przywraca kontekstu: polecenia zależne od wyniku wpisz po wykonaniu odpowiedniego zadania."
def request(t):
 if t in ("pokaz nowe polecenia","pokaz nowe polecenia 0.66","pokaz polecenia 0.66"):return "batch66:menu"
 m=re.fullmatch(r"pokaz (?:nowe )?polecenia 0\.66(?: do)? (.+)",t)
 if m:
  k={"internetu":"internet","grafiki":"grafika","plikow":"dane","codzienne":"rozmowa","modeli":"modelowanie"}.get(m[1],m[1])
  if k in {g[0] for g in GROUPS}:return "batch66:"+k
 return None
def rows(cat):
 if cat=="batch66:menu":return [{"label":label,"message":"Pokaż polecenia 0.66 "+query} for _,label,query,_,_ in GROUPS]
 return [{"label":l,"message":m} for key,_,_,_,items in GROUPS if cat=="batch66:"+key for l,m in items]
def answer(cat):
 if cat=="batch66:menu":return NOTE
 for key,label,_,note,items in GROUPS:
  if cat=="batch66:"+key:return "Przykłady 0.66: "+label+". Dostosuj nazwy i wyślij. Sam wybór niczego nie uruchamia. "+note+"\n"+"\n".join(m for _,m in items)
 return ""
def current(cat):return isinstance(cat,str) and (cat=="batch66:menu" or cat in {"batch66:"+g[0] for g in GROUPS})
def search_rows():return [(label,message,"batch66 "+key) for key,title,_,_,items in GROUPS for label,message in items]
