"""Frozen prior reference decoder for migration/measurement; never shipped as active route."""
import hashlib,struct,zlib
from material_photo import MAX_SIDE,_paeth
def old_decode(raw,*,before_pixels=None):
    if not isinstance(raw,bytes) or not 33<=len(raw)<=20*1024*1024:raise ValueError("Nieprawidłowy rozmiar PNG.")
    if raw[:8]!=b"\x89PNG\r\n\x1a\n":raise ValueError("Nieprawidłowy PNG.")
    pos=8;w=h=channels=0;blocks=[];end=False
    while pos+12<=len(raw):
        length=struct.unpack_from(">I",raw,pos)[0];t=raw[pos+4:pos+8];start=pos+8;stop=start+length
        if stop+4>len(raw):raise ValueError("Uszkodzony PNG.")
        data=raw[start:stop]
        if zlib.crc32(t+data)&0xffffffff!=struct.unpack_from(">I",raw,stop)[0]:raise ValueError("Niezgodna suma PNG.")
        pos=stop+4
        if t==b"IHDR":
            if w or length!=13:raise ValueError("Nieprawidłowy nagłówek PNG.")
            w,h,bit,ctype,comp,flt,interlace=struct.unpack(">IIBBBBB",data)
            if not 16<=w<=MAX_SIDE or not 16<=h<=MAX_SIDE or bit!=8 or ctype not in (0,2,4,6) or comp or flt or interlace:raise ValueError("Obsługiwany PNG RGB/RGBA/gray 8-bit, bez przeplotu, 16–2048 px.")
            channels={0:1,2:3,4:2,6:4}[ctype]
        elif t==b"IDAT":
            if not w:raise ValueError("Brak nagłówka PNG.")
            blocks.append(data)
        elif t==b"IEND":
            end=True;break
        elif t[:1].isupper() and t not in (b"PLTE",):raise ValueError("Nieobsługiwany krytyczny blok PNG.")
    if not end or not blocks or not channels:raise ValueError("Niepełny PNG.")
    if before_pixels is not None:before_pixels(w,h)
    stride=w*channels;expected=(stride+1)*h
    stream=zlib.decompressobj()
    scan=stream.decompress(b"".join(blocks),expected+1)
    if len(scan)!=expected or not stream.eof or stream.unconsumed_tail or stream.unused_data:raise ValueError("Nieprawidłowy rozmiar danych PNG.")
    result=bytearray(w*h*3);prev=bytearray(stride)
    for y in range(h):
        f=scan[y*(stride+1)];line=bytearray(scan[y*(stride+1)+1:(y+1)*(stride+1)])
        if f>4:raise ValueError("Nieprawidłowy filtr PNG.")
        if f:
            for i in range(stride):
                a=line[i-channels] if i>=channels else 0;b=prev[i];c=prev[i-channels] if i>=channels else 0
                x=a if f==1 else b if f==2 else (a+b)//2 if f==3 else _paeth(a,b,c)
                line[i]=(line[i]+x)&255
        prev=line
        for x in range(w):
            i=x*channels;j=(y*w+x)*3
            if channels in (2,4) and line[i+channels-1]!=255:raise ValueError("Tekstura ze zdjęcia musi być nieprzezroczysta.")
            if channels in (1,2):result[j:j+3]=bytes((line[i],)*3)
            else:result[j:j+3]=line[i:i+3]
    return w,h,result,hashlib.sha256(raw).hexdigest()
