"""Generate tileable approximate material maps from a user-selected PNG.

No external packages, no hidden network, no modification of the original.
Only bounded RGB/RGBA/gray 8-bit, non-interlaced PNG files accepted.
Color correction and normal/height inference are heuristic, not measured PBR.
"""
import math,struct,zlib,hashlib,json
from pathlib import Path
from array import array
from material_jobs import png,clamp

MAX_SIDE=2048
def _paeth(a,b,c):
    p=a+b-c;pa,pb,pc=abs(p-a),abs(p-b),abs(p-c)
    return a if pa<=pb and pa<=pc else b if pb<=pc else c

def decode_png(path,*,before_pixels=None):
    path=Path(path).expanduser().resolve(strict=True)
    if not path.is_file() or path.suffix.lower()!=".png" or not 33<=path.stat().st_size<=20*1024*1024:raise ValueError("Wybierz prawidłowy plik PNG (maks. 20 MB).")
    raw=path.read_bytes()
    return decode_png_bytes(raw,before_pixels=before_pixels)

def decode_png_bytes(raw,*,before_pixels=None):
    if not isinstance(raw,bytes) or not 33<=len(raw)<=20*1024*1024:raise ValueError("Nieprawidłowy rozmiar PNG.")
    if raw[:8]!=b"\x89PNG\r\n\x1a\n":raise ValueError("Nieprawidłowy PNG.")
    pos=8;w=h=channels=0;has_blocks=False;end=False
    view=memoryview(raw)
    while pos+12<=len(raw):
        length=struct.unpack_from(">I",raw,pos)[0];t=raw[pos+4:pos+8];start=pos+8;stop=start+length
        if stop+4>len(raw):raise ValueError("Uszkodzony PNG.")
        data=view[start:stop]
        if zlib.crc32(data,zlib.crc32(t))&0xffffffff!=struct.unpack_from(">I",raw,stop)[0]:raise ValueError("Niezgodna suma PNG.")
        pos=stop+4
        if t==b"IHDR":
            if w or length!=13:raise ValueError("Nieprawidłowy nagłówek PNG.")
            w,h,bit,ctype,comp,flt,interlace=struct.unpack(">IIBBBBB",data)
            if not 16<=w<=MAX_SIDE or not 16<=h<=MAX_SIDE or bit!=8 or ctype not in (0,2,4,6) or comp or flt or interlace:raise ValueError("Obsługiwany PNG RGB/RGBA/gray 8-bit, bez przeplotu, 16–2048 px.")
            channels={0:1,2:3,4:2,6:4}[ctype]
        elif t==b"IDAT":
            if not w:raise ValueError("Brak nagłówka PNG.")
            has_blocks=True
        elif t==b"IEND":
            end=True;break
        elif t[:1].isupper() and t not in (b"PLTE",):raise ValueError("Nieobsługiwany krytyczny blok PNG.")
    if not end or not has_blocks or not channels:raise ValueError("Niepełny PNG.")
    if before_pixels is not None:before_pixels(w,h)
    stride=w*channels;expected=(stride+1)*h
    # Inflate into one bounded scan buffer. Neither CRC nor zlib needs a
    # second copy of the complete compressed image or an IDAT join.
    stream=zlib.decompressobj();scan=bytearray(expected);written=0
    # All chunks have already passed CRC and bounds validation above.
    # A second header walk avoids retaining one Python tuple per tiny IDAT.
    pos=8
    while pos+12<=len(raw):
        length=struct.unpack_from(">I",raw,pos)[0];t=raw[pos+4:pos+8];start=pos+8;stop=start+length;pos=stop+4
        if t==b"IEND":break
        if t!=b"IDAT":continue
        for i in range(start,stop,65536):
            part=view[i:min(stop,i+65536)]
            while part:
                data=stream.decompress(part,min(65536,expected-written+1))
                if written+len(data)>expected or stream.unused_data:raise ValueError("Nieprawidłowy rozmiar danych PNG.")
                scan[written:written+len(data)]=data;written+=len(data)
                tail=stream.unconsumed_tail
                if len(tail)==len(part) and not data:raise ValueError("Nieprawidłowy rozmiar danych PNG.")
                part=tail
    # zlib can retain output after consuming all supplied input when max_length
    # was hit; drain it in bounded pieces without adding input.
    while not stream.eof:
        data=stream.decompress(b"",min(65536,expected-written+1))
        if not data:break
        if written+len(data)>expected or stream.unused_data:raise ValueError("Nieprawidłowy rozmiar danych PNG.")
        scan[written:written+len(data)]=data;written+=len(data)
    if written!=expected or not stream.eof or stream.unconsumed_tail or stream.unused_data:raise ValueError("Nieprawidłowy rozmiar danych PNG.")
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

