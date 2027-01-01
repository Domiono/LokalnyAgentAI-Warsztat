"""Exact synthetic only. No copyrighted audio; WAV silence."""
import pathlib,struct,zlib,wave,random,sys
p=pathlib.Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
with wave.open(str(p/'Mono.wav'),'wb') as w:w.setparams((1,2,8000,0,'NONE','not compressed'));w.writeframes(b'\0\0'*1000000)
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
r=random.Random(71);raw=b''.join(b'\0'+r.randbytes(400*3) for y in range(220))
(p/'Logo.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',400,220,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
(p/'Tabela.csv').write_text('name,count\na,1\nb,2\n')
