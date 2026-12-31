from goal_flow_fixture068 import FILES as BASE
from glb_preview_fixture060 import FILES as GOOD
FILES={"Dane.csv":BASE["Dane.csv"],"Config.json":BASE["Config.json"],"Nowe.csv":b"Produkt,Cena\nA,7\nB,4\nC,8\n","Inne.json":b'{"new":1,"new":2,"new":3,"x":4}',"Dzwiek.wav":BASE["Dzwiek.wav"],"Broken.json":b'{"broken":',"A.glb":GOOD["model.glb"],"B.glb":GOOD["model.glb"],"Old.png":BASE["Obraz.png"],"New.png":BASE["Obraz.png"]}
MUTATION=b'{"new":1,"new":2,"new":3,"new":4}'
STEPS=[
 ("Sprawdź, czy Dane.csv i Config.json są poprawne.","2/2 ma odczyt"),
 ("Zapamiętaj ten sposób","Zapamiętałem sprawdzony sposób"),
 ("Sprawdź tak samo Inne.json i Nowe.csv","Nie mam sprawdzonego sposobu"),
 ("Sprawdź tak samo Nowe.csv i Dzwiek.wav","Nie mam sprawdzonego sposobu"),
 ("Sprawdź tak samo Nowe.csv i Inne.json","Proponuję sprawdzony wcześniej sposób"),
 ("Tak, sprawdź","2/2 ma odczyt"),
 ("Wznów plan","Odzyskałem zapisane wyniki"),
 ("Jakie wymiary mają Old.png i A.glb?","2/2 ma odczyt"),
 ("Zapamiętaj ten sposób","Zapamiętałem sprawdzony sposób"),
 ("Zrób tę samą kontrolę dla New.png i B.glb","Proponuję sprawdzony wcześniej sposób"),
 ("Wykonaj tę kontrolę","2/2 ma odczyt"),
 ("Zapomnij sposób sprawdzania","Zapomniałem zapamiętane sposoby"),
 ("Sprawdź tak samo Nowe.csv i Inne.json","Nie mam sprawdzonego sposobu"),
 ("Sprawdź Dane.csv i Broken.json","1/2 ma odczyt"),
 ("Zapamiętaj ten sposób","Nie zapamiętałem sposobu"),
]
