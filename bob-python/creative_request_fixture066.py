"""Held-out natural requests, intentionally no public repository or model."""
QUESTIONS=[
 ("Chciałbym realistyczne zdjęcie domu, lokalnie","Przygotowałem lokalny opis obrazu","local_photo"),
 ("Bob, mam prośbę: przygotuj obraz lasu bez GitHuba","Przygotowałem lokalny opis obrazu","local_photo"),
 ("Potrzebuję prostego modelu 3D krzesła lokalnie","Krzesło 3D z oparciem","local_blender"),
 ("Byłabym wdzięczna, gdybyś przygotował model 3D ławki, lokalnie","Prosty model 3D","local_blender"),
 ("Proszę o teksturę betonu 256 px","Wygenerowałem cztery mapy materiału PBR","material"),
 ("Czy mógłbyś dla mnie wygenerować zdjęcie domu, lokalnie?","Przygotowałem lokalny opis obrazu","local_photo"),
]
AMBIGUOUS=[
 "Zrób zdjęcie domu i model 3D domu",
 "Zrób model 3D krzesła i przygotuj teksturę drewna",
]
DEFERRED=[
 "Zrób zdjęcie lasu, ale nie generuj jeszcze",
 "Potrzebuję modelu 3D krzesła, lecz nie uruchamiaj generatora",
]

AMBIGUOUS_SHARED=["Chciałbym obraz albo model 3D krzesła"]
