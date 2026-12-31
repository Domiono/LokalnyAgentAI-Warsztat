import io,zipfile,struct,zlib,wave
from glb_bounds_fixture059 import fixture
def png():
    raw=b"IHDR"+struct.pack(">IIBBBBB",320,200,8,6,0,0,0)
    return b"\x89PNG\r\n\x1a\n"+struct.pack(">I",13)+raw+struct.pack(">I",zlib.crc32(raw))
def wav():
    b=io.BytesIO()
    with wave.open(b,"wb") as w:w.setparams((1,2,8000,0,"NONE","not compressed"));w.writeframes(struct.pack("<4h",0,32767,1,-32768))
    return b.getvalue()
def zipped():
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:z.writestr("../bad.txt",b"x")
    return b.getvalue()
FILES={"ustawienia.json":b'{"k":1,"k":2}',"dane.csv":b"a,b\n1,2\n3\n","bounds.glb":fixture(),"obraz.png":png(),"audio.wav":wav(),"result.zip":zipped()}
QUESTIONS=(
 ("Czy w ustawienia.json powtarzaja sie klucze?","Powtórzone klucze w tych samych obiektach JSON: 1."),
 ("Czy dane.csv ma wiersze z roznymi kolumnami?","rekordy o innej liczbie kolumn 1"),
 ("Jakie wymiary ma obraz.png?","PNG: 320 × 200 pikseli"),
 ("Czy audio.wav ma przesterowania?","próbki na granicy zakresu 2"),
 ("Czy result.zip ma ryzykowne sciezki?","ścieżki ryzykowne 1"),
 ("Jaka jest suma kontrolna pliku dane.csv?","SHA-256"),
)
