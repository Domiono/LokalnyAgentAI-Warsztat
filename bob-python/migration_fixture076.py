"""0.76 direct 0.75 migration fixture: preserve all proven prior cases and saved owner provenance."""
from migration_fixture071 import *
import migration_fixture071 as legacy
BASELINES={75:"76d6205982a40ec2eee2750583ba5382ce20ca58"}
OWNER_SEED=(("Zapamietaj, ze mam na imie Iga.","Zapamiętałem"),("Jak mam na imie?","Masz na imię Iga."))
OWNER_VERIFY=(("Jak mam na imie?","Masz na imię Iga."),("Skad o tym wiesz?","Skorzystałem z Twojej notatki „mam na imie Iga”."),("Zamiast tego, zapamietaj, ze mam na imie Lena.","Poprawiłem pamięć"),("Jak mam na imie?","Masz na imię Lena."))
FACT_REQUESTS=(OWNER_VERIFY[0][0],OWNER_VERIFY[1][0])
FACT_ANCHOR={"kind":"local_chat_history","personal_fact":True}
OLD_NOTE="mam na imie Iga."
NEW_NOTE="mam na imie Lena."
MODEL_NAME="bielik-15b-chat.gguf"
PART_NAME="bielik-15b-chat.part"
PART_BYTES=b"QA synthetic untrusted incomplete download prefix; not GGUF"
def seed(version):return legacy.seed(70 if version==75 else version)+(OWNER_SEED if version==75 else ())
def verify(version):return legacy.verify(70 if version==75 else version)
def keys(version):return legacy.keys(70 if version==75 else version)
def owner_before(notes):
 assert notes==[OLD_NOTE,"lubie zielone kubki"],notes
def owner_after(notes):
 assert notes==[NEW_NOTE,"lubie zielone kubki"],notes
