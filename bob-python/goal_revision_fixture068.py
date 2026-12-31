import struct,zlib
from goal_flow_fixture068 import FILES as BASE
FILES={k:BASE[k] for k in ("Dane.csv","Broken.png","Obraz2.png","Config.json")}
raw=b"IHDR"+struct.pack(">IIBBBBB",96,48,8,6,0,0,0)
MUTATION=b"\x89PNG\r\n\x1a\n"+struct.pack(">I",13)+raw+struct.pack(">I",zlib.crc32(raw))
STEPS=[
 ("Sprawdź Dane.csv i Broken.png","1/2 ma odczyt"),
 ("Nie o to chodziło, sprawdź Config.json zamiast Broken.png","Nie zmieniłem poprzedniego planu"),
 ("Nie o to chodziło, sprawdź Obraz2.png zamiast Broken.png","Zastąpię tylko niepotwierdzony plik Broken.png"),
 ("Nie","Anulowałem poprawkę zakresu"),
 ("Nie o to chodziło, sprawdź Obraz2.png zamiast Broken.png","Zachowam 1"),
 ("Tak, sprawdź","2/2 ma odczyt"),
 ("Wznów plan","Odzyskałem zapisane wyniki"),
 ("Sprawdź Dane.csv i Broken.png","1/2 ma odczyt"),
 ("Nie ten plik, sprawdź Obraz2.png","Zastąpię tylko niepotwierdzony plik Broken.png"),
 ("Tak","Nie potwierdziłem aktualnej poprawki zakresu"),
]
