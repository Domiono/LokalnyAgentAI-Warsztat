import json,struct
from glb_phone_audit_fixture062 import FILES as BASE
from glb_texture_compare_fixture061 import png
# Rebuild a second real GLB with exact smaller image bytes using same buffer view.
def small_model():
 raw=BASE['model.glb'];n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n]);b=bytearray(raw[28+n:])
 view=doc['bufferViews'][doc['images'][0]['bufferView']];off=view['byteOffset'];previous=view['byteLength'];image=png(256,256);view['byteLength']=len(image)
 b[off:off+previous]=image;b.extend(b'\0'*((-len(b))%4));doc['buffers'][0]['byteLength']=len(b)
 j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
 return struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
FILES={**BASE,'small.glb':small_model()}
STEPS=[
 ("Zapamietaj budzet modeli na telefon: 1 MiB i 2 trojkatow","Zapamiętałem Twój budżet modeli"),
 ("Sprawdz model model.glb wedlug zapamietanego budzetu","tekstury 1 MiB z mipmapami — przekroczony; trójkąty w instancjach 2 — w zakresie"),
 ("Sprawdz model small.glb wedlug zapamietanego budzetu","tekstury 1 MiB z mipmapami — w zakresie; trójkąty w instancjach 2 — w zakresie"),
 ("Porownaj modele model.glb i small.glb wedlug zapamietanego budzetu","Oba modele sprawdzone osobno"),
 ("Zapamietaj budzet modeli na telefon: 6 MiB i 1 trojkatow","Inny budżet jest już zapisany"),
 ("Zmien budzet modeli na telefon: 6 MiB i 1 trojkatow","Zapamiętałem Twój budżet modeli"),
 ("Sprawdz model model.glb wedlug zapamietanego budzetu","tekstury 6 MiB z mipmapami — w zakresie; trójkąty w instancjach 1 — przekroczony"),
 ("Sprawdz model uv.glb wedlug zapamietanego budzetu","trójkąty w instancjach 1 — niepotwierdzony"),
 ("Usun budzet modeli na telefon","Usunąłem budżet modeli"),
 ("Sprawdz model model.glb wedlug zapamietanego budzetu","Nie mam zapamiętanego budżetu"),
]
def verify(i,a,raw):
 rows=list(json.loads(raw).values())
 if i<5:assert rows==[[1,2]]
 elif i<8:assert rows==[[6,1]]
 else:assert rows==[]
 assert 'model.glb' not in raw and 'small.glb' not in raw
 if i==3:assert "model.glb" in a and "small.glb" in a and "tekstury 1 MiB z mipmapami — przekroczony" in a and "tekstury 1 MiB z mipmapami — w zakresie" in a
