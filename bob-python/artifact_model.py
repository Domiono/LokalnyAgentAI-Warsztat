"""Read verified Blender result archives without extracting or running files."""
import io,json,re,zipfile,struct
from artifact_photo import MAX_ZIP
def model_preview(archive):
    if not isinstance(archive,bytes) or not 1<=len(archive)<=MAX_ZIP:raise ValueError("Nieprawidłowe archiwum modelu.")
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        info=z.infolist();names=[x.filename for x in info]
        if len(info)>32 or len(names)!=len(set(names)) or sum(x.file_size for x in info)>64*1024*1024:raise ValueError("Nieoczekiwany rozmiar modelu.")
        required={"preview.png","model.glb","model.blend","report.json","validated.json"}
        if not required<=set(names):raise ValueError("Niepełne archiwum modelu.")
        for item in info:
            if item.is_dir() or not re.fullmatch(r"[A-Za-z0-9_.-]{1,120}",item.filename) or item.filename.startswith(".") or (item.filename not in required and not item.filename.endswith(".png")) or item.file_size>40*1024*1024:raise ValueError("Nieoczekiwany plik modelu.")
        checked=json.loads(z.read("validated.json")).get("glb_verified")
        valid=checked is True or (isinstance(checked,dict) and checked.get("tool")=="glb_metadata" and type(checked.get("file_bytes")) is int and checked["file_bytes"]==z.getinfo("model.glb").file_size)
        if z.read("model.glb")[:4]!=b"glTF" or not valid:raise ValueError("Brak zweryfikowanego modelu.")
        png=z.read("preview.png")
        if not 24<=len(png)<=6*1024*1024 or not png.startswith(b"\x89PNG\r\n\x1a\n") or png[12:16]!=b"IHDR" or any(not 1<=v<=2048 for v in struct.unpack_from(">II",png,16)):raise ValueError("Nieprawidłowy podgląd modelu.")
        return png
