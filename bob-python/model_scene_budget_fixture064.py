from glb_tube_fixture064 import Q,verify
from project_model_save064 import extract
from glb_texture058 import inspect
ONE="Czy ten model nadaje sie do mojej gry na telefon?"
MANY="Czy 100 takich modeli nada sie do gry na telefon z budzetem 10000 trojkatow?"
def check(archive,answer):
 verify(archive);raw,m=extract(archive);t={};inspect(lambda i,n:raw[i:i+n],len(raw),metrics=t)
 assert m["triangles"]==192 and m["primitives"]==1 and t["mips"]==0
 assert "100 kopii: 19200" in answer and "przekroczony o 9200" in answer and "0 B przy współdzieleniu" in answer and "nie jest pomiar FPS" in answer
