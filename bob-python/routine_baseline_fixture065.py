from project_routines_fixture065 import CSV,JSON,JSON_CHANGED,SAVE,DROP
CSV_EQUIVALENT=CSV.replace(b"A;",b"Z;")
CSV_INVALID=b"Nazwa;Cena\nA;nieznana\nB;7\n"
BASELINE="Zapisz punkt odniesienia rutyny Przeglad"
COMPARE="Porownaj rutyne Przeglad z punktem odniesienia"
REMOVE="Usun punkt odniesienia rutyny Przeglad"
