from native_form069 import parse_fields
BODY="Nazwa tekst, Ilosc liczba, Data wpisu data"
BODY2="Towar tekst, Cena liczba, Magazyn tekst, Dzien data"
FIELDS=parse_fields(BODY);FIELDS2=parse_fields(BODY2)
CSV='\ufeff"Nazwa";"Ilosc";"Data wpisu"\r\n"\'=2+2";"-2.5";"2026-12-30"\r\n"Kot";"7";"2026-12-31"\r\n'.encode("utf-8")
