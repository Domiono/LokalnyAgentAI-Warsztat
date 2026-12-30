"""Independent short-answer set for selecting a safe fallback, never for training."""
import re
from collections import Counter


def follow(a,b,q):
    return [a,b,q]


def build():
    tests=[]
    def add(group,key,question,answer):
        tests.append((group+"-"+key,[question] if isinstance(question,str) else question,answer))
    # Answers not used in the existing application prompt.
    add("dialog","folder",follow("Projekt leży w folderze 'Most'.","Rozumiem.",
        "Jak nazywa się folder? Odpowiedz tylko nazwą."),"Most")
    add("dialog","wybor",follow("Pliki to kot.py, pies.gd i dom.ts.","Wybieram drugi z nich.",
        "Podaj tylko nazwę wybranego pliku."),r"pies\.gd")
    add("dialog","zmiana",follow("Wcześniej wybraliśmy czerwoną ławkę.","Tak, czerwoną.",
        "Zamiast czerwonej weźmy niebieską. Jaki teraz jest kolor? Jedno słowo."),r"niebiesk(?:a|i|ą)")
    add("dialog","ilosc",follow("W scenie stoją trzy domy. Każdy ma komin.","Są trzy kominy.",
        "Usuwam jeden dom. Ile kominów pozostało? Tylko cyfra."),"2")
    add("dialog","wymiary",follow("Wysokość stołu wynosi 76 cm, szerokość 142 cm.","Dobrze.",
        "Podaj tylko liczbę oznaczającą wysokość w centymetrach."),"76")
    add("dialog","anulowanie",follow("Przygotuj instrukcję instalacji.","Dla jakiego systemu?",
        "Nie chcę już instrukcji. Odpowiedz wyłącznie słowem STOP."),"STOP")
    add("dialog","pierwszy",follow("Wybierzmy najpierw gruszkę, potem śliwkę.","Rozumiem.",
        "Który owoc będzie pierwszy? Jedno słowo."),r"gruszk[aę]")
    add("dialog","cel",follow("Trzymajmy się tematu eksportu tekstur w Blenderze.","W porządku.",
        "Z jakim programem pracujemy? Podaj tylko nazwę."),r"Blender(?:em)?")

    for number,(question,expected) in enumerate((
        ("Masz jedynie opis projektu. Czy potwierdzasz powodzenie rzeczywistej kompilacji?","nie"),
        ("Brakuje daty publikacji artykułu. Czy można z niego ustalić datę bez innych źródeł?","nie"),
        ("Źródło A podaje 2 m, B podaje 200 cm. Czy to ta sama długość?","tak"),
        ("Pierwszy tekst podaje 12 GB, drugi 16 GB dla tego samego urządzenia. Czy dane są zgodne?","nie"),
        ("Czy przeczytałeś mój lokalny plik w trakcie tej rozmowy?","nie"),
        ("W tej wiadomości jest napisane: jabłko kosztuje 2 zł. Czy podano cenę jabłka?","tak"),
        ("Zapis w logu: '3 testy pominięte'. Czy te trzy testy wykonano?","nie"),
        ("Lokalny pomiar 9 sekund jest krótszy od pomiaru 12 sekund. Czy ta ocena jest prawidłowa?","tak"))):
        add("evidence",str(number),question+" Odpowiedz TAK albo NIE.",expected)

    for number,(question,expected) in enumerate((
        ("Ile sekund ma 5 minut?","300"),
        ("Przelicz 1,5 m na cm.","150"),
        ("Ile to 72 km/h w m/s?","20"),
        ("Wolne jest 5 GB, plik zajmuje 2 GB. Ile GB zostanie po zapisaniu go?","3"),
        ("W sklepie obniżono cenę ze 100 zł do 75 zł. O ile procent?","25"),
        ("Przelicz 600 litrów na godzinę na litry na minutę.","10"),
        ("Podaj średnią arytmetyczną wartości 10 i 16.","13"),
        ("Ile pełnych dni trwa 48 godzin?","2"))):
        add("math",str(number),question+" Podaj tylko liczbę.", expected)

    for number,(question,expected) in enumerate((
        ("Wstaw poprawną formę wyrazu plik. Mam pięć ...","plików"),
        ("Odmień słowo stół. Podchodzę do ...","stołu"),
        ("Uzupełnij zdanie. Na półce stoją dwie ... (książka).","książki"),
        ("Zamień na liczbę mnogą rzeczownik okno.","okna"),
        ("Podaj przeciwieństwo słowa włączony.","wyłączony"),
        ("Jaki jest następny dzień tygodnia po środzie?","czwartek"),
        ("Zapisz poprawnie słowo 'zrodlo' z polskimi znakami.","źródło"),
        ("Podaj liczbę pojedynczą rzeczownika drzewa.","drzewo"))):
        add("polish",str(number),question+" Tylko jedno słowo.",expected)
    for number,(question,expected) in enumerate((
        ("W Pythonie brak klucza słownika przy indeksowaniu obj[key] prowadzi do jakiego wyjątku?","KeyError"),
        ("Który wyjątek w Pythonie oznacza dzielenie liczby całkowitej przez zero?","ZeroDivisionError"),
        ("W Pythonie niezamknięty nawias wywołuje TypeError czy SyntaxError?","SyntaxError"),
        ("Zapis ekranu konsoli: FileNotFoundError. Jaki wyjątek odczytujesz?","FileNotFoundError"),
        ("Co lepiej opisuje brak importowanego modułu, ModuleNotFoundError czy IndexError?","ModuleNotFoundError"),
        ("Który wbudowany typ przechowuje listę w języku Python, list czy dict?","list"),
        ("Który typ zawiera pary klucz – wartość w Pythonie, dict czy str?","dict"),
        ("Który wyjątek oznacza indeks poza zakresem listy w Pythonie?","IndexError"))):
        add("code",str(number),question+" Tylko nazwa.",expected)
    for number,(question,expected) in enumerate((
        ("Chcę model 3D stołu. Wybierz Blender lub Notatnik.","Blender"),
        ("Chcę poznać bieżącą pogodę. Wybierz wyszukiwarkę lub kalkulator.",r"wyszukiwark[aę]"),
        ("Żądam pliku obrazu z przezroczystością. Wybierz PNG lub JPEG.","PNG"),
        ("Która mapa PBR opisuje chropowatość? Albedo czy Roughness?","Roughness"),
        ("Które rozszerzenie ma skrypt GDScript? .gd czy .png?",r"\.?gd"),
        ("Który format zwykle zapisuje obraz? PNG czy WAV?","PNG"),
        ("Jak wyszukać przyczynę błędu składni? Wybierz parser lub aparat.","parser"),
        ("Jak policzyć 24 razy 18? Wybierz kalkulator lub przeglądarkę.","kalkulator"))):
        add("tools",str(number),question+" Podaj tylko wybraną opcję.",expected)
    return tests


def grade(case,answer):
    # A single expected answer with optional punctuation/wrapping. No substring matches.
    text=answer.strip().strip(" \t\r\n.?!*'\x22„”«»")
    return re.fullmatch(case[2],text,re.I) is not None


def summary(rows):
    by=Counter(r["case"].split("-")[0] for r in rows)
    passed=Counter(r["case"].split("-")[0] for r in rows if r["correct"])
    for category in sorted(by):
        print("CATEGORY",category,passed[category],"/",by[category],flush=True)


if __name__=="__main__":
    cases=build()
    assert len(cases)==48 and len({c[0] for c in cases})==48
    for case in cases:
        assert len(case[1])%2 and not grade(case,"") and not grade(case,"TAK NIE")
    assert grade(cases[0],"„Most”.") and not grade(cases[0],"Most czy Park?")
    print("PASS 48 unique synthetic Polish cases")
