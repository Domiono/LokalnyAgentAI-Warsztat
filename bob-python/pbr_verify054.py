"""Verify procedural material's saved PNG data and tile edges, not its appearance."""
import io,json,re,struct,zipfile,zlib
from natural_chat import fold
from png_info052 import header
NAMES=("basecolor.png","normal.png","roughness.png","height.png")
MAX_MAP=6*1024*1024

def requested(text):
 return fold(text).rstrip(" ?!.") in ("sprawdz ostatni material pbr","sprawdz zapisane mapy pbr","zweryfikuj ostatnia teksture pbr")

def map_check(raw,n,channels):
 if not 0<len(raw)<=MAX_MAP or header(raw[:33])!=(n,n,8,2 if channels==3 else 0) or raw[28]!=0:raise ValueError("Format mapy")
 pos=33;compressed=bytearray();ended=False;had_idat=False
 while pos+12<=len(raw):
  size=struct.unpack_from(">I",raw,pos)[0];kind=raw[pos+4:pos+8];end=pos+12+size
  if end>len(raw) or zlib.crc32(raw[pos+4:end-4])!=struct.unpack_from(">I",raw,end-4)[0]:raise ValueError("CRC")
  if kind==b"IDAT" and not ended:
   had_idat=True;compressed.extend(raw[pos+8:end-4])
  elif kind==b"IEND" and size==0 and had_idat and end==len(raw):
   ended=True;break
  else:raise ValueError("Niekanoniczny generator PNG")
  pos=end
 if not ended:raise ValueError("Niepełny PNG")
 stride=n*channels+1;expected=n*stride
 d=zlib.decompressobj();pixels=d.decompress(bytes(compressed),expected+1)
 if len(pixels)!=expected or not d.eof or d.unconsumed_tail or d.unused_data:raise ValueError("Nieprawidłowe dane PNG")
 seams=True
 for y in range(n):
  off=y*stride
  if pixels[off]!=0:raise ValueError("Nieobsługiwany filtr")
  if pixels[off+1:off+1+channels]!=pixels[off+stride-channels:off+stride]:seams=False
 return seams and pixels[1:stride]==pixels[-stride+1:]

def archive_report(archive,preview):
 if not isinstance(archive,bytes) or not 0<len(archive)<=8*1024*1024:raise ValueError("Archiwum")
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  names=z.namelist()
  if len(names)!=5 or set(names)!=set(NAMES+("report.json",)):raise ValueError("Układ archiwum")
  for name in names:
   info=z.getinfo(name)
   if not 0<info.file_size<=(65536 if name=="report.json" else MAX_MAP) or info.flag_bits&1:raise ValueError("Rozmiar mapy")
  report=json.loads(z.read("report.json"));n=report.get("recipe",{}).get("resolution")
  if type(n) is not int or n not in (256,512,1024) or report.get("maps")!=list(NAMES):raise ValueError("Raport")
  good=seams=0
  for i,name in enumerate(NAMES):
   raw=z.read(name)
   if i==0 and raw!=preview:raise ValueError("Podgląd niezgodny")
   same=map_check(raw,n,3 if i<2 else 1);good+=1;seams+=same
 return result(n,good,seams)

def result(n,good,seams):
 return f"Materiał PBR {n} × {n}: {good}/4 map poprawnych strukturalnie, {seams}/4 z identycznymi przeciwległymi krawędziami."+"\nOdczyt zapisanego wyniku; bez ponownego generowania. Nie oceniam automatycznie wyglądu ani działania materiału w silniku."

def latest(db):
 rows=db.execute("""SELECT a.detail,p.png,p.archive FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id
 LEFT JOIN chat_media_refs r ON r.message_id=m.id LEFT JOIN chat_media p ON p.message_id=COALESCE(r.source_id,m.id)
 WHERE m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
 ORDER BY m.id DESC LIMIT 40""").fetchall()
 for detail,png,archive in rows:
  try:a=json.loads(detail)
  except (ValueError,TypeError):continue
  if isinstance(a,dict) and a.get("kind")=="material":
   try:return archive_report(archive,png)
   except (ValueError,TypeError,AttributeError,OSError,zipfile.BadZipFile,RuntimeError,zlib.error):return "Nie potwierdziłem kompletności lub integralności ostatnich map PBR. Nie wygenerowałem nowych."
 return "Nie ma zapisanego materiału PBR do sprawdzenia w bieżącej historii."
