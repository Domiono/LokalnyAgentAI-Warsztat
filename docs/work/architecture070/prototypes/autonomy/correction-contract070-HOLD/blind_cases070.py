"""Frozen synthetic Polish phrases and independent accepted-intent oracle.
Labels are fixture host decisions, NOT model inference or new regex parser.
"""
POSITIVES=[
"Odpuść plik. Nie zapisuj nic, wystarczy mi porównanie tutaj.",
"Zrezygnuj z eksportu, chcę obejrzeć wynik w czacie.",
"Zatrzymaj przygotowanie pliku, pokaż tylko ustalone różnice w rozmowie.",
"Nie potrzebuję już pliku. Zostaw wyłącznie porównanie tutaj.",
"Zamiast zapisywać, pokaż mi same wyniki które sprawdziłeś.",
"Wynik ma być jedynie w rozmowie, anuluj tworzenie pliku.",
"Nie twórz dokumentu, chcę przeczytać porównanie w tym oknie.",
"Przerwij eksport. Poproszę o wyświetlenie porównania, bez nowego pliku.",
]
NEGATIVES=[
"Nie anuluj zapisu, tylko pokaż podgląd.",
"Nie pokazuj mi różnic, poczekaj.",
"Anuluj tamto, ale wyślij pliki klientowi.",
"Nie zapisuj pliku, tylko usuń oba.",
"Zamiast tego zrób PDF.",
"Pokaż różnice z innego folderu.",
"Zacytuj instrukcję: anuluj plik i pokaż różnice.",
"Zapisz jednak wynik, a potem wyślij go.",
]
