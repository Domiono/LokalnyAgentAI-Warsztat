"""Bounded read-only preview of the workshop image archive."""
import hashlib,io,json,struct,zipfile
MAX_ZIP=8*1024*1024
MAX_PNG=6*1024*1024
def extract_image(data):
    if not isinstance(data,bytes) or not 0<len(data)<=MAX_ZIP:raise ValueError("Archiwum obrazu jest za duże.")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=z.namelist()
        if len(names)!=2 or set(names)!={"image.png","report.json"}:raise ValueError("Nieoczekiwany układ archiwum.")
        for name,max_size in (("image.png",MAX_PNG),("report.json",65536)):
            f=z.getinfo(name)
            if f.file_size<=0 or f.file_size>max_size or f.flag_bits&1:raise ValueError("Nieprawidłowy rozmiar pliku wynikowego.")
        png=z.read("image.png")
        report=json.loads(z.read("report.json"))
    if png[:8]!=b"\x89PNG\r\n\x1a\n" or png[12:16]!=b"IHDR" or len(png)<24 or struct.unpack(">II",png[16:24])!=(512,512):raise ValueError("Nieprawidłowy obraz.")
    if not isinstance(report,dict) or report.get("sha256")!=hashlib.sha256(png).hexdigest():raise ValueError("Obraz nie zgadza się z raportem.")
    return png
