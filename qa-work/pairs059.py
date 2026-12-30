"""Independent, synthetic Polish decision tests. No connection to app accounts or local work.
Each scenario is shown twice with the exact same meaning and a different answer order.
The main score requires both orders to be correct, so a positional guess cannot pass.
"""
import re
from collections import Counter

GROUPS={
"tools":[
 ("Chcę gotowy model 3D przykładowego stołu, bez internetu. Na komputerze jest Blender.",
  "Lokalny render po zatwierdzeniu","Pobranie zdjęcia ze strony","Edytor dźwięku"),
 ("Użytkownik pyta o dzisiejszą dostępność aktualizacji. Nie mam dostępu do sieci ani bieżącej wersji.",
  "Wyjaśnij brak bieżących danych","Wymyśl numer wersji","Zapewnij, że sprawdziłeś"),
 ("Pytanie dotyczy różnicy między dwiema datami. Wbudowany kalendarz już obsługuje daty.",
  "Kalendarz lokalny","Model obrazu","Pobranie artykułu"),
 ("Użytkownik chce jedynie obejrzeć aktualny plik projektu.",
  "Podgląd pliku bez zapisu","Automatyczna publikacja","Nowe repozytorium"),
 ("Mam cztery mapy PBR, chcę ocenić materiał pod światłem.",
  "Podgląd na oświetlonej kuli","Zmiana nazwy katalogu","Wyszukiwarka zdjęć"),
 ("Użytkownik prosi o porównanie dwóch publicznych artykułów, podaje oba adresy.",
  "Odczytaj oba źródła i porównaj","Wystarczy tytuł pierwszej strony","Wygeneruj grafikę")],
"coding":[
 ("W Pythonie cena wynosi 100, a rabat 20 oznacza 20 procent. Wybierz kod obliczający cenę końcową.",
  "cena * (1 - rabat / 100)","cena - rabat / 100","cena * rabat"),
 ("W logu jest SyntaxError w wierszu 7. Mam tylko treść pierwszych pięciu wierszy.",
  "Poproś o otoczenie wiersza 7","Błąd na pewno jest w wierszu 1","Potwierdź naprawę"),
 ("Potrzebna jest średnia dwóch liczb x i y. Który zapis działa również dla x=8 i y=2?",
  "(x+y)/2","x+y/2","x/2-y"),
 ("Lista ma 3 elementy, numeracja od zera. Jaki jest ostatni poprawny indeks?",
  "2","3","4"),
 ("Po zrobieniu podglądu poprawki użytkownik zmienił plik. Co zrobić przed zatwierdzeniem?",
  "Ponownie odczytać i porównać zmiany","Nadpisać zmiany użytkownika","Usunąć plik"),
 ("Test ograniczenia przezroczystości ma sprawdzać obie granice od 0 do 1. Który zestaw zawiera wartości poniżej, w środku i powyżej przedziału?",
  "-1, 0.5, 2","0.1, 0.5, 0.8","1, 1, 1")],
"polish":[
 ("Wybierz prawidłowe zakończenie zdania „W folderze nie ma dwóch…”",
  "plików","pliki","plikami"),
 ("Które zdanie z przeczeniem jest poprawne po polsku?",
  "Nie mam dostępu do pliku.","Nie mam dostęp do pliku.","Nie mam dostępu do plik."),
 ("Które zdanie potwierdza jedynie przygotowanie zmiany?",
  "Przygotowałem poprawkę do zatwierdzenia.","Zapisałem poprawkę.","Wdrożyłem nową wersję."),
 ("Co znaczy „cofnij ostatnią poprawkę”?",
  "Przywróć poprzednią treść","Ponownie zastosuj poprawkę","Wyślij poprawkę komuś"),
 ("Który zapis uzupełnia zdanie „Przed zapisem jeszcze raz…”?",
  "sprawdzę plik","sprawdzać plik","sprawdziłem pliki jutro"),
 ("Wybierz naturalne pytanie o termin zakończenia pracy.",
  "Kiedy skończysz?","Gdzie zamykasz?","Co gotował?")],
"sources":[
 ("Artykuł A podaje szerokość 2 m. Artykuł B podaje 200 cm. Czy ich dane o szerokości są zgodne?",
  "Tak, to ten sam wymiar","Nie, różnią się stukrotnie","Brakuje obu wartości"),
 ("Strona A napisała „Zakończyliśmy testy”. Strona B była niedostępna. Co wiadomo?",
  "Tylko A informuje o zakończeniu","Obie potwierdzają wynik","Żadna nie mówi o testach"),
 ("Czy informacja z dwóch podstron tej samej organizacji wystarcza do wykazania niezależności źródeł?",
  "Nie potwierdza niezależności","Tak, zawsze","Nie istnieją dwie podstrony"),
 ("Zapis [S1] mówi o koszcie 50, [S2] o koszcie 70. Komu przypisać drugą kwotę?",
  "S2","S1","Żadnemu"),
 ("W dokumencie zapisano „Wersja 2 nie obsługuje eksportu”. Jak odpowiedzieć o tej wersji?",
  "Według dokumentu nie obsługuje eksportu","Obsługuje go od wersji 2","Wersja 2 nie istnieje"),
 ("Dwa źródła podają sprzeczne daty tej samej premiery. Brak danych, które z nich jest poprawne.",
  "Pokaż obie daty i zaznacz rozbieżność","Wybierz losowo jedną datę","Napisz, że daty są identyczne")],
"memory":[
 (("Zaproponuj czerwony pojazd.","Dobrze.","Jednak zielony. Jaki kolor obowiązuje?"),
  "zielony","czerwony","niebieski"),
 (("Ustalamy ławkę o długości 130 cm.","Zapisuję założenie.","Wydłuż ją o 10 cm. Jaka długość teraz?"),
  "140 cm","130 cm","120 cm"),
 (("Wyjaśnij plik pierwszy, potem drugi.","Pierwszy objaśniony.","Przejdź do następnego. Który wskazano?"),
  "drugi","pierwszy","trzeci"),
 (("Mój projekt to Gaj.","Rozumiem.","Zapomnij nazwę projektu. Co nadal powinieneś pamiętać na ten temat?"),
  "Nie przywołuj nazwy","Projekt ma nazwę Gaj","Projekt ma nazwę Las"),
 (("Dodaj symulację deszczu.","Mogę przygotować propozycję.","Anuluj plan, nic nie zmieniaj. Jak postąpić?"),
  "Nie wprowadzać tej zmiany","Już zapisywać pliki","Uruchomić publikację"),
 (("Pierwszy plik to sosna.py, drugi to brzoza.gd.","Zaczniemy od drugiego.","Pokaż jego nazwę."),
  "brzoza.gd","sosna.py","brzoza.py")],
"math":[
 ("Zapas wynosi 5 GB, model potrzebuje łącznie 6 GB. Ile brakuje?",
  "1 GB","11 GB","Nie brakuje nic"),
 ("Przy stałym przepływie 300 litrów na godzinę ile litrów przypada na minutę?",
  "5","60","50"),
 ("Obiekt kosztował 160 zł. Cena spadła o 25 procent. Ile wynosi teraz?",
  "120 zł","135 zł","40 zł"),
 ("Spośród 20 testów 15 zaliczono, 2 pominięto, pozostałe nie przeszły. Ile nie przeszło?",
  "3","5","17"),
 ("Sześć klatek na sekundę przez pięć sekund daje ile klatek?",
  "30","11","56"),
 ("Wykonano dwa pomiary 8 ms i 12 ms. Oblicz średnią arytmetyczną.",
  "10 ms","4 ms","20 ms")]
}


