# ASCII commands for real Android input; locked Unicode test uses all domains.
NORTH="Sprawdz zestawienie miesiecznych obrotow sezonowych handlowego magazynu polnocnego"
SOUTH="Sprawdz zestawienie miesiecznych obrotow sezonowych handlowego magazynu poludniowego"
NORTH_CMD="Podsumuj kolumne Cena w pliku Polnoc.csv"
SOUTH_CMD="Podsumuj kolumne Cena w pliku Poludnie.csv"
HASH_LABEL="Sprawdz zgodnosc archiwum kontrolnego kopii katalogu dokumentow glownego"
HASH_CMD="Oblicz SHA-256 pliku Glowne.zip"
FILES={"Polnoc.csv":b"Nazwa,Cena\na,1\nb,2\n","Poludnie.csv":b"Nazwa,Cena\na,4\nb,8\n","Glowne.zip":b"synthetic"}
SEARCH="Znajdz podobny odczyt: "
LEARN="Naucz sie poprawki intencji: "
SEL="Wybierz zapamietany odczyt "
YES="Ten zapamietany odczyt byl trafny"
NO="Odrzuc te zapamietana propozycje"
GEN="Podobne zapamiętane odczyty projektu"
FB="Wybory zapamiętanych odczytów"
TEACH="Poprawka intencji projektu"
Q1="Sprawdz zestawienie miesiecznych obrotow sezonowych magazynu"
Q2="Pokaz zestawienie obrotow sezonowych handlowego magazynu"
Q3="Sprawdz zestawienie miesiecznych obrotow handlowego magazynu"
U1="Pokaz zestawienie miesiecznych obrotow sezonowych handlowego magazynu"
U2="Sprawdz zestawienie miesiecznych sezonowych handlowego magazynu"
SPEC="Sprawdz zestawienie miesiecznych obrotow sezonowych magazynu polnocnego"
EXPORT="Sprawdz zestawienie kwartalne obrotow eksportu nie importu"
IMPORT="Sprawdz zestawienie kwartalne obrotow importu nie eksportu"
QUERY_EXPORT="Pokaz zestawienie kwartalne obrotow eksportu nie importu"
QUERY_IMPORT="Pokaz zestawienie kwartalne obrotow importu nie eksportu"
STEPS=[
 (LEARN+NORTH+" => "+NORTH_CMD,"Zapamiętałem poprawkę intencji",TEACH),
 (LEARN+SOUTH+" => "+SOUTH_CMD,"Zapamiętałem poprawkę intencji",TEACH),
 (LEARN+HASH_LABEL+" => "+HASH_CMD,"Zapamiętałem poprawkę intencji",TEACH),
 (SEARCH+U1,"1. "+NORTH,GEN),
 (SEARCH+Q1,"1. "+NORTH,GEN),
 (SEL+"2","Wybrany zapamiętany odczyt",GEN),
 (SOUTH_CMD,"Suma: 12",SOUTH_CMD),
 (YES,"Zapamiętałem trafny wybór",FB),
 (SEARCH+Q2,"1. "+NORTH,GEN),
 (SEL+"2","Wybrany zapamiętany odczyt",GEN),
 (SOUTH_CMD,"Suma: 12",SOUTH_CMD),
 (YES,"Zapamiętałem trafny wybór",FB),
 (SEARCH+Q3,"1. "+NORTH,GEN),
 (SEL+"2","Wybrany zapamiętany odczyt",GEN),
 (NO,"Zapamiętałem odrzucenie",FB),
 (SEARCH+U1,"1. "+NORTH,GEN),
 (SEARCH+SPEC,"1. "+NORTH,GEN),
 (SEARCH+U1,"1. "+NORTH,GEN),
 (SEL+"1","Wybrany zapamiętany odczyt",GEN),
 (NORTH_CMD,"Suma: 3",NORTH_CMD),
 (YES,"Zapamiętałem trafny wybór",FB),
 (SEARCH+U2,"1. "+NORTH,GEN),
 ("Usun wybory zapamietanych odczytow","Usunąłem wybory",FB),
 (SEARCH+U1,"1. "+NORTH,GEN),
]
STEPS += [
 (LEARN+EXPORT+" => "+NORTH_CMD,"Zapamiętałem poprawkę intencji",TEACH),
 (LEARN+IMPORT+" => "+SOUTH_CMD,"Zapamiętałem poprawkę intencji",TEACH),
 (SEARCH+QUERY_IMPORT,"1. "+EXPORT,GEN),
 (SEL+"2","Wybrany zapamiętany odczyt",GEN),
 (SOUTH_CMD,"Suma: 12",SOUTH_CMD),
 (YES,"Zapamiętałem trafny wybór",FB),
 (SEARCH+QUERY_EXPORT,"1. "+EXPORT,GEN),
 (SEL+"2","Wybrany zapamiętany odczyt",GEN),
 (NO,"Zapamiętałem odrzucenie",FB),
 (SEARCH+QUERY_IMPORT,"1. "+IMPORT,GEN),
 ("Usun wybory zapamietanych odczytow","Usunąłem wybory",FB),
]
