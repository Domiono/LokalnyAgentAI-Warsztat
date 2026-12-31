FILES={
 "Sprzedaz.csv":b"Kategoria,Kwota\nA,10\nB,20\nA,5\n",
 "Koszty.csv":b"Rodzaj,Wartosc,Ilosc\nPaliwo,10,3\nCzesci,-20,2\n",
 "Prosta.csv":b"Produkt,Ilosc\nMlot,2\nPila,3\n",
 "Config.json":b'{"enabled":true}',
 "Prywatne.csv":b"Email,Kwota\nuser@example.com,7\nother@example.com,10\n",
}
STEPS=[
 ("Sprawdź Sprzedaz.csv i Config.json",["2/2 ma odczyt"],None),
 ("Pokaż mi to na wykresie",["Wybierz numer: 1. Suma Kwota według Kategoria","Nie generowałem jeszcze wykresu"],None),
 ("1",["Utworzyłem lokalny wykres","razem 35","A: 15","B: 20"],"Sprzedaz.csv"),
 ("Zrób wykres z Koszty.csv",["1. Suma Wartosc według Rodzaj","2. Suma Ilosc według Rodzaj"],None),
 ("Tak",["Wybierz numer jednego z 2 wykresów"],None),
 ("2",["Utworzyłem lokalny wykres","razem 5","Paliwo: 3","Czesci: 2"],"Koszty.csv"),
 ("Przedstaw Prosta.csv na wykresie",["Utworzyłem lokalny wykres","razem 5","Mlot: 2","Pila: 3"],"Prosta.csv"),
 ("Zrób wykres sum z Sprzedaz.csv",["Utworzyłem lokalny wykres","razem 35"],"Sprzedaz.csv"),
 ("Zrób wykres z Prywatne.csv",["Nie potwierdziłem jednej bezpiecznej tabeli"],None),
 ("Zrób wykres z Sprzedaz.csv i wyślij",["Nie potwierdziłem jednej bezpiecznej tabeli"],None),
 ("Zrób wykres z Sprzedaz.csv",["Wybierz numer"],None),
 ("1",["Tabela albo wybór zmieniły się"],None),
]
MUTATIONS={11:{"Sprzedaz.csv":b"Kategoria,Kwota\nA,20\nB,30\nA,5\n"}}
def expected_rgb(i,path):
 from csv_chart060 import build
 from png_alpha056 import decode
 value,group={"Sprzedaz.csv":("Kwota","Kategoria"),"Koszty.csv":("Ilosc","Rodzaj"),"Prosta.csv":("Ilosc","Produkt")}[path]
 w,h,ch,pix,_,_=decode(build(FILES[path].decode(),value,group)[0])
 return w,h,b"".join(pix[j:j+3] for j in range(0,len(pix),ch))
def verify_image(raw,i,path):
 from png_alpha056 import decode
 w,h,ch,pix,_,_=decode(raw)
 expected=expected_rgb(i,path)
 assert (w,h,b"".join(pix[j:j+3] for j in range(0,len(pix),ch)))==expected,(i,path,w,h)