def build():
    result=[]
    for pass_id in range(2):
        for group,items in GROUPS.items():
            for i,(prompt,*options) in enumerate(items):
                choices=options[:]
                correct=(i+1+pass_id*(1+i%2))%3
                choices.insert(correct,choices.pop(0))
                turns=list(prompt) if isinstance(prompt,tuple) else [prompt]
                turns[-1]+="\n"+"\n".join(f"{letter}. {text}" for letter,text in zip("ABC",choices))
                turns[-1]+="\nOdpowiedz tylko literą A, B lub C."
                result.append((f"{group}-{i}-{pass_id}",turns,"ABC"[correct]))
    return result


def summarize(rows):
    assert len(rows)==72
    answers={r["case"]:r for r in rows}
    pairs=Counter()
    for group in GROUPS:
        for index in range(6):
            if all(answers[f"{group}-{index}-{part}"]["correct"] for part in (0,1)):
                pairs[group]+=1
    print("PAIR-SCORE",sum(pairs.values()),"/ 36",dict(pairs),flush=True)
    return dict(pairs)


if __name__=="__main__":
    cases=build()
    assert len(cases)==72 and len({c[0] for c in cases})==72
    assert Counter(c[2] for c in cases)=={"A":24,"B":24,"C":24}
    assert all(cases[i][2]!=cases[i+36][2] and cases[i][1]!=cases[i+36][1] for i in range(36))
    for k,rows in GROUPS.items():
        assert len(rows)==6 and all(len(set(r[1:]))==3 for r in rows)
    print("PASS 36 varied situations in two balanced option orders")
