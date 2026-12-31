import io,struct,zlib,wave
from pathlib import Path
from agent import Workspace,Memory
import gui
class NoModel:
    def complete(self,*arg):raise AssertionError('no model')
READ='Podaj częstotliwość próbkowania Mono.wav, a w Logo.png rozdzielczość i liczbę rekordów Tabela.csv.'
CRIT='Czy te wyniki spełniają warunki: Mono.wav ma dokładnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokładnie 2 rekordy?'
def png():
    w,h=400,220
    def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+chunk(b'IEND',b'')
def files(broken=False):
    b=io.BytesIO()
    with wave.open(b,'wb') as w:w.setparams((1,2,8000,4,'NONE','not compressed'));w.writeframes(struct.pack('<hhhh',0,32767,-32768,0))
    return {'Mono.wav':b'invalid' if broken else b.getvalue(),'Logo.png':png(),'Tabela.csv':b'Nazwa,Cena\nA,1\nB,2\n'}
def setup(root,broken=False):
    f=files(broken)
    for n,v in f.items():(root/n).write_bytes(v)
    return f
def state(root,db=':memory:'):
    mem=Memory(db);return gui.State(Workspace(root),mem,NoModel()),mem