def align_crop(w,h,rgb):
    """Choose large opposing edge strips with similar appearance before blending.
    Coarse deterministic search; retains at least roughly 75% of each dimension.
    """
    def find(axis,start_other,end_other):
        total=w if axis==0 else h
        advance=max(1,total//100);margin=max(2,total//80)
        minspan=int(total*.76);maxspan=total-2*margin-1
        if maxspan<minspan:return (0,total-1)
        best=(float("inf"),margin,total-margin-1)
        samples=range(start_other+1,end_other, max(1,(end_other-start_other)//72))
        for start in range(margin,total-minspan-margin,advance):
            for end in range(start+minspan,total-margin,advance):
                span=end-start;cost=0;count=0
                for pos in samples:
                    for offset in (-2,0,2):
                        if axis==0:i=(pos*w+start+offset)*3;j=(pos*w+end+offset)*3
                        else:i=((start+offset)*w+pos)*3;j=((end+offset)*w+pos)*3
                        cost+=(abs(rgb[i]-rgb[j])+abs(rgb[i+1]-rgb[j+1])+abs(rgb[i+2]-rgb[j+2]))/3;count+=1
                score=cost/max(1,count)+4*(1-span/maxspan)
                if score<best[0]:best=(score,start,end)
        return best[1],best[2]
    x0,x1=find(0,0,h-1);y0,y1=find(1,x0,x1)
    return x0,y0,x1,y1

def square_crop(crop):
    """Use the largest centered square inside the edge-aligned crop.

    The output must be square: crop rather than stretch rectangular source
    pixels. Endpoint spans (not sample counts) determine the sampling scale.
    """
    x0,y0,x1,y1=crop
    span=min(x1-x0,y1-y0)
    if span<=0:raise ValueError("Nieprawidłowy obszar źródłowy.")
    left=x0+(x1-x0-span)//2;top=y0+(y1-y0-span)//2
    return left,top,left+span,top+span

def resample_crop(w,h,rgb,n,crop=None):
    if crop is None:
        side=min(w,h);left=(w-side)//2;top=(h-side)//2;crop=(left,top,left+side-1,top+side-1)
    x0,y0,x1,y1=crop
    def coords(start,end):
        result=[]
        for i in range(n):
            pos=start+i*(end-start)/(n-1);j=int(pos);result.append((j,min(j+1,end),pos-j))
        return result
    xs=coords(x0,x1);ys=coords(y0,y1)
    out=array("f",[0])* (n*n*3)
    for y,(a,b,v) in enumerate(ys):
        for x,(c,d,u) in enumerate(xs):
            i=(y*n+x)*3
            for z in range(3):out[i+z]=((rgb[(a*w+c)*3+z]*(1-u)+rgb[(a*w+d)*3+z]*u)*(1-v)+(rgb[(b*w+c)*3+z]*(1-u)+rgb[(b*w+d)*3+z]*u)*v)/255
    return out

def tile_crossfade(raw,n):
    # After alignment, blend directly across a narrow edge strip. The center
    # never shifts or crossfades, so repeated structured patterns stay crisp.
    band=max(3,n//24);period=n-1
    xpass=array("f",raw);result=array("f",raw)
    for y in range(n):
        for x in range(band):
            u=x/band;weight=.5*(1-u*u*(3-2*u))
            a=(y*n+x)*3;b=(y*n+period-x)*3
            for z in range(3):
                xpass[a+z]=raw[a+z]*(1-weight)+raw[b+z]*weight
                xpass[b+z]=raw[b+z]*(1-weight)+raw[a+z]*weight
    result=array("f",xpass)
    for y in range(band):
        v=y/band;weight=.5*(1-v*v*(3-2*v))
        for x in range(n):
            a=(y*n+x)*3;b=((period-y)*n+x)*3
            for z in range(3):
                result[a+z]=xpass[a+z]*(1-weight)+xpass[b+z]*weight
                result[b+z]=xpass[b+z]*(1-weight)+xpass[a+z]*weight
    return result

def generate_from_image(source,out,resolution=512,roughness=.8,strength=1.5,*,before_compute=None):
    if type(resolution) is not int or resolution not in (256,512,1024):raise ValueError("Wybierz 256, 512 lub 1024.")
    if type(roughness) not in (int,float) or not .1<=roughness<=1 or type(strength) not in (int,float) or not .2<=strength<=4:raise ValueError("Nieprawidłowa siła/roughness.")
    before_pixels=None
    if before_compute is not None:
        from heavy_local068 import large_import
        def before_pixels(w,h):
            if large_import(resolution,w,h):before_compute()
    w,h,raw,sha=decode_png(source,before_pixels=before_pixels);n=resolution;period=n-1
    edge_crop=align_crop(w,h,raw);crop=square_crop(edge_crop)
    tiled=tile_crossfade(resample_crop(w,h,raw,n,crop),n)
    luminance=array("f",(.2126*tiled[i]+.7152*tiled[i+1]+.0722*tiled[i+2] for i in range(0,len(tiled),3)))
    # Remove low-frequency shading from *derived height*, not from source colors.
    # A small wrapped blur acts as a high-pass filter.
    height=array("f",[0])*(n*n)
    off=max(2,n//80)
    for y in range(n):
        yy=y%period
        for x in range(n):
            xx=x%period;i=y*n+x
            avg=sum(luminance[((yy+dy)%period)*n+((xx+dx)%period)] for dy in (-off,0,off) for dx in (-off,0,off))/9
            height[i]=clamp(.5+(luminance[i]-avg)*strength)
    color=bytearray(n*n*3);norm=bytearray(n*n*3);rough=bytearray(n*n);hm=bytearray(n*n)
    for y in range(n):
        yy=y%period
        for x in range(n):
            xx=x%period;i=y*n+x;j=i*3
            dx=(height[yy*n+(xx+1)%period]-height[yy*n+(xx-1)%period])*2
            dy=(height[((yy+1)%period)*n+xx]-height[((yy-1)%period)*n+xx])*2
            mag=math.sqrt(1+dx*dx+dy*dy)
            norm[j:j+3]=bytes([round((.5-.5*dx/mag)*255),round((.5+.5*dy/mag)*255),round((.5+.5/mag)*255)])
            color[j:j+3]=bytes(round(clamp(tiled[j+z])*255) for z in range(3))
            rough[i]=round(clamp(roughness-.10*(height[i]-.5))*255);hm[i]=round(height[i]*255)
    out=Path(out)
    if out.exists():raise ValueError("Katalog wyniku już istnieje.")
    out.mkdir(parents=True)
    for name,b,channels in (("basecolor.png",color,3),("normal.png",norm,3),("roughness.png",rough,1),("height.png",hm,1)):
        stride=n*channels
        for y in range(n):b[y*stride+stride-channels:y*stride+stride]=b[y*stride:y*stride+channels]
        b[(n-1)*stride:n*stride]=b[:stride]
        assert all(b[(y*n)*channels:(y*n+1)*channels]==b[(y*n+n-1)*channels:(y*n+n)*channels] for y in range(n))
        assert b[:stride]==b[(n-1)*stride:]
        png(out/name,n,n,bytes(b),channels)
    report={"kind":"photo_derived","source_sha256":sha,"source_dimensions":[w,h],"aligned_crop":list(crop),"resolution":n,"roughness":roughness,"height_strength":strength,"maps":["basecolor.png","normal.png","roughness.png","height.png"],"edge_continuity":"exact duplicated boundary on all 4 maps","note":"Mapa koloru z wybranego PNG (mogą pozostać cienie); mapy wysokości, normalne i szorstkość są heurystyczne, nie są pomiarem fizycznym. Upscaling nie dodaje szczegółów źródłowych."}
    if crop!=edge_crop:
        retained=(crop[2]-crop[0]+1)*(crop[3]-crop[1]+1)
        report.update(edge_aligned_crop=list(edge_crop),crop_mode="center_square_no_stretch",source_crop_pixels=[retained,w*h])
        report["note"]+=" Kwadrat bez rozciągania: centralny kwadrat obszaru dopasowanego do krawędzi. Zachowano "+str((100*retained+w*h//2)//(w*h))+"% pikseli źródłowego kadru przed skalowaniem; reszta pominięta."
    (out/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    return report
