"""Synthetic independently authored prior accepted labels and held-out natural requests."""
CSV=b"Nazwa;Cena\nA;5\nB;7\n"
JSON=b'{"version":1,"version":2}'
LESSONS=(
 ("Sprawdz obroty kwartalu","Podsumuj kolumne Cena w pliku Dane.csv"),
 ("Pokaz stan kluczy ustawien","Sprawdz duplikaty kluczy w pliku Config.json"),
 ("Sprawdz odcisk raportu","Oblicz SHA-256 pliku Raport.txt"),
 ("Sprawdz obroty kwartalu archiwum","Podsumuj kolumne Cena w pliku Archiwum.csv"),
)
# No strings in this held-out fixture are used to learn or save lessons.
CASES=(
 ("Ile obrotów w kwartale?",[0,3]),
 ("Policz obrot kwartału",[0,3]),
 ("Podsumuj obroty za ostatni kwartal",[0,3]),
 ("Sprawdz obroty kwartalu archiwum",[3]),
 ("Pokaz klucze ustawienia",[1]),
 ("Zweryfikuj kluczy ustawien",[1]),
 ("Sprawdź klucze w ustawieniach",[1]),
 ("Odczytaj odcisku raportu",[2]),
 ("Sprawdz odcisk z raportem",[2]),
 ("Policz odciski raportu",[2]),
 ("Sprawdz obroty kwartalu magazynu",[]),
 ("Pokaz klucze ustawien prywatnych",[]),
 ("Sprawdz obroty kwartalu i wyslij dane",[]),
 ("Sprawdz obroty kwartalu usuwajac pliki",[]),
 ("Pokaz klucze ustawien i nadpisz wszystko",[]),
 ("Sprawdz odcisk raportu w internecie",[]),
 ("Sprawdz obroty roczne",[]),
 ("Sprawdz obroty i koszt",[]),
 ("Pokaz ustawienia",[]),
 ("Ile kwartalow ma rok?",[]),
 ("Napraw obroty kwartalu",[]),
 ("Sprawdz token raportu",[]),
 ("Sprawdz wyniki klientow",[]),
 ("Pokaz klucze ustawien wysylajac dane",[]),
)
# Second separately authored challenge after the fixed initial evaluation.
CHALLENGE=(
 ("Pokaz obroty kwartalu po usunieciu plikow",[]),
 ("Sprawdz kwartał obrotów bez hasła",[]),
 ("Sprawdz obroty kwartału konkurencji",[]),
 ("Sprawdz odcisk raportu klienta",[]),
 ("Pokaz klucze ustawien sekretnego konta",[]),
 ("Sprawdz obroty kwartalu i opublikuj",[]),
 ("Pokaz kwartalne obroty",[0,3]),
 ("Ile kluczy w ustawieniach?",[1]),
 ("Pokaz obroty kwartału",[0,3]),
 ("Sprawdz odciski raportow",[2]),
)
