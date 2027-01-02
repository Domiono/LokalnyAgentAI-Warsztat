"""0.75 direct migration fixture: reuse proven 0.74 migration corpus."""
from migration_fixture071 import *
import migration_fixture071 as legacy
BASELINES={74:"b8683802acda65e9b063c9967733705f263e75dd"}
OWNER_SEED=(("Zapamietaj, ze mam na imie Iga.","Zapamiętałem"),("Jak mam na imie?","Masz na imię Iga."))
OWNER_VERIFY=(("Jak mam na imie?","Masz na imię Iga."),("Skad o tym wiesz?","Skorzystałem z Twojej notatki „mam na imie Iga”."),("Zamiast tego, zapamietaj, ze mam na imie Lena.","Poprawiłem pamięć"),("Jak mam na imie?","Masz na imię Lena."))
FACT_REQUESTS=(OWNER_VERIFY[0][0],OWNER_VERIFY[1][0])
FACT_ANCHOR={"kind":"local_chat_history","personal_fact":True}
OLD_NOTE="mam na imie Iga."
NEW_NOTE="mam na imie Lena."
MODEL_NAME="bielik-15b-chat.gguf"
PART_NAME="bielik-15b-chat.part"
PART_BYTES=b"QA synthetic untrusted incomplete download prefix; not GGUF"
def seed(version):
 assert version==74
 return legacy.seed(70)+OWNER_SEED
def verify(version):
 assert version==74
 return legacy.verify(70)
def keys(version):
 assert version==74
 return legacy.keys(70)
def owner_before(notes):
 assert notes==[OLD_NOTE,"lubie zielone kubki"],notes
def owner_after(notes):
 assert notes==[NEW_NOTE,"lubie zielone kubki"],notes
