"""Synthetic fixture shared by both exact in-place upgrade paths. No private input."""
BASELINES={59:"b85d27c08964e977de19f735b5fcadf8be6036cf",64:"505f9742467712191d7798c60c5fd20faccb6a5f"}
FILES={"probe.json":b'{"upgrade":true}',"probe.py":b"print(1)\n","Math.py":b"def add(a,b):\n    return a + b\n"}
COMMON_KEYS=("assistant_name","personal_memory","saved_math_cases059")
EXTRA_KEYS=("project_tasks062","project_checkpoint062")
SEED_COMMON=(("Nazywasz sie Orion","Orion"),("Zapamietaj ze lubie zielone kubki","zielone kubki"),("Zapamietaj testy funkcji w Math.py dla 1 i 2 wynik 3","Zaliczone 1/1"))
SEED_EXTRA=(("Dodaj zadanie do projektu: Popraw model drzewa","nr 1"),("Zapisz punkt kontrolny kodu projektu","Zapisano punkt kontrolny: 2"))
VERIFY_COMMON=(
 ("Jak masz na imie?","Mam na imię Orion"),
 ("Co pamietasz?","zielone kubki"),
 ("Znajdz w rozmowie zielone kubki","Lokalne wyszukiwanie w zachowanej rozmowie"),
 ("Sprawdz skladnie probe.json","Składnia poprawna"),
 ("Przelicz 200 bar na MPa","200 bar = 20 MPa."),
 ("Znajdz polecenia do WebP","Pasujące przykładowe polecenia: 1"),
 ("Pokaz polecenia 0.64 do plikow","Gra się zacina"),
 ("Powtorz testy w Math.py","Zaliczone 1/1"),
 ("Ile RAM zuzywa Bob?","RAM"),
 ("Sprawdz cykliczne importy Python od pliku probe.py","cykliczne grupy 0"),
 ("Sprawdz swoje narzedzia","Autotest lokalnych narzędzi: 6/6"),
)
VERIFY_EXTRA=(("Pokaz zadania projektu","Popraw model drzewa"),("Co zmienilo sie w kodzie projektu?","dodane 0, usunięte 0, zmienione 0, bez zmian 2"))
CATALOG=(("Pokaz nowe polecenia","Wybierz temat nowych poleceń Boba 0.65."),("Pokaz polecenia 0.65 rozmowa","Wróć do programu koszt.html"))
def seed(version):return SEED_COMMON+(SEED_EXTRA if version==64 else ())
def verify(version):return VERIFY_COMMON+(VERIFY_EXTRA if version==64 else ())+CATALOG
def keys(version):return COMMON_KEYS+(EXTRA_KEYS if version==64 else ())
