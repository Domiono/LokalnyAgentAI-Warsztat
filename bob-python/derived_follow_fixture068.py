from material_jobs import png_bytes
RAW=png_bytes(256,128,bytes([255,0,0]*128+[0,30,255]*128)*128,3)
STEPS=[('Sprawdz wymiary grafika.png, potem zmniejsz do 128 px jako mini.png.','Zapisano nową kopię PNG mini.png'),('Teraz zejdz do polowy rozmiaru','Proponuję nowy plik mini_64px.png'),('tak','Proponuję nowy plik mini_64px_2.png'),('tak','Zapisano nową kopię PNG mini_64px_2.png'),('Teraz zmniejsz go o polowe jako najmniejsza.png','Zapisano nową kopię PNG najmniejsza.png'),('Sprawdz zapis kopii','Sprawdziłem istniejącą kopię najmniejsza.png'),('Teraz zmniejsz do 16 px','Nie potwierdziłem ostatniej kopii'),('Sprawdz wymiary grafika.png, potem zmniejsz do 128 px jako fresh.png.','Zapisano nową kopię PNG fresh.png'),('Teraz zmniejsz o polowe jako stale.png','Nie potwierdziłem ostatniej kopii')]
# Fixture-only external changes simulate races, never app edits.
MUTATIONS={2:{'mini_64px.png':b'existing collision'},8:{'fresh.png':b'tampered'}}
def pixels(size):return bytes([255,0,0]*(size//2)+[0,30,255]*(size//2))*(size//2)
