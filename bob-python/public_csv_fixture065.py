import public_web
Q="Otworz https://example.com/data.csv"
FOLLOW="Pokaz tabele z tej strony"
URL="https://example.com/data.csv"
EXPECTED="Publiczny CSV: 2 rekordów danych, 3 kolumn"
CSV='Nazwa;Ilosc;Opis\r\nA;2;"tekst, element"\r\nB;3;"=1+1"\r\n'
def read(u):
 assert u==URL
 return public_web.extract(CSV.encode(),u,"text/csv; charset=utf-8")
