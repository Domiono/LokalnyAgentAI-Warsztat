"""Read only PNG IHDR metadata and compute an RGBA8 allocation estimate."""
import re,struct,zlib
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:rozmiar|wymiary|pamięć|pamiec)\s+(?:tekstury|obrazu|png)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?",text.strip())
 return m[1] if m else None
def header(raw):
 if len(raw)!=33 or raw[:8]!=b"\x89PNG\r\n\x1a\n" or raw[8:16]!=b"\x00\x00\x00\x0dIHDR" or zlib.crc32(raw[12:29])!=struct.unpack(">I",raw[29:33])[0]:raise ValueError("Niepoprawny nagłówek PNG.")
 w,h,depth,color,compression,filter_,interlace=struct.unpack(">IIBBBBB",raw[16:29])
 valid={0:{1,2,4,8,16},2:{8,16},3:{1,2,4,8},4:{8,16},6:{8,16}}
 if not 1<=w<=32768 or not 1<=h<=32768 or depth not in valid.get(color,()) or compression!=0 or filter_!=0 or interlace not in (0,1):raise ValueError("Nieobsługiwane parametry PNG.")
 return w,h,depth,color
def report(raw,size):
 w,h,depth,color=header(raw);estimate=w*h*4
 return f"PNG: {w} × {h} pikseli; głębia {depth} bit; plik {size} B. Szacunek RGBA8: {estimate} B ({estimate/1048576:.2f} MiB) przed kompresją GPU.\nOdczytałem tylko nagłówek IHDR z kontrolą CRC; nie dekodowałem obrazu, nie sprawdzałem całego PNG ani rzeczywistej pamięci GPU."
def run(w,path):
 p=safe_path(w.root,path,{".png"})
 with p.open("rb") as f:raw=f.read(33)
 return report(raw,p.stat().st_size)
