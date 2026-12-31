from material_jobs import png_bytes
RAW=png_bytes(128,64,bytes([255,0,0]*64+[0,30,255]*64)*64,3)
Q='Sprawdz wymiary grafika.png, a potem przygotuj mniejsza kopie do 64 px jako mini.png.'
STEPS=[(Q,'Zapisano nową kopię PNG mini.png'),('Sprawdz zapis kopii','Sprawdziłem istniejącą kopię mini.png'),(Q,'Nie nadpisałem istniejącego pliku'),('Sprawdz zapis kopii','Sprawdziłem istniejącą kopię mini.png'),('Sprawdz zapis kopii','Nie potwierdziłem zapisu kopii'),('Wznow zapis kopii','Nie potwierdziłem zapisu kopii'),('Odrzuc zapis kopii','Odrzuciłem tylko lokalny zapis'),('Chce najpierw sprawdzic obraz grafika.png, potem zmniejszyc go do 64 pikseli i zapisac osobno jako druga.png.','Zapisano nową kopię PNG druga.png'),(Q+' Wyslij na GitHub.','Nie rozpocząłem tworzenia kopii')]
EXPECTED_RGB=bytes([255,0,0]*32+[0,30,255]*32)*32
