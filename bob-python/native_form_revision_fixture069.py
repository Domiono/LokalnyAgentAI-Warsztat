"""Natural form revision fixture, exact schemas and independent change expectations."""
from native_form_intent_fixture069 import A,C,P
ADD="Dodaj pole Telefon"
ADDED=A+[{"label":"Telefon","type":"tekst"}]
RENAME="Zmień nazwę pola Kwota na Koszt"
RENAMED=[A[0],{"label":"Koszt","type":"liczba"},A[2],ADDED[-1]]
REMOVE="Usuń pole Data zakupu"
REMOVED=[A[0],RENAMED[1],ADDED[-1]]
TYPE="Zmień typ pola Koszt na tekst"
TYPED=[A[0],{"label":"Koszt","type":"tekst"},ADDED[-1]]
CASES=[
 (ADD,P,("add","Telefon")),
 ("a możesz dodać do formularza pola Uwagi, Termin zwrotu?",P,("add","Uwagi, Termin zwrotu")),
 (RENAME,P,("rename","Kwota","Koszt")),
 (REMOVE,P,("remove","Data zakupu")),
 (TYPE,P,("type","Koszt","tekst")),
 ("Ustaw pole Kwota na liczbowe",P,("type","Kwota","liczbowe")),
 ("zmień typ pola Data zakupu na tekst",P,("type","Data zakupu","tekst")),
 ("Przemianuj pole „Nazwa” na Przedmiot",P,("rename","„Nazwa”","Przedmiot")),
 ("Usuń z formularza pole Uwagi",P,("remove","Uwagi")),
 ("Zmień pole Kwota na Koszt",P,("hold",)),
 ("Dodaj pole Uwagi i zbuduj APK",P,("hold",)),
 ("Usuń pole Kwota i wyślij",P,("hold",)),
 ("Dodaj do formularza przycisk oblicz",P,("hold",)),
 ("Zmień nazwę formularza na Moje wydatki",P,("hold",)),
 ("Dodaj pole Telefon",None,None),
 ("Dodaj pole Telefon",{"kind":"local_app064"},None),
 ("Przygotuj APK",P,None),
 ("Zrób mi program do odczytu plików docx na Androidzie",P,None),
 ("Nie usuwaj pola Kwota",P,None),
]
