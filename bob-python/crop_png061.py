"""Lossless bounded pixel rectangle crop, separate image, no source modification."""
import re,zlib,struct
from png_alpha056 import decode
from program_adapters import safe_path
BAD="Nie przygotowałem kopii. Prostokąt musi mieścić się w obrazie PNG 8-bit RGB/RGBA bez przeplotu, maks. 1 megapiksel."
PAT=re.compile(r"(?iu)(?:wytnij|przytnij)\s+(?:fragment|obszar)\s+(?:obrazu\s+)?(?:w\s+)?(?:z\s+)?pliku\s+([A-Za-z0-9_./-]{1,160}\.png)\s+x\s*(\d{1,5})\s+y\s*(\d{1,5})\s+szeroko(?:ść|sc)\s*(\d{1,5})\s+wysoko(?:ść|sc)\s*(\d{1,5})(?:\s*px)?[?!]?")
def request(text):
    m=PAT.fullmatch(text.strip())
    return (m[1],*(int(v) for v in m.groups()[1:])) if m else None

def crop(raw,x,y,tw,th):
    w,h,ch,data,_,_=decode(raw)
    if ch not in (3,4) or min(x,y)<0 or min(tw,th)<1 or x+tw>w or y+th>h:raise ValueError(BAD)
    expected=b"".join(data[(j*w+x)*ch:(j*w+x+tw)*ch] for j in range(y,y+th))
    def chunk(t,v):return struct.pack(">I",len(v))+t+v+struct.pack(">I",zlib.crc32(t+v)&0xffffffff)
    scan=b"".join(b"\0"+expected[j*tw*ch:(j+1)*tw*ch] for j in range(th))
    png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",tw,th,8,2 if ch==3 else 6,0,0,0))+chunk(b"IDAT",zlib.compress(scan,6))+chunk(b"IEND",b"")
    a,b,c,pixels,_,_=decode(png)
    if (a,b,c)!=(tw,th,ch) or pixels!=expected:raise ValueError(BAD)
    return png,w,h,tw,th,x,y,ch
def run(w,path,*rect):
    p=safe_path(w.root,path,{".png"})
    with p.open("rb") as f:return crop(f.read(8*1024*1024+1),*rect)
def answer(w,h,tw,th,x,y,ch):
    return f"Wyciąłem osobny fragment PNG {w} × {h} → {tw} × {th}; x {x}, y {y} od lewego górnego rogu (od zera). Zachowałem dokładne próbki {'RGB' if ch==3 else 'RGBA'}; bez skalowania, metadane PNG pominięte. Oryginał bez zmian. Zapisz kopię poniżej."
