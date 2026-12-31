from native_form069 import parse_fields
from native_composed_form069 import make_spec
SPECS=[
 make_spec(parse_fields("Nazwa tekst, Stawka liczba, Dni liczba"),"Kwota","stawka razy dni"),
 make_spec(parse_fields("Nazwa tekst, Liczba sztuk liczba, Suma liczba"),"Cena","suma przez liczba_sztuk"),
]
CSV='\ufeff"Nazwa";"Stawka";"Dni";"Kwota"\r\n"\'=2+2";"12.5";"3";"37.5"\r\n"Kot";"7";"2";"14"\r\n'.encode("utf-8")
