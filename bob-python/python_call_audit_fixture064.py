FILES={"Billing.py":b'''def charge(price, tax, currency="PLN"):
    return price * tax
charge(
    4,
)
charge(2, 3, "PLN", 4)
charge(1, tax=2, vat=3)
charge(1, price=3, tax=4)
charge(1, tax=2)
charge = other
charge()
def decorated(*args):
    pass
decorated(1,2)
''',"Complex.py":b"v = f'{1+2}'\n"}
Q=[("Sprawdz argumenty wywolan funkcji w pliku Python Billing.py","sprawdzone wywołania 5; kandydaci na błędy 4"),("Sprawdz bledy argumentow w pliku Python Complex.py","Kontrola argumentów niepełna")]
DETAILS=["wiersz 3, charge: brakuje: tax","wiersz 6, charge: za dużo argumentów pozycyjnych","wiersz 7, charge: nieznany argument vat","wiersz 8, charge: powtórzony argument price","Zakres niepełny"]
