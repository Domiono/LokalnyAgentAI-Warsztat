"""Synthetic immutable input bytes, normal Polish read/user history prompts."""
import io,struct,zlib,wave

def png(w,h):
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+chunk(b'IEND',b'')
stream=io.BytesIO()
with wave.open(stream,'wb') as w:w.setparams((1,2,11025,8,'NONE','not compressed'));w.writeframes(struct.pack('<hhhhhhhh',0,1,-1,2,-2,3,-3,4))
FILES={'Karta.png':png(23,31),'Ton.wav':stream.getvalue(),'Tabela.csv':b'Kategoria,Ilosc\nA,2\nB,4\nC,8\n','Uklad.json':b'{"polka":3,"polka":4}'}
CHANGED={'Karta.png':png(77,88),'Tabela.csv':b'Kategoria,Ilosc\nX,999\n'}
FOLDERS=('BobQA','BobQA2')
FIRST='Sprawdz, czy Karta.png i Ton.wav sa poprawne.';SECOND='Sprawdz pliki Tabela.csv i Uklad.json.'
LIST='Pokaz ostatnie lokalne odczyty';LATEST='Wroc do ostatniego planu odczytow';PICK='Wroc do odczytu 1';PICK2='Wroc do odczytu 2';LEGACY='Podsumuj kolumne Ilosc w pliku Tabela.csv'
MISSING='Nie widzę potwierdzonego pasującego lokalnego odczytu w bieżącej rozmowie i projekcie.'
PICK_HOLD='Wybierz numer z właśnie pokazanej listy lokalnych odczytów. Nie powtarzam odczytu automatycznie.'
RESTORED='Przywrócony zapisany odczyt (bez ponownego otwierania pliku):\n'
HISTORICAL='To dane z wcześniejszej kontroli, nie potwierdzenie obecnego stanu plików.'
