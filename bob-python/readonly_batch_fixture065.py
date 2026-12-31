import hashlib
from glb_bounds_fixture059 import fixture
Q="Zrob kolejno: Przelicz 180 l/h na l/min; Podsumuj kolumne cena w pliku dane.csv; Sprawdz duplikaty kluczy w pliku ustawienia.json; Sprawdz SHA-256 pliku dane.csv; Sprawdz wymiary siatek GLB w pliku bounds.glb"
FILES={"dane.csv":b"nazwa,cena\na,12\nb,18\n","ustawienia.json":b'{"k":1,"k":2}',"bounds.glb":fixture()}
BAD="Zrob kolejno: Podsumuj kolumne cena w pliku dane.csv; Usun plik dane.csv"
FOLLOW="Zrob kolejno: Przelicz 180 l/h na l/min; A dla 300"
def check(result):
    for text in ("1. 180 l/h = 3 l/min.","Suma: 30","Powtórzone klucze w tych samych obiektach JSON: 1.",hashlib.sha256(FILES["dane.csv"]).hexdigest(),"GLB: potwierdzone wymiary prymitywów 1, niepotwierdzone 1"):
        assert text in result,(text,result)
