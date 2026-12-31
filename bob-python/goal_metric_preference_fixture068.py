from goal_flow_fixture068 import FILES as BASE
FILES={name:BASE["Miasto.glb"] for name in ("Miasto.glb","Miasto2.glb","Wysoka.glb","Most.glb")}
FILES["Bad.glb"]=b"not a GLB"
STEPS=[
 ("Sprawdź wielkość Miasto.glb i Miasto2.glb","Który wynik chcesz otrzymać?"),
 ("Nie, chodziło mi o rozmiar pliku, nie wymiary","Zapamiętałem ten wybór pomiaru"),
 ("Wznów plan","Odzyskałem zapisane wyniki"),
 ("Sprawdź rozmiar Wysoka.glb i Most.glb","Proponuję tę opcję"),
 ("wybieram 2","2/2 ma odczyt"),
 ("Zapomnij wybór pomiaru","Zapomniałem wybory pomiaru"),
 ("Sprawdź rozmiar Wysoka.glb i Most.glb","Który wynik chcesz otrzymać?"),
 ("Chodziło mi o metadane, a nie wymiary, wyślij je na GitHub","Wybierz jeden z podanych wyników"),
 ("2","2/2 ma odczyt"),
 ("Sprawdź wielkość Miasto.glb i Bad.glb","Który wynik chcesz otrzymać?"),
 ("Chodzi mi o rozmiar pliku, a nie wymiary","1/2 ma odczyt"),
]
