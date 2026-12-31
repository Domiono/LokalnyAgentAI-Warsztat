import hashlib
FILES={"a.csv":b"nazwa,cena,netto\na,12,10\nb,18,15\n","b.csv":b"nazwa,cena,netto\nc,2,1\nd,3,2\n"}
H="Sprawdz SHA-256 pliku a.csv z "+hashlib.sha256(FILES["a.csv"]).hexdigest()
B=hashlib.sha256(FILES["b.csv"]).hexdigest()
